"""Distinguish a configured binary-channel failure from a privacy impossibility."""
from fractions import Fraction as F
from .bounds import log_bracket
from .operating_search import _req, EXAMPLE, preflight as _legacy


def preflight(requirements=EXAMPLE):
    """Evaluate necessary conditions. Possible never means a trained model passes."""
    p=_req(requirements)
    plan=_legacy(p)
    # A positive recall floor and a nontrivial false-alarm limit require
    # r >= max(recall/fpr, (1-fpr)/(1-recall)). Ratios are exact when supplied.
    if plan['min_ratio'] is None:
        state='IMPOSSIBLE'
    else:
        required=F(plan['min_ratio'])
        if isinstance(p.local,str):
            state='POSSIBLE' if F(p.local[4:-1])>=required else 'IMPOSSIBLE'
        else:
            lo,hi=log_bracket(required)
            state='IMPOSSIBLE' if p.local<lo else 'POSSIBLE' if hi<=p.local else 'UNRESOLVED'
    reason=('POSSIBLE' if plan['compatible'] else
            'INCOMPATIBLE_PRIVACY' if state=='IMPOSSIBLE' else 'INCOMPATIBLE_CHANNEL')
    return dict(plan,reason=reason,requested_local=str(p.local),privacy_feasibility=state,
                min_false_alarm_scope='configured ratio only',performance_certified=False)
