"""Postprocessing of an internal supplier flag for one declared observer only.
The calculation chooses no operating rule and releases no flag. Apache-2.0.
"""
from fractions import Fraction as F
from functools import lru_cache
from .recipient import _assignments,_call,profile

@lru_cache(maxsize=128)
def lines(schedule,m,timing,c):
    block=schedule=='blocks'
    n=10 if block else 5
    atoms={(i,j):_call(block,i,j) for i in (0,1) for j in range(5)}
    def state(x):
        p,b=atoms[x[0],sum(x[1:5])]
        if len(timing)==2:low,high=timing
        else:
            mass=m**sum(x)*(1-m)**(n-sum(x))*p
            low=max(F(),1-n*c*timing[0]/mass) if mass else F()
            high=F(1)
        # Half of the total and signed slope for the probability of audit bit one.
        return (p+b)/2, p*low-(p+b)/2, p*high-(p+b)/2
    rows=[]
    for rep in _assignments(block,len(timing)==1):
        x=tuple(rep)
        a,lo,hi=state(x)
        right=set()
        for j in range(n):
            y=x[:j]+(1-x[j],)+x[j+1:]
            b,sl,sh=state(y)
            if (b,sl,sh) in right:continue
            right.add((b,sl,sh))
            rows.append((a,b,hi,sl,x,y,'call_1_audit_1'))
            rows.append((a,b,-lo,-sh,x,y,'call_1_audit_0'))
    if not block:
        for k in range(5):
            x=(1,)*k+(0,)*(5-k)
            y=(1,)*(k+1)+(0,)*(4-k)
            a=F(1,2)+F(243*4**(5-k),2048*5**5)
            b=F(1,2)+F(243*4**(4-k),2048*5**5)
            rows.extend([(a,b,F(),F(),x,y,'skip'),(b,a,F(),F(),y,x,'skip')])
    return rows

def compute(p,c):
    f=p['fidelity']
    B=p['ceiling']
    t=2*f-1
    best=F()
    limit=F(1)
    witness=None
    possible=True
    for a,b,i,j,x,y,atom in lines(p['schedule'],p['m'],p['timing'],c):
        slack=B*b-a
        slope=i-B*j
        if slack<0:possible=False
        elif slope>0:limit=min(limit,slack/slope)
        left,right=a+i*t,b+j*t
        if left and best is not None and (not right or left>best*right):
            best=left/right if right else None
            witness=dict(left=x,right=y,event=atom,left_probability=str(left),right_probability=str(right))
    maximum=(1+limit)/2 if possible else None
    if (best is not None and best<=B)!=(maximum is not None and f<=maximum):
        raise ArithmeticError("Inconsistent audit boundary")
    return dict(factor='infinity' if best is None else str(best),witness=witness,
                maximum_fidelity=None if maximum is None else str(maximum),
                fidelity=str(f),mechanism='Symmetric binary randomized response on the substitution flag only')
