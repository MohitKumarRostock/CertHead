"""Condition a signed geometric release on independently public class totals.

Each arithmetic operation is rational. No simulated quantiles or tail truncation.
The calibration uses error totals, group sizes and the declared noise law alone.
"""
from math import comb
from functools import lru_cache
from fractions import Fraction as F
from .privacy import fixed

BETA=F(2,3)


@lru_cache(maxsize=8192)
def _prob(k,t):
    # Difference of two independent sums of k nonnegative geometric draws.
    # Sum the polynomial times the geometric sequence by finite differences.
    if k<1:
        return F(t==0)
    t=abs(t)
    seq=[comb(j+k-1,k-1)*comb(j+t+k-1,k-1) for j in range(2*k-1)]
    x=BETA**2
    factor=1/(1-x)
    val=F(0)
    while seq:
        val+=factor*seq[0]
        seq=[b-a for a,b in zip(seq,seq[1:])]
        factor*=x/(1-x)
    return (1-BETA)**(2*k)*BETA**t*val


def _part(total,k):
    return int(total==0) if k==0 else (comb(total-1,k-1) if total>=k else 0)


def _neg_mass(k,d,q):
    # Exactly q units of negative noise. Positive mass must equal q+d.
    if q<0 or q+d<0:
        return F(0)
    ways=sum(comb(k,i)*_part(q,i)*comb(q+d+k-i-1,k-i-1)
             for i in range(k) if i<=q)
    if q+d==0:
        ways+=_part(q,k)
    return ways*((1-BETA)/(1+BETA))**k*BETA**(2*q+d)


@lru_cache(maxsize=4096)
def _band(k,d,g,alpha):
    if g==0 or g==k:
        return (0,0,F(0)) if not g else (d,d,F(0))
    norm=_prob(k,d)
    # Expand around E[sum of g coordinates | total=d]=g*d/k.
    lo=(d*g)//k
    hi=lo-1
    p=F()
    while p<(1-alpha)*norm:
        x,y=lo-1,hi+1
        delta=min(abs(k*x-d*g),abs(k*y-d*g))
        if abs(k*x-d*g)==delta:
            p+=_prob(g,x)*_prob(k-g,d-x)
            lo=x
        if abs(k*y-d*g)==delta:
            p+=_prob(g,y)*_prob(k-g,d-y)
            hi=y
    return lo,hi,1-p/norm


def calibrate_column(k,d,sizes,label):
    """Allocate 1/40 to this class, equal shares for coordinates, mass, and groups."""
    if type(k) is not int or not 2<=k<=8 or type(d) is not int or abs(d)>500:
        raise ValueError('Unsupported release. No claim for this error total.')
    if not sizes or any(type(g) is not int or not 0<=g<=k for g in sizes):
        raise ValueError('Invalid size')
    share=F(1,40*(2+len(sizes)))
    lo,hi,risk=_band(k,d,1,share/k)
    failure=k*risk
    den=_prob(k,d)
    b=max(0,-d)-1
    covered=F(0)
    while covered<(1-share)*den:
        b+=1
        covered+=_neg_mass(k,d,b)
    failure+=1-covered/den
    groups=[]
    for g in sizes:
        if label not in (0,1):
            raise ValueError('Binary label expected')
        bound,risk=upper_cut(k,d if label else -d,g,share)
        groups.append([None,bound] if label else [-bound,None])
        failure+=risk
    if not 0<=failure<=F(1,40):
        raise ArithmeticError('Conditional tail computation failed')
    return dict(noise_total=d,coordinates=[lo,hi],negative_mass=b,groups=groups,
                failure_upper=fixed(failure,True,12))


@lru_cache(maxsize=8192)
def upper_tail(k,d,g,t):
    """Exact conditional probability of subgroup error strictly above t."""
    if not g or g==k:
        return F((d if g else 0)>t)
    if t<min(0,d):
        return 1-upper_tail(k,-d,g,-t-1)
    start=max(t+1,0,d)
    p=sum((_prob(g,v)*_prob(k-g,d-v) for v in range(t+1,start)),F())
    # Beyond both kinks the product is beta^(2j) times degree k-2.
    x=BETA*BETA
    values=[_prob(g,start+j)*_prob(k-g,d-start-j)/x**j for j in range(k-1)]
    weight=1/(1-x)
    while values:
        p+=weight*values[0]
        values=[b-a for a,b in zip(values,values[1:])]
        weight*=x/(1-x)
    return p/_prob(k,d)


def upper_cut(k,d,g,alpha):
    t=(g*d)//k
    while upper_tail(k,d,g,t)>alpha:
        t+=1
    while upper_tail(k,d,g,t-1)<=alpha:
        t-=1
    return t,upper_tail(k,d,g,t)
