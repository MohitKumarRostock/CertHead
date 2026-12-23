"""Diagnostic postprocessing of already verified private receiver bounds."""
from fractions import Fraction as F


def routing_diagnostics(result, *, expected_id):
    """Recover intervals for aggregate routing rates using the one-bit channel law."""
    if not isinstance(expected_id,str) or not expected_id:
        raise ValueError('Supply the independently retained release ID')
    rep = result.verify(expected_id)
    certs = rep['certificates']
    r = F(certs['local']['ratio'])
    flip = 1/(1+r)
    if r==1:
        return dict(invertible=False,reason='Channel is independent of the assigned bit')
    def invert(x):
        return (F(x)-flip)/(1-2*flip)
    answer = dict(invertible=True,release_id=expected_id,flip=str(flip),
                  scope='Aggregate bit assignments before randomized response on the same cohort')
    for name in ('recall','false_alarm'):
        c = certs[name]
        answer[name] = dict(required=str(invert(c['limit'])),
                            comparison='>=' if name=='recall' else '<=',
                            lower=None if c['lower'] is None else str(invert(c['lower'])),
                            upper=None if c['upper'] is None else str(invert(c['upper'])))
    return answer
