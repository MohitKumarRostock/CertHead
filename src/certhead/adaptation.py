"""Automated adaptation of a frozen encoder to a binary private receiver."""
from copy import deepcopy
from dataclasses import dataclass, asdict
from fractions import Fraction as F
import json
from pathlib import Path
from .core import _digest, _label, _read_json, canonical
from .industrial import _checked, _string, _verify_encoder, _write
from .ledger import PrivacyLedger
from .lifecycle import _schema, _claim
from .operating_search import OperatingRequirements
from .opportunity import family_risk_bounds
from .privacy import beta, noise
from .receiver import ReceiverResult, _contract, _lock, _report
from .receiver_math import receiver_preflight, calibration, fit_receiver, _queries, assess_receiver
from .statistics import release
from .tree import _vector
from .dual_runtime import _Local, RemoteClient, RemoteDecoder

FORMAT = 'certhead-auto-1.4'


@dataclass(frozen=True)
class TrustRequirements:
    risk: object = '0.10'
    excess_risk: object = '0.01'
    training_privacy: object = '1'
    inference_privacy: object = '2'
    recall: object = '0.70'
    false_alarm: object = '0.20'
    confidence: object = '0.95'

    def policy(self):
        req = OperatingRequirements(self.risk,self.excess_risk,self.training_privacy,
                                    self.inference_privacy,self.recall,self.false_alarm)
        if not F(1,10)<=req.central<=1 or req.central.denominator>1000:
            raise ValueError('Supported central epsilon is 0.1 through 1, denominator at most 1000')
        if not F(0)<F(str(self.confidence))<1 or F(str(self.confidence)).denominator>10**9:
            raise ValueError('Use confidence in (0,1) with denominator at most one billion')
        return req


def _calibration(k, confidence, budget):
    default = calibration(k,confidence)
    if budget==1:
        return default
    # Noise for sensitivity 2 and 1. Combined likelihood ratio <= (1+epsilon/3)^3.
    b = 1/(1+budget/3)
    def tail(radius,count):
        return 2*count*b**(radius+1)/(1+b)
    def radius(count):
        t = 0
        while tail(t,count)>(1-confidence)/(2*k):
            t+=1
        return t
    c,g = radius(4),radius(1)
    return dict(default,counts_beta=str(b),gap_beta=str(b),counts_radius=c,gap_radius=g,
                coverage=str(1-k*(tail(c,4)+tail(g,1))))


def _plan(*,encoder_id,name,dimension,regime,n_reference,n_train,n_test,max_depth,
          requirements,confidence,studies,provenance):
    if regime not in ('A','B','C'):
        raise ValueError('Use A for labeled, B for unlabeled or C for private design')
    if any(type(x) is not int for x in (dimension,n_reference,n_train,n_test,max_depth)):
        raise ValueError('Supply integer dimensions, sample sizes and depth')
    if dimension<1 or n_train<2 or n_test<2 or not 1<=max_depth<=3:
        raise ValueError('Invalid size, embedding dimension or depth')
    if (regime=='C' and n_reference!=0) or (regime!='C' and n_reference<4):
        raise ValueError('A and B need at least four public examples. C takes none.')
    req = OperatingRequirements(**requirements)
    confidence = F(str(confidence))
    TrustRequirements(req.risk,req.excess,req.central,req.local,req.recall,req.false_alarm,
                      confidence).policy()
    # The decoder screen depends on the prediction law, not the central noise scale.
    base = dict(req.to_dict(),central='1')
    screen = receiver_preflight(n_test,base)
    cal = _calibration(studies,confidence,req.central)
    split = n_train//2 if regime=='C' else 0
    if not isinstance(provenance,dict):
        raise ValueError('Use a public provenance dictionary')
    g=cal['gap_radius']
    cap=req.excess
    size=(max(2,(4*g*cap.denominator+cap.numerator-1)//cap.numerator) if cap else None)
    return dict(format=FORMAT,name=_string(name),encoder_id=_string(encoder_id),dimension=dimension,
                regime=regime,n_reference=n_reference,n_train=n_train,n_design=split,n_fit=n_train-split,
                n_test=n_test,max_depth=max_depth,requirements=req.to_dict(),calibration=cal,
                preflight=screen,zero_gap_sufficient_n=size,
                provenance=json.loads(canonical(provenance)))


def _restore(raw):
    fields = ('encoder_id','name','dimension','regime','n_reference','n_train','n_test',
              'max_depth','requirements','provenance')
    plan = _plan(**{k:raw[k] for k in fields},confidence=raw['calibration']['confidence'],
                 studies=raw['calibration']['studies'])
    _checked(raw,plan,'auto plan')
    if not plan['preflight']['allowed']:
        raise ValueError('Incompatible plan')
    return plan


def _mapper(plan,spec):
    if plan['regime']=='C':
        from .private_design import PrivateMap
        mapper=PrivateMap(spec)
        _checked(spec['n'],plan['n_design'],'design size')
        _checked(spec['budget'],plan['requirements']['central'],'private design budget')
    else:
        from .public_design import PublicMap
        mapper=PublicMap(spec)
        _checked(spec['regime'],plan['regime'],'public design regime')
        _checked(spec['diagnostics']['n_public'],plan['n_reference'],'reference size')
    _checked(spec['dimension'],plan['dimension'],'embedding width')
    _checked(spec['max_depth'],plan['max_depth'],'depth policy')
    _checked(mapper.tree.to_dict(),spec['tree'],'selected partition')
    if not 1<=mapper.tree.depth<=plan['max_depth']:
        raise ValueError('Invalid selected tree depth')
    return mapper


def _embedding(encoder,plan,raw):
    _verify_encoder(encoder,plan['encoder_id'])
    v=_vector(encoder(raw))
    _verify_encoder(encoder,plan['encoder_id'])
    if len(v)!=plan['dimension']:
        raise ValueError('Unexpected embedding dimension')
    return v


def _encoder_id(plan,spec):
    return 'auto14-'+_digest([plan['encoder_id'],_digest(spec)])


class _Adapted:
    """Run the raw encoder then the locked design inside the trusted boundary."""
    def __init__(self,encoder,plan,spec):
        _verify_encoder(encoder,plan['encoder_id'])
        self._plan=plan
        self._encoder=encoder
        self._map=_mapper(plan,spec)
        self.encoder_id=_encoder_id(plan,spec)

    def __call__(self,raw):
        return self._map(_embedding(self._encoder,self._plan,raw))


def _receiver_contract(plan,spec):
    tree=_mapper(plan,spec).tree
    cal=plan['calibration']
    req=plan['requirements']
    c=_contract(name=plan['name'],encoder_id=_encoder_id(plan,spec),tree=tree,
                n_train=plan['n_fit'],n_test=plan['n_test'],n_public=plan['n_reference'],
                requirements=dict(req,central='1'),confidence=cal['confidence'],studies=cal['studies'],
                provenance=dict(plan_id=_digest(plan),design_id=_digest(spec),regime=plan['regime']))
    if F(req['central'])!=1:
        c.update(requirements=req,calibration=cal,format='certhead-auto-scaled-1.4',
                 training='geometric beta='+str(beta(2,req['central'])))
    return c


def _assess(c,m,lock,observation):
    eps=F(c['requirements']['central'])
    if eps==1:
        return _report(c,m,lock,observation)
    items=assess_receiver(observation,m,c)
    b=F(c['calibration']['counts_beta'])
    items['central']=dict(lower='0',upper=str(eps),limit=str(eps),status='CERTIFIED',delta='0',
                          training_ratio=str(1/beta(2,eps)**2),assessment_ratio=str(1/b**3))
    passed=sum(v['status']=='CERTIFIED' for v in items.values())
    body=dict(lock_id=lock['lock_id'],assessment_id=_digest(observation),
              coverage=c['calibration']['coverage'],certificates=items,passed=passed,
              all_six=passed==6,deployable=False,public_class_totals=False)
    return dict(body,release_id=_digest(body))


def _diagnose(report):
    certs=report['certificates']
    best=family_risk_bounds(certs)
    rejected=sorted(k for k,v in certs.items() if v['status']=='REJECTED')
    inconclusive=sorted(k for k,v in certs.items() if v['status']=='INCONCLUSIVE')
    if report['all_six']:
        action='ELIGIBLE_FOR_SHADOW_REVIEW'
    elif best['status']=='TARGET_EXCLUDED':
        action='REVIEW_REPRESENTATION_OR_PARTITION'
    elif rejected:
        action='REVIEW_HEAD_AND_INPUTS'
    else:
        action='COLLECT_NEW_EVIDENCE'
    return dict(action=action,rejected=rejected,inconclusive=inconclusive,best_family_risk=best)


@dataclass(frozen=True)
class AutoResult:
    plan: dict
    design: dict
    receiver: ReceiverResult

    @property
    def report(self):
        return deepcopy(self.receiver.report)

    @property
    def release_id(self):
        return self.receiver.report['release_id']

    def verify(self,expected_id=None):
        p=_restore(self.plan)
        c=_receiver_contract(p,self.design)
        r=self.receiver
        _checked(r.contract,c,'selected receiver contract')
        m=fit_receiver(r.training,c)
        _checked(m,r.model,'head selection')
        lock=_lock(c,r.training,m)
        _checked(lock,r.lock,'locked model')
        rep=_assess(c,m,lock,r.assessment)
        _checked(rep,r.report,'assessment')
        if expected_id is not None:
            _checked(_string(expected_id),rep['release_id'],'release pin')
        return dict(rep,diagnosis=_diagnose(rep))

    def export(self,path):
        snap=deepcopy(self)
        snap.verify()
        _write(path,asdict(snap))
        return snap.release_id

    def for_lifecycle(self,encoder,*,expected_id):
        """Return a v1.3-compatible locked receiver and local encoding pipeline."""
        snap=deepcopy(self)
        info=snap.verify(_string(expected_id))
        if not info['all_six']:
            raise PermissionError('Uncertified receiver')
        if snap.plan['requirements']['central']!='1':
            raise ValueError('The v1.3 lifecycle supports the epsilon-one profile only')
        snap.receiver.verify(expected_id)
        return snap.receiver,_Adapted(encoder,snap.plan,snap.design)

    def client(self,encoder,*,ledger,expected_id):
        snap=deepcopy(self)
        report=snap.verify(_string(expected_id))
        if not report['all_six'] or not isinstance(ledger,PrivacyLedger):
            raise PermissionError('Require six certificates and a trusted query ledger')
        wrapped=_Adapted(encoder,snap.plan,snap.design)
        c,m=snap.receiver.contract,snap.receiver.model
        r=F(c['preflight']['channel']['channel_ratio'])
        local=_Local(wrapped,c['encoder_id'],wrapped._map.tree,m['mask'],r,r,ledger,r)
        return RemoteClient(local,RemoteDecoder(tuple(F(v,10) for v in m['ticks']),F(m['threshold'])))


def verify_auto(path, *, expected_id=None):
    """Verify either a saved directory or a portable exported JSON release."""
    path=Path(path)
    if path.is_dir():
        plan=_read_json(path/'plan.json')
        spec=_read_json(path/'design.json')
        r=ReceiverResult(*(_read_json(path/(k+'.json')) for k in
                           ('contract','training','model','lock','assessment','report')))
    else:
        raw=_read_json(path)
        if set(raw)!={'plan','design','receiver'}:
            raise ValueError('Unexpected exported fields')
        plan,spec=raw['plan'],raw['design']
        r=ReceiverResult(**raw['receiver'])
    result=AutoResult(plan,spec,r)
    result.verify(expected_id)
    return result


class AutoHead:
    """Automated design, training lock, independent assessment and portable export."""
    def __init__(self, encoder, *, name, dimension, regime, n_train, n_test,
                 n_reference=0, requirements=TrustRequirements(), studies=1,
                 max_depth=3, provenance=None):
        eid=_string(getattr(encoder,'encoder_id',None))
        _verify_encoder(encoder,eid)
        if isinstance(requirements,dict):
            requirements=TrustRequirements(**requirements)
        self._encoder=encoder
        self._plan=_plan(encoder_id=eid,name=name,dimension=dimension,regime=regime,
                         n_reference=n_reference,n_train=n_train,n_test=n_test,
                         max_depth=max_depth,requirements=requirements.policy().to_dict(),
                         confidence=requirements.confidence,studies=studies,
                         provenance={} if provenance is None else provenance)
        self.plan_id=_digest(self._plan)
        self._stage='NEW'

    def contract(self):
        _checked(_digest(self._plan),self.plan_id,'plan pin')
        return deepcopy(self._plan)

    def preflight(self):
        p=self.contract()
        return dict(p['preflight'],n_design=p['n_design'],n_fit=p['n_fit'],
                    calibration=p['calibration'],zero_gap_sufficient_n=p['zero_gap_sufficient_n'])

    def design(self, reference=None):
        p=self.contract()
        if self._stage!='NEW':
            raise ValueError('Design already started')
        if not p['preflight']['allowed']:
            raise ValueError(p['preflight']['reason'])
        self._public=[]
        self._spec=None
        if p['regime']=='C':
            if reference is not None:
                raise ValueError('C cannot consume any reference data')
        else:
            if not callable(reference):
                raise ValueError('Supply a public reference factory')
            from .public_design import design
            inputs,labels=[],[]
            width=3 if p['regime']=='A' else 2
            for row in reference():
                if len(row)!=width or len(inputs)>=p['n_reference']:
                    raise ValueError('Wrong public row schema or count')
                self._public.append(_string(row[0]))
                inputs.append(_embedding(self._encoder,p,row[1]))
                if width==3:
                    labels.append(int(_label(row[2],'binary')))
            if len(inputs)!=p['n_reference'] or len(set(self._public))!=len(inputs):
                raise ValueError('Check public identities and size')
            self._spec=design(inputs,labels if width==3 else None,max_depth=p['max_depth'])
            _mapper(p,self._spec)
        self._spec_pin=_digest(self._spec)
        self._stage='DESIGNED'
        return self

    def fit(self,training,*,train_keys,test_keys,ledger,cohort,out,disjoint=False,prior_keys=()):
        p=self.contract()
        if self._stage!='DESIGNED' or not callable(training) or disjoint is not True:
            raise ValueError('Design first, confirm disjoint roles and pass a training factory')
        if not isinstance(ledger,PrivacyLedger):
            raise ValueError('Use a persistent authority')
        _verify_encoder(self._encoder,p['encoder_id'])
        _checked(_digest(self._spec),self._spec_pin,'design pin')
        train,test=tuple(train_keys),tuple(test_keys)
        if len(train)!=p['n_train'] or len(test)!=p['n_test']:
            raise ValueError('Wrong roster size')
        self._root=Path(out)
        self._root.mkdir(exist_ok=False,parents=True)
        _write(self._root/'plan.json',p)
        self._stage='RESERVED'
        # Cohort identities are fixed and checked before either protected role opens.
        with ledger._transaction(write=True) as db:
            _schema(db)
            _claim(db,ledger,prior_keys,prior=True)
            _claim(db,ledger,self._public,prior=True)
            _claim(db,ledger,train+test)
        eps=F(p['requirements']['central'])
        ledger.reserve_training(_string(cohort),train_epsilon=eps,assessment_epsilon=eps,limit=eps)
        self._test=test
        rows=iter(training())
        if p['regime']=='C':
            from .private_design import design
            values,labels=[],[]
            for key in train[:p['n_design']]:
                actual,x,y=next(rows)
                _checked(_string(actual),key,'private design roster')
                values.append(_embedding(self._encoder,p,x))
                labels.append(int(_label(y,'binary')))
            self._spec=design(values,labels,budget=str(eps),max_depth=p['max_depth'])
            del values,labels
        c=_receiver_contract(p,self._spec)
        enc=_Adapted(self._encoder,p,self._spec)
        tree=enc._map.tree
        _write(self._root/'design.json',self._spec)
        _write(self._root/'contract.json',c)
        def cells():
            for key in train[p['n_design']:]:
                actual,x,y=next(rows)
                _checked(_string(actual),key,'head roster')
                yield tree.route(enc(x)),int(_label(y,'binary'))
            if next(rows,self) is not self:
                raise ValueError('Training count exceeded')
        signed=release(cells(),leaves=tree.leaves,Q=1,budget=eps,assessment=False,layout='leaves')
        m=fit_receiver(signed,c)
        lock=_lock(c,signed,m)
        for k,v in [('training',signed),('model',m),('lock',lock)]:
            _write(self._root/(k+'.json'),v)
        self._locked=lock
        self._stage='LOCKED'
        return self

    def certify(self,assessment):
        if self._stage!='LOCKED' or not callable(assessment):
            raise ValueError('Require one locked, unassessed receiver and a lazy assessment')
        p=self.contract()
        def read(k):
            return _read_json(self._root/(k+'.json'))
        _checked(read('plan'),p,'pre-assessment plan')
        spec=read('design')
        c=_receiver_contract(p,spec)
        _checked(read('contract'),c,'pre-assessment contract')
        signed=read('training')
        m=fit_receiver(signed,c)
        _checked(read('model'),m,'pre-assessment head')
        lock=_lock(c,signed,m)
        _checked(read('lock'),lock,'pre-assessment file')
        _checked(lock,self._locked,'pre-assessment lock')
        enc=_Adapted(self._encoder,p,spec)
        tree=enc._map.tree
        self._stage='ASSESSING'
        # Exclusive local marker avoids a second read from copied in-process fit handles.
        _write(self._root/'assessment_started.json',dict(lock_id=lock['lock_id']))
        pairs=[[0,0] for _ in range(tree.leaves)]
        rows=iter(assessment())
        for key in self._test:
            actual,x,y=next(rows)
            _checked(_string(actual),key,'assessment roster')
            pairs[tree.route(enc(x))][int(_label(y,'binary'))]+=1
        if next(rows,self) is not self:
            raise ValueError('Assessment count exceeded')
        cells,gap=_queries(pairs,m,F(c['preflight']['channel']['channel_ratio']))
        cal=c['calibration']
        obs=dict(signed_counts=[v+noise(F(cal['counts_beta'])) for v in cells],
                 signed_half_gap=gap+noise(F(cal['gap_beta'])))
        _write(self._root/'assessment.json',obs)
        report=_assess(c,m,lock,obs)
        _write(self._root/'report.json',report)
        self._stage='COMPLETE'
        return verify_auto(self._root,expected_id=report['release_id'])

    def fit_and_certify(self,training,assessment,*,reference=None,**options):
        if not callable(assessment):
            raise ValueError('Pass a lazy assessment factory')
        return self.design(reference).fit(training,**options).certify(assessment)
