"""Exact, fixed-set Brier envelopes on a common noisy, signed contingency table."""
from fractions import Fraction as F
from itertools import product
from functools import lru_cache

from .optimizer import books, optimize


@lru_cache(maxsize=256)
def _shapes(width, cap):
    """Leaf widths of every pruning of a given complete, ordered tree."""
    rows=[(width,)]
    if width>1 and cap>1:
        children=_shapes(width//2,cap-1)
        rows.extend(a+b for a in children for b in children if len(a)+len(b)<=cap)
    return tuple(rows)


def count_descriptions(f):
    sizes={}
    for shape in _shapes(len(f['groups']),f['cap']):
        sizes[len(shape)]=sizes.get(len(shape),0)+1
    return sum(sum(n*len(ticks)**s for s,n in sizes.items())
               for ticks in books(f['grid'],f['outputs'],f['catalog']))


def _costs(ticks, q, ratio):
    """Integer numerator of E[(y-g(Z))^2] at y=0,1. One denominator per book."""
    b=ratio.denominator
    r=ratio.numerator-b
    z=[t*t for t in ticks]
    o=[(q-t)**2 for t in ticks]
    x,y=b*sum(z),b*sum(o)
    return [(x+r*u,y+r*v) for u,v in zip(z,o)],q*q*(b*len(ticks)+r)


def _assignment(groups, segments):
    actions=[None]*sum(map(len,groups))
    for start,end,index in segments:
        for group in groups[start:end]:
            for leaf in group:
                actions[leaf]=index
    return actions


def coefficients(f,model):
    rows,den=_costs(model['ticks'],f['grid'],F(f['ratio']))
    return tuple(v for i in _assignment(f['groups'],model['segments']) for v in rows[i]),den


def train_all(families,training):
    """No assessment input. Tie order is public and deterministic."""
    fitted={}
    for f in families:
        pairs=[tuple(sum(training['pairs'][j][k] for j in group) for k in (0,1))
               for group in f['groups']]
        head=optimize(pairs,f['cap'],f['grid'],f['outputs'],F(f['ratio']),catalog=f['catalog'])
        score=F(head.pop('objective'))/training['n']
        fitted[f['id']]=dict(model=head,train=str(score))
    def rank(f):
        rec=fitted[f['id']]
        return (F(rec['train']),F(f['ratio']),len(rec['model']['segments']),f['id'])
    return min(families,key=rank),fitted


class CountSet:
    """Box intersected with the public fixed sum. Extremes are attained at integer counts."""
    def __init__(self,assessment,width):
        n=self.n=assessment['n']
        noisy=[x for pair in assessment['pairs'] for x in pair]
        lo=[max(0,x-width) for x in noisy]
        hi=[min(n,x+width) for x in noisy]
        self.feasible=all(a<=b for a,b in zip(lo,hi)) and sum(lo)<=n<=sum(hi)
        if not self.feasible:
            # Outside the confidence event. Give deterministic ranges, never certify.
            lo,hi=[0]*len(noisy),[n]*len(noisy)
        self.lo=lo
        self.room=[b-a for a,b in zip(lo,hi)]
        self.remaining=n-sum(lo)

    def extrema(self,c):
        if len(c)!=len(self.lo):
            raise ValueError('Coefficient dimension mismatch')
        start=sum(a*b for a,b in zip(self.lo,c))
        order=sorted(range(len(c)),key=c.__getitem__)
        def fill(indices):
            total,more=start,self.remaining
            for j in indices:
                add=min(more,self.room[j])
                total+=add*c[j]
                more-=add
                if not more:
                    break
            return total
        return fill(order),fill(reversed(order))

    def interval(self,c,d):
        return tuple(F(x,d*self.n) for x in self.extrema(c))

    def floor(self):
        # ab/(a+b) is the minimum squared loss in a cell even without LDP.
        # It increases in both counts. Minima of individual counts suffice.
        return sum((F(a*b,a+b) for a,b in zip(self.lo[::2],self.lo[1::2]) if a+b),F(0))/self.n


def _patterns(f,k):
    for widths in _shapes(len(f['groups']),f['cap']):
        for action in product(range(k),repeat=len(widths)):
            start=0
            segments=[]
            for w,i in zip(widths,action):
                segments.append([start,start+w,i])
                start+=w
            yield _assignment(f['groups'],segments),segments


def _better(value,den,old,minimize):
    if old is None:
        return True
    a,b=value*old[1],old[0]*den
    return a<b if minimize else a>b


def envelope(families,fitted,winner,box):
    """Enumerate all descriptions. Compare each to the same training-locked anchor."""
    anchor,ad=coefficients(winner,fitted[winner['id']]['model'])
    risk=box.interval(anchor,ad)
    candidates=[]
    paired=[None,None]
    witnesses=[None,None]
    total=0
    for f in families:
        saved=fitted[f['id']]
        ratio=F(f['ratio'])
        count=0
        best=[None,None]
        patterns={}
        for ticks in books(f['grid'],f['outputs'],f['catalog']):
            k=len(ticks)
            if k not in patterns:
                patterns[k]=tuple(_patterns(f,k))
            costs,d=_costs(ticks,f['grid'],ratio)
            for assign,segments in patterns[k]:
                v=tuple(x for i in assign for x in costs[i])
                values=box.extrema(v)
                gaps=box.extrema(tuple(x*d-y*ad for x,y in zip(anchor,v)))
                for side in (0,1):
                    if _better(values[side],d,best[side],True):
                        best[side]=(values[side],d)
                    if _better(gaps[side],ad*d,paired[side],False):
                        paired[side]=(gaps[side],ad*d)
                        witnesses[side]=dict(id=f['id'],ticks=list(ticks),segments=segments)
                count+=1
        total+=count
        candidates.append(dict(**f,**saved,descriptions=count,
             risk=list(map(str,box.interval(*coefficients(f,saved['model'])))),
             family=[str(F(a,b*box.n)) for a,b in best]))
    family=[min(F(row['family'][side]) for row in candidates) for side in (0,1)]
    gaps=[F(a,b*box.n) for a,b in paired]
    return dict(candidates=candidates,winner=winner['id'],risk=list(map(str,risk)),
                family=list(map(str,family)),excess=list(map(str,gaps)),witnesses=witnesses,
                description_count=total,floor=str(box.floor()),feasible=box.feasible)
