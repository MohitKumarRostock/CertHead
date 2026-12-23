"""Tight fixed-margin comparisons for one high-score device action.

The signed counts are observed. The true class totals must come from an
independent public source. No class totals are obtained from the protected data.
"""
from fractions import Fraction as F
from itertools import combinations
from .conditional_tail import calibrate_column


class Column:
    def __init__(self,obs,total,mask,cal,index):
        self.n=total
        self.obs=tuple(obs)
        self.mask=mask
        self.all=(1<<len(obs))-1
        lo,hi=cal['coordinates']
        self.items=[(max(0,o-hi),max(0,min(total,o)),min(total,o-lo)) for o in obs]
        self.budget=cal['negative_mass']-sum(max(0,-o) for o in obs)
        self.ranks={}
        if any(l>h for l,mid,h in self.items) or self.budget<0:
            raise ValueError('Empty conditional region')
        # The profile uses the calibration's symmetric band about the mean.
        # A positive lower error may constrain x strictly below the observation.
        self.items=[(l,max(l,min(h,m)),h) for l,m,h in self.items]
        self.budget-=sum(max(0,l-max(o,0)) for o,(l,_,_) in zip(obs,self.items))
        e=sum(o for i,o in enumerate(obs) if (mask>>i)&1)
        low,high=cal['groups'][index]
        a,b,c=self.rank(mask)
        d,f,g=self.rank(mask^self.all)
        self.fills=[]
        start=max(a,total-g,0 if high is None else e-high)
        stop=min(c,total-d,total if low is None else e-low)
        for flagged in range(start,stop+1):
            cost1=max(0,flagged-b)
            cost0=max(0,total-flagged-f)
            left=self.budget-cost1-cost0
            if left>=0:
                self.fills.append((flagged,cost1,cost0,left))
        if not self.fills:
            raise ValueError('Empty conditional region')
        self.flag=(self.fills[0][0],self.fills[-1][0])

    def rank(self,mask):
        if mask not in self.ranks:
            self.ranks[mask]=tuple(sum(row[j] for i,row in enumerate(self.items) if mask>>i&1)
                                    for j in range(3))
        return self.ranks[mask]

    def profile(self,other):
        """Possible comparator counts for each feasible count flagged by anchor.

        In each of the two anchor groups, moving one more record to the
        comparator consumes at most one additional unit of negative mass.
        Split each group at the comparator and merge the two unit-cost tails.
        """
        x=self.mask
        y=x^self.all
        a,b,c=self.rank(x&other)
        d,e,f=self.rank(x&~other)
        h,i,j=self.rank(y&other)
        l,m,o=self.rank(y&~other)
        for z,u,v,spare in self.fills:
            w=self.n-z
            high1=min(c,z-d)
            high0=min(j,w-l)
            low1=max(a,z-f)
            low0=max(h,w-o)
            top=min(high1+high0,min(high1,b+u)+min(high0,i+v)+spare)
            bottom=max(low1+low0,max(low1,z-e-u)+max(low0,w-m-v)-spare)
            if bottom>top:
                raise ArithmeticError('Invalid profile')
            yield z,bottom,top


def calibrate(assessment,positives,masks):
    a=assessment
    n=a['n']
    obs=a['pairs']
    k=len(obs)
    if (type(n) is not int or type(positives) is not int or not 0<positives<n or
        not 2<=k<=8 or not masks or any(type(m) is not int or not 0<m<(1<<k)-1 for m in masks)
        or len(set(masks))!=len(masks) or any(len(row)!=2 or any(type(v) is not int for v in row) for row in obs)):
        raise ValueError('Need nonempty fixed public classes, proper masks, and signed integer counts')
    sizes=[m.bit_count() for m in masks]
    return [calibrate_column(k,sum(c[y] for c in obs)-total,sizes,y)
            for y,total in enumerate((n-positives,positives))]


def _loss(ticks,label):
    return tuple((x-10*label)**2 for x in ticks)


def _bounds(unit,x,y):
    return [str(F(x,unit)),str(F(y,unit))]


def measure(assessment,positives,ticks,mask,calibrations,index):
    """Optimize upper and lower endpoints of paired Brier differences."""
    n=assessment['n']
    size=100*n
    k=len(assessment['pairs'])
    if (len(ticks)!=2 or any(type(t) is not int for t in ticks) or not 0<=ticks[0]<ticks[1]<=10):
        raise ValueError('Two distinct scores on tenths grid required')
    cols=[Column(data,total,mask,calibrations[y],index)
          for y,(data,total) in enumerate(zip(zip(*assessment['pairs']),(n-positives,positives)))]
    base=g1=g2=0
    slopes=[]
    for y,c in enumerate(cols):
        l,h=_loss(ticks,y)
        base+=l*c.n
        slopes.append(h-l)
        g1+=min((h-l)*x for x in c.flag)
        g2+=max((h-l)*x for x in c.flag)
    lower=upper=-size
    witness=None
    count=0
    books=list(combinations(range(11),2))
    for alt in range(1<<k):
        profiles=[tuple(c.profile(alt)) for c in cols]
        cache=[{},{}]
        for low,high in (books+[(x,x) for x in range(11)] if alt==0 else books):
            count+=1
            vmin=vmax=base
            for y,col in enumerate(cols):
                l,h=_loss((low,high),y)
                s=l-h
                if s not in cache[y]:
                    a=slopes[y]
                    # The other head's count can be optimized separately per label.
                    xs=[(a*t+s*q,a*t+s*r) for t,q,r in profiles[y]]
                    cache[y][s]=(min(v[0 if s>=0 else 1] for v in xs),
                                 max(v[1 if s>=0 else 0] for v in xs))
                small,large=cache[y][s]
                vmin+=small-l*col.n
                vmax+=large-l*col.n
            lower=max(lower,vmin)
            if vmax>upper:
                upper=vmax
                witness=dict(mask=alt,ticks=[low,high] if low!=high else [low])
    if not 0<=lower<=upper<=size:
        raise ArithmeticError('Invalid excess')
    return dict(risk=_bounds(size,base+g1,base+g2),excess=_bounds(size,lower,upper),
                recall=_bounds(positives,*cols[1].flag),false_alarm=_bounds(n-positives,*cols[0].flag),
                true_positives=list(cols[1].flag),false_positives=list(cols[0].flag),
                heads=count,witness=witness)
