"""Grouped public design and a single private trial for a bounded physical target."""
from copy import deepcopy
from dataclasses import dataclass, asdict
from fractions import Fraction as F
from math import fsum, sqrt, isfinite
from pathlib import Path

from . import regression_math as rm
from .core import _digest, _read_json
from .dual_runtime import _Local, RemoteClient, RemoteDecoder
from .industrial import _checked, _string, _verify_encoder, _write
from .ledger import PrivacyLedger
from .lifecycle import _schema, _claim
from .regression_audit import check
from .tree import PublicTree, _vector

FORMAT='certhead-bounded-regression-1.6'
METHODS=('Magnitude','Critical event','Joint target','Linear score')
MENU=[(label,depth) for label in METHODS for depth in (1,2)]


def _spec(scale,critical,threshold):
    a,b,d=(F(str(v)) for v in (scale,critical,threshold))
    if not 0<b<=a or not 0<d<=a:
        raise ValueError('Set positive critical and decision levels within the physical scale')
    return dict(scale=str(a),critical=str(b),threshold=str(d))


def _read_reference(encoder,factory,spec):
    identity=_string(encoder.encoder_id)
    keys,x,y,events=[],[],[],[]
    for key,raw,value in factory():
        _verify_encoder(encoder,identity)
        z=_vector(encoder(raw))
        _verify_encoder(encoder,identity)
        if not z or (x and len(z)!=len(x[0])):
            raise ValueError('Inconsistent reference vectors')
        level,event=rm.target(value,spec['scale'],spec['critical'])
        keys.append(_string(key))
        x.append(z)
        y.append(level)
        events.append(event)
    if len(keys)<12 or len(set(keys))!=len(keys):
        raise ValueError('Need at least twelve distinct public examples')
    public_id=_digest([x,list(map(str,y)),events])
    return keys,x,y,events,public_id


def check_reference(encoder,plan,reference):
    _verify_encoder(encoder,plan['encoder_id'])
    ids,_,_,_,digest=_read_reference(encoder,reference,plan)
    _checked(_digest(ids),plan['reference_id'],'ordered public roster')
    _checked(digest,plan['reference_values_id'],'public vectors and targets')
    return ids


def _projection(x,targets):
    """Standardized linear score fitted only on the earlier public segment."""
    cols=list(zip(*x))
    n=len(x)
    center=[fsum(col)/n for col in cols]
    sd=[sqrt(fsum((v-u)**2 for v in col)/n) or 1. for col,u in zip(cols,center)]
    z=[[(v-u)/s for v,u,s in zip(row,center,sd)] for row in x]
    avg=fsum(targets)/n
    residual=[v-avg for v in targets]
    w=[0.]*len(cols)
    # Eight cyclic passes of ridge coordinate descent with squared norm penalty n/20.
    for _ in range(8):
        for j,col in enumerate(zip(*z)):
            step=(fsum(v*r for v,r in zip(col,residual))-n*w[j]/20)/(fsum(v*v for v in col)+n/20)
            residual=[r-step*v for r,v in zip(residual,col)]
            w[j]+=step
    return dict(center=center,scale=sd,weights=w,offset=avg)


def _transform(row,map_spec):
    if map_spec is None:
        return row
    out=map_spec['offset']+fsum(w*((v-u)/s) for w,v,u,s in zip(
        map_spec['weights'],row,map_spec['center'],map_spec['scale'],strict=True))
    if not isfinite(out):
        raise ValueError('Invalid local score')
    return (out,)


def _entry(label,depth,tree,mapping,dev,tune,spec):
    c=dict(spec,leaves=tree.leaves,n_train=dev['n'])
    m=rm.fit(dev,c)
    rm.validate(tune,dict(n_test=tune['n'],leaves=tree.leaves),assessment=True)
    for part in (dev,tune):
        if sum(map(sum,part['pairs']))!=part['n']*rm.S or min(map(min,part['pairs']))<0:
            raise ValueError('Invalid public aggregate')
    metrics=rm.public_metrics(tune,m)
    return dict(name=label+' / '+str(1<<depth)+' leaves',method=label,leaves=tree.leaves,
                tree=tree.to_dict(),mapping=mapping,development=dev,tuning=tune,proxy=m,**metrics)


def _rank(options):
    return min(options,key=lambda v:(-F(v['margin']),F(v['risk'])))


def design_regression(encoder,reference,*,name,unit,scale,critical,threshold,n_train,n_test):
    """Use only ordered, unrestricted public reference triples (key, input, target)."""
    spec=_spec(scale,critical,threshold)
    if any(type(n) is not int or n<2 for n in (n_train,n_test)):
        raise ValueError('Choose fixed positive training and holdout sizes')
    keys,x,y,flags,digest=_read_reference(encoder,reference,spec)
    split=len(x)*2//3
    if set(flags[:split])!={0,1} or set(flags[split:])!={0,1}:
        raise ValueError('Each public time segment must contain both event states')
    candidates=[]
    mag=list(map(float,y[:split]))
    joint=[(v+e)/2 for v,e in zip(mag,flags[:split])]
    for method in METHODS:
        mapping=_projection(x[:split],joint) if method=='Linear score' else None
        vectors=[_transform(v,mapping) for v in x]
        labels={'Magnitude':mag,'Critical event':flags[:split]}.get(method,joint)
        for depth in (1,2):
            tree=PublicTree.from_public(vectors[:split],depth,labels)
            def pool(start,end,second):
                rows=((tree.route(vectors[i]),y[i],flags[i]) for i in range(start,end))
                return rm.accumulate(rows,tree.leaves,second=second)
            candidates.append(_entry(method,depth,tree,mapping,pool(0,split,False),
                                     pool(split,len(y),True),spec))
    selection=dict(candidates=candidates,winner=_rank(candidates)['name'],
                   fit_n=split,tune_n=len(x)-split,certified=False)
    return dict(format=FORMAT,name=_string(name),unit=_string(unit),encoder_id=_string(encoder.encoder_id),
                dimension=len(x[0]),n_reference=len(keys),reference_id=_digest(keys),
                reference_values_id=digest,n_train=n_train,n_test=n_test,**spec,
                baseline=str(sum(y)/len(y)),selection=selection,requirements=dict(rm.LIMITS),
                calibration=rm.parameters(_rank(candidates)['leaves']),Q=rm.Q,grid=rm.GRID,
                ratio=str(rm.RATIO),training_targets=dict(recall='18/25',false_alarm='9/50'))


def _validate(plan):
    spec=_spec(plan['scale'],plan['critical'],plan['threshold'])
    for k,v in spec.items():
        _checked(plan[k],v,'scale and thresholds')
    for k in ('name','unit','encoder_id','reference_id','reference_values_id'):
        _string(plan[k])
    for key,minimum in [('n_train',2),('n_test',2),('n_reference',12),('dimension',1)]:
        if type(plan[key]) is not int or plan[key]<minimum:
            raise ValueError('Invalid plan size')
    if not 0<=F(plan['baseline'])<=1:
        raise ValueError('Invalid public constant')
    sel=plan['selection']
    items=sel['candidates']
    start=2*plan['n_reference']//3
    _checked([len(items),sel['fit_n'],sel['tune_n'],sel['certified']],
             [len(MENU),start,plan['n_reference']-start,False],'public split')
    for v,(label,depth) in zip(items,MENU):
        tree=PublicTree.from_dict(v['tree'])
        mapping=v['mapping']
        if label=='Linear score':
            _checked(tree.dimension,1,'projected score')
            for key in ('center','scale','weights'):
                _checked(len(_vector(mapping[key])),plan['dimension'],'input dimension')
            if min(mapping['scale'])<=0 or not isfinite(mapping['offset']):
                raise ValueError('Bad score function')
        else:
            _checked(mapping,None,'direct mapping')
            _checked(tree.dimension,plan['dimension'],'encoder width')
        _checked([tree.depth,v['development']['n'],v['tuning']['n']],[depth,start,sel['tune_n']],'menu size')
        _checked(v,_entry(label,depth,tree,mapping,v['development'],v['tuning'],spec),'public decision')
    winner=_rank(items)
    _checked(sel['winner'],winner['name'],'selected candidate')
    _checked([plan['format'],plan['requirements'],plan['calibration'],plan['Q'],plan['grid'],
              plan['ratio'],plan['training_targets']],
             [FORMAT,rm.LIMITS,rm.parameters(winner['leaves']),rm.Q,rm.GRID,str(rm.RATIO),
              dict(recall='18/25',false_alarm='9/50')],'fixed operational profile')
    return winner


def contract(plan):
    best=_validate(plan)
    return dict({k:v for k,v in plan.items() if k!='selection'},plan_id=_digest(plan),
                leaves=best['leaves'],tree=best['tree'],mapping=best['mapping'],
                selected=best['name'],mechanism='floor_laplace',scope='fixed cohort')


def _lock(c,t,m):
    fields=dict(contract_id=_digest(c),training_id=_digest(t),model_id=_digest(m))
    return dict(fields,lock_id=_digest(fields))


class _LocalEncoder:
    def __init__(self,encoder,c):
        self._base=encoder
        self._c=c
        self.encoder_id='bounded-'+_digest(c)
        _verify_encoder(encoder,c['encoder_id'])

    def __call__(self,raw):
        _verify_encoder(self._base,self._c['encoder_id'])
        z=_vector(self._base(raw))
        _verify_encoder(self._base,self._c['encoder_id'])
        if len(z)!=self._c['dimension']:
            raise ValueError('Changed frozen encoder width')
        return _transform(z,self._c['mapping'])


@dataclass(frozen=True)
class RegressionResult:
    plan: dict
    contract: dict
    training: dict
    model: dict
    lock: dict
    assessment: dict
    report: dict

    def verify(self,expected_id):
        c=contract(self.plan)
        _checked(self.contract,c,'regression contract')
        m=rm.fit(self.training,c)
        _checked(self.model,m,'selected private model')
        lock=_lock(c,self.training,m)
        _checked(self.lock,lock,'model lock')
        report=rm.assess(self.assessment,c,m,lock)
        _checked(self.report,report,'held-out report')
        _checked(_string(expected_id),report['release_id'],'release ID')
        check(c,self.training,m,self.assessment,report)
        return report

    def export(self,path,*,expected_id):
        snap=deepcopy(self)
        snap.verify(expected_id)
        _write(Path(path),asdict(snap))

    def client(self,encoder,*,ledger,expected_id):
        snap=deepcopy(self)
        report=snap.verify(expected_id)
        if not report['all_six'] or not isinstance(ledger,PrivacyLedger):
            raise PermissionError('Six certificates and one persistent private authority required')
        c=snap.contract
        enc=_LocalEncoder(encoder,c)
        sender=_Local(enc,enc.encoder_id,PublicTree.from_dict(c['tree']),snap.model['mask'],
                      rm.RATIO,rm.RATIO,ledger,rm.RATIO)
        scores=tuple(F(c['scale'])*tick/rm.GRID for tick in snap.model['ticks'])
        return RemoteClient(sender,RemoteDecoder(scores,F(c['threshold'])))


def verify_regression(out,*,expected_id):
    folder=Path(out)
    if folder.is_dir():
        result=RegressionResult(**{k:_read_json(folder/(k+'.json')) for k in RegressionResult.__annotations__})
        _checked(_read_json(folder/'assessment_started.json'),dict(lock_id=result.lock['lock_id']),'pre-read marker')
    else:
        result=RegressionResult(**_read_json(folder))
    result.verify(expected_id)
    return result


def run_regression(encoder,plan,training,assessment,*,reference_keys,train_keys,test_keys,
                   ledger,cohort,out,disjoint=False,expected_id,prior_keys=()):
    """Do not open a protected stream before irrevocable roster claims and budget reservation."""
    if disjoint is not True or not isinstance(ledger,PrivacyLedger) or not all(map(callable,(training,assessment))):
        raise ValueError('Require authorized disjoint roles, lazy readers and a private ledger')
    plan=deepcopy(plan)
    _checked(_digest(plan),_string(expected_id),'registered design')
    c=contract(plan)
    enc=_LocalEncoder(encoder,c)
    tree=PublicTree.from_dict(c['tree'])
    ref,tr,te=tuple(reference_keys),tuple(train_keys),tuple(test_keys)
    _checked(_digest(ref),c['reference_id'],'public identities')
    if any(len(batch)!=c['n_'+role] for batch,role in ((ref,'reference'),(tr,'train'),(te,'test'))):
        raise ValueError('Wrong roster sizes')
    if len(set(ref+tr+te))!=len(ref)+len(tr)+len(te):
        raise ValueError('Overlapping record roles')
    tag=_string(cohort)
    if ledger.balance('training',tag) is not None:
        raise ValueError('Cohort already registered')
    root=Path(out)
    root.mkdir(exist_ok=False,parents=True)
    _write(root/'plan.json',plan)
    _write(root/'contract.json',c)
    with ledger._transaction(write=True) as db:
        _schema(db)
        _claim(db,ledger,prior_keys,prior=True)
        _claim(db,ledger,ref,prior=True)
        _claim(db,ledger,tr+te)
    ledger.reserve_training(tag,train_epsilon=1,assessment_epsilon=1,limit=1)
    def records(factory,roster):
        for key,(actual,x,y) in zip(roster,factory(),strict=True):
            _checked(_string(actual),key,'registered order')
            yield (tree.route(enc(x)),*rm.target(y,c['scale'],c['critical']))
    t=rm.release(records(training,tr),c,assessment=False)
    m=rm.fit(t,c)
    lock=_lock(c,t,m)
    for k,data in [('training',t),('model',m),('lock',lock)]:
        _write(root/(k+'.json'),data)
    for k,data in [('plan',plan),('contract',c),('training',t),('model',m),('lock',lock)]:
        _checked(_read_json(root/(k+'.json')),data,'before assessment '+k)
    _write(root/'assessment_started.json',dict(lock_id=lock['lock_id']))
    obs=rm.release(records(assessment,te),c,assessment=True)
    _write(root/'assessment.json',obs)
    report=rm.assess(obs,c,m,lock)
    _write(root/'report.json',report)
    return verify_regression(root,expected_id=report['release_id'])
