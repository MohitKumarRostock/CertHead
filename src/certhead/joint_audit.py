"""Independent arithmetic checks and simultaneous one-sided performance bounds.

Only the released scalar and public contract are used. Verify the trusted
study, source, model, encoder and release IDs separately before calling.
This module does not import the training or private validation code.
"""
from fractions import Fraction as F


def _release_parameters(record):
    if type(record) is not dict:
        raise ValueError('Expected a joint release dictionary')
    n, observed = record.get('n'), record.get('noisy_margin')
    if type(n) is not int or n < 2 or type(observed) is not int:
        raise ValueError('Expected public cohort size and signed integer release')

    # For Z with mass (1-q)/(1+q) times q**abs(z), the positive tail past c is
    # q**(c+1)/(1+q). Find the smallest nonnegative c meeting 95% coverage.
    q = F(3, 8)
    radius, miss = 0, q / (1 + q)
    while miss > F(1, 20):
        radius += 1
        miss *= q
    # The benchmark head is in its comparator family, so excess is >= 0.
    lower = min(observed - radius, n // 200)
    decision = 'CERTIFIED' if lower >= 0 else 'INCONCLUSIVE'
    checks = dict(central='CERTIFIED', local='CERTIFIED', risk=decision,
                  excess=decision, recall=decision, false_alarm=decision)
    expected = dict(policy=dict(risk='1/10', excess='1/100', recall='7/10',
                                false_alarm='1/5', central='1', local='2'),
                    beta=str(q), sensitivity=1, radius=radius, lower_margin=lower,
                    requested_confidence='19/20', coverage=str(1-miss),
                    assessment_epsilon='log(8/3)', central_cap='1',
                    local_epsilon='log(369/50)', delta=0, checks=checks,
                    decision=decision, deployable=False)
    for key, value in expected.items():
        if type(record.get(key)) is not type(value) or record[key] != value:
            raise ValueError('Inconsistent joint release field ' + key)
    return n, lower


def _rate_limits(n, lower):
    # The two presence slacks and TP <= P, FP >= 0 constrain both class sizes.
    p_min = max(lower + 1, (10*lower + 2)//3)
    n_min = max(lower + 1, 5*lower)
    p_max, n_max = n - n_min, n - p_min
    if p_min > p_max:
        raise ValueError('Impossible lower margin under the class constraints')

    # The ceiling/floor correction repeats modulo 10/5. Within a residue
    # class, the weakest bound is attained at the largest denominator.
    recall = min(F((7*p + 9)//10 + lower, p)
                 for p in range(max(p_min, p_max - 9), p_max + 1))
    false_alarm = max(F(t//5 - lower, t)
                      for t in range(max(n_min, n_max - 4), n_max + 1))
    return recall, false_alarm


def joint_bounds(record):
    """Check the fixed-policy arithmetic and return exact simultaneous bounds.

    The input is the original prospective release, already verified against the
    trusted study pins. A negative lower margin returns uninformative bounds for
    all four metrics. In that case even class presence may be unestablished.
    """
    n, lower = _release_parameters(record)
    if lower < 0:
        return {key: ['0', '1'] for key in ('risk', 'excess', 'recall', 'false_alarm')}
    slack = F(lower, n)
    recall, false_alarm = _rate_limits(n, lower)
    return dict(risk=['0', str(F(1, 10) - slack)],
                excess=['0', str(F(1, 100) - 2*slack)],
                recall=[str(recall), '1'],
                false_alarm=['0', str(false_alarm)])
