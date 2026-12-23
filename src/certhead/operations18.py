"""Certified selection from a locked set of regression heads and one assessment."""
from copy import deepcopy
from dataclasses import asdict, dataclass
from fractions import Fraction as F
from math import isfinite
from pathlib import Path

from . import upgrade_math as um, operations_math as ops
from .core import _digest, _read_json
from .dual_runtime import RemoteDecoder
from .industrial import _checked, _string, _verify_encoder, _write
from .ledger import PrivacyLedger
from .lifecycle import _schema, _claim
from .privacy import randomize
from .tree import PublicTree
from .upgrade17 import _read, _incumbent, check_reference, _leaf, _lock, _row, levels
from .upgrade_audit import check as screen_audit
from .cost_audit18 import check as independent

FORMAT='certhead-operational-regression-1.8'


def _partition(score_index,cuts,dim):
    if type(score_index) is not int or not 0<=score_index<dim:
        raise ValueError('Expected a zero-based feature index')
    if (type(cuts) not in (list,tuple) or not 1<=len(cuts)<=3 or
        any(type(x) not in (float,int) or not isfinite(x) for x in cuts) or
        any(a>=b for a,b in zip(cuts,cuts[1:]))):
        raise ValueError('Expected one to three increasing finite cutpoints')
    return list(map(float,cuts))


def design_operations(encoder,reference,*,name,unit,lower,upper,ambient,score_index,cuts,policy,
                      n_screen,n_train,n_test):
    lo,hi=F(str(lower)),F(str(upper))
    if hi<=lo or any(type(n) is not int or n<2 for n in (n_screen,n_train,n_test)):
        raise ValueError('Expected an increasing physical range and fixed role sizes')
    op=ops.policy(policy)
    keys,x,y,b,digest=_read(encoder,reference,lo,hi)
    n=len(x)
    dim=len(x[0])
    cuts=_partition(score_index,cuts,dim)
    L=len(cuts)+1
    if type(ambient) is not int or not 1<=ambient<=dim:
        raise ValueError('Expected a nonempty incumbent feature prefix')
    fit_n=2*n//3
    if set(b)!={0,1}:
        raise ValueError('The reference needs both event states')
    inc=_incumbent(x[:fit_n],y[:fit_n],ambient)
    tree=PublicTree.from_dict(inc['tree'])
    rows=((_leaf(row[score_index],cuts),y[i],b[i],tree.route(row[:ambient]))
          for i,row in enumerate(x))
    public=um.accumulate(rows,L,inc['ticks'],train=True)
    return dict(format=FORMAT,name=_string(name),unit=_string(unit),lower=str(lo),upper=str(hi),
                threshold=str((lo+hi)/2),ambient=ambient,dimension=dim,encoder_id=encoder.encoder_id,
                reference_id=_digest(keys),reference_values_id=digest,n_reference=n,n_screen=n_screen,
                n_train=n_train,n_test=n_test,incumbent=inc,public=public,score_index=score_index,
                cuts=cuts,leaves=L,policy=op,grid=um.GRID,Q=um.Q,ratio=str(um.RATIO),gamma=str(um.GAMMA),
                requirements=dict(um.LIMITS,cost_saving='0',capacity=op['capacity']),
                calibration=ops.profile(L))


def contract(plan):
    p=deepcopy(plan)
    for key in ('name','unit','encoder_id','reference_id','reference_values_id'):
        _string(p[key])
    for key,minimum in [('n_screen',2),('n_train',2),('n_test',2),('n_reference',18),('dimension',1),('ambient',1)]:
        if type(p[key]) is not int or p[key]<minimum:
            raise ValueError('Invalid design sizes')
    lo,hi=F(p['lower']),F(p['upper'])
    if not lo<hi or p['ambient']>p['dimension']:
        raise ValueError('Invalid physical range or ambient width')
    _checked([p['lower'],p['upper'],p['threshold']],[str(lo),str(hi),str((lo+hi)/2)],'target range')
    inc=p['incumbent']
    itree=PublicTree.from_dict(inc['tree'])
    _checked([itree.depth,itree.dimension,inc['width']],[1,p['ambient'],p['ambient']],'incumbent tree')
    um.accumulate((),2,inc['ticks'],train=True)
    cuts=_partition(p['score_index'],p['cuts'],p['dimension'])
    L=len(cuts)+1
    _checked([p['cuts'],p['leaves']],[cuts,L],'partition')
    op=ops.policy(p['policy'])
    t=p['public']
    um.validate(t,dict(leaves=L,n_train=p['n_reference']),'train')
    if sum(map(sum,t['pairs']))!=t['n']*um.S or min(map(min,t['pairs']))<0:
        raise ValueError('Invalid public aggregate')
    _checked([p['format'],p['grid'],p['Q'],p['ratio'],p['gamma'],p['policy'],p['requirements'],p['calibration']],
             [FORMAT,um.GRID,um.Q,str(um.RATIO),str(um.GAMMA),op,
              dict(um.LIMITS,cost_saving='0',capacity=op['capacity']),ops.profile(L)],'registered profile')
    return dict(p,plan_id=_digest(p),scope='fixed cohort',mechanism='floor_laplace')


def _screen_check(c,s,gate):
    screen_audit(dict(c,calibration=um.parameters(c['leaves']),requirements=um.LIMITS),s,gate)


def _decision(c,s,gate,models,lock,obs):
    reports=[]
    choice=dict(index=None,action=gate['action'],eligible=[])
    if gate['action']=='PROCEED':
        reports=[ops.assess(c,m,obs) for m in models]
        choice=ops.choose(reports)
    i=choice['index']
    selected=(reports[i] if i is not None else
              dict(action=choice['action'],all_nine=False,all_seven=False,passed=0,certificates={},
                   deployable=False,coverage=c['calibration']['coverage']))
    body=dict(selected,contract_id=_digest(c),screen_id=_digest(s),gate_id=_digest(gate),
              lock_id=lock['lock_id'] if lock else None,assessment_id=_digest(obs) if obs else None,
              assessed=c['n_test'] if obs else 0,choice=choice,reports_id=_digest(reports),candidates=len(reports))
    return reports,choice,dict(body,release_id=_digest(body))


class _Sender:
    def __init__(self,encoder,ledger,c,m):
        self._encoder=encoder
        self._ledger=ledger
        self._contract=c
        self._model=m

    def message(self,raw,*,subject):
        self._ledger.reserve_query(subject,ratio=um.RATIO,limit=um.RATIO)
        x=_row(self._encoder,self._contract,raw)
        idx=_leaf(x[self._contract['score_index']],self._contract['cuts'])
        return randomize(self._model['assignment'][idx],self._model['k'],um.RATIO)


def levels(c,m):
    return tuple(F(c['lower'])+(F(c['upper'])-F(c['lower']))*t/20 for t in m['ticks'])


@dataclass(frozen=True)
class OperationsClient:
    _sender: object
    decoder: RemoteDecoder

    def message(self,raw,*,subject):
        return self._sender.message(raw,subject=subject)


@dataclass(frozen=True)
class OperationsResult:
    plan: dict
    contract: dict
    screen: dict
    gate: dict
    training: dict | None
    models: list | None
    lock: dict | None
    assessment: dict | None
    reports: list
    choice: dict
    report: dict

    @property
    def model(self):
        i=self.choice['index']
        return self.models[i] if i is not None else None

    def verify(self,expected_id):
        c=contract(self.plan)
        _checked(c,self.contract,'contract')
        gate=um.opportunity(c,self.screen)
        _checked(gate,self.gate,'opportunity')
        _screen_check(c,self.screen,gate)
        if gate['action']=='PROCEED':
            um.validate(self.training,c,'train')
            models=ops.fit_candidates(c['public'],self.training)
            _checked(self.models,models,'candidate fits')
            _checked(self.lock,_lock(c,self.screen,gate,self.training,models),'candidate lock')
        elif any(x is not None for x in (self.training,self.models,self.lock,self.assessment)):
            raise ValueError('Training or testing requires a positive opportunity decision')
        reports,choice,report=_decision(c,self.screen,gate,self.models,self.lock,self.assessment)
        _checked([reports,choice,report],[self.reports,self.choice,self.report],'certificates and selection')
        _checked(_string(expected_id),report['release_id'],'externally retained release ID')
        if gate['action']=='PROCEED':
            independent(c,c['public'],self.training,self.assessment,self.models,reports,choice)
        return report

    def export(self,path,*,expected_id):
        snap=deepcopy(self)
        snap.verify(expected_id)
        _write(Path(path),asdict(snap))

    def client(self,encoder,*,ledger,expected_id):
        s=deepcopy(self)
        if not s.verify(expected_id)['all_nine'] or not isinstance(ledger,PrivacyLedger):
            raise PermissionError('Need all nine certificates and a persistent privacy authority')
        c=s.contract
        _verify_encoder(encoder,c['encoder_id'])
        return OperationsClient(_Sender(encoder,ledger,c,s.model),
                             RemoteDecoder(levels(c,s.model),F(c['threshold'])))


def verify_operations(path,*,expected_id):
    root=Path(path)
    if root.is_dir():
        base={k:_read_json(root/(k+'.json')) for k in ('plan','contract','screen','gate','reports','choice','report')}
        proceed=base['gate']['action']=='PROCEED'
        for k in ('training','models','lock','assessment'):
            source=root/(k+'.json')
            if not proceed and source.exists():
                raise ValueError('Unexpected artifacts after a negative screen')
            base[k]=_read_json(source) if proceed else None
        marker=root/'assessment_started.json'
        if proceed:
            _checked(_read_json(marker),dict(lock_id=base['lock']['lock_id']),'pre-read marker')
        elif marker.exists():
            raise ValueError('Unexpected assessment marker')
        result=OperationsResult(**base)
    else:
        result=OperationsResult(**_read_json(root))
    result.verify(expected_id)
    return result


def run_operations(encoder,plan,screen,training,assessment,*,reference_keys,screen_keys,train_keys,test_keys,
                ledger,cohort,out,expected_id,disjoint=False,prior_keys=()):
    """Consume a single authorization across three fixed disjoint rosters.

    Train and test iterators stay unopened on either nonpositive pre-fit decision.
    """
    if (disjoint is not True or not isinstance(ledger,PrivacyLedger) or
        not all(map(callable,(screen,training,assessment)))):
        raise ValueError('Need separate roles, lazy streams and a private authority')
    p=deepcopy(plan)
    _checked(_digest(p),_string(expected_id),'preregistered plan')
    c=contract(p)
    _verify_encoder(encoder,c['encoder_id'])
    keys={role:tuple(_string(k) for k in group) for role,group in
          [('reference',reference_keys),('screen',screen_keys),('train',train_keys),('test',test_keys)]}
    _checked(_digest(keys['reference']),c['reference_id'],'public identities')
    seen=set()
    for role,roster in keys.items():
        if len(roster)!=c['n_'+role] or len(set(roster))!=len(roster) or not seen.isdisjoint(roster):
            raise ValueError('Wrong sizes or overlapping roster identities')
        seen.update(roster)
    tag=_string(cohort)
    if ledger.balance('training',tag) is not None:
        raise ValueError('Cohort already registered')
    folder=Path(out)
    folder.mkdir(parents=True,exist_ok=False)
    def save(name,obj):
        _write(folder/(name+'.json'),obj)
    def match(name,obj):
        _checked(_read_json(folder/(name+'.json')),obj,name)
    save('plan',p)
    save('contract',c)
    with ledger._transaction(write=True) as db:
        _schema(db)
        _claim(db,ledger,prior_keys,prior=True)
        _claim(db,ledger,keys['reference'],prior=True)
        _claim(db,ledger,keys['screen'])
    # The screen and final assessment together cost max(1,1)=1 on disjoint
    # units. In turn these two assessment rosters are disjoint from training.
    ledger.reserve_training(tag,train_epsilon=1,assessment_epsilon=1,limit=1)
    itree=PublicTree.from_dict(c['incumbent']['tree'])
    def observations(reader,role):
        for key,(actual,raw,v) in zip(keys[role],reader(),strict=True):
            _checked(_string(actual),key,'registered record order')
            x=_row(encoder,c,raw)
            leaf=_leaf(x[c['score_index']],c['cuts'])
            yield leaf,*um.target(v,c['lower'],c['upper']),itree.route(x[:c['ambient']])
    s=ops.emit(observations(screen,'screen'),c,'screen')
    save('screen',s)
    gate=um.opportunity(c,s)
    _screen_check(c,s,gate)
    save('gate',gate)
    t=m=lock=obs=None
    for k,x in [('plan',p),('contract',c),('screen',s),('gate',gate)]:
        match(k,x)
    if gate['action']=='PROCEED':
        with ledger._transaction(write=True) as db:
            _schema(db)
            _claim(db,ledger,keys['train']+keys['test'])
        t=ops.emit(observations(training,'train'),c,'train')
        m=ops.fit_candidates(c['public'],t)
        lock=_lock(c,s,gate,t,m)
        for k,x in [('training',t),('models',m),('lock',lock)]:
            save(k,x)
        for k,x in [('plan',p),('contract',c),('screen',s),('gate',gate),
                    ('training',t),('models',m),('lock',lock)]:
            match(k,x)
        save('assessment_started',dict(lock_id=lock['lock_id']))
        obs=ops.emit(observations(assessment,'test'),c,'test')
        save('assessment',obs)
    reports,choice,report=_decision(c,s,gate,m,lock,obs)
    save('reports',reports)
    save('choice',choice)
    save('report',report)
    return verify_operations(folder,expected_id=report['release_id'])
