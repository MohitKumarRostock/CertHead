"""Verified postprocessing for a fixed binary receiver and public assessment planning.

The diagnostics never modify a release, open a protected stream or issue a
certificate. See DIAGNOSIS15.md for assumptions and the count-box argument.
"""
from copy import deepcopy
from fractions import Fraction as F
from itertools import product
from math import ceil

from .adaptation import AutoResult, _calibration
from .industrial import _checked, _string
from .opportunity import family_risk_bounds
from .receiver import ReceiverResult
from .receiver_diagnostics import routing_diagnostics
from .receiver_math import BOOKS


def plan_assessment(*, studies=1, confidence='0.95', central='1', excess='0.01',
                    risk_margin='0.01', recall_margin='0.05',
                    false_alarm_margin='0.05', channel_ratio='369/50'):
    """Conditional sufficient sizes for a new schedule under fixed true margins.

    Margins are in units of loss or rate, not relative percentages.  The class
    sizes are assumptions for planning only. Never count labels to select rows.
    """
    try:
        conf, eps, cap, risk, recall, alarm, ratio = (
            F(str(x)) for x in (confidence, central, excess, risk_margin,
                                recall_margin, false_alarm_margin, channel_ratio))
    except (ValueError, ZeroDivisionError, OverflowError):
        raise ValueError('Use finite rational planning parameters') from None
    if not (0 < conf < 1 and conf.denominator <= 10**9 and
            F(1,10) <= eps <= 1 and eps.denominator <= 1000 and
            0 <= cap <= 1 and 1 <= ratio <= F(369,50) and
            all(0 < v <= 1 for v in (risk, recall, alarm))):
        raise ValueError('Check the privacy profile, channel, confidence and margins')
    cal = _calibration(studies, conf, eps)
    c, g = cal['counts_radius'], cal['gap_radius']
    attenuation = (ratio-1)/(ratio+1)

    def support(margin):
        return max(4*c+1, ceil(2*c*attenuation/margin))

    pos, neg = support(recall), support(alarm)
    risk_n = max(2, ceil(4*c/risk))
    zero_n = max(2, ceil(4*g/cap)) if cap else None
    half_n = max(2, ceil((4*g+2)/(cap/2))) if cap else None
    return dict(cal, central=str(eps), channel_ratio=str(ratio), excess=str(cap),
                risk_margin=str(risk), recall_margin=str(recall),
                false_alarm_margin=str(alarm), risk_sufficient_n=risk_n,
                recall_sufficient_positives=pos, false_alarm_sufficient_negatives=neg,
                zero_gap_sufficient_n=zero_n, half_cap_gap_sufficient_n=half_n,
                scope='Fresh fixed cohorts with assumed true margins and class support',
                performance_certified=False)


def _vertices(centres, radius, n):
    """Vertices of the four count intervals intersected with their known sum."""
    box = [(max(0, x-radius), min(n, x+radius)) for x in centres]
    if any(lo > hi for lo, hi in box):
        return ()
    points = set()
    for i,(lo,hi) in enumerate(box):
        for other in product(*(box[:i]+box[i+1:])):
            free = n - sum(other)
            if lo <= free <= hi:
                points.add(other[:i]+(free,)+other[i:])
    return tuple(sorted(points))


def _mass(counts, ratio):
    """Integer weights by received bit (rows) and label (columns)."""
    tn, fp, fn, tp = counts
    a, b = ratio.numerator, ratio.denominator
    return ((a*tn+b*fp, a*fn+b*tp), (b*tn+a*fp, b*fn+a*tp))


def _decoder(centres, radius, n, ratio, cap, locked_ticks, locked_risk):
    """Search only score changes on the same bit. Do not optimize the assignment."""
    masses = [_mass(v, ratio) for v in _vertices(centres, radius, n)]
    if not masses or locked_risk['lower'] is None:
        return dict(evaluated=0, status='UNAVAILABLE', best_ticks=None,
                    best_lower=None, best_upper=None, continuous_witness_risk=None,
                    continuous_obstruction=None, continuous_lower=None,
                    counterfactual_only=True)
    scale = n*(ratio.numerator+ratio.denominator)
    # Each fixed pair has affine risk in the four counts. All vertices are integral.
    def interval(ticks):
        losses = [sum(neg*t*t+pos*(10-t)**2
                      for (neg,pos),t in zip(weights,ticks)) for weights in masses]
        return F(min(losses),100*scale), F(max(losses),100*scale)

    _checked(list(map(str, interval(locked_ticks))),
             [locked_risk['lower'], locked_risk['upper']], 'locked risk extrema')
    choices = {ticks:interval(ticks) for ticks in BOOKS}
    best = min(choices, key=lambda ticks: (choices[ticks][1],ticks))
    lo, hi = choices[best]
    possible = sum(lower <= cap for lower,_ in choices.values())
    status = ('RISK_BOUND_WITHIN_LIMIT' if hi <= cap else
              'NO_UNIFORM_PASS' if possible else 'TARGET_EXCLUDED')
    # Vertex Bayes risks give lower bounds on the best fixed decoder's
    # worst-case loss, even if its scores could take arbitrary real values.
    floors = [sum(F(neg*pos,neg+pos) for neg,pos in weights)/scale for weights in masses]
    return dict(evaluated=len(choices), status=status, best_ticks=list(best),
                best_lower=str(lo), best_upper=str(hi), pairs_not_excluded=possible,
                continuous_lower=str(min(floors)), continuous_witness_risk=str(max(floors)),
                continuous_obstruction=max(floors)>cap, counterfactual_only=True)


def _decision(rejected, inconclusive, family_status, decoder_status):
    if rejected:
        if family_status == 'TARGET_EXCLUDED':
            return 'REJECTED', 'REFINE_PARTITION_OR_FEATURES'
        if ('recall' in rejected or 'false_alarm' in rejected or
            ('risk' in rejected and decoder_status in ('TARGET_EXCLUDED','NO_UNIFORM_PASS'))):
            return 'REJECTED', 'REFINE_ROUTING'
        return 'REJECTED', 'REVIEW_HEAD'
    if inconclusive:
        return 'INCONCLUSIVE', 'COLLECT_FRESH_EVIDENCE'
    return 'ALL_SIX', 'SHADOW_REVIEW'


def diagnose(result, *, expected_id):
    """Recompute diagnostics from a pinned AutoResult or ReceiverResult only."""
    pin = _string(expected_id)
    if type(result) not in (AutoResult, ReceiverResult):
        raise TypeError('Expected an AutoResult or ReceiverResult')
    verified = deepcopy(result)
    report = verified.verify(pin)
    receiver = verified.receiver if type(verified) is AutoResult else verified
    certs = report['certificates']
    contract = receiver.contract
    calibration = contract['calibration']
    rejected = sorted(k for k,v in certs.items() if v['status']=='REJECTED')
    inconclusive = sorted(k for k,v in certs.items() if v['status']=='INCONCLUSIVE')
    family = family_risk_bounds(certs)
    decoder = _decoder(receiver.assessment['signed_counts'], calibration['counts_radius'],
                       contract['n_test'], F(certs['local']['ratio']), F(certs['risk']['limit']),
                       receiver.model['ticks'], certs['risk'])
    status, action = _decision(rejected, inconclusive, family['status'], decoder['status'])
    planner = plan_assessment(confidence=calibration['confidence'], studies=1,
                              central=certs['central']['limit'], excess=certs['excess']['limit'],
                              channel_ratio=certs['local']['ratio'])
    return dict(format='certhead-diagnosis-1.5', release_id=pin, passed=report['passed'],
                status=status, action=action, rejected=rejected, inconclusive=inconclusive,
                best_family_risk=family, routing=routing_diagnostics(verified, expected_id=pin),
                decoder=decoder, planner=planner, training_slack=receiver.model['training_slack'],
                replay_privacy_spend=0, deployable=False)
