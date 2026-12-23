"""Exact joint confidence region. Only signed DP counts and public sizes enter."""
from fractions import Fraction as F
from itertools import chain


def _take(items,limit):
    for cost,size in items:
        if limit<=0:
            break
        if size:
            yield cost,min(size,limit)
            limit-=size


def _split(items,q):
    """Cost of the first q units and the unconsumed marginal cost list."""
    total,tail=0,[]
    for v,size in items:
        take=min(size,q)
        q-=take
        total+=take*v
        if size>take:
            tail.append((v,size-take))
    if q:
        raise ArithmeticError('Insufficient counting capacity')
    return total,tail


class _Label:
    """One observed column with budgets for positive and negative errors."""
    def __init__(self,obs,n,t,b):
        self.mid=[min(n,max(0,c)) for c in obs]
        self.down=[a-max(0,c-t) for a,c in zip(self.mid,obs)]
        self.up=[min(n,c+t)-a for a,c in zip(self.mid,obs)]
        self.minus=min(sum(self.down),b-sum(max(0,x-n) for x in obs))
        self.plus=min(sum(self.up),b-sum(max(0,-x) for x in obs))
        self.lo=sum(self.mid)-self.minus
        self.hi=sum(self.mid)+self.plus
        self.ok=min(self.down+self.up+[self.minus,self.plus])>=0

    def curve(self,c):
        # Begin at the minimum class size, removing expensive units first.
        # Merge undoing removals with the least costly new units.
        drops=list(_take(sorted(zip(c,self.down),reverse=True),self.minus))
        adds=_take(sorted(zip(c,self.up)),self.plus)
        value=sum(v*w for v,w in zip(c,self.mid))-sum(v*w for v,w in drops)
        return value,sorted(chain(drops,adds))


class JointSet:
    """Interleaved (y=0,y=1) by cell. Integral optimizers, including class totals."""
    def __init__(self,assessment,calibration):
        n=self.n=assessment['n']
        t,b,d=(calibration[k] for k in ('radius','mass','contrast'))
        obs=list(zip(*assessment['pairs']))
        if len(obs)!=2 or n<1 or any(type(v) is not int or v<0 for v in (t,b,d)):
            raise ValueError('Invalid calibration or assessment')
        self.cells=len(obs[0])
        a,h=self.labels=tuple(_Label(row,n,t,b) for row in obs)
        mid=n+sum(obs[1])-sum(obs[0])
        pmin=max(0,h.lo,n-a.hi,(mid-d+1)//2)
        pmax=min(n,h.hi,n-a.lo,(mid+d)//2)
        self.feasible=a.ok and h.ok and pmin<=pmax
        self.bounds=((n-pmax,n-pmin),(pmin,pmax)) if self.feasible else None

    def _min(self,c):
        total=0
        tail=[]
        for j,(col,(lo,hi)) in enumerate(zip(self.labels,self.bounds)):
            base,items=col.curve(c[j::2])
            fixed,rest=_split(items,lo-col.lo)
            total+=base+fixed
            tail.extend(_take(rest,hi-lo))
        more=self.n-self.bounds[0][0]-self.bounds[1][0]
        return total+_split(sorted(tail),more)[0]

    def extrema(self,c):
        c=tuple(c)
        if len(c)!=2*self.cells or not self.feasible:
            raise ValueError('Invalid linear objective or empty confidence region')
        return self._min(c),-self._min(tuple(-v for v in c))

    def interval(self,c,d=1):
        return tuple(F(v,d*self.n) for v in self.extrema(c))

    def conditional(self,probabilities,label):
        """A linear fractional mean is monotone on each segment of the cost curve."""
        p=tuple(map(F,probabilities))
        if label not in (0,1) or len(p)!=self.cells or not self.feasible:
            raise ValueError('Invalid conditional objective or empty confidence region')
        lo,hi=self.bounds[label]
        if not lo:
            return None
        col=self.labels[label]
        def lowest(c):
            v,items=col.curve(c)
            diff,rest=_split(items,lo-col.lo)
            v+=diff
            w=lo
            best=v/w
            for price,size in _take(rest,hi-lo):
                v+=price*size
                w+=size
                best=min(best,v/w)
            return best
        return lowest(p),-lowest(tuple(-x for x in p))
