"""Independent, read-only replay of the numerical claims for one v1.9 period.

Only earlier independent verifiers supply helpers. No fitting, monitoring or
release engine code is imported. The caller authenticates the ordered history,
enforces its schedule and caps the number of assessments at five.
"""
from fractions import Fraction as F
from itertools import product
from math import factorial

from . import upgrade_audit as risk
from . import cost_audit18 as cost


_S = 419 * 16000**2
_RADIUS = 24 * _S
_COVERAGE = F(24, 25)
_expect = cost._expect


def _require(valid, name):
    if not valid:
        raise ValueError('Independent lifecycle audit disagrees on ' + name)


def _profile(c):
    L = c['leaves']
    _require(type(L) is int and L in (2, 3, 4), 'leaves')
    _expect(c, dict(grid=20, Q=16000, ratio='369/50', gamma='1/20'), 'profile')
    for role in ('n_screen', 'n_train', 'n_test'):
        _require(type(c[role]) is int and c[role] > 0, role)
    ticks = c['incumbent']['ticks']
    _require(type(ticks) is list and len(ticks) == 2
             and all(type(t) is int and 5 <= t <= 15 for t in ticks), 'incumbent ticks')

    # Strict lower bounds for the two exponentials using only rational arithmetic.
    _require(sum(F(2**j, factorial(j)) for j in range(8)) > F(369, 50), 'local privacy')
    exp8 = sum(F(8**j, factorial(j)) for j in range(20))
    _require(1 - (4*L + 2 + 5*(4*L + 4)) / exp8 >= _COVERAGE, 'joint coverage')
    _expect(c['calibration'], dict(screen_coordinates=4*L+2, train_coordinates=4*L,
            test_coordinates=4*L+4, radius=_RADIUS, coverage=str(_COVERAGE),
            family_size=risk._count(L), screen_sensitivity=3*_S,
            train_sensitivity=2*_S, test_sensitivity=3*_S), 'calibration')

    policy = {k: F(c['policy'][k]) for k in ('miss', 'false_alarm', 'review', 'capacity')}
    _expect(c['policy'], {k: str(v) for k, v in policy.items()}, 'policy')
    _require(min(policy.values()) >= 0 and policy['capacity'] <= 1 and
             sum(policy.values()) > policy['capacity'], 'policy range')
    if 'requirements' in c:
        limits = {k: str(x) for k, x in dict(risk._LIMITS, improvement=F(1, 20)).items()}
        _expect(c['requirements'], limits, 'requirements')
    return policy


def _region(obs):
    total = obs['n'] * _S
    box = tuple(tuple((max(0, z - _RADIUS), min(total, z + _RADIUS)) for z in row)
                for row in obs['pairs'])
    coords = [pair for row in box for pair in row]
    c = max(0, obs['C'] - _RADIUS), min(total // 4, obs['C'] + _RADIUS)
    i = obs['I'] - _RADIUS, obs['I'] + _RADIUS
    if (any(lo > hi for lo, hi in coords + [c]) or
            not sum(a for a, b in coords) <= total <= sum(b for a, b in coords)):
        return None
    return box, c, i


def _limits(obs, model=None):
    region = _region(obs)
    if region is None:
        return dict.fromkeys(('risk', 'excess', 'gain', 'margin', 'baseline', 'recall',
                              'false_alarm', 'improvement'))
    box, c, i = region
    D, N = risk._D, obs['n'] * _S
    base = risk._clip([F(a+b, N) for a, b in zip(c, i)], risk._SINGLE, 0)
    out = dict(baseline=base)
    if model is None:
        reduction = risk._maximum(box, [(0,)*4]*len(box))
    else:
        channel = tuple(risk._channel(tuple(model['ticks'])))
        anchor = tuple(channel[j] for j in model['assignment'])
        loss = risk._span(anchor, box)
        out['risk'] = risk._clip([F(D*a+b, D*N) for a, b in zip(c, loss)], risk._SINGLE, 0)
        reduction = -loss[1], -loss[0]
        excess = risk._maximum(box, anchor)
        out['excess'] = risk._clip([F(x, D*N) for x in excess], risk._DIFF, 0)
        for event, name in enumerate(('false_alarm', 'recall')):
            out[name] = risk._rates(box, model['assignment'], model['k'], event)
    gain = risk._clip([F(D*a+b, D*N) for a, b in zip(i, reduction)], risk._DIFF, -1)
    # The margin is 19/20 of incumbent loss minus the candidate's loss.
    margin = risk._clip([F((19*a-b)*D+20*x, 20*D*N)
                         for a, b, x in zip(i, reversed(c), reduction)],
                        risk._DIFF + risk._SINGLE/20, -1)
    relative = None
    if base[0] > 0:
        ratios = [a/b for a, b in product(gain, base)]
        relative = min(ratios), min(F(1), max(ratios))
    out.update(gain=gain, margin=margin, improvement=relative)
    return out


def screen(c, s, gate):
    """Check the screen against the wider simultaneous uncertainty region."""
    _profile(c)
    risk._read(c, 'screen', s)
    values = _limits(s)
    family = risk._count(c['leaves'])
    _expect(gate, dict(action=risk._decision(values), family_size=family,
                       **{k: risk._interval(values[k]) for k in ('baseline', 'gain', 'margin')}),
            'opportunity')
    return dict(checked=True, enumerated=family, replay_privacy_spend=0, deployable=False)


def _bounds(obs):
    region = _region(obs)
    if region is None:
        return None
    return [(a[0] + b[0], a[1] + b[1])
            for row in region[0] for a, b in (row[:2], row[2:])]


def _probabilities(model, leaves):
    k, ticks, idx = model['k'], model['ticks'], model['assignment']
    _require(type(k) is int and k in (2, 3)
             and type(ticks) is list and len(ticks) == k
             and all(type(v) is int and 0 <= v <= 20 for v in ticks)
             and ticks == sorted(set(ticks)) and ticks[-2] < 10 <= ticks[-1]
             and type(idx) is list and len(idx) == leaves
             and all(type(v) is int for v in idx) and set(idx) == set(range(k)),
             'fitted model')
    return [F(369 if j == k-1 else 50, 319+50*k) for j in idx]


def _validate_obs(c, obs):
    _require(type(obs) is dict and set(obs) == {'n', 'pairs', 'I', 'C', 'J'}, 'period fields')
    risk._read(c, 'test', {key: obs[key] for key in ('n', 'pairs', 'I', 'C')})
    _require(type(obs['J']) is list and len(obs['J']) == 2 and
             all(type(j) is int for j in obs['J']), 'signed review sums')


def paired(c, obs, old_model, new_model):
    """Enclose old minus new expected operating cost on the same records."""
    policy = _profile(c)
    _validate_obs(c, obs)
    p, q = (_probabilities(m, c['leaves']) for m in (old_model, new_model))
    bounds = _bounds(obs)
    if bounds is None:
        return risk._interval(None)
    # The missed-event constant cancels. No incumbent adjustment is present.
    slopes = policy['false_alarm'] + policy['review'], policy['review'] - policy['miss']
    weights = [(a-b)*s for a, b in zip(p, q) for s in slopes]
    total = obs['n'] * _S
    return risk._interval(tuple(x / total for x in cost._range(weights, bounds, total)))


def _operating(obs, model, ticks, policy):
    total = obs['n'] * _S
    bounds = _bounds(obs)
    if bounds is None:
        return dict.fromkeys(cost._METRICS)
    miss, alarm, fee = (policy[key] for key in ('miss', 'false_alarm', 'review'))
    cap = max(miss, alarm + fee)
    p0 = F(sum(t >= 10 for t in ticks), 2)
    shift = width = F(0)
    if p0 == F(1, 2):
        for j, factor in zip(obs['J'], (alarm + fee, fee - miss)):
            w = F(4 * 319, 419) * factor
            shift += w * j
            width += abs(w) * _RADIUS
    weights = {key: [] for key in cost._METRICS}
    for p in _probabilities(model, len(obs['pairs'])):
        for event in (0, 1):
            fn = (1-p) * event
            fp = p * (1-event)
            loss = miss*fn + alarm*fp + fee*p
            base = (miss*(1-p0) if event else alarm*p0) + fee*p0
            for key, value in zip(cost._METRICS, (fn, fp, p, loss, base, base-loss)):
                weights[key].append(value)
    result = {}
    for key, vector in weights.items():
        lo, hi = cost._range(vector, bounds, total)
        if key in ('incumbent', 'saving'):
            lo += shift - width
            hi += shift + width
        lower = -cap if key == 'saving' else F(0)
        upper = F(1) if key in ('fn', 'fp', 'workload') else cap
        result[key] = tuple(max(lower, min(upper, F(v, total))) for v in (lo, hi))
    return result


def _report(obs, model, ticks, policy):
    values = _limits(obs, model)
    values.update(central=(F(0), F(1)), local=(F(0), F(2)))
    ops = _operating(obs, model, ticks, policy)
    certs = {}
    for name, limit in dict(risk._LIMITS, improvement=F(1, 20)).items():
        pair = values[name]
        status = risk._verdict(name, pair, limit, values)
        certs[name] = dict(risk._interval(pair), limit=str(limit), status=status)
    certs['central']['delta'] = '0'
    certs['local'].update(delta='0', ratio='369/50')
    seven = all(item['status'] == 'CERTIFIED' for item in certs.values())
    for key, metric, limit in [('cost_saving', 'saving', F(0)),
                               ('capacity', 'workload', policy['capacity'])]:
        pair = ops[metric]
        status = cost._decision(pair, limit, key == 'cost_saving')
        certs[key] = dict(risk._interval(pair), limit=str(limit), status=status)
    passed = sum(item['status'] == 'CERTIFIED' for item in certs.values())
    rejected = any(item['status'] == 'REJECTED' for item in certs.values())
    action = 'SHADOW_REVIEW' if passed == 9 else 'RETAIN' if rejected else 'INCONCLUSIVE'
    return dict(certificates=certs, coverage=str(_COVERAGE), passed=passed, all_nine=passed == 9,
                action=action, all_seven=seven, deployable=False,
                **{k: risk._interval(values[k]) for k in ('baseline', 'gain', 'margin')},
                operating={k: risk._interval(pair) for k, pair in ops.items()})


def check(c, public, training, obs, models, reports, choice):
    """Reconstruct the locked candidate list, nine claims and period ranking."""
    try:
        policy = _profile(c)
        _require(type(public['n']) is int and public['n'] > 0, 'public size')
        if 'n_reference' in c:
            _expect(public['n'], c['n_reference'], 'public sample size')
        risk._read(dict(n_train=public['n'], leaves=c['leaves']), 'train', public)
        counts = [x for row in public['pairs'] for x in row]
        _require(min(counts) >= 0 and sum(counts) == public['n'] * _S, 'public mass')
        risk._read(c, 'train', training)
        _validate_obs(c, obs)
        fitted = list(cost._candidates(public, training))
        _expect(models, fitted, 'candidates')
        expected = [_report(obs, model, c['incumbent']['ticks'], policy) for model in fitted]
        _expect(reports, expected, 'reports')
        for r in reports:
            _require(len(r['certificates']) == 9, 'nine certificates')
        _expect(choice, cost._choose(expected), 'choice')
    except (KeyError, TypeError, ZeroDivisionError) as exc:
        raise ValueError('Invalid independent lifecycle transcript') from exc
    return dict(checked=True, candidates=len(fitted), replay_privacy_spend=0)
