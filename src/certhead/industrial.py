"""One protected training release, a persisted model lock, then one prospective gate.

Both protected streams must be lazy, disjoint and subject to the same local
authority. Only the saved output bundle belongs outside the trusted process.
"""
from copy import deepcopy
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import combinations
import json
import os
from pathlib import Path

from .core import _read_json,_digest,canonical,_label
from .tree import PublicTree
from .ledger import PrivacyLedger
from .statistics import release
from .privacy import noise
from .dual_runtime import DeviceClient,RemoteDecoder,_Local
from .prospective import _margin,_release,_POLICY,_BETA
from .joint_audit import joint_bounds,_rate_limits

FORMAT='certhead-field-1.0'
METRICS=('risk','excess','central','local','recall','false_alarm')
TREE=PublicTree(3,((0,.5),(1,.5),(1,.5),(2,.5),(2,.5),(2,.5),(2,.5)))
RATIO=F(369,50)


def _string(v):
    if not isinstance(v,str) or not v or v.strip()!=v or len(v)>1024:
        raise ValueError('Expected a nonempty canonical string')
    return v


def _write(path,value):
    # Each file is persisted before the next stage starts. Never overwrite.
    with Path(path).open('x',encoding='utf8') as stream:
        json.dump(value,stream,sort_keys=True,indent=2,allow_nan=False)
        stream.write('\n')
        stream.flush()
        os.fsync(stream.fileno())


def _checked(actual,wanted,field):
    if canonical(actual)!=canonical(wanted):
        raise ValueError('Mismatch in '+field)


def _verify_encoder(encoder,eid):
    if not callable(encoder) or getattr(encoder,'encoder_id',None)!=eid:
        raise ValueError('Expected the locked encoder')


def _book():
    for tick in range(11):
        yield tick,tick,0
    for a,b in combinations(range(11),2):
        for mask in range(256):
            yield a,b,mask


def _fit(training,contract):
    """Find best training safety margin under exactly the declared limits."""
    n=contract['n_train']
    if (set(training)!={'n','pairs','T'} or type(training['n']) is not int or
        training['n']!=n or training['T'] is not None or len(training['pairs'])!=8 or
        any(len(row)!=2 or any(type(x) is not int for x in row) for row in training['pairs'])):
        raise ValueError('Malformed signed training release')
    x=[[max(0,v) for v in row] for row in training['pairs']]
    neg,pos=map(sum,zip(*x))
    mass=neg+pos
    rate=[(sum(u for i,(u,v) in enumerate(x) if m>>i&1),
           sum(v for i,(u,v) in enumerate(x) if m>>i&1)) for m in range(256)]
    def loss(a,b,m):
        fp,tp=rate[m]
        return a*a*(neg-fp)+b*b*fp+(10-a)**2*(pos-tp)+(10-b)**2*tp
    opt=min(loss(*z) for z in _book())
    # All slacks scaled by 200. Do not floor until the assessment.
    def order(z):
        a,b,m=z
        c=loss(a,b,m)
        fp,tp=rate[m]
        w=min(2*(10*mass-c),mass-c+opt,20*(10*tp-7*pos),40*(neg-5*fp),
              200*(pos-1),200*(neg-1))
        return -w,c,-tp,fp,a,b,m
    a,b,m=min((z for z in _book() if 0<z[2]<255),key=order)
    model=dict(kind='device',encoder_id=contract['encoder_id'],tree=TREE.to_dict(),grid=10,
               ticks=[a,b],mask=m,threshold=str(F(b,10)),wire='randomized_flag',ratio=str(RATIO))
    return model


def _contract(name,description,signals,encoder_id,provenance,n_train,n_test,n_public):
    if (any(type(i) is not int or i<0 for i in (n_train,n_test,n_public)) or
        min(n_train,n_test)<2 or len(signals)!=3 or len(set(signals))!=3):
        raise ValueError('Need three unique binary signals and fixed role sizes')
    return dict(format=FORMAT,name=_string(name),description=_string(description),
                signals=[_string(x) for x in signals],encoder_id=_string(encoder_id),
                provenance=_string(provenance),n_train=n_train,n_test=n_test,n_public=n_public,
                tree=TREE.to_dict(),policy=deepcopy(_POLICY),confidence='19/20',
                winner='maximize_minimum_normalized_margin_then_minimize_brier',
                comparison='11 constants and 55 score pairs with all 256 index assignments',
                training='signed_geometric_2/3',assessment='one_minimum_margin_geometric_3/8',
                wire='only_one_scheduled_randomized_flag',local_ratio=str(RATIO),
                unit='one fixed-role record',scope='fixed_cohort_only',deployable=False)


def _rebuild(c):
    expected=_contract(**{k:c[k] for k in ('name','description','signals','encoder_id','provenance',
                                               'n_train','n_test','n_public')})
    _checked(c,expected,'contract')
    return expected


def _lock(c,training,model):
    return dict(contract_id=_digest(c),training_id=_digest(training),model_id=_digest(model),
                encoder_id=c['encoder_id'],n=c['n_test'],heads=14091)


def _proof(lock,observed):
    return _release(dict(source_id=lock['contract_id'],training_id=lock['training_id'],
                    lock_id=_digest(lock),encoder_id=lock['encoder_id'],model_id=lock['model_id'],
                    heads=14091,variant='industrial_locked'),lock['n'],observed)


def portfolio_bounds(record,count=2):
    """One extra conservative adjustment for a prespecified group of studies."""
    joint_bounds(record)
    if type(count) is not int or not 1<=count<=10000:
        raise ValueError('Choose a fixed positive number of studies')
    radius=0
    while count*_BETA**(radius+1)/(1+_BETA)>F(1,20):
        radius+=1
    n=record['n']
    lower=min(n//200,record['noisy_margin']-radius)
    bounds={k:['0','1'] for k in ('risk','excess','recall','false_alarm')}
    if lower>=0:
        rec,fp=_rate_limits(n,lower)
        bounds.update(risk=['0',str(F(1,10)-F(lower,n))],
                      excess=['0',str(F(1,100)-F(2*lower,n))],
                      recall=[str(rec),'1'],false_alarm=['0',str(fp)])
    return dict(studies=count,radius=radius,lower_margin=lower,
                coverage=str(1-count*_BETA**(radius+1)/(1+_BETA)),bounds=bounds,
                decision='CERTIFIED' if lower>=0 else 'INCONCLUSIVE')


def _report(c,model,lock,record):
    bounds=joint_bounds(record)
    shared=dict(release_id=record['release_id'],model_id=lock['model_id'],lock_id=record['lock_id'],
                deployable=False)
    items={}
    for k in METRICS:
        obj=dict(**shared,key=k,limit=c['policy'][k],check=record['checks'][k])
        if k in bounds:
            obj.update(interval=bounds[k],coverage=record['coverage'],n=record['n'],
                       scope='fixed assessment, simultaneous over one release draw',
                       side='lower' if k=='recall' else 'upper')
            if k=='excess':
                obj.update(heads=lock['heads'],comparator=c['comparison'])
        elif k=='central':
            obj.update(training_epsilon='2 log(3/2)',assessment_epsilon='log(8/3)',
                       accounting_cap='1',delta=0,adjacency=c['unit'],
                       composition='parallel for disjoint protected roles only',
                       excludes='Public reference and design rows, source archives and earlier disclosures')
        else:
            obj.update(epsilon='log(369/50)',ratio=str(RATIO),delta=0,
                       wire=c['wire'],excludes='Exact local decision, scores, metadata, timing, physical actions and logs')
        items[k]=obj
    report=dict(**shared,name=c['name'],description=c['description'],encoder_id=c['encoder_id'],
                n_public=c['n_public'],n_train=c['n_train'],n_test=c['n_test'],policy=c['policy'],
                scores=[str(F(t,10)) for t in model['ticks']],threshold=model['threshold'],mask=model['mask'],
                signals=c['signals'],checks=record['checks'],decision=record['decision'],
                met=list(record['checks'].values()).count('CERTIFIED'),bounds=bounds,
                observed_margin=record['noisy_margin'],radius=record['radius'],
                lower_margin=record['lower_margin'],coverage=record['coverage'],heads=14091)
    return report,items


@dataclass(frozen=True)
class FieldResult:
    contract: dict
    training: dict
    model: dict
    lock: dict
    release: dict
    report: dict
    certificates: dict

    def verify(self,expected_id=None):
        c=_rebuild(self.contract)
        m=_fit(self.training,c)
        _checked(self.model,m,'model')
        l=_lock(c,self.training,m)
        _checked(self.lock,l,'lock')
        r=_proof(l,self.release['noisy_margin'])
        _checked(self.release,r,'release')
        if expected_id is not None and expected_id!=r['release_id']:
            raise ValueError('Untrusted release ID')
        report,items=_report(c,m,l,r)
        _checked(self.report,report,'report')
        _checked(self.certificates,items,'certificates')
        return report

    def local_demo(self,encoder,*,expected_id,ledger=None):
        """Evaluation-only client for fresh inputs. No remote transport or actuation."""
        snapshot=deepcopy(self)
        _string(expected_id)
        if snapshot.verify(expected_id)['decision']!='CERTIFIED':
            raise PermissionError('Six simultaneous passes are required')
        m=snapshot.model
        _verify_encoder(encoder,m['encoder_id'])
        if ledger is not None and not isinstance(ledger,PrivacyLedger):
            raise ValueError('Expected a provisioned ledger')
        local=_Local(encoder,m['encoder_id'],TREE,m['mask'],RATIO,RATIO,ledger,RATIO)
        decoder=RemoteDecoder(tuple(F(t,10) for t in m['ticks']),F(m['threshold']))
        return DeviceClient(local,decoder)


def verify_field(folder,*,expected_id=None):
    folder=Path(folder)
    def load(key):
        return _read_json(folder/(key+'.json'))
    obj=FieldResult(*(load(k) for k in ('contract','training','model','lock','release','report')),
                    {k:load('certificates/'+k) for k in METRICS})
    obj.verify(expected_id)
    return obj


class FieldTrial:
    """Fixed public binary feature map with private head training and one untouched cohort."""
    def __init__(self,*,name,description,signals,encoder_id,provenance,n_train,n_test,n_public):
        self._data=_contract(name,description,signals,encoder_id,provenance,n_train,n_test,n_public)
        self._id=_digest(self._data)

    def contract(self):
        if _digest(self._data)!=self._id:
            raise ValueError('Modified contract')
        return deepcopy(self._data)

    def run(self,*,public_keys,training,assessment,encoder,ledger,cohort,out,disjoint=False):
        """Provide three lazy zero-argument factories. Each is invoked once in order."""
        c=self.contract()
        if disjoint is not True or not isinstance(ledger,PrivacyLedger):
            raise ValueError('Confirm disjoint roles and provision a persistent ledger')
        if not all(callable(f) for f in (public_keys,training,assessment)):
            raise ValueError('Use lazy role factories')
        _verify_encoder(encoder,c['encoder_id'])
        folder=Path(out)
        folder.mkdir(exist_ok=False,parents=True)
        _write(folder/'contract.json',c)
        seen=set()
        for key in public_keys():
            if _string(key) in seen:
                raise ValueError('Repeated ID in public roles')
            seen.add(key)
        if len(seen)!=c['n_public']:
            raise ValueError('Unexpected public size')
        # One pre-spend before either role opens. A failure never cancels the charge.
        ledger.reserve_training(cohort,train_epsilon=1,assessment_epsilon=1,limit=1)
        def cells(factory,n):
            used=0
            for key,raw,y in factory():
                if _string(key) in seen or used>=n:
                    raise ValueError('Duplicate identity or wrong number of records')
                seen.add(key)
                _verify_encoder(encoder,c['encoder_id'])
                x=tuple(encoder(raw))
                _verify_encoder(encoder,c['encoder_id'])
                if len(x)!=3 or any(bit not in (0,1) for bit in x):
                    raise ValueError('Expected three binary signals')
                yield TREE.route(tuple(int(bit) for bit in x)),int(_label(y,'binary'))
                used+=1
            if used!=n:
                raise ValueError('Role size mismatch')
        signed=release(cells(training,c['n_train']),leaves=8,Q=1,budget=1,
                       assessment=False,layout='leaves',mechanism='geometric')
        _write(folder/'training.json',signed)
        m=_fit(signed,c)
        _write(folder/'model.json',m)
        l=_lock(c,signed,m)
        _write(folder/'lock.json',l)
        for name,obj in [('contract',c),('training',signed),('model',m),('lock',l)]:
            _checked(_read_json(folder/(name+'.json')),obj,name)
        # Never export raw cohort statistics, even for an unsuccessful study.
        pairs=[[0,0] for _ in range(8)]
        for i,y in cells(assessment,c['n_test']):
            pairs[i][y]+=1
        observation=_margin(pairs,m['ticks'],m['mask'])+noise(_BETA)
        record=_proof(l,observation)
        _write(folder/'release.json',record)
        report,items=_report(c,m,l,record)
        _write(folder/'report.json',report)
        (folder/'certificates').mkdir()
        for k,v in items.items():
            _write(folder/'certificates'/(k+'.json'),v)
        return verify_field(folder,expected_id=record['release_id'])
