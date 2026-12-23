"""Prospective fixed-set planning for one locked binary device action.

Only public parameters enter the planner. No ledger charge, record access, or
release. The two rates apply to the true action inside the trusted device.
See RECALL_PLAN.md for scope, noise calibration and fresh-cohort assumptions.
"""
from fractions import Fraction as F
from functools import lru_cache
from math import ceil
from .contract import _decimal
from .privacy import fixed


def _groups(groups):
    if type(groups) is int:
        groups=(groups,groups)
    if (not isinstance(groups,(tuple,list)) or len(groups)!=2 or
            any(type(g) is not int or g<1 for g in groups) or sum(groups)>8):
        raise ValueError('Supply positive numbers of flagged and unflagged cells, up to eight in total')
    return tuple(groups)


@lru_cache(maxsize=32)
def _law(weights, limit):
    """Integer lower truncation for W = sum w_i Geom(1/3) on nonnegative integers."""
    # At stage j, c[t] is the probability of t multiplied by 3**(j+t).
    c=[1]+[0]*limit
    for w in weights:
        f=2*3**(w-1)
        for t in range(w,limit+1):
            c[t]+=f*c[t-w]
    # Convert to a common denominator. No renormalization at the cutoff.
    scale=1
    for t in range(limit,-1,-1):
        c[t]*=scale
        scale*=3
    d=3**(len(weights)+limit)
    cumulative=[]
    running=0
    for v in c:
        running+=v
        cumulative.append(running)
    return tuple(c),tuple(cumulative),d


def _tail(weights,k,limit):
    """Bound P(W-W' >= k), including all omitted mass on the upper side."""
    if k<0:
        raise ValueError('Tail threshold must be nonnegative')
    c,s,d=_law(weights,limit)
    lo=sum(a*b for a,b in zip(c[k:],s))
    # If W <= limit, W' <= W-k in this event, hence the only possible
    # omitted contribution is from W > limit.
    return lo,lo+d*(d-s[-1]),d*d


@lru_cache(maxsize=128)
def _critical(weights,alpha):
    """Smallest positive integer k with upper-tail probability at most alpha."""
    for limit in (256,512,1024,2048):
        low,high=0,limit+1
        while high-low>1:
            k=(low+high)//2
            _,hi,d=_tail(weights,k,limit)
            if hi*alpha.denominator <= d*alpha.numerator:
                high=k
            else:
                low=k
        if high>limit:
            continue
        prev,_,d=_tail(weights,high-1,limit)
        if prev*alpha.denominator>d*alpha.numerator:
            _,hi,d=_tail(weights,high,limit)
            return high,F(hi,d)
    raise ArithmeticError('Unable to separate both sides of the critical value exactly')


def _level(value,key):
    return _decimal(value,key,F(1,2),F('0.999999'))


def _metrics(groups):
    a,b=groups
    # Each geometric difference is symmetric, so only absolute weights matter.
    return (('recall',(3,)*a+(7,)*b,'3 TP - 7 FN'),
            ('false_alarm',(4,)*a+(1,)*b,'TN - 4 FP'))


def _row(rate,margin,positive):
    p=_decimal(rate,'assumed fixed-set rate',0,1)
    gap=10*p-7 if positive else 1-5*p
    return dict(rate=str(rate),n=ceil(F(margin)/gap) if gap>0 else None)


def plan_recall(groups=4,confidence='0.95',power='0.90',*,
                recalls=('0.75','0.80','0.85','0.90'),
                false_alarms=('0.02','0.05','0.10')):
    """Sufficient counts for the two rates only. Actual class totals stay private.

    groups=4 sums four noisy cells per confusion entry. A (flagged,unflagged)
    pair handles other locked deterministic masks. groups=1 plans a direct
    four-entry release. Confidence and power are simultaneous over both rates.
    """
    g=_groups(groups)
    confidence,power=_level(confidence,'confidence'),_level(power,'power')
    result=dict(scope='prospective_fixed_set_two_rates_only',groups=list(g),
                epsilon='1',beta='2/3',confidence=str(confidence),power=str(power),
                recall_target='7/10',false_alarm_limit='1/5')
    cover=success=F(1)
    for name,weights,contrast in _metrics(g):
        k,a=_critical(weights,(1-confidence)/2)
        j,b=_critical(weights,(1-power)/2)
        result[name]=dict(contrast=contrast,critical=k,power_critical=j,margin=k+j-1,
                          error_upper=fixed(a,True,10),miss_upper=fixed(b,True,10))
        cover-=a
        success-=b
    result['coverage_lower']=fixed(cover,False,10)
    result['power_lower']=fixed(success,False,10)
    result['positive']=[_row(p,result['recall']['margin'],True) for p in recalls]
    result['negative']=[_row(p,result['false_alarm']['margin'],False) for p in false_alarms]
    return result


def assess_rates(tp,fn,fp,tn,groups=4,confidence='0.95'):
    """Predeclared checks on four signed noisy sums for one fresh locked action.

    Inputs must come from a valid independent geometric release at epsilon 1.
    This mathematical check alone cannot establish provenance or authorize use.
    """
    if any(type(n) is not int for n in (tp,fn,fp,tn)):
        raise ValueError('Use signed integer sums of the original noisy counts')
    g=_groups(groups)
    confidence=_level(confidence,'confidence')
    result=dict(groups=list(g),confidence=str(confidence),scope='locked_device_rates_only')
    for (name,weights,contrast),value in zip(_metrics(g),(3*tp-7*fn,tn-4*fp)):
        k,_=_critical(weights,(1-confidence)/2)
        result[name]=dict(contrast=contrast,value=value,critical=k,
                          check='CERTIFIED' if value>=k else 'INCONCLUSIVE')
    return result


if __name__=='__main__':
    import argparse
    import json
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--confidence',default='0.95')
    cli.add_argument('--power',default='0.90')
    cli.add_argument('--groups',type=int,nargs=2,metavar=('FLAGGED','UNFLAGGED'),default=(4,4))
    opts=cli.parse_args()
    print(json.dumps(plan_recall(opts.groups,opts.confidence,opts.power),indent=2))
