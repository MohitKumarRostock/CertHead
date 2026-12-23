"""Adaptive codebooks, a protected pre-fit comparison and a fresh paired assessment."""
from copy import deepcopy
from dataclasses import asdict, dataclass
from fractions import Fraction as F
from math import fsum, sqrt, isfinite
from pathlib import Path

from . import upgrade_math as um
from .core import _digest, _read_json
from .dual_runtime import RemoteDecoder
from .industrial import _checked, _string, _verify_encoder, _write
from .ledger import PrivacyLedger
from .lifecycle import _schema, _claim
from .privacy import randomize, rounded
from .tree import PublicTree, _vector
from .upgrade_audit import check

FORMAT='certhead-adaptive-regression-1.7'
# Public cutpoints on the normalized regression score. Each defines a pruned interval tree.
SPLITS=((.50,),(.25,.50),(.30,.50),(.35,.50),(.25,.50,.75))
METHODS=('Linear','Quadratic')


def _read(encoder,reader,lo,hi):
    identity=_string(encoder.encoder_id)
    keys,x,y,b=[],[],[],[]
    for key,raw,value in reader():
        _verify_encoder(encoder,identity)
        row=_vector(encoder(raw))
        _verify_encoder(encoder,identity)
        if not row or (x and len(x[0])!=len(row)):
            raise ValueError('Inconsistent encoder dimensions')
        z,flag=um.target(value,lo,hi)
        keys.append(_string(key))
        x.append(row)
        y.append(z)
        b.append(flag)
    if len(x)<18 or len(set(keys))!=len(keys):
        raise ValueError('Need at least eighteen distinct public records')
    return keys,x,y,b,_digest([x,list(map(str,y)),b])


def check_reference(encoder,plan,reference):
    _verify_encoder(encoder,plan['encoder_id'])
    keys,_,_,_,digest=_read(encoder,reference,plan['lower'],plan['upper'])
    _checked(_digest(keys),plan['reference_id'],'public order')
    _checked(digest,plan['reference_values_id'],'public features and targets')
    return keys


def _features(row,design):
    z=[(x-m)/s for x,m,s in zip(row,design['center'],design['scale'],strict=True)]
    if design['method']=='Quadratic':
        z=z+[x*y for i,x in enumerate(z) for y in z[i:]]
    return [1.0]+z


def _score(row,design):
    u=fsum(v*w for v,w in zip(_features(row,design),design['weights'],strict=True))
    if not isfinite(u):
        raise ValueError('Invalid public head score')
    return u


def _leaf(score,cuts):
    return sum(score>=t for t in cuts)


def _projection(x,y,method):
    """Small public ridge fit by Cholesky factorization, unpenalized intercept."""
    n=len(y)
    cols=list(zip(*x))
    avg=[fsum(col)/n for col in cols]
    sd=[sqrt(fsum((a-m)**2 for a in col)/n) or 1.0 for m,col in zip(avg,cols)]
    data=dict(method=method,center=avg,scale=sd)
    cols=list(zip(*(_features(row,data) for row in x)))
    def dot(a,b):
        return fsum(v*w for v,w in zip(a,b))
    L=[]
    rhs=[]
    for i,col in enumerate(cols):
        row=[]
        for j in range(i):
            row.append((dot(col,cols[j])-dot(row,L[j]))/L[j][j])
        diagonal=sqrt(dot(col,col)+(n/1000 if i else 0)-dot(row,row))
        rhs.append((dot(col,y)-dot(row,rhs))/diagonal)
        L.append(row+[diagonal])
    w=[0.0]*len(cols)
    for i in reversed(range(len(w))):
        w[i]=(rhs[i]-fsum(w[j]*L[j][i] for j in range(i+1,len(w))))/L[i][i]
    return dict(data,weights=w)


def _incumbent(x,y,width):
    tree=PublicTree.from_public([row[:width] for row in x],1,list(map(float,y)))
    idx=[tree.route(row[:width]) for row in x]
    ticks=[]
    for j in (0,1):
        nums=[369 if a==j else 50 for a in idx]
        mu=sum(w*v for w,v in zip(nums,y))/sum(nums)
        ticks.append(max(5,min(15,rounded(20*mu))))
    return dict(tree=tree.to_dict(),ticks=ticks,width=width)


def _rank(rows):
    def rank(v):
        return (not v['eligible'],F(v['risk']),v['leaves'],v['k'])
    return min(rows,key=rank)


def _candidates(groups):
    rows=[]
    for g in groups:
        L=len(g['cuts'])+1
        for k in range(2,min(3,L)+1):
            model=um.fit(g['development'],sizes=(k,))
            metrics=um.public_metrics(g['tuning'],model)
            label=g['method']+' '+('/'.join(str(round(100*z)) for z in g['cuts']))+'% · '+str(k)+' levels'
            rows.append(dict(name=label,k=k,leaves=L,method=g['method'],cuts=g['cuts'],proxy=model,**metrics))
    return rows


def design_upgrade(encoder,reference,*,name,unit,lower,upper,ambient,n_screen,n_train,n_test):
    lo,hi=F(str(lower)),F(str(upper))
    if hi<=lo or any(type(n) is not int or n<2 for n in (n_screen,n_train,n_test)):
        raise ValueError('Expected an increasing physical range and fixed role sizes')
    keys,x,y,b,digest=_read(encoder,reference,lo,hi)
    n=len(x)
    dim=len(x[0])
    if type(ambient) is not int or not 1<=ambient<=dim:
        raise ValueError('Expected a nonempty incumbent feature prefix')
    fit_n=2*n//3
    if set(b[:fit_n])!={0,1} or set(b[fit_n:])!={0,1}:
        raise ValueError('Each public segment needs both event states')
    inc=_incumbent(x[:fit_n],y[:fit_n],ambient)
    tree=PublicTree.from_dict(inc['tree'])
    refidx=[tree.route(row[:ambient]) for row in x]
    maps={}
    groups=[]
    for method in METHODS:
        projection=_projection(x[:fit_n],list(map(float,y[:fit_n])),method)
        scores=[_score(row,projection) for row in x]
        maps[method]=projection
        for cuts in SPLITS:
            def part(start,end,train):
                rows=((_leaf(scores[i],cuts),y[i],b[i],refidx[i]) for i in range(start,end))
                return um.accumulate(rows,len(cuts)+1,inc['ticks'],train=train)
            groups.append(dict(method=method,cuts=list(cuts),development=part(0,fit_n,True),
                               tuning=part(fit_n,n,False)))
    candidates=_candidates(groups)
    winner=_rank(candidates)
    selection=dict(candidates=candidates,winner=winner['name'],fit_n=fit_n,tune_n=n-fit_n,certified=False)
    return dict(format=FORMAT,name=_string(name),unit=_string(unit),lower=str(lo),upper=str(hi),
                threshold=str((lo+hi)/2),ambient=ambient,dimension=dim,encoder_id=encoder.encoder_id,
                reference_id=_digest(keys),reference_values_id=digest,n_reference=n,n_screen=n_screen,
                n_train=n_train,n_test=n_test,incumbent=inc,groups=groups,maps=maps,selection=selection,
                grid=um.GRID,Q=um.Q,ratio=str(um.RATIO),gamma=str(um.GAMMA),requirements=dict(um.LIMITS),
                calibration=um.parameters(winner['leaves']))


def _validate(p):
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
    dim=p['dimension']
    for method in METHODS:
        proj=p['maps'][method]
        _checked(proj['method'],method,'score type')
        for key in ('center','scale','weights'):
            expected=dim if key!='weights' else 1+dim+(dim*(dim+1)//2 if method=='Quadratic' else 0)
            _checked(len(_vector(proj[key])),expected,'map dimensions')
        if min(proj['scale'])<=0:
            raise ValueError('Invalid scale')
    n=p['n_reference']
    split=2*n//3
    for g,(method,cuts) in zip(p['groups'],product_menu(),strict=True):
        _checked([g['method'],g['cuts']],[method,list(cuts)],'public candidate')
        for key,role,size in [('development','train',split),('tuning','test',n-split)]:
            t=g[key]
            um.validate(t,dict(leaves=len(cuts)+1,n_train=split,n_test=n-split),role)
            if sum(map(sum,t['pairs']))!=size*um.S or min(map(min,t['pairs']))<0:
                raise ValueError('Invalid public aggregate')
    rows=_candidates(p['groups'])
    best=_rank(rows)
    _checked(p['selection'],dict(candidates=rows,winner=best['name'],fit_n=split,
                                 tune_n=n-split,certified=False),'public model selection')
    _checked([p['format'],p['grid'],p['Q'],p['ratio'],p['gamma'],p['requirements'],p['calibration']],
             [FORMAT,um.GRID,um.Q,str(um.RATIO),str(um.GAMMA),um.LIMITS,um.parameters(best['leaves'])],
             'registered profile')
    return best


def product_menu():
    return [(method,cuts) for method in METHODS for cuts in SPLITS]


def contract(plan):
    winner=_validate(plan)
    return dict({k:v for k,v in plan.items() if k not in ('maps','groups','selection')},
                plan_id=_digest(plan),selected=winner['name'],leaves=winner['leaves'],
                mapping=plan['maps'][winner['method']],cuts=winner['cuts'],
                scope='fixed cohort',mechanism='floor_laplace')


def _lock(c,screen,gate,t,m):
    ids=dict(contract_id=_digest(c),screen_id=_digest(screen),gate_id=_digest(gate),
             training_id=_digest(t),model_id=_digest(m))
    return dict(ids,lock_id=_digest(ids))


def _report(c,screen,gate,model,lock,obs):
    if gate['action']=='PROCEED':
        body=dict(um.assess(c,model,obs),lock_id=lock['lock_id'],assessment_id=_digest(obs),assessed=c['n_test'])
    else:
        body=dict(contract_id=_digest(c),screen_id=_digest(screen),gate_id=_digest(gate),
                  action=gate['action'],assessed=0,all_seven=False,passed=0,deployable=False,
                  coverage=c['calibration']['coverage'],certificates={})
    return dict(body,release_id=_digest(body))


def _row(encoder,c,raw):
    _verify_encoder(encoder,c['encoder_id'])
    x=_vector(encoder(raw))
    _verify_encoder(encoder,c['encoder_id'])
    if len(x)!=c['dimension']:
        raise ValueError('Changed input width')
    return x


class _Sender:
    def __init__(self,encoder,ledger,c,m):
        self._encoder=encoder
        self._ledger=ledger
        self._contract=c
        self._model=m

    def message(self,raw,*,subject):
        self._ledger.reserve_query(subject,ratio=um.RATIO,limit=um.RATIO)
        x=_row(self._encoder,self._contract,raw)
        idx=_leaf(_score(x,self._contract['mapping']),self._contract['cuts'])
        return randomize(self._model['assignment'][idx],self._model['k'],um.RATIO)


def levels(c,m):
    return tuple(F(c['lower'])+(F(c['upper'])-F(c['lower']))*t/20 for t in m['ticks'])


@dataclass(frozen=True)
class UpgradeClient:
    _sender: object
    decoder: RemoteDecoder

    def message(self,raw,*,subject):
        return self._sender.message(raw,subject=subject)


@dataclass(frozen=True)
class UpgradeResult:
    plan: dict
    contract: dict
    screen: dict
    gate: dict
    training: dict | None
    model: dict | None
    lock: dict | None
    assessment: dict | None
    report: dict

    def verify(self,expected_id):
        c=contract(self.plan)
        _checked(c,self.contract,'contract')
        gate=um.opportunity(c,self.screen)
        _checked(gate,self.gate,'opportunity')
        if gate['action']=='PROCEED':
            um.validate(self.training,c,'train')
            m=um.fit(self.training)
            _checked(self.model,m,'adaptive fit')
            _checked(self.lock,_lock(c,self.screen,gate,self.training,m),'prefit decision and model lock')
        elif any(x is not None for x in (self.training,self.model,self.lock,self.assessment)):
            raise ValueError('Training or testing requires a positive opportunity decision')
        report=_report(c,self.screen,gate,self.model,self.lock,self.assessment)
        _checked(report,self.report,'final report')
        _checked(_string(expected_id),report['release_id'],'externally retained release ID')
        check(c,self.screen,gate,self.training,self.model,self.assessment,
              report if self.model is not None else None)
        return report

    def export(self,path,*,expected_id):
        snap=deepcopy(self)
        snap.verify(expected_id)
        _write(Path(path),asdict(snap))

    def client(self,encoder,*,ledger,expected_id):
        s=deepcopy(self)
        if not s.verify(expected_id)['all_seven'] or not isinstance(ledger,PrivacyLedger):
            raise PermissionError('Need all seven certificates and a persistent privacy authority')
        c=s.contract
        _verify_encoder(encoder,c['encoder_id'])
        return UpgradeClient(_Sender(encoder,ledger,c,s.model),
                             RemoteDecoder(levels(c,s.model),F(c['threshold'])))


def verify_upgrade(path,*,expected_id):
    root=Path(path)
    if root.is_dir():
        base={k:_read_json(root/(k+'.json')) for k in ('plan','contract','screen','gate','report')}
        proceed=base['gate']['action']=='PROCEED'
        for k in ('training','model','lock','assessment'):
            source=root/(k+'.json')
            if not proceed and source.exists():
                raise ValueError('Unexpected artifacts after a negative screen')
            base[k]=_read_json(source) if proceed else None
        marker=root/'assessment_started.json'
        if proceed:
            _checked(_read_json(marker),dict(lock_id=base['lock']['lock_id']),'pre-read marker')
        elif marker.exists():
            raise ValueError('Unexpected assessment marker')
        result=UpgradeResult(**base)
    else:
        result=UpgradeResult(**_read_json(root))
    result.verify(expected_id)
    return result


def run_upgrade(encoder,plan,screen,training,assessment,*,reference_keys,screen_keys,train_keys,test_keys,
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
            leaf=_leaf(_score(x,c['mapping']),c['cuts'])
            yield leaf,*um.target(v,c['lower'],c['upper']),itree.route(x[:c['ambient']])
    s=um.release(observations(screen,'screen'),c,'screen')
    save('screen',s)
    gate=um.opportunity(c,s)
    check(c,s,gate)
    save('gate',gate)
    t=m=lock=obs=None
    for k,x in [('plan',p),('contract',c),('screen',s),('gate',gate)]:
        match(k,x)
    if gate['action']=='PROCEED':
        with ledger._transaction(write=True) as db:
            _schema(db)
            _claim(db,ledger,keys['train']+keys['test'])
        t=um.release(observations(training,'train'),c,'train')
        m=um.fit(t)
        lock=_lock(c,s,gate,t,m)
        for k,x in [('training',t),('model',m),('lock',lock)]:
            save(k,x)
        for k,x in [('plan',p),('contract',c),('screen',s),('gate',gate),
                    ('training',t),('model',m),('lock',lock)]:
            match(k,x)
        save('assessment_started',dict(lock_id=lock['lock_id']))
        obs=um.release(observations(assessment,'test'),c,'test')
        save('assessment',obs)
    report=_report(c,s,gate,m,lock,obs)
    save('report',report)
    return verify_upgrade(folder,expected_id=report['release_id'])
