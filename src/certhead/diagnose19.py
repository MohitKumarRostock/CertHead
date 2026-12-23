"""Postprocess verified, jointly covered reports on a fixed monitored head."""
from fractions import Fraction as F

_SCORES = ('risk', 'excess', 'recall', 'false_alarm')
_OPERATING = ('workload', 'cost', 'saving')
_CHECKS = _SCORES + ('central', 'local', 'improvement', 'cost_saving', 'capacity')


def _interval(metric):
    a, b = metric['lower'], metric['upper']
    if a is None and b is None:
        return None
    if a is None or b is None or F(a) > F(b):
        raise ValueError('Invalid metric interval')
    return F(a), F(b)


def _difference(a, b):
    x, y = _interval(a), _interval(b)
    return None if x is None or y is None else (x[0]-y[1], x[1]-y[0])


def _bounds(pair):
    if pair is None:
        return dict(lower=None, upper=None)
    return dict(lower=str(pair[0]), upper=str(pair[1]))


def compare(reference, current, *, same_costs=True):
    """Current minus reference. Supply the same model and comparable cohorts."""
    if type(same_costs) is not bool:
        raise ValueError('Confirm whether cost weights match')
    changes = {}
    for name in _SCORES + _OPERATING:
        section = 'certificates' if name in _SCORES else 'operating'
        pair = None
        if same_costs or name not in ('cost', 'saving'):
            pair = _difference(current[section][name], reference[section][name])
        status = 'UNAVAILABLE'
        if pair is not None:
            lo, hi = pair
            if name not in ('recall', 'saving'):
                lo, hi = -hi, -lo
            status = 'IMPROVED' if lo > 0 else 'DETERIORATED' if hi < 0 else 'UNRESOLVED'
        changes[name] = dict(_bounds(pair), status=status)
    return changes


def diagnose(report, *, alternatives=()):
    """Identify binding requirements. The caller verifies other nine-pass IDs."""
    cert = report['certificates']
    if set(cert) != set(_CHECKS) or any(
            item['status'] not in ('CERTIFIED', 'INCONCLUSIVE', 'REJECTED')
            for item in cert.values()):
        raise ValueError('Expected nine evaluated certificates')
    ids = list(alternatives)
    if any(type(i) is not int or i < 0 for i in ids) or len(set(ids)) != len(ids):
        raise ValueError('Expected distinct nonnegative candidate indices')
    rejected = [k for k in _CHECKS if cert[k]['status'] == 'REJECTED']
    unresolved = [k for k in _CHECKS if cert[k]['status'] == 'INCONCLUSIVE']
    family = _difference(cert['risk'], cert['excess'])
    if family is not None:
        a, b = max(F(0), family[0]), min(F(1), family[1])
        family = (a, b) if a <= b else None
    blocked = family is not None and family[0] > F(cert['risk']['limit'])
    issues = set(rejected + unresolved)
    operational = {'cost_saving', 'capacity'}
    if not issues:
        summary = 'ALL_CERTIFIED'
    elif issues & {'central', 'local'}:
        summary = 'PRIVACY_CHECK'
    elif blocked:
        summary = 'FAMILY_RISK_UNATTAINABLE'
    elif not rejected:
        summary = 'INSUFFICIENT_EVIDENCE'
    elif issues == {'capacity'}:
        summary = 'CAPACITY_ONLY'
    elif issues <= operational:
        summary = 'OPERATING_REQUIREMENTS'
    elif issues & operational:
        summary = 'MIXED_REQUIREMENTS'
    else:
        summary = 'PREDICTION_REQUIREMENTS'
    return dict(summary=summary, rejected=rejected, unresolved=unresolved,
                family_risk=_bounds(family), family_risk_unattainable=blocked,
                alternatives=sorted(ids))
