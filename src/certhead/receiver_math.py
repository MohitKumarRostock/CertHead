"""Exact binary receiver optimization and simultaneous fixed-cohort assessment."""
from fractions import Fraction as F
from itertools import combinations, combinations_with_replacement
from math import ceil, floor, lcm

from .operating_search import EXAMPLE, _req
from .screen import preflight as channel_preflight

COUNT_BETA = F(73, 100)
GAP_BETA = F(7, 10)
BOOKS = tuple(combinations_with_replacement(range(11), 2))
DISTINCT = tuple(combinations(range(11), 2))


def _cost(ticks, ratio):
    """Two assigned bits by two true labels. Divide by 100*(num+den)."""
    p, q = ratio.numerator, ratio.denominator
    return tuple(tuple(p*(ticks[j]-10*y)**2 + q*(ticks[1-j]-10*y)**2
                       for y in (0, 1)) for j in (0, 1))


def _scale(r):
    return 100*(r.numerator+r.denominator)


def _screen_pair(cost, challengers, n, req, den):
    # A perfect router gives the smallest possible loss separately per label.
    # The comparator can reuse every bit assignment, even for constants.
    lo, hi = 1, n-1
    def intersect(a, b, cap):
        nonlocal lo, hi
        remaining = n*(cap*den-a)
        if b > a:
            hi = min(hi, floor(remaining/(b-a)))
        elif b < a:
            lo = max(lo, ceil(remaining/(b-a)))
        elif remaining < 0:
            hi = -1
    intersect(cost[0][0], cost[1][1], req.risk)
    for other in challengers:
        diffs = [min(cost[j][y]-other[j][y] for j in (0,1)) for y in (0,1)]
        intersect(*diffs, req.excess)
        if lo > hi:
            return None
    return [lo, hi]


def receiver_preflight(n_test, requirements=EXAMPLE):
    """Necessary, never sufficient. No data, encoder calls or external class totals."""
    if type(n_test) is not int or n_test < 2:
        raise ValueError('Declare a fixed assessment size of at least two')
    req = _req(requirements)
    if req.central != 1:
        raise ValueError('This release profile requires a central cap of one')
    screen = channel_preflight(req)
    r = F(screen['channel_ratio'])
    costs = {a:_cost(a,r) for a in BOOKS}
    feasible = []
    for ticks in DISTINCT:
        window = _screen_pair(costs[ticks], costs.values(), n_test, req, _scale(r))
        if window is not None:
            feasible.append(dict(ticks=list(ticks), possible_positive_counts=window))
    q = 1/(1+r)
    ok = bool(feasible) and q <= req.false_alarm and req.recall <= 1-q
    reason = ('OPEN' if ok else 'INCOMPATIBLE_PRIVACY' if screen['privacy_feasibility']=='IMPOSSIBLE'
              else 'INCOMPATIBLE_CHANNEL' if q > req.false_alarm or req.recall > 1-q
              else 'INCOMPATIBLE_DECODERS')
    return dict(allowed=ok, reason=reason, channel=screen, n_test=n_test,
                surviving_pairs=feasible, excluded=55-len(feasible), performance_certified=False)


def _loss(c, neg, pos, fp, tp):
    return c[0][0]*(neg-fp) + c[0][1]*(pos-tp) + c[1][0]*fp + c[1][1]*tp


def _opt(pairs, r):
    # All assignments are allowed, so each leaf can choose its better bit.
    return min(sum(min(u*x+v*y for x,y in _cost(ticks,r)) for u,v in pairs)
               for ticks in BOOKS)


def _routes(pairs):
    flags = [(0, 0)]
    for u, v in pairs:
        flags.extend([(x+u, y+v) for x,y in flags])
    return flags


def fit_receiver(training, contract):
    """Maximize the smallest expected count slack. Resolve all ties publicly."""
    cells = len(contract['tree']['splits']) + 1
    if (set(training) != {'n','T','pairs'} or training['T'] is not None or
        type(training['n']) is not int or training['n'] != contract['n_train'] or
        len(training['pairs']) != cells or
        any(len(p)!=2 or any(type(z) is not int for z in p) for p in training['pairs'])):
        raise ValueError('Invalid signed training release')
    s = contract['preflight']
    if not s['allowed']:
        raise ValueError('Blocked by preflight')
    r = F(s['channel']['channel_ratio'])
    req = _req(contract['requirements'])
    pairs = [tuple(max(0,z) for z in row) for row in training['pairs']]
    neg, pos = map(sum, zip(*pairs))
    n = neg+pos
    opt = _opt(pairs,r)
    d = _scale(r)
    unit = lcm(2*d, req.risk.denominator, 2*req.excess.denominator,
               req.recall.denominator, req.false_alarm.denominator)
    scale = unit//d
    risk = int(n*req.risk*unit)
    gap = int(n*req.excess*unit/2) + opt*(scale//2)
    q = 1/(1+r)
    delta = int((1-2*q)*unit)
    base_hit = int((q-req.recall)*pos*unit)
    base_alarm = int((req.false_alarm-q)*neg*unit)
    rates = [(fp,tp,min(base_hit+delta*tp, base_alarm-delta*fp))
             for fp,tp in _routes(pairs)]
    winner = None
    for row in s['surviving_pairs']:
        a,b = row['ticks']
        c = _cost((a,b),r)
        for mask,(fp,tp,rate) in enumerate(rates):
            loss = _loss(c,neg,pos,fp,tp)*scale
            merit = min(risk-loss, gap-loss//2, rate)
            order = (-merit,loss,-tp,fp,a,b,mask)
            if winner is None or order < winner:
                winner = order
    minus,loss,_,_,a,b,mask = winner
    return dict(ticks=[a,b],mask=mask,threshold=str(F(b,10)),
                training_slack=str(F(-minus, unit)), training_loss_sum=str(F(loss,unit)),
                training_best_sum=str(F(opt,d)), comparator_size=11+55*2**cells,
                candidate_size=len(rates)*len(s['surviving_pairs']))


def _queries(pairs, model, ratio):
    """Private function. No exact result from this function is a public artifact."""
    neg,pos = map(sum,zip(*pairs))
    fp,tp = (sum(row[y] for i,row in enumerate(pairs) if (model['mask']>>i)&1)
             for y in (0,1))
    den = _scale(ratio)
    loss = _loss(_cost(model['ticks'],ratio),neg,pos,fp,tp)
    gap = ceil(F(loss-_opt(pairs,ratio), 2*den))
    return [neg-fp,fp,pos-tp,tp],gap


def calibration(studies=1, confidence='0.95'):
    if type(studies) is not int or not 1 <= studies <= 1000000:
        raise ValueError('Supply the number of prespecified studies')
    confidence = F(str(confidence))
    if not 0 < confidence < 1:
        raise ValueError('Use a confidence in (0,1)')
    def radius(b,k):
        t = 0
        while 2*k*b**(t+1)/(1+b) > (1-confidence)/(2*studies):
            t += 1
        return t, 2*k*b**(t+1)/(1+b)
    tc, ac = radius(COUNT_BETA,4)
    tg, ag = radius(GAP_BETA,1)
    return dict(studies=studies,confidence=str(confidence),counts_radius=tc,
                gap_radius=tg,counts_beta=str(COUNT_BETA),gap_beta=str(GAP_BETA),
                coverage=str(1-studies*(ac+ag)))


def _limits(centres, t, n, ticks, r):
    """Exact extrema over the nonnegative integer count box cut by total n."""
    low = [max(0,x-t) for x in centres]
    high = [min(n,x+t) for x in centres]
    start = max(sum(low[2:]), n-sum(high[:2]))
    end = min(sum(high[2:]), n-sum(low[:2]))
    if any(x>y for x,y in zip(low,high)) or start>end:
        return None
    c = _cost(ticks,r)
    loss_min,loss_max = n*_scale(r),0
    tpr, fpr = [F(1),F(0)], [F(1),F(0)]
    q = 1/(1+r)
    for pos in range(start,end+1):
        neg = n-pos
        fl,fh = max(low[1],neg-high[0]),min(high[1],neg-low[0])
        tl,th = max(low[3],pos-high[2]),min(high[3],pos-low[2])
        loss_min = min(loss_min,_loss(c,neg,pos,fl,th))
        loss_max = max(loss_max,_loss(c,neg,pos,fh,tl))
        for bounds,l,h,mass in ((tpr,tl,th,pos),(fpr,fl,fh,neg)):
            if mass:
                bounds[0] = min(bounds[0],q+(1-2*q)*l/mass)
                bounds[1] = max(bounds[1],q+(1-2*q)*h/mass)
    return dict(risk=[F(v,n*_scale(r)) for v in (loss_min,loss_max)],
                recall=tpr if start>0 else None, false_alarm=fpr if end<n else None)


def assess_receiver(observation, model, contract):
    """All public calculations depend only on the two noisy releases and contract."""
    req = _req(contract['requirements'])
    plan = contract['calibration']
    n = contract['n_test']
    r = F(contract['preflight']['channel']['channel_ratio'])
    if (set(observation) != {'signed_counts','signed_half_gap'} or
        type(observation['signed_half_gap']) is not int or len(observation['signed_counts'])!=4 or
        any(type(z) is not int for z in observation['signed_counts'])):
        raise ValueError('Bad assessment release')
    limits = _limits(observation['signed_counts'], plan['counts_radius'], n, model['ticks'], r)
    a,t = observation['signed_half_gap'],plan['gap_radius']
    gap = [max(F(0),F(2*(a-t-1),n)),min(F(1),F(2*(a+t),n))]
    consistent = limits is not None and gap[0] <= gap[1] and gap[0] <= limits['risk'][1]
    if not consistent:
        limits = dict.fromkeys(('risk','recall','false_alarm','excess'))
    else:
        limits['excess'] = [gap[0],min(gap[1],limits['risk'][1])]
    results = {}
    for k in ('risk','excess','recall','false_alarm'):
        target = getattr(req,k)
        lo, hi = limits[k] or (None,None)
        status = 'INCONCLUSIVE'
        if lo is not None:
            good,bad = (lo>=target,hi<target) if k=='recall' else (hi<=target,lo>target)
            status = 'CERTIFIED' if good else 'REJECTED' if bad else 'INCONCLUSIVE'
        results[k] = dict(lower=None if lo is None else str(lo),
                          upper=None if hi is None else str(hi),limit=str(target),status=status)
    results['central'] = dict(lower='0',upper='1',limit='1',status='CERTIFIED',
                              training_ratio='9/4',assessment_ratio=str(1/(COUNT_BETA**2*GAP_BETA)),delta='0')
    results['local'] = dict(lower='0',upper=str(req.local),limit=str(req.local),
                            status='CERTIFIED',ratio=str(r),delta='0')
    return results
