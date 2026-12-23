"""Local binary task adaptation from precomputed frozen embeddings and ID rosters."""
import argparse
import csv
import json
from math import isfinite
from pathlib import Path

from .adaptation import AutoHead, verify_auto
from .adapters import IdentityEncoder
from .core import _read_json
from .industrial import _string, _write
from .ledger import PrivacyLedger


_CONFIG={'name','encoder_id','dimension','regime','n_reference','n_train','n_test',
         'requirements','studies','max_depth'}


def _head(path):
    spec=_read_json(path)
    if type(spec) is not dict or set(spec)!=_CONFIG or type(spec['requirements']) is not dict:
        raise ValueError('See AUTO_CSV.md for the exact configuration schema')
    return AutoHead(IdentityEncoder(spec.pop('encoder_id')),**spec)


def _header(d,labeled):
    return ['id']+[f'x{i}' for i in range(d)]+(['y'] if labeled else [])


def _rosters(root,p):
    seen=set()
    roles={}
    for role in ('train','test','reference'):
        ids=root/(role+'.ids')
        n=p['n_'+role]
        if n==0:
            if ids.exists() or (root/'reference.csv').exists():
                raise ValueError('Regime C requires a folder without reference files')
            continue
        with ids.open(encoding='utf8') as f:
            batch=tuple(_string(line.rstrip('\r\n')) for line in f)
        if len(batch)!=n or len(set(batch))!=n or not seen.isdisjoint(batch):
            raise ValueError('Wrong size or overlapping role rosters')
        roles[role]=batch
        seen.update(batch)
    return roles


def _rows(root,role,ids,d,labeled):
    # Called lazily. Protected files open only inside the charged engine.
    with (root/(role+'.csv')).open(encoding='utf8',newline='') as f:
        reader=csv.reader(f,strict=True)
        header=_header(d,labeled)
        if next(reader,None)!=header:
            raise ValueError('Unexpected CSV header')
        for key in ids:
            row=next(reader,None)
            if not row or len(row)!=len(header) or row[0]!=key:
                raise ValueError('Row does not match the ordered identity roster or schema')
            try:
                x=tuple(float(v) for v in row[1:1+d])
            except (ValueError,OverflowError):
                raise ValueError('Expected finite numeric features') from None
            if not all(map(isfinite,x)):
                raise ValueError('Expected finite numeric features')
            if labeled:
                if row[-1] not in ('0','1'):
                    raise ValueError('Use binary labels')
                yield key,x,int(row[-1])
            else:
                yield key,x
        if next(reader,None) is not None:
            raise ValueError('Unexpected extra CSV record')


def _run(args):
    head=_head(args.config)
    if args.plan_id is not None and head.plan_id!=args.plan_id:
        raise ValueError('Changed plan')
    p=head.contract()
    if not p['preflight']['allowed']:
        raise ValueError(p['preflight']['reason'])
    if not args.disjoint or args.out.exists():
        raise ValueError('Confirm disjoint roles and provide a new output directory')
    authority=PrivacyLedger(args.ledger,create=False)
    authority.balance('training',_string(args.cohort))  # Validate the alias before claiming rows.
    ids=_rosters(args.data,p)
    def factory(role):
        return lambda: _rows(args.data,role,ids[role],p['dimension'],
                             role!='reference' or p['regime']=='A')
    result=head.fit_and_certify(factory('train'),factory('test'),
        reference=factory('reference') if 'reference' in ids else None,
        train_keys=ids['train'],test_keys=ids['test'],ledger=authority,cohort=args.cohort,
        out=args.out,disjoint=args.disjoint)
    return result.verify()


def _demo(root,regime):
    root.mkdir(mode=0o700,exist_ok=False)
    p=dict(name='Synthetic sign detector',encoder_id='synthetic-vector-1',dimension=2,
           regime=regime,n_reference=0 if regime=='C' else 500,n_train=4800,n_test=4800,
           studies=1,max_depth=2,requirements=dict(risk='0.10',excess_risk='0.01',
           training_privacy='1',inference_privacy='2',recall='0.70',false_alarm='0.20',
           confidence='0.95'))
    _write(root/'config.json',p)
    for role in ('reference','train','test'):
        if not p['n_'+role]:
            continue
        labeled=role!='reference' or regime=='A'
        with (root/(role+'.ids')).open('x',encoding='utf8') as keys, \
             (root/(role+'.csv')).open('x',encoding='utf8',newline='') as rows:
            writer=csv.writer(rows)
            writer.writerow(_header(2,labeled))
            for i in range(p['n_'+role]):
                key=f'toy-{regime}-{role}-{i}'
                target=int(i%10==0)
                keys.write(key+'\n')
                writer.writerow([key,5 if target else -1,(i%7)/100]+([target] if labeled else []))
    return dict(synthetic=True,regime=regime)


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='cmd',required=True)
    a=sub.add_parser('demo',help='Write artificial data in a new local directory')
    a.add_argument('directory',type=Path)
    a.add_argument('--regime',choices=('A','B','C'),default='C')
    sub.add_parser('provision',help='One-time creation of a new private authority').add_argument('ledger',type=Path)
    sub.add_parser('plan',help='Public configuration only').add_argument('config',type=Path)
    a=sub.add_parser('run',help='One charged fit and assessment')
    a.add_argument('config',type=Path)
    for key in ('data','ledger','out'):
        a.add_argument('--'+key,required=True,type=Path)
    a.add_argument('--cohort',required=True)
    a.add_argument('--disjoint',action='store_true',required=True)
    a.add_argument('--plan-id')
    for cmd in ('verify','export'):
        a=sub.add_parser(cmd)
        a.add_argument('path',type=Path)
        a.add_argument('--id',required=True)
        if cmd=='export':
            a.add_argument('--out',type=Path,required=True)
    args=parser.parse_args(argv)
    try:
        if args.cmd=='demo':
            result=_demo(args.directory,args.regime)
        elif args.cmd=='provision':
            if args.ledger.exists():
                raise FileExistsError('Existing ledger')
            PrivacyLedger(args.ledger)
            result=dict(provisioned=True)
        elif args.cmd=='plan':
            head=_head(args.config)
            result=dict(plan_id=head.plan_id,**head.preflight())
        elif args.cmd=='run':
            result=_run(args)
        else:
            release=verify_auto(args.path,expected_id=args.id)
            result=release.verify(args.id)
            if args.cmd=='export':
                result=dict(release_id=release.export(args.out),exported=True)
    except Exception as exc:
        # Never print raw embeddings, identifiers, CSV values or underlying error text.
        parser.exit(2,'Operation stopped ('+type(exc).__name__+'). Check the private setup and AUTO_CSV.md. '
                    'A failed run can retain a charge. Do not retry protected rows.\n')
    print(json.dumps(result,sort_keys=True,indent=2))


if __name__=='__main__':
    main()
