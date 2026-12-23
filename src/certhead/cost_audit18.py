"""Independent arithmetic replay for the CertHead 1.8 candidate decision.

Inputs are public design values and previously released aggregates. This module
shares only the earlier independent numerical checker. See COST_AUDIT18.md for
the derivation and the limits of what can be inferred from a transcript.
"""
from fractions import Fraction as F
from itertools import combinations, product

from . import upgrade_audit as old


_S = 419 * 16000**2
_RADIUS = 21 * _S
_METRICS = ('fn', 'fp', 'workload', 'cost', 'incumbent', 'saving')


def _require(ok, label):
    if not ok:
        raise ValueError('Independent cost audit disagrees on ' + label)


def _expect(value, expected, label):
    """Check required fields with strict scalar types. Allow extra metadata."""
    _require(type(value) is type(expected), label)
    if isinstance(expected, dict):
        _require(expected.keys() <= value.keys(), label)
        for key, item in expected.items():
            _expect(value[key], item, label + '.' + key)
    elif isinstance(expected, list):
        _require(len(value) == len(expected), label)
        for i, item in enumerate(expected):
            _expect(value[i], item, f'{label}[{i}]')
    else:
        _require(value == expected, label)


def _candidates(public, training):
    """Evaluate squared distances at the four endpoints for each possible tick."""
    costs = []
    for reference, private in zip(public['pairs'], training['pairs']):
        mixed = [a * training['n'] + max(0, b) * public['n']
                 for a, b in zip(reference, private)]
        costs.append([sum(n * (y - tick)**2 for n, y in zip(mixed, (0, 10, 10, 20)))
                      for tick in range(21)])
    for k in (2, 3):
        books = [t for t in combinations(range(21), k) if t[-2] < 10 <= t[-1]]
        for route in product(range(k), repeat=len(costs)):
            if len(set(route)) != k:
                continue
            # For each possible output symbol j, integrate over all leaves
            # that can generate j. The normalizer is constant for fixed k.
            score = [[sum((369 if i == j else 50) * loss[tick]
                          for i, loss in zip(route, costs)) for tick in range(21)]
                     for j in range(k)]
            _, ticks = min((sum(row[t] for row, t in zip(score, book)), book)
                           for book in books)
            yield dict(k=k, ticks=list(ticks), assignment=list(route))


def _range(weights, bounds, total):
    """Linear extrema on a bounded box with fixed sum via scalar duality."""
    lows, highs = [], []
    for price in set(weights):
        lo = hi = price * total
        for w, (a, b) in zip(weights, bounds):
            x, y = (w - price) * a, (w - price) * b
            lo += min(x, y)
            hi += max(x, y)
        lows.append(lo)
        highs.append(hi)
    return max(lows), min(highs)


def _operating(obs, model, ticks, policy):
    """Reconstruct six intervals over one common assessment region."""
    total = obs['n'] * _S
    coords = [v for row in obs['pairs'] for v in row]
    lows = [max(0, v - _RADIUS) for v in coords]
    highs = [min(total, v + _RADIUS) for v in coords]
    if (not -_RADIUS <= obs['C'] <= total // 4 + _RADIUS
            or any(a > b for a, b in zip(lows, highs))
            or not sum(lows) <= total <= sum(highs)):
        return dict.fromkeys(_METRICS)
    bounds = [(sum(lows[j:j+2]), sum(highs[j:j+2])) for j in range(0, len(coords), 2)]
    miss, alarm, fee = (policy[key] for key in ('miss', 'false_alarm', 'review'))
    cap = max(miss, alarm + fee)
    # The affine offset for a binary incumbent uses its actual reviewed
    # ticks. With no split at tick 10 its decision is deterministic.
    p0 = F(sum(t >= 10 for t in ticks), 2)
    shift = width = F(0)
    if p0 == F(1, 2):
        for j, factor in zip(obs['J'], (alarm + fee, fee - miss)):
            w = F(4 * 319, 419) * factor
            shift += w * j
            width += abs(w) * _RADIUS

    weights = {key: [] for key in _METRICS}
    for symbol in model['assignment']:
        k = model['k']
        p = F(369 if symbol == k - 1 else 50, 319 + 50 * k)
        for event in (0, 1):
            fn = (1 - p) * event
            fp = p * (1 - event)
            cost = miss * fn + alarm * fp + fee * p
            base = (miss * (1 - p0) if event else alarm * p0) + fee * p0
            for key, value in zip(_METRICS, (fn, fp, p, cost, base, base - cost)):
                weights[key].append(value)
    result = {}
    for key, vector in weights.items():
        lo, hi = _range(vector, bounds, total)
        if key in ('incumbent', 'saving'):
            lo += shift - width
            hi += shift + width
        lower = -cap if key == 'saving' else F(0)
        upper = F(1) if key in ('fn', 'fp', 'workload') else cap
        result[key] = tuple(max(lower, min(upper, F(v, total))) for v in (lo, hi))
    return result


def _decision(pair, limit, saving=False):
    if pair is None:
        return 'INCONCLUSIVE'
    lo, hi = pair
    if saving:
        return 'CERTIFIED' if lo > limit else 'REJECTED' if hi <= limit else 'INCONCLUSIVE'
    return 'CERTIFIED' if hi <= limit else 'REJECTED' if lo > limit else 'INCONCLUSIVE'


def _report(obs, model, ticks, policy, gamma, coverage):
    coeffs = tuple(old._channel(tuple(model['ticks'])))
    anchor = tuple(coeffs[x] for x in model['assignment'])
    intervals = old._limits(obs, gamma, (model, anchor))
    intervals.update(central=(F(0), F(1)), local=(F(0), F(2)))
    ops = _operating(obs, model, ticks, policy)
    rules = dict(old._LIMITS, improvement=gamma, cost_saving=F(0), capacity=policy['capacity'])
    certs = {}
    for name, limit in rules.items():
        if name in ('cost_saving', 'capacity'):
            pair = ops['saving' if name == 'cost_saving' else 'workload']
            status = _decision(pair, limit, name == 'cost_saving')
        else:
            pair = intervals[name]
            status = old._verdict(name, pair, limit, intervals)
        certs[name] = dict(old._interval(pair), limit=str(limit), status=status)
    certs['central']['delta'] = '0'
    certs['local'].update(delta='0', ratio='369/50')
    passed = sum(item['status'] == 'CERTIFIED' for item in certs.values())
    rejected = any(item['status'] == 'REJECTED' for item in certs.values())
    action = 'SHADOW_REVIEW' if passed == 9 else 'RETAIN' if rejected else 'INCONCLUSIVE'
    return dict(certificates=certs, coverage=str(coverage), passed=passed, all_nine=passed == 9,
                action=action,
                baseline=old._interval(intervals['baseline']), gain=old._interval(intervals['gain']),
                margin=old._interval(intervals['margin']), deployable=False,
                operating={k: old._interval(pair) for k, pair in ops.items()})


def _choose(reports):
    eligible = [i for i, r in enumerate(reports) if r['all_nine']]
    winner = None
    if eligible:
        def key(i):
            r = reports[i]
            return (F(r['operating']['cost']['upper']), F(r['certificates']['risk']['upper']), i)
        winner = min(eligible, key=key)
        action = 'SHADOW_REVIEW'
    elif all(any(x['status'] == 'REJECTED' for x in r['certificates'].values())
             for r in reports):
        action = 'RETAIN'
    else:
        action = 'INCONCLUSIVE'
    return dict(index=winner, eligible=eligible, action=action)


def check(c, public, training, obs, models, reports, choice):
    """Verify the complete fitted list, every report and the selected index."""
    try:
        return _check(c, public, training, obs, models, reports, choice)
    except (KeyError, TypeError, ZeroDivisionError) as exc:
        raise ValueError('Invalid cost audit transcript') from exc


def _check(c, public, training, obs, models, reports, choice):
    profile = {key: c[key] for key in ('leaves', 'grid', 'Q', 'ratio', 'gamma', 'incumbent',
                                       'n_train', 'n_screen', 'n_test')}
    leaves, gamma, _ = old._profile(profile)
    coverage = 1 - F(8 * leaves + 6, 1000)
    _require(coverage >= F(19, 20), 'coverage')
    policy = {key: F(c['policy'][key]) for key in ('miss', 'false_alarm', 'review', 'capacity')}
    _expect(c['policy'], {key: str(x) for key, x in policy.items()}, 'policy')
    _require(min(policy.values()) >= 0 and policy['capacity'] <= 1 and
             sum(policy.values()) > policy['capacity'], 'policy range')
    if 'calibration' in c:
        _expect(c['calibration'], dict(screen_coordinates=4*leaves+2,
                train_coordinates=4*leaves, test_coordinates=4*leaves+4,
                radius=_RADIUS, coverage=str(coverage), family_size=old._count(leaves),
                screen_sensitivity=3*_S, train_sensitivity=2*_S, test_sensitivity=3*_S),
                'calibration')
    rules = {name: str(x) for name, x in dict(old._LIMITS, improvement=gamma).items()}
    if 'requirements' in c:
        _expect(c['requirements'], rules, 'requirements')

    _require(type(public['n']) is int and public['n'] > 0, 'public size')
    old._read(dict(n_train=public['n'], leaves=leaves), 'train', public)
    counts = [x for row in public['pairs'] for x in row]
    _require(min(counts) >= 0 and sum(counts) == public['n'] * _S, 'public mass')
    old._read(c, 'train', training)
    old._read(c, 'test', {key: obs[key] for key in ('n', 'pairs', 'I', 'C')})
    _require(type(obs['J']) is list and len(obs['J']) == 2 and
             all(type(j) is int for j in obs['J']), 'signed review sums')
    fitted = list(_candidates(public, training))
    _expect(models, fitted, 'candidates')
    expected = [_report(obs, model, c['incumbent']['ticks'], policy, gamma, coverage)
                for model in fitted]
    _expect(reports, expected, 'reports')
    for i, (actual, predicted) in enumerate(zip(reports, expected)):
        if 'all_seven' in actual:
            seven = all(predicted['certificates'][k]['status'] == 'CERTIFIED' for k in rules)
            _expect(actual['all_seven'], seven, f'reports[{i}].all_seven')
    _expect(choice, _choose(expected), 'choice')
    return dict(checked=True, candidates=len(fitted), replay_privacy_spend=0)
