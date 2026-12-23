"""CertHead v0.8. One release, two separately trained actions and explicit wire privacy."""
from copy import deepcopy
from dataclasses import dataclass
from fractions import Fraction as F
from pathlib import Path

from . import statistics as st
from .adapters import IdentityEncoder
from .core import _digest, _dump, _read_json, _read, _stats_check, canonical
from .design import _spec, _status, _enough, _label, _validate
from .ledger import PrivacyLedger
from .operating_search import (EXAMPLE, OperatingRequirements, _req, preflight,
    select, _bit, _coef, _flags, _s, _operating, _envelope)
from .operating_tail import calibrate
from .refinement import _public, _design, verify_refinement
from .tree import PublicTree

VERSION='certhead-dual-1'
MODES=('remote','device')
FOUR=('risk','excess','central','local')


def _decision(states):
    states=tuple(states)
    return ('REJECTED' if 'REJECTED' in states else
            'CERTIFIED' if states and all(s=='CERTIFIED' for s in states) else 'INCONCLUSIVE')


def _rule_checks(op,p):
    rec,fp=op['recall'],op['false_alarm']
    return dict(recall=('INCONCLUSIVE' if rec is None else 'CERTIFIED' if F(rec[0])>=p.recall
                        else 'REJECTED' if F(rec[1])<p.recall else 'INCONCLUSIVE'),
                false_alarm='INCONCLUSIVE' if fp is None else _status(*fp,p.false_alarm))


def _used(mask,d):
    return [j for j in range(d) if any(_bit(mask,i)!=_bit(mask,i^(1<<(d-1-j))) for i in range(1<<d))]


def _choose(training,req):
    # All fitting and threshold selection operate on training alone.
    return {kind:select(training,preflight(req)['channel_ratio'] if kind=='remote' else None,req)
            for kind in MODES}


def _rate(region,probabilities):
    if not region.feasible:
        return dict(recall=None,false_alarm=None,flagged=None)
    return dict(recall=_s(region.conditional(probabilities,1)),false_alarm=_s(region.conditional(probabilities,0)),
                flagged=_s(region.interval(tuple(v for x in probabilities for v in (x,x)))))


def _mode(e,kind,locked,cal,policy):
    r=F(preflight(policy)['channel_ratio'])
    remote=kind=='remote'
    rr=r if remote else None
    region,performance=_envelope(e['assessment'],cal,rr,locked)
    rows=_operating(locked,e['training'],region,rr)
    op=next(row for row in rows if row['selected'])
    half=next(row for row in rows if F(row['threshold'])==F(1,2))
    _,act=_flags(locked['ticks'],locked['mask'],region.cells,rr,F(op['threshold']))
    # The secret action NEVER goes on the wire in device mode. These are rates
    # for a receiver that interprets reported bit 1 as a flag, not the local rates.
    observable=act if remote else [(1+(r-1)*a)/(r+1) for a in act]
    reporting=_rate(region,observable)
    mask=locked['mask']
    dep=_used(mask,len(e['plan']['signals']))
    varying=bool(dep) if remote else len(set(act))>1
    likelihood=r if varying else F(1)
    if remote and r==1:
        dep=[]
    modecheck='remote_message' if remote else 'device_kept_local'
    wire='randomized_score_index' if remote else 'randomized_flag'
    model=dict(kind=kind,encoder_id=e['encoder_id'],tree=e['tree'],grid=10,ticks=locked['ticks'],
               mask=mask,threshold=locked['threshold'],ratio=str(r),wire=wire)
    checks=dict(risk=_status(*performance['risk'],policy.risk),excess=_status(*performance['excess'],policy.excess),
                central='CERTIFIED' if F(e['central'])<=policy.central else 'REJECTED',
                local='CERTIFIED' if _enough(likelihood,policy.local) else 'REJECTED',
                **_rule_checks(op,policy))
    if not region.feasible:
        checks['risk']=checks['excess']='INCONCLUSIVE'
    four=_decision(checks[k] for k in FOUR)
    possible=not remote or preflight(policy)['compatible']
    decision=_decision(checks.values()) if possible else 'REJECTED'
    # A nearest training fallback is always diagnostic. Reused data cannot turn
    # a benchmark into a deployment. Fresh use must have been specified in advance.
    deployable=(decision=='CERTIFIED' and locked['selection']=='TRAINING_ELIGIBLE' and
                e['use']=='operational' and e['source'] is None)
    result=dict(**performance,**locked,kind=kind,checks=checks,feasible=region.feasible,
                certificates_decision=four,decision=decision,deployable=deployable,
                local_ratio=str(likelihood),model_id=_digest(model),used=dep,
                scores=[str(F(t,10)) for t in locked['ticks']],operating=op,half=half,thresholds=rows,
                reporting=reporting,scope=modecheck,wire=wire,policy_possible=possible)
    return region,result,model,act


def _compare(region,models,acts):
    if not region.feasible:
        return None
    a,b=(models[k] for k in MODES)
    c,cd=_coef(a['ticks'],a['mask'],region.cells,F(a['ratio']))
    d,dd=_coef(b['ticks'],b['mask'],region.cells,None)
    delta=tuple(y-x for x,y in zip(acts['remote'],acts['device']))
    return dict(risk_gain=_s(region.interval([x*dd-y*cd for x,y in zip(c,d)],cd*dd)),
                recall_gain=_s(region.conditional(delta,1)),
                false_alarm_reduction=_s(region.conditional(tuple(-v for v in delta),0)))


def _compute(e,locked=None):
    p=_req(e['requirements'])
    tree=PublicTree.from_dict(e['tree'])
    cal=calibrate(tree.leaves,e['central'],e['confidence'])
    chosen=locked if locked is not None else _choose(e['training'],p)
    modes,models,acts={},{},{}
    for kind in MODES:
        region,modes[kind],models[kind],acts[kind]=_mode(e,kind,chosen[kind],cal,p)
    common={k:e[k] for k in ('name','provenance','confidence','central','requirements','use','encoder_id')}
    plan=preflight(p)
    report=dict(**common,**modes,preflight=plan,channel_ratio=plan['channel_ratio'],
           signals=[s['name'] for s in e['plan']['signals']],evidence_id=_digest(e),
           source_id=_digest(e['source']) if e['source'] else None,
           incremental_epsilon='0' if e['source'] else e['central'],calibration=cal,
           feasible=region.feasible,n_train=e['training']['n'],n_assessment=e['assessment']['n'],
           paired=_compare(region,models,acts))
    return report,models


def _configuration(plan,encoder_id,name,provenance,use,p,central,confidence):
    if use not in ('evaluation','operational'):
        raise ValueError('Invalid use')
    tree,menu=_design(plan,p)
    _validate(tree,menu,p)
    spec=_spec(encoder_id,name,central,confidence,p)
    if not _enough(F(preflight(p)['channel_ratio']),p.local):
        raise ValueError('Channel exceeds the input cap')
    return dict(format=VERSION,plan=deepcopy(plan),tree=tree.to_dict(),encoder_id=_label(encoder_id),
                name=_label(name),provenance=_label(provenance),requirements=p.to_dict(),use=use,
                central=str(spec.train_epsilon),confidence=str(spec.confidence))


def _replay(e):
    p=_req(e['requirements'])
    config=_configuration(e['plan'],e['encoder_id'],e['name'],e['provenance'],e['use'],p,
                          e['central'],e['confidence'])
    if canonical(config)!=canonical({k:v for k,v in e.items() if k not in ('source','training','assessment')}):
        raise ValueError('Public contract mismatch')
    if F(e['central'])>p.central and e['source'] is None:
        raise ValueError('Fresh release beyond policy')
    if e['source'] is None and set(e['plan'])!={'format','screened','features','n_public','max_bits','public_digest','signals'}:
        raise ValueError('Expected a fresh public plan without retrospective design fields')
    if e['source'] is not None:
        src=e['source']
        if (e['use']!='evaluation' or src['format']!='certhead-design-1' or src['source'] is not None
            or e['plan']['encoder_id']!=src['encoder_id'] or
            _digest({k:v for k,v in src.items() if k not in ('training','assessment')})!=e['plan']['design']['design_id']
            or any(canonical(e[k])!=canonical(src[k]) for k in
                   ('encoder_id','name','provenance','confidence','tree','central','training','assessment'))):
            raise ValueError('Modified source or attempted promotion')
    tree=PublicTree.from_dict(e['tree'])
    spec=_spec(e['encoder_id'],e['name'],e['central'],e['confidence'],p)
    for test,key in enumerate(('training','assessment')):
        _stats_check(e[key],tree.leaves,spec,bool(test))
    return _compute(e)


def _certs(report,kind):
    m=report[kind]
    common=dict(evidence_id=report['evidence_id'],model_id=m['model_id'],mode=kind,scope=m['scope'])
    def item(key,**obj):
        return dict(**common,check=m['checks'][key],limit=report['requirements'][key],**obj)
    perf=dict(n=report['n_assessment'],confidence=report['confidence'],calibration=report['calibration'],
              target='uniform_fixed_assessment',feasible=report['feasible'])
    return dict(
        risk=item('risk',metric='Expected Brier risk of the decision score',interval=m['risk'],**perf),
        optimality=item('excess',metric='Excess over every allowed head in this mode',
             interval=m['excess'],family=m['family'],heads=m['heads'],witnesses=m['witnesses'],**perf),
        training_privacy=item('central',epsilon_upper=report['central'],delta=0,sensitivity=2,
             adjacency='One fixed-role replacement',composition='Disjoint roles, postprocessing across modes',
             incremental_epsilon=report['incremental_epsilon'],beta=str(F(2)/(2+F(report['central'])))),
        input_privacy=item('local',likelihood_ratio=m['local_ratio'],delta=0,
             epsilon_upper='log('+m['local_ratio']+')',wire=m['wire'],unit='One randomized message',
             excludes='All retained device data, unprivatized actions, metadata and side channels'))


@dataclass(frozen=True)
class DualResult:
    evidence: dict
    report: dict
    models: dict

    def certificates(self,kind):
        return deepcopy(_certs(self.report,kind))

    def _files(self):
        out=dict(evidence=self.evidence,report=self.report)
        for kind in MODES:
            m=self.report[kind]
            operations={k:m[k] for k in ('threshold','operating','half','reporting','model_id','checks',
                 'scope','decision','deployable','selection','policy_possible')}
            operations.update(evidence_id=self.report['evidence_id'],requirements=self.report['requirements'])
            items=dict(model=self.models[kind],operations=operations,**self.certificates(kind))
            out.update({kind+'/'+k:v for k,v in items.items()})
        return out

    def verify(self):
        result=_replay(self.evidence)
        if canonical(result)!=canonical((self.report,self.models)):
            raise ValueError('Changed model, operating rule or certificate')
        return result[0]

    def save(self,path):
        self.verify()
        path=Path(path)
        path.mkdir(parents=True,exist_ok=False)
        for k in MODES:
            (path/k).mkdir()
        for k,v in self._files().items():
            _dump(path/(k+'.json'),v)
        return path

    def runtime(self,kind,encoder,*,ledger=None,query_limit_ratio=None):
        from .dual_runtime import make_runtime
        return make_runtime(self,kind,encoder,ledger,query_limit_ratio)


def verify_dual(folder,*,requirements=None,evidence_id=None,source_id=None):
    path=Path(folder)
    e=_read_json(path/'evidence.json')
    if requirements is not None and _req(requirements).to_dict()!=e['requirements']:
        raise ValueError('Policy mismatch')
    if evidence_id is not None and _digest(e)!=evidence_id:
        raise ValueError('Evidence mismatch')
    if source_id is not None and (not e['source'] or _digest(e['source'])!=source_id):
        raise ValueError('Source mismatch')
    result=DualResult(e,*_replay(e))
    for key,val in result._files().items():
        if canonical(_read_json(path/(key+'.json')))!=canonical(val):
            raise ValueError('Saved result differs at '+key)
    return result


def reuse_refinement(folder,*,requirements=EXAMPLE,source_id=None):
    """Zero additional privacy cost. Retrospective results always stay evaluation-only."""
    old=verify_refinement(folder,evidence_id=source_id)
    src=old.base.evidence
    p=_req(requirements)
    e=_configuration(old.plan,src['encoder_id'],src['name'],src['provenance'],'evaluation',
                     p,src['central'],src['confidence'])
    e.update(training=src['training'],assessment=src['assessment'],source=src)
    return DualResult(e,*_replay(e))


class DualTask:
    """A frozen public plan shared across two actions and two message interfaces."""
    def __init__(self,public,*,features,encoder_id,requirements=EXAMPLE,name='Binary inspection',
                 max_bits=3,confidence='0.95',use='evaluation',provenance='Public design and disjoint roles.'):
        p=_req(requirements)
        plan,self._keys=_public(public,features,max_bits)
        self._config=_configuration(plan,encoder_id,name,provenance,use,p,p.central,confidence)
        self._id=_digest(self._config)

    def plan(self):
        if _digest(self._config)!=self._id:
            raise ValueError('Public plan changed')
        return deepcopy(dict(**self._config,preflight=preflight(self._config['requirements'])))

    def fit(self,training,assessment,*,encoder=None,ledger,cohort='shared',central_limit=None,require_remote=False):
        e=self.plan()
        plan=e.pop('preflight')
        if require_remote and not plan['compatible']:
            raise ValueError('Remote policy impossible. No privacy expenditure.')
        if encoder is None:
            encoder=IdentityEncoder(e['encoder_id'])
        if not callable(encoder) or getattr(encoder,'encoder_id',None)!=e['encoder_id']:
            raise ValueError('Expected the frozen encoder')
        req=_req(e['requirements'])
        spec=_spec(e['encoder_id'],e['name'],e['central'],e['confidence'],req)
        tree=PublicTree.from_dict(e['tree'])
        db=ledger if isinstance(ledger,PrivacyLedger) else PrivacyLedger(ledger)
        db.reserve_training(cohort,train_epsilon=e['central'],assessment_epsilon=e['central'],
                           limit=req.central if central_limit is None else central_limit)
        seen=set(self._keys)
        def release(rows,test):
            return st.release(_read(rows,encoder,tree,spec,seen),leaves=tree.leaves,Q=1,
                budget=spec.train_epsilon,assessment=test,layout='leaves',mechanism='geometric')
        e.update(source=None,training=release(training,False))
        locked=_choose(e['training'],req)
        e['assessment']=release(assessment,True)
        if getattr(encoder,'encoder_id',None)!=e['encoder_id']:
            raise ValueError('Encoder changed during processing')
        return DualResult(e,*_compute(e,locked))
