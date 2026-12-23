"""Independent arithmetic for one CertHead 1.6 fixed-cohort regression release.

This module imports no CertHead code. Authenticate artifacts against a trusted
external release ID first. Replay cannot attest collection, roles or randomness.
"""
from fractions import Fraction as F
from itertools import combinations, product
from json import dumps
from math import factorial

_Q, _GRID = 16000, 20
_UNIT = _Q ** 2
_DEN = 419 * _GRID ** 2
_TARGET = dict(risk=F(1,10), excess=F(1,100), central=F(1), local=F(2),
               recall=F(7,10), false_alarm=F(1,5))


def _require(test, field):
    if not test:
        raise ValueError('Independent regression audit disagrees on ' + field)


def _same(x, y, field):
    # Exact JSON equality, including distinctions between booleans and numbers.
    _require(dumps(x, sort_keys=True, allow_nan=False) ==
             dumps(y, sort_keys=True, allow_nan=False), field)


def _profile(c):
    leaves = c['leaves']
    _require(type(leaves) is int and leaves in (2, 4), 'leaf count')
    _same([c['grid'], c['Q'], c['ratio']], [_GRID, _Q, '369/50'], 'grids and channel')
    scale, critical, threshold, base = (F(c[k]) for k in
                                         ('scale', 'critical', 'threshold', 'baseline'))
    _require(0 < critical <= scale and 0 < threshold <= scale and 0 <= base <= 1,
             'target specification')
    for field in ('n_train', 'n_test'):
        _require(type(c[field]) is int and c[field] > 0, field)
    # Finite Taylor sums give rational witnesses and avoid binary64 comparisons.
    _require(F(369,50) < sum(F(2**j, factorial(j)) for j in range(8)),
             'local privacy')
    _require(400 < sum(F(6**j, factorial(j)) for j in range(14)), 'tail allocation')
    coverage = 1 - F(4*leaves + 1, 400)
    _require(coverage >= F(19,20), 'joint coverage')
    _same(c['requirements'], {k:str(x) for k,x in _TARGET.items()}, 'fixed policy')
    _same(c['calibration'], dict(radius=18*_UNIT, coordinates=4*leaves+1,
                                 coverage=str(coverage),train_sensitivity=2*_UNIT,
                                 test_sensitivity=3*_UNIT), 'joint calibration')
    return leaves, threshold/scale, base, coverage


def _read(obj, n, leaves, *, test):
    _same(sorted(obj), ['T','n','pairs'], 'release keys')
    _same(obj['n'], n, 'role size')
    _require((type(obj['T']) is int if test else obj['T'] is None),
             'one shared assessment moment')
    rows = obj['pairs']
    _require(type(rows) is list and len(rows)==leaves and
             all(type(r) is list and len(r)==4 and all(type(v) is int for v in r)
                 for r in rows), 'stratified moment table')
    return tuple(v for r in rows for v in r)


def _weight(a, b):
    """Reduced loss at endpoint labels 0 and 1 in units of 1/_DEN."""
    # At target 1 subtract its shared squared target from both conditional losses.
    return (369*a*a + 50*b*b, 369*(_GRID-a)**2 + 50*(_GRID-b)**2 - _DEN)


def _catalog(leaves):
    """Enumerate every description directly, including constant decoders."""
    levels = range(_GRID+1)
    for a in levels:
        yield (a, a, 0, _weight(a,a)*(2*leaves))
    for a,b in combinations(levels, 2):
        off, on = _weight(a,b)*2, _weight(b,a)*2
        for bits in product((0,1), repeat=leaves):
            mask = sum(1<<i for i,v in enumerate(bits) if v)
            yield (a,b,mask,tuple(x for bit in bits for x in (on if bit else off)))


def _train(catalog, raw, cut):
    counts = tuple(max(0,x) for x in raw)
    mass = sum(counts)
    positive = sum(v for j,v in enumerate(counts) if j%4 >= 2)
    negative = mass-positive
    losses = [sum(w*v for w,v in zip(weights, counts)) for _,_,_,weights in catalog]
    best = min(losses)
    # Twice the common loss denominator makes all three objective terms integral.
    twice = 2*_DEN
    def ranking():
        for (a,b,mask,weights),loss in zip(catalog,losses):
            if not a < cut*_GRID <= b:
                continue
            tp = fp = 0
            for j,v in enumerate(counts):
                if (mask >> (j//4)) & 1:
                    if j%4 >= 2:
                        tp += v
                    else:
                        fp += v
            recall = (369*tp + 50*(positive-tp))*(twice//419)
            alarms = (369*fp + 50*(negative-fp))*(twice//419)
            margin = min(recall - 72*(twice//100)*positive,
                         18*(twice//100)*negative - alarms,
                         (_DEN//100)*mass - loss + best)
            yield (-margin,loss,-tp,fp,a,b,mask), weights
    choices = list(ranking())
    (minus,loss,_,_,a,b,mask), weights = min(choices)
    return dict(ticks=[a,b], mask=mask, reduced=str(F(loss,_DEN*_UNIT)),
                best=str(F(best,_DEN*_UNIT)), slack=str(F(-minus,twice*_UNIT)),
                candidate_size=len(choices), comparator_size=len(catalog)), weights


def _support(weights, box, total):
    """Dual support function on a box with one equality. No primal sorting."""
    def upper(price):
        return price*total + sum((v-price)*(hi if v>price else lo)
                                 for v,(lo,hi) in zip(weights,box))
    return min(upper(price) for price in set(weights))


def _span(weights, box, total):
    return (-_support(tuple(-v for v in weights),box,total),
            _support(weights,box,total))


def _rates(box, mask, event):
    # Project each stratum to an enclosing rectangle, dropping the global total.
    cells = [[0,0],[0,0]]
    for j,(lo,hi) in enumerate(box):
        if (j%4)//2 == event:
            pair = cells[(mask >> (j//4)) & 1]
            pair[0] += lo
            pair[1] += hi
    if cells[0][0] + cells[1][0] == 0:
        return None
    corners = [F(50*x + 369*y,419*(x+y))
               for x,y in product(*cells)]
    return min(corners),max(corners)


def _bounded(lo, hi, floor=0):
    return max(F(floor), min(F(1),lo)), max(F(floor), min(F(1),hi))


def _limits(catalog, locked, mask, baseline, raw, moment, n):
    total, radius = n*_UNIT, 18*_UNIT
    bounds = tuple((max(0,v-radius),min(total,v+radius)) for v in raw+(moment,))
    box, (tlo,thi) = bounds[:-1],bounds[-1]
    if (any(a>b for a,b in bounds) or sum(x[0] for x in box)>total or
            sum(x[1] for x in box)<total):
        return dict.fromkeys(('risk','recall','false_alarm','excess','gain','baseline'))
    single = 1-(1-F(1,2*_Q))**2
    difference = F(1,_Q)
    den = _DEN*total

    def risk(w):
        l,h = _span(w,box,total)
        return _bounded((l+_DEN*tlo)/den - single, (h+_DEN*thi)/den + single)

    # Use rational weights even if the public mean does not lie on the grid.
    constant = (_DEN*baseline**2,_DEN*((1-baseline)**2-1))*(len(box)//2)
    baseline_diff = tuple(a-b for a,b in zip(constant,locked))
    g0,g1 = _span(baseline_diff,box,total)
    gap_lo = gap_hi = 0  # the locked description is itself a competitor
    for _,_,_,other in catalog:
        costs = tuple(a-b for a,b in zip(locked,other))
        low,high = _span(costs,box,total)
        gap_lo = max(gap_lo,low)
        gap_hi = max(gap_hi,high)
    return dict(risk=risk(tuple(map(F,locked))), baseline=risk(constant),
                gain=_bounded(g0/den-difference,g1/den+difference,-1),
                excess=_bounded(F(gap_lo,den)-difference,F(gap_hi,den)+difference),
                recall=_rates(box,mask,1), false_alarm=_rates(box,mask,0))


def _interval(pair):
    return dict(lower=None,upper=None) if pair is None else dict(lower=str(pair[0]),upper=str(pair[1]))


def _decide(key, pair):
    target = _TARGET[key]
    if pair is None:
        return 'INCONCLUSIVE'
    meets = {v>=target if key=='recall' else v<=target for v in pair}
    if len(meets)!=1:
        return 'INCONCLUSIVE'
    return 'CERTIFIED' if True in meets else 'REJECTED'


def check(contract,training,model,assessment,report):
    """Reconstruct and cross-check the six decisions from already released data."""
    leaves,cut,baseline,coverage = _profile(contract)
    tr = _read(training,contract['n_train'],leaves,test=False)
    te = _read(assessment,contract['n_test'],leaves,test=True)
    family = tuple(_catalog(leaves))
    winner,weights = _train(family,tr,cut)
    _same(model,winner,'selected model')
    limits = _limits(family,weights,winner['mask'],baseline,te,assessment['T'],contract['n_test'])
    limits.update(central=(F(0),F(1)),local=(F(0),F(2)))
    certs = report['certificates']
    _same(sorted(certs),sorted(_TARGET),'six requirements')
    passed = 0
    for k,threshold in _TARGET.items():
        status = _decide(k,limits[k])
        passed += int(status=='CERTIFIED')
        want = dict(_interval(limits[k]),limit=str(threshold),status=status)
        if k in ('central','local'):
            want['delta']='0'
        if k=='local':
            want['ratio']='369/50'
        _require(set(want)<=set(certs[k]), 'missing '+k+' fields')
        _same({field:certs[k][field] for field in want},want,k)
    for k in ('baseline','gain'):
        _same(report[k],_interval(limits[k]),k)
    for k,v in dict(coverage=str(coverage),passed=passed,all_six=passed==6,deployable=False).items():
        _same(report[k],v,k)
    return dict(checked=True,passed=passed,coverage=str(coverage),enumerated=len(family),
                training_sensitivity=2*_UNIT,assessment_sensitivity=3*_UNIT,
                replay_privacy_spend=0,deployable=False)
