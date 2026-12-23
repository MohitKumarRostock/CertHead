"""One private scalar for a locked device head on a genuinely new cohort."""
from copy import deepcopy
from fractions import Fraction as F
from itertools import combinations

from .core import _digest, _label, canonical
from .dual import DualResult
from .ledger import PrivacyLedger
from .privacy import noise
from .tree import PublicTree

_BETA = F(3, 8)
_POLICY = dict(risk='1/10', excess='1/100', recall='7/10',
               false_alarm='1/5', central='1', local='2')


def _lock(model, source, pinned_encoder_id):
    """Validate previously released evidence without opening any new records."""
    if type(source) is not DualResult:
        raise ValueError('Supply the verified original dual bundle')
    checked = deepcopy(source)
    r = checked.verify()
    if (r['requirements'] != _POLICY or r['central'] != '1' or
            r['device']['checks']['central'] != 'CERTIFIED' or
            r['device']['checks']['local'] != 'CERTIFIED'):
        raise ValueError('Source must establish both privacy caps under the fixed policy')
    base = checked.models['device']
    m = deepcopy(model)
    eid = base['encoder_id'] if pinned_encoder_id is None else pinned_encoder_id
    if not isinstance(eid, str) or not eid.strip() or eid.strip() != eid:
        raise ValueError('Expected pinned encoder identity')
    if m['encoder_id'] not in (base['encoder_id'], eid):
        raise ValueError('Unknown encoder identity')
    normalized = dict(m, encoder_id=base['encoder_id'])
    variant = 'anchor'
    if canonical(normalized) != canonical(base):
        from .validation import guards
        candidate = guards(checked.evidence['training'], base)['candidate']
        if canonical(normalized) != canonical(candidate):
            raise ValueError('Unknown model or changed action')
        variant = 'training_guard'
    if (m['kind'] != 'device' or m['wire'] != 'randomized_flag' or
            m['ratio'] != '369/50' or m['grid'] != 10 or len(m['ticks']) != 2 or
            F(m['threshold']) != F(m['ticks'][1], 10)):
        raise ValueError('Device head must flag the high score on the tenths grid')
    tree = PublicTree.from_dict(m['tree'])
    if tree.leaves not in (2, 4, 8):
        raise ValueError('Unsupported public tree')
    m['encoder_id'] = eid
    lock = dict(source_id=r['evidence_id'], base_model_id=r['device']['model_id'],
                encoder_id=eid, changed_encoder=eid != base['encoder_id'],
                model_id=_digest(m), variant=variant, heads=11+55*(1 << tree.leaves))
    minimum_registry = r['n_train']+r['n_assessment']+checked.evidence['plan']['n_public']
    return lock, tree, m, minimum_registry


def _margin(pairs, ticks, mask):
    """Sensitive statistic, never export it. All calculations are integer."""
    n = sum(a+b for a,b in pairs)
    p = sum(b for a,b in pairs)
    neg = n-p
    hit = alarm = loss = 0
    for i, (a,b) in enumerate(pairs):
        high = (mask >> i) & 1
        t = ticks[high]
        hit += b*high
        alarm += a*high
        loss += t*t*a + (10-t)**2*b
    costs = [[t*t*a+(10-t)**2*b for a,b in pairs] for t in range(11)]
    # An unrestricted mask lets each cell take the cheaper of the two scores.
    best = min(map(sum,costs))
    for low, high in combinations(costs, 2):
        best = min(best, sum(min(x,y) for x,y in zip(low, high)))
    return min((10*n-loss)//100, (n-loss+best)//200,
               (10*hit-7*p)//10, (neg-5*alarm)//5, p-1, neg-1)


def _release(lock, n, noisy):
    if type(n) is not int or n < 2 or type(noisy) is not int:
        raise ValueError('Expected a fixed public size and integer observation')
    radius = 0
    while _BETA**(radius+1)/(1+_BETA) > F(1,20):
        radius += 1
    failure = _BETA**(radius+1)/(1+_BETA)
    # Reducing an overly large lower bound preserves its one-sided coverage.
    lower = min(noisy-radius, n//200)
    ok = lower >= 0
    decision = 'CERTIFIED' if ok else 'INCONCLUSIVE'
    checks = {k: decision for k in ('risk', 'excess', 'recall', 'false_alarm')}
    checks.update(central='CERTIFIED', local='CERTIFIED')
    out = dict(format='certhead-prospective-1', **lock, policy=_POLICY.copy(),
               n=n, noisy_margin=noisy, radius=radius, lower_margin=lower,
               coverage=str(1-failure), requested_confidence='19/20',
               beta=str(_BETA), sensitivity=1, assessment_epsilon='log(8/3)',
               central_cap='1', local_epsilon='log(369/50)', delta=0,
               local_scope='One randomized flag only. Keep the actual action local.',
               scope='One new fixed assessment with disjoint, fixed record identities',
               checks=checks, decision=decision, deployable=False)
    out['release_id'] = _digest(out)
    return out


def _key(value):
    if not isinstance(value, str) or not value.strip() or value.strip() != value:
        raise ValueError('Use canonical stable record IDs')
    return value


def certify_prospective(model, rows, *, source, encoder, ledger, cohort, n,
                        previous_ids, disjoint, pinned_encoder_id=None):
    """Produce one private release. Use lazy rows and an authoritative private registry.

    previous_ids covers prior public, protected, and reference/training identities.
    Disjointness must also be enforced across aliases and studies by the operator.
    Never rerun with a different account after a failure.
    """
    if disjoint is not True or type(n) is not int or n < 2:
        raise ValueError('Predeclare disjointness and fixed public size')
    if not isinstance(ledger, PrivacyLedger) or previous_ids is None:
        raise ValueError('A provisioned private ledger and prior-ID registry are mandatory')
    lock, tree, m, required = _lock(model, source, pinned_encoder_id)
    if not callable(encoder) or getattr(encoder,'encoder_id',None) != lock['encoder_id']:
        raise ValueError('Wrong frozen encoder')
    ledger.reserve_training(cohort, train_epsilon=0, assessment_epsilon=1, limit=1)
    seen = {_key(k) for k in previous_ids}
    if len(seen) < required:
        raise ValueError('Incomplete prior-ID registry')
    pairs = [[0,0] for _ in range(tree.leaves)]
    count = 0
    for ident, image, y in rows:
        if count >= n or _key(ident) in seen:
            raise ValueError('Unexpected cohort membership or duplicate ID')
        seen.add(ident)
        if getattr(encoder,'encoder_id',None) != lock['encoder_id']:
            raise ValueError('Encoder identity changed')
        cell = tree.route(encoder(image))
        if getattr(encoder,'encoder_id',None) != lock['encoder_id']:
            raise ValueError('Encoder identity changed')
        pairs[cell][int(_label(y,'binary'))] += 1
        count += 1
    if count != n:
        raise ValueError('Unexpected cohort size')
    return _release(lock, n, _margin(pairs, m['ticks'], m['mask']) + noise(_BETA))


def verify_prospective(release, model, *, source, release_id=None, pinned_encoder_id=None):
    """Replay public postprocessing. A trusted external digest pins the original release."""
    lock, _, _, _ = _lock(model, source, pinned_encoder_id)
    actual = _release(lock, release['n'], release['noisy_margin'])
    if (canonical(release) != canonical(actual) or
            (release_id is not None and actual['release_id'] != release_id)):
        raise ValueError('Prospective release or model mismatch')
    return actual


def plan_joint(*,risk='0.06',excess='0.005',recall='0.80',false_alarm='0.05',power='0.90'):
    """Sufficient quotas for *all* gates, conditional on the fixed set's qualities."""
    from math import ceil
    r,x,t,f,w=(F(str(v)) for v in (risk,excess,recall,false_alarm,power))
    if not (0<=r<=1 and 0<=x<=r and 0<=t<=1 and 0<=f<=1 and F(1,2)<=w<=F('0.999999')):
        raise ValueError('Check the proposed rates, Brier risks and power')
    a=F(1,10)-r
    b=(F(1,100)-x)/2
    c=t-F(7,10)
    d=F(1,5)-f
    radius=0
    while _BETA**(radius+1)/(1+_BETA)>F(1,20):
        radius+=1
    margin=radius
    while _BETA**(margin-radius+1)/(1+_BETA)>1-w:
        margin+=1
    miss=_BETA**(margin-radius+1)/(1+_BETA)
    res=dict(assumed=dict(risk=str(r),excess=str(x),recall=str(t),false_alarm=str(f)),
             requested_power=str(w),power_lower=str(1-miss),required_margin=margin,
             scope='Sufficient sizes conditional on true performance of the fixed cohort')
    if min(a,b,c,d)<=0:
        return dict(**res,n=None,positives=None,negatives=None,
                    reason='No positive slack at one or more thresholds. No finite sufficient size from this bound.')
    p=max(margin+1,ceil(margin/c))
    q=max(margin+1,ceil(margin/d))
    return dict(**res,n=max(p+q,ceil(margin/a),ceil(margin/b)),positives=p,negatives=q)
