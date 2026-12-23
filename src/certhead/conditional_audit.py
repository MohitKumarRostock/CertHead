"""Independent network-flow audit of a locked, deterministic device head.

Checks the extrema conditional on supplied calibrations. The caller verifies
the noise law, public class totals, group allocation and evidence provenance.
Only the indexing convention and declared grid are shared with the main fit.
"""
from fractions import Fraction as F
from itertools import combinations


def _require(ok):
    if not ok:
        raise ValueError('Invalid data or empty conditional region')


class _Flow:
    """One class of a signed noisy histogram, with the anchor group constrained.

    Start each cell at its smallest possible true count. Additional units up
    to the observed count are free. Subsequent units draw on the common
    negative-noise allowance. This is a single-commodity flow from one source
    via the free/paid and unflagged/flagged layers to a sink. Parallel arcs
    carry the costs of individual cells. A paid unit can always be exchanged
    for an unused free unit of that same cell, so the projection is exact.
    """
    def __init__(self, observed, total, flags, cal, index):
        _require(type(total) is int and total>0 and all(type(x) is int for x in observed))
        _require(type(cal['noise_total']) is int and sum(observed)-total==cal['noise_total'])
        low,high=cal['coordinates']
        budget=cal['negative_mass']
        _require(all(type(x) is int for x in (low,high,budget)) and low<=high and budget>=0)
        _require(type(index) is int and 0<=index<len(cal['groups']))
        lb,ub=cal['groups'][index]
        _require(all(x is None or type(x) is int for x in (lb,ub)))
        z=sum(x*f for x,f in zip(observed,flags))
        minimum=0 if ub is None else max(0,z-ub)
        maximum=total if lb is None else min(total,z-lb)
        _require(minimum<=maximum)
        self.floor=[]
        self.free=[]
        self.paid=[]
        base=[0,0]
        for i,(x,f) in enumerate(zip(observed,flags)):
            a=max(0,x-high)
            b=x-low
            _require(a<=b)
            self.floor.append(a)
            base[f]+=a
            budget-=max(0,a-x)
            pivot=min(b,max(a,x))
            if pivot>a:
                self.free.append((i,f,pivot-a))
            if b>pivot:
                self.paid.append((i,f,b-pivot))
        self.budget=budget
        self.units=total-sum(base)
        self.required=(max(0,total-maximum-base[0]),max(0,minimum-base[1]))
        _require(budget>=0 and self.units>=sum(self.required))
        # At unit price for the budget and zero rewards, this quantity is
        # the remaining budget after sending the cheapest feasible flow.
        _require(self._dual([0]*len(observed),1)>=0)

    def _dual(self,values,price):
        """Inner maximum after pricing the single shared paid arc."""
        result=price*self.budget
        arcs=[(values[i],f,n) for i,f,n in self.free]
        arcs.extend((values[i]-price,f,n) for i,f,n in self.paid)
        need=list(self.required)
        left=self.units
        # Keep enough units for the other group's minimum. Everything else
        # can be assigned in descending marginal reward order.
        for score,f,count in sorted(arcs,reverse=True):
            use=min(count,left-need[1-f])
            result+=score*use
            need[f]=max(0,need[f]-use)
            left-=use
            if not left:
                break
        _require(not left and not any(need))
        return result

    def maximum(self,values):
        # Integer capacities imply an integral optimum for the flow LP.
        # By LP duality, minimizing the relaxation over nonnegative prices
        # recovers the primal optimum. The ordering of the arcs changes only
        # at pairwise reward differences. Beyond the last difference the
        # slope is nonnegative because feasibility has already been checked.
        prices={0}
        prices.update(abs(a-b) for a,b in combinations(set(values),2))
        base=sum(x*y for x,y in zip(values,self.floor))
        return base+min(self._dual(values,p) for p in prices)

    def bounds(self,values):
        return -self.maximum([-x for x in values]),self.maximum(values)


def _book(k):
    for t in range(11):
        yield (t,)*k
    for a,b in combinations(range(11),2):
        for code in range(1<<k):
            yield tuple(b if code>>i&1 else a for i in range(k))


def _ratios(bounds,n):
    return [str(F(x,n)) for x in bounds]


def audit_head(assessment,positives,ticks,mask,calibrations,group_index):
    """Recompute sharp class-wise bounds and the gap to the full tenths grid.

    A candidate comparison uses the *same* assignment across classes. Only
    the nuisance histogram splits into two separate maximizations. The given
    group index refers to this anchor's high-score leaves in both columns.
    """
    pairs=assessment['pairs']
    n=assessment['n']
    k=len(pairs)
    _require(2<=k<=8 and all(len(z)==2 for z in pairs))
    _require(type(n) is int and type(positives) is int and 0<positives<n)
    _require(type(mask) is int and 0<=mask<1<<k)
    _require(len(ticks)==2 and all(type(t) is int for t in ticks) and 0<=ticks[0]<ticks[1]<=10)
    _require(len(calibrations)==2)
    flags=tuple((mask>>i)&1 for i in range(k))
    totals=(n-positives,positives)
    flows=[_Flow([z[y] for z in pairs],totals[y],flags,calibrations[y],group_index)
           for y in (0,1)]
    anchor=[[(ticks[f]-10*y)**2 for f in flags] for y in (0,1)]
    losses=[flow.bounds(c) for flow,c in zip(flows,anchor)]
    risk=[sum(pair[i] for pair in losses) for i in (0,1)]
    worst=0
    for candidate in _book(k):
        loss=0
        for y in (0,1):
            gap=[v-(w-10*y)**2 for v,w in zip(anchor[y],candidate)]
            loss+=flows[y].maximum(gap)
        worst=max(worst,loss)
    return dict(risk=_ratios(risk,100*n),excess_upper=str(F(worst,100*n)),
                recall=_ratios(flows[1].bounds(flags),totals[1]),
                false_alarm=_ratios(flows[0].bounds(flags),totals[0]))
