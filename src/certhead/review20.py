"""Verify a frozen shadow trial without access to its sensors or ledger."""
import argparse
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
import json
from .core import _digest,canonical,_read_json
from .industrial import _checked,_write,_string
from .renewal191 import verify_renewal
from .study20 import registration,prepare,Archive
from hashlib import sha256
from .dispatch20 import journal
from .audit20 import check
from .operations18 import levels
from .privacy import fixed

ROOT=Path(__file__).resolve().parent/'borne_run'
TEMPLATE=Path(__file__).parent/'ui'/'borne20.html'
PROTOCOL='7501dd91c405c9aedc139172f579d6683875c0048eb5144be1cff6e2f9cd5e1c'
RELEASE='54996231e71e52abab32ab364d37292c22348378757c44684e913e7c8f993100'
CHAIN='1273a9b45044c8e3769bae547cb44f079aa83d34122b9463c17def5dffec2710'

def _journal(spec,log,raw):
    prev=PROTOCOL
    content=[]
    for kind,payload in journal(spec,log):
        prev=_digest([prev,kind,payload])
        content.append(canonical([prev,kind,payload])+'\n')
    _checked(prev,CHAIN,'schedule journal ID')
    if ''.join(content)!=raw:
        raise ValueError('Receipt sequence does not match')
    return len(content)

def summarize(t,spec,log):
    metrics=check(t,spec,log)
    history=[]
    confirmed=0
    old=None
    c=t['base']['contract']
    for i,e in enumerate(t['events']):
        model=e['focus']
        issued=[r for r in log['requests'] if r['tip']==e['event_id'] and r['symbol'] is not None]
        incumbent=e['reports'][old] if old is not None else None
        if incumbent is not None and incumbent['passed']==9:
            confirmed+=1
        book=levels(c,t['base']['models'][model]) if model is not None else ()
        flags=sum(book[r['symbol']]>=F(c['threshold']) for r in issued)
        history.append(dict(name=e['name'],n=e['n'],decision=e['action'],head=model,
                        passed=e['passed'],prior=old,prior_passed=incumbent['passed'] if incumbent else None,
                        eligible=e['choice']['eligible'],issued=len(issued),flags=flags,
                        decoded_levels=list(map(str,book))))
        old=model
    metrics.update(history=history,assessed=sum(e['n'] for e in t['events']),
        models=len(t['base']['models']),reports=sum(len(e['reports']) for e in t['events']),
        held_over_passes=confirmed,profile=t['plan']['calibration']['coverage'],
        flags=sum(x['flags'] for x in history),post_initial=metrics['requests']-metrics['counts'].get('PENDING',0))
    return metrics

EVIDENCE='3f91a281078ae67ec1ed8dbdd86ab96762f103fd59e68bf92f80bbf6d630eb29'

def _historical(profile):
    """Reconstruct the original entry point by reverting only the version literal.

    All other pinned source bytes must match the original experiment. Never
    accept a different package entry point or normalize other source changes.
    """
    module=Path(__file__).with_name('__init__.py').read_bytes()
    label=b'__version__ = "2.1.0"'
    if module.count(label)!=1:
        raise ValueError('Unexpected release identity')
    _checked(sha256(module).hexdigest(),profile['code']['__init__'],'installed entry point')
    original=module.replace(label,b'__version__ = "2.0.0"')
    code=dict(profile['code'],__init__=sha256(original).hexdigest())
    return dict(profile,code=code)

def verify(path=None,*,expected_id=None):
    if path is not None and not expected_id:
        raise ValueError('External evidence requires its trusted ID')
    p=_read_json(ROOT/'protocol.json')
    _checked(_digest(p),PROTOCOL,'compiled design')
    t=verify_renewal(ROOT/'track',expected_id=RELEASE)
    _checked(t,_read_json(ROOT/'history.json'),'complete renewal evidence')
    _checked(_historical(registration(t['plan'],p['spec'],p['source'])),p,'frozen sources and policy')
    log=_read_json(ROOT/'receipts.json')
    m=summarize(t,p['spec'],log)
    m['journal_entries']=_journal(p['spec'],log,(ROOT/'journal.txt').read_text(encoding='ascii'))
    times=_read_json(ROOT/'performance.json')
    _checked(times['n'],m['served'],'latency sample size')
    if not (0<times['median_ns']<=times['p95_ns']<=times['p99_ns'] and times['cpu_ns']>0 and times['wall_ns']>0):
        raise ValueError('Invalid service benchmark')
    body=dict(format='certhead-prospective-simulation-2.0',protocol=p,protocol_id=PROTOCOL,
             history=t,receipts=log,journal_id=CHAIN,summary=m,performance=times,
             replay_privacy_spend=0,deployable=False)
    result=dict(body,evidence_id=_digest(body))
    _checked(result['evidence_id'],EVIDENCE,'v2.0 evidence ID')
    if expected_id is not None:
        _checked(_string(expected_id),result['evidence_id'],'expected simulation evidence')
    if path is not None:
        _checked(_read_json(path),result,'evidence content')
    return result

def bands(r):
    a=[]
    for k,d,s in [('risk',6,1),('excess',6,1),('central',0,1),('local',0,1),('recall',2,100),
                  ('false_alarm',2,100),('improvement',2,100),('cost_saving',2,1000),('capacity',2,1000)]:
        v=r['certificates'][k]
        if k in ('central','local'):
            label='ε ≤ '+v['upper']+'  ·  δ = 0'
        elif v['lower'] is None:
            label='Unavailable'
        else:
            label='–'.join(fixed(F(v[z])*s,up=bool(i),digits=d) for i,z in enumerate(('lower','upper')))
            if s==100:
                label+='%'
        a.append([label,v['status']])
    return a

def viewer(data,*,standalone=True):
    p=data['protocol']
    m=data['summary']
    h=data['history']
    rows=[]
    for e in h['events']:
        rows.append([bands(r) for r in e['reports']])
    receipts=[[r['at'],r['state'],r['head'],r['symbol'],r['joined']] for r in data['receipts']['requests']]
    view=dict(stats=m,periods=p['spec']['windows'],decisions=data['receipts']['decisions'],bands=rows,
              requests=receipts,performance=data['performance'],evidence=data['evidence_id'],
              books=[[str(z) for z in levels(h['base']['contract'],x)] for x in h['base']['models']])
    html=TEMPLATE.read_text(encoding='utf8')
    if html.count('__BORNE_JSON__')!=1:
        raise ValueError('Unexpected interface template')
    if not standalone:
        html=html[:html.index('<style>')]+'<link rel="stylesheet" href="/borne20.css">'+html[html.index('</style>')+8:]
        html=html[:html.index('<script>')]+'<script src="/borne20.js"></script>'+html[html.rindex('</script>')+9:]
        html='\n'.join(s for s in html.splitlines() if 'http-equiv="Content-Security-Policy"' not in s)
    return html.replace('__BORNE_JSON__',canonical(view).replace('<','\\u003c'))

def asset(kind):
    if kind not in ('css','js'):
        raise ValueError('Bad asset')
    tag='style' if kind=='css' else 'script'
    return TEMPLATE.read_text(encoding='utf8').split('<'+tag+'>',1)[1].split('</'+tag+'>',1)[0].encode()

def main(argv=None):
    cli=argparse.ArgumentParser(description=__doc__)
    sub=cli.add_subparsers(dest='command',required=True)
    v=sub.add_parser('verify')
    v.add_argument('--file')
    v.add_argument('--id')
    for label in ('export','report'):
        sub.add_parser(label).add_argument('--out',required=True)
    sub.add_parser('rebuild-public').add_argument('--raw',required=True)
    opts=cli.parse_args(argv)
    d=verify(getattr(opts,'file',None),expected_id=getattr(opts,'id',None))
    if opts.command=='export':
        _write(opts.out,d)
    if opts.command=='report':
        with open(opts.out,'x',encoding='utf8',newline='\n') as f:
            f.write(viewer(d))
    if opts.command=='rebuild-public':
        plan,proto=prepare(Archive(opts.raw))
        _checked(_historical(proto),d['protocol'],'public protocol')
        _checked(plan,d['history']['plan'],'public design')
    print(json.dumps(dict(verified=True,evidence_id=d['evidence_id'],deployable=False,replay_privacy_spend=0,
                          **d['summary']),indent=2))
if __name__=='__main__':
    main()
