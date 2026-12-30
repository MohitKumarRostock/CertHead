"""CertHead Phase 12.39. Pure privacy for a call instruction and a substitution flag.
One changed assigned signal. Two timing specifications are assessed separately.
Probabilities are exact. Apache-2.0. Prepared with AI assistance.
"""
from fractions import Fraction as F
from math import comb

def _call(block, bit, k):
    """Probabilities for call 1 with report one or zero.
    Among its four companions k assigned inputs are one. The other half integrates out.
    """
    positive = (3124,1996,1504,1216,1024)
    p = q = 0
    for a in range(k+1):
        for b in range(5-k):
            # a positive reports from assigned ones, b from assigned zeros
            weight = comb(k,a)*comb(4-k,b)*4**(a+4-k-b)
            j = a+b
            p += weight*positive[j]
            q += weight*(1024 if block and j==0 else positive[j]//4)
    return F((1+3*bit)*p,5**5*10240), F((4-3*bit)*q,5**5*10240)

def _check_schedule(schedule):
    if schedule not in ('expected','blocks'):
        raise ValueError('Unknown schedule')
    return schedule=='blocks'

def profile(schedule,low,high):
    """Sharp worst ratio for the pointwise timing interval alone.
    One interval applies to every assignment and position conditional on a positive
    selected report. No average delay cap enters this function.
    """
    block=_check_schedule(schedule)
    if any(type(x) not in (int,F) for x in (low,high)) or not 0<=low<=high<=1:
        raise ValueError('Exact bounds required with 0 <= low <= high <= 1')
    low,high = F(low),F(high)
    result=_ratios(block,lambda x,p:low,high,False)
    return dict(result,low=str(low),high=str(high))

def pooled_profile(schedule,miss,delay):
    """Sharp worst ratio under a single aggregate cap, with iid assigned signals.
    Delay is the maximum late fraction of call mass. To attain an extremal ratio,
    only one selected positive call event on one assignment needs any delay.
    Assignments of probability zero remain in the privacy comparison.
    """
    block=_check_schedule(schedule)
    if any(type(x) not in (int,F) or x<0 or x>1 for x in (miss,delay)):
        raise ValueError('Exact probabilities required')
    m,eta=F(miss),F(delay)
    n=10 if block else 5
    # The five-position rule has call mass 1/2 except after five negative reports.
    c=F(1,10) if block else (F(1,2)-F(243,2048)*((4-3*m)/5)**5)/5
    budget=n*c*eta
    probabilities=[m**k*(1-m)**(n-k) for k in range(n+1)]
    def mass(x,p):return probabilities[sum(x)]*p
    def floor(x,p):
        z=mass(x,p)
        return max(F(0),1-budget/z) if z else F(0)
    critical,assignment=min((mass(x,_call(block,x[0],sum(x[1:5]))[0])/(n*c),x)
                            for x in _assignments(block,True))
    result=_ratios(block,floor,F(1),True)
    if (eta>=critical)!=(result['factor']=='infinity'):
        raise ArithmeticError('Delay threshold differs from event comparison')
    return dict(result,miss=str(m),delay=str(eta),call_rate=str(c),
                late_cap_per_decision=str(budget),critical_delay=str(critical),
                critical_assignment=assignment)

def _assignments(block,pooled):
    # Orbit representatives under permutations of the four companions and
    # of the five other-half positions. With a uniform pointwise interval
    # even the number of positive signals in the other half is irrelevant.
    for bit in range(2):
        for k in range(5):
            for j in range(6 if block and pooled else 1):
                x=[bit]+[1]*k+[0]*(4-k)
                if block:x+=[1]*j+[0]*(5-j)
                yield x

def _ratios(block,floor,high,pooled):
    """A missing event category has value None. 'infinity' denotes a positive
    numerator over zero. Witnesses specify both adjacent conditional rates.
    """
    values = {}
    witnesses = {}
    def test(key,x,y,p,q,u=None,v=None):
        if not p:
            return
        r = p/q if q else None
        if key in values:
            prev = values[key]
            if prev is None or (r is not None and r<=prev):
                return
        values[key] = r
        event = 'skip' if key=='skip' else 'call_1_'+key
        witnesses[key] = dict(left=x,right=y,event=event,
            left_probability=str(p),right_probability=str(q),
            left_timely=None if u is None else str(u),right_timely=None if v is None else str(v))
    # Symmetry reduces the observed call to the first position in the first half.
    # Every possible relative location of the changed signal is retained.
    atoms = {(b,k):_call(block,b,k) for b in (0,1) for k in range(5)}
    for x in _assignments(block,pooled):
        k=sum(x[1:5])
        p,q=atoms[x[0],k]
        lx=floor(x,p)
        changes = [0]
        if k:changes.append(k)
        if k<4:changes.append(k+1)
        if block:
            j=sum(x[5:])
            if j:changes.append(5)
            if j<5:changes.append(5+j)
        for h in changes:
            y = x.copy()
            y[h] ^= 1
            a,b = atoms[y[0],sum(y[1:5])]
            ly=floor(y,a)
            test('substitution',x,y,p*high,a*ly,high,ly)
            test('retention',x,y,q+(1-lx)*p,b+(1-high)*a,lx,high)
    if not block:
        # Residual mass is one half, plus 243/2048 for all-negative reports.
        for k in range(5):
            x,y = [1]*k+[0]*(5-k),[1]*(k+1)+[0]*(4-k)
            u = F(1,2)+F(243*4**(5-k),2048*5**5)
            v = F(1,2)+F(243*4**(4-k),2048*5**5)
            test('skip',x,y,u,v)
            test('skip',y,x,v,u)
    category = max(values,key=lambda name:(values[name] is None,values[name]))
    def show(name):
        if name not in values:return None
        return 'infinity' if values[name] is None else str(values[name])
    return dict(factor=show(category),witness=witnesses[category],
                by_event={k:show(k) for k in ('substitution','retention','skip')})
