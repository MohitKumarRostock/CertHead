"""Training-only sparse-cell expansion and conditional fixed-set reassessment.

All returned models are evaluation-only. No retrospective head is promoted.
"""
from copy import deepcopy
from fractions import Fraction as F
from math import isqrt
from pathlib import Path

from .core import _digest,_read_json,_dump,canonical
from .dual import verify_dual,_decision,_rule_checks
from .operating_search import EXAMPLE,_training_rates
from .design import _status
from .conditional import calibrate,measure
from .ambiguity import analyze_face
from .recall_plan import plan_recall

ROOT=Path(__file__).resolve().parents[1]
BASE_ID='aa426e87c05b7bacee22b4884426fab679ee5d009a48724847a65a897041118d'
KSDD1='65dc621693418585de9c4467d1340ea7958a6181816f0dc2883a1e8b61f9d4dc'
STUDIES={'ksdd':('KolektorSDD2',1004,110,'https://www.vicos.si/resources/kolektorsdd2/'),
          'transfer':('KolektorSDD',399,52,'https://www.vicos.si/resources/kolektorsdd/')}
KEYS=('risk','excess','recall','false_alarm')


def guards(training,model):
    """Use a training support threshold. Enumerate every nontrivial expansion."""
    if (model['kind']!='device' or model['grid']!=10 or len(model['ticks'])!=2 or
        not F(model['ticks'][0],10)<F(model['threshold'])<=F(model['ticks'][1],10)):
        raise ValueError('A two-score device action with a high-only flag is required')
    s=[sum(max(0,v) for v in row) for row in training['pairs']]
    n=training['n']
    k=len(s)
    m=model['mask']
    if not 0<m<(1<<k)-1 or n<=0:
        raise ValueError('Need two nonempty decisions')
    order=sorted((s[j],j) for j in range(k) if not (m>>j)&1)
    family=[m]
    candidate=m
    for mass,i in order[:-1]:
        m|=1<<i
        family.append(m)
        if mass*mass<n:
            candidate=m
    return dict(support=s,rare_below=isqrt(n-1)+1,masks=family,
                candidate=dict(deepcopy(model),mask=candidate))


def make_plan(source,key,pin=None):
    if key not in STUDIES or source.report['evidence_id']!=BASE_ID or _digest(source.evidence)!=BASE_ID:
        raise ValueError('Unexpected study or source. Use the original evidence pin.')
    m=deepcopy(source.models['device'])
    if (source.report['requirements']!=EXAMPLE.to_dict() or source.evidence['central']!='1' or
            source.report['device']['model_id']!=_digest(m)):
        raise ValueError('Unexpected model or policy')
    if key=='transfer':
        if pin is None or pin['base_encoder_id']!=m['encoder_id']:
            raise ValueError('Missing transfer encoder execution profile')
        m['encoder_id']=pin['encoder_id']
    training=source.evidence['training']
    name,n,p,url=STUDIES[key]
    return dict(format='certhead-validation-1',study=key,name=name,n=n,positives=p,source_url=url,
                profile_id=None if key=='ksdd' else _digest(pin),base_id=BASE_ID,original=m,
                requirement=EXAMPLE.to_dict(),confidence='19/20',calibration='conditional-4-rules-v1',
                archive=KSDD1 if key=='transfer' else None,**guards(training,m))


def _result(model,training,assessment,positives,cal,idx):
    r=measure(assessment,positives,model['ticks'],model['mask'],cal,idx)
    flagged=[F((model['mask']>>j)&1) for j in range(len(training['pairs']))]
    tr,tf=_training_rates(training['pairs'],flagged)
    eligible=tr is not None and tf is not None and tr>=EXAMPLE.recall and tf<=EXAMPLE.false_alarm
    if model['wire']!='randomized_flag' or F(model['ratio'])!=F(369,50):
        raise ValueError('Changed reporting channel')
    checks={k:_status(*r[k],getattr(EXAMPLE,k)) for k in ('risk','excess')}
    checks.update(_rule_checks(r,EXAMPLE),central='CERTIFIED',local='CERTIFIED')
    return dict(**r,model_id=_digest(model),mask=model['mask'],scores=[str(F(t,10)) for t in model['ticks']],
        threshold=model['threshold'],checks=checks,met=list(checks.values()).count('CERTIFIED'),
        decision=_decision(checks.values()),deployable=False,training_eligible=eligible,
        training_rates=[str(tr),str(tf)])


def evaluate(source,plan,assessment,*,audit=False):
    if (assessment['n']!=plan['n'] or assessment.get('T') is not None or
            len(assessment['pairs'])!=8 or set(assessment)!={'pairs','n','T'}):
        raise ValueError('Unexpected release')
    if plan['study']=='ksdd' and canonical(assessment)!=canonical(source.evidence['assessment']):
        raise ValueError('The original signed release is required')
    p=plan['positives']
    c=calibrate(assessment,p,plan['masks'])
    fits=[]
    for i,m in enumerate(plan['masks']):
        model=dict(plan['original'],mask=m)
        r=_result(model,source.evidence['training'],assessment,p,c,i)
        if audit:
            from .conditional_audit import audit_head
            other=audit_head(assessment,p,model['ticks'],m,c,i)
            if (any(other[k]!=r[k] for k in ('risk','recall','false_alarm')) or
                    other['excess_upper']!=r['excess'][1]):
                raise ValueError('Independent bound mismatch')
        fits.append(r)
    candidate=fits[plan['masks'].index(plan['candidate']['mask'])]
    cov=1-sum(F(v['failure_upper']) for v in c)
    if cov<F(19,20):
        raise ArithmeticError('Coverage check failed')
    face=analyze_face(assessment,p,plan['candidate']['ticks'],candidate['mask'])
    common={k:plan[k] for k in ('name','n','positives','study','confidence','requirement','source_url','base_id')}
    return dict(**common,plan_id=_digest(plan),assessment_id=_digest(assessment),calibrations=c,
        conditional_coverage_lower=str(cov),candidate=candidate,original=fits[0],family=fits,face=face,
        scope='fixed_assessment_over_release_noise',deployable=False,
        independent_transfer=plan['study']=='transfer',
        incremental_epsilon='0' if plan['study']=='ksdd' else '1',
        selection='training_only_sparse_expansion',central='1',local_ratio='369/50')


def files(plan,assessment,report):
    out=dict(plan=plan,assessment=assessment,report=report)
    for branch in ('original','candidate'):
        r=report[branch]
        common=dict(plan_id=report['plan_id'],assessment_id=report['assessment_id'],
            model_id=r['model_id'],study=report['name'],deployable=False)
        perf=dict(**common,coverage=report['confidence'],scope=report['scope'],n=report['n'])
        for name,key in [('risk','risk'),('optimality','excess'),('recall','recall'),('false_alarm','false_alarm')]:
            obj=dict(**perf,metric=key,interval=r[key],limit=report['requirement'][key],check=r['checks'][key])
            if key=='excess':
                obj.update(heads=r['heads'],comparator='All two-score and constant heads on the tenths grid')
            if key in ('recall','false_alarm'):
                pos=key=='recall'
                obj.update(numerator=r['true_positives' if pos else 'false_positives'],
                           denominator=plan['positives'] if pos else plan['n']-plan['positives'])
            out[branch+'/'+name]=obj
        out[branch+'/model']=plan[branch]
        out[branch+'/training_privacy']=dict(**common,check=r['checks']['central'],epsilon_upper='1',delta=0,
            sensitivity=2,beta='2/3',adjacency='One fixed-role record replacement',
            incremental_assessment_epsilon=report['incremental_epsilon'],composition='Disjoint roles only')
        out[branch+'/input_privacy']=dict(**common,check=r['checks']['local'],delta=0,
            ratio='369/50',epsilon_upper='log(369/50)',unit='One scheduled randomized flag',
            excluded='Raw image, local action, timing, identifiers, logs and side channels')
    return out


def replay(key,folder=None,*,audit=False,create=False,release=None,root=ROOT):
    """Verify against pinned benchmark evidence. Reading a stored run spends nothing."""
    source=verify_dual(root/'dual_runs/ksdd',evidence_id=BASE_ID)
    profile=_read_json(root/'examples/ksdd_environment.json')
    plan=make_plan(source,key,profile)
    folder=Path(folder) if folder else root/'validation_runs'/key
    if key=='ksdd':
        assessment=source.evidence['assessment']
    else:
        lock=_read_json(root/'examples/transfer_lock.json')
        if (lock['plan_id']!=_digest(plan) or lock['plan_id']!=TRANSFER_PLAN or
                canonical(lock['model'])!=canonical(plan['candidate']) or lock['masks']!=plan['masks'] or
                lock['requirements']!=plan['requirement'] or lock['n']!=plan['n'] or lock['positives']!=plan['positives']):
            raise ValueError('Transfer study lock mismatch')
        assessment=release if create else _read_json(folder/'assessment.json')
        if _digest(assessment)!=TRANSFER_RELEASE:
            raise ValueError('Replaced transfer counts')
    report=evaluate(source,plan,assessment,audit=audit)
    if create:
        folder.mkdir(exist_ok=False,parents=True)
        for name in ('original','candidate'):
            (folder/name).mkdir()
    for name,val in files(plan,assessment,report).items():
        path=folder/(name+'.json')
        if create:
            _dump(path,val)
        elif canonical(val)!=canonical(_read_json(path)):
            raise ValueError('Changed artifact at '+name)
    return report


def summary(*,audit=False):
    results={k:replay(k,audit=audit) for k in STUDIES}
    results['plan']=plan_recall(groups=(6,2),confidence='0.975')
    return results


TRANSFER_RELEASE='1f8551c297b82caca37c61862832909510d4ddfecd150a78c669c3124450e9a9'

TRANSFER_PLAN='053223d7ad87771d002f534433b14f8f2a97d5038be7362b16a3ce46be0b9f00'
