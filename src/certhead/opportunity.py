"""Postprocessing diagnostics for simultaneously verified fixed-cohort evidence."""
from fractions import Fraction as F
from .lifecycle import _interval


def family_risk_bounds(certificates):
    """Conservative risk interval for the best family member. Does not grant a pass.

    Inputs must be the risk and excess bounds from one authenticated batch
    on a joint coverage event. The optimizer need not satisfy rate constraints.
    """
    risk = _interval(certificates['risk'])
    gap = _interval(certificates['excess'])
    limit = F(certificates['risk']['limit'])
    if not 0<=limit<=1:
        raise ValueError('Invalid risk limit')
    if not risk or not gap:
        return dict(lower=None,upper=None,status='UNRESOLVED')
    lo = max(F(0),risk[0]-gap[1])
    hi = risk[1]-gap[0]
    if lo>hi:
        raise ValueError('Contradictory risk and excess bounds')
    status = ('TARGET_EXCLUDED' if lo>limit else
              'ATTAINABLE_FOR_RISK_ONLY' if hi<=limit else 'UNRESOLVED')
    return dict(lower=str(lo),upper=str(hi),status=status)
