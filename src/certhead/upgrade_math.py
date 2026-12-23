"""Exact score, family comparison and release arithmetic for adaptive regression."""
from fractions import Fraction as F
from itertools import combinations, product
from functools import lru_cache
from math import factorial

from .privacy import rounded, laplace_noise

Q = 16000
S = 419*Q**2
GRID = 20
D = GRID**2*419*469
RATIO = F(369,50)
GAMMA = F(1,20)
LIMITS = dict(risk='1/10',excess='1/100',central='1',local='2',recall='7/10',
              false_alarm='1/5',improvement='1/20')
H = F(1,Q)
SINGLE = H-H**2/4


def parameters(leaves):
    if type(leaves) is not int or leaves not in (2,3,4):
        raise ValueError('Only two, three or four public leaves are supported')
    if (sum(F(7**i,factorial(i)) for i in range(21))<=1000 or
        sum(F(2**i,factorial(i)) for i in range(10))<=RATIO):
        raise ArithmeticError('Exponential witnesses failed')
    p=4*leaves+2
    return dict(coordinates=p,coverage=str(1-F(2*p,1000)),radius=21*S,
                family_size=21+210*2**leaves+1330*3**leaves,
                screen_sensitivity=3*S,train_sensitivity=2*S,test_sensitivity=3*S)


def target(value,lower,upper):
    if type(value) is bool:
        raise ValueError('Expected a numeric target')
    lo,hi=F(lower),F(upper)
    y=(F(str(value))-lo)/(hi-lo)
    return max(F(0),min(F(1),y)),int(y>=F(1,2))


def accumulate(rows,leaves,inc_ticks,*,train):
    """A row supplies leaf, normalized target, event and incumbent index."""
    if len(inc_ticks)!=2 or any(type(t) is not int or not 5<=t<=15 for t in inc_ticks):
        raise ValueError('Incumbent ticks must be within the inner half')
    pairs=[[0]*4 for _ in range(leaves)]
    C=I=n=0
    v=[(t-10)*(Q//20) for t in inc_ticks]
    for leaf,y,b,idx in rows:
        if (type(leaf) is not int or not 0<=leaf<leaves or idx not in (0,1) or
            not 0<=y<=1 or b!=int(y>=F(1,2))):
            raise ValueError('Invalid routed contribution')
        j=rounded(Q*y)
        w=2*j-b*Q
        pairs[leaf][2*b]+=419*Q*(Q-w)
        pairs[leaf][2*b+1]+=419*Q*w
        if not train:
            z=j-Q//2
            C+=419*z*z
            I+=369*v[idx]*(v[idx]-2*z)+50*v[1-idx]*(v[1-idx]-2*z)
        n+=1
    return dict(n=n,pairs=pairs,C=None if train else C,I=None if train else I)


def release(rows,c,role):
    if role not in ('screen','train','test'):
        raise ValueError('Unknown role')
    tr=role=='train'
    data=accumulate(rows,c['leaves'],c['incumbent']['ticks'],train=tr)
    if data['n']!=c['n_'+role]:
        raise ValueError('Unexpected number of records')
    rate=F(1,(2 if tr else 3)*S)
    for row in data['pairs']:
        for i in range(4):
            row[i]+=laplace_noise(rate)
    if not tr:
        data['C']+=laplace_noise(rate)
        data['I']+=laplace_noise(rate)
    return data


def validate(data,c,role):
    if (set(data)!={'n','pairs','C','I'} or type(data['n']) is not int or
        data['n']!=c['n_'+role] or type(data['pairs']) is not list or
        len(data['pairs'])!=c['leaves'] or
        any(type(p) is not list or len(p)!=4 or any(type(x) is not int for x in p)
            for p in data['pairs']) or
        any((data[k] is not None if role=='train' else type(data[k]) is not int) for k in ('C','I'))):
        raise ValueError('Invalid moment table')


@lru_cache(maxsize=1600)
def weights(ticks):
    """D-scaled coefficients at z = -1/2, 0, 0, 1/2 for each assigned symbol."""
    k=len(ticks)
    t=[v-10 for v in ticks]
    out=[]
    for u in t:
        if k==1:
            nu,mu=u*u*419*469,u*419*469
        else:
            f=D//((319+50*k)*400)
            nu=(50*sum(v*v for v in t)+319*u*u)*f
            mu=(50*sum(t)+319*u)*f
        out.append((nu+20*mu,nu,nu,nu-20*mu))
    return tuple(out)


def catalog():
    for k in (1,2,3):
        yield from combinations(range(21),k)


def _scalar(x,w):
    return x[0]*w[0]+x[1]*w[1]+x[2]*w[2]+x[3]*w[3]


def _selected(model):
    v=weights(tuple(model['ticks']))
    return tuple(v[j] for j in model['assignment'])


def _operating(pairs,assignment,k):
    def rate(event):
        mass=[x[2*event]+x[2*event+1] for x in pairs]
        total=sum(mass)
        count=sum(z for z,a in zip(mass,assignment) if a==k-1)
        f=F(count,total) if total else F(0)
        return (50+319*f)/(319+50*k)
    return rate(1),rate(0)


def fit(data,*,sizes=(2,3)):
    """Prefer the smallest operating shortfall, then minimize expected reduced loss."""
    pairs=[[max(z,0) for z in row] for row in data['pairs']]
    L=len(pairs)
    best=None
    for k in sizes:
        if k>L:
            continue
        if k not in (2,3):
            raise ValueError('Expected a binary or ternary channel')
        for idx in product(range(k),repeat=L):
            if len(set(idx))!=k:
                continue
            hit,fp=_operating(pairs,idx,k)
            short=max(F(0),F(18,25)-hit,fp-F(9,50))
            # Conditional costs depend only on the grouped sums for this assignment.
            grouped=[[sum(row[t] for row,j in zip(pairs,idx) if j==i)
                      for t in range(4)] for i in range(k)]
            for low in combinations(range(10),k-1):
                for high in range(10,21):
                    book=low+(high,)
                    loss=sum(_scalar(v,w) for v,w in zip(grouped,weights(book)))
                    key=(short,loss,k,book,idx)
                    if best is None or key<best:
                        best=key
    if best is None:
        raise ValueError('Too few leaves')
    short,loss,k,book,idx=best
    return dict(ticks=list(book),assignment=list(idx),k=k,shortfall=str(short),reduced=str(F(loss,D*S)))


def public_metrics(obs,model):
    p=obs['pairs']
    n=obs['n']*S
    a,b=_operating(p,model['assignment'],model['k'])
    loss=sum(_scalar(x,w) for x,w in zip(p,_selected(model)))
    best=min(sum(min(_scalar(x,w) for w in weights(t)) for x in p) for t in catalog())
    risk=F(loss+obs['C']*D,n*D)
    baseline=F(obs['C']+obs['I'],n)
    gap=F(loss-best,n*D)
    return dict(risk=str(risk),baseline=str(baseline),excess=str(gap),recall=str(a),false_alarm=str(b),
                eligible=(a>=F(18,25) and b<=F(9,50) and risk<=F(1,10) and gap<=F(1,100)))


def _bounds(v,err=0,floor=0,ceiling=1):
    return tuple(max(F(floor),min(F(ceiling),x)) for x in (v[0]-err,v[1]+err))


def ends(pair):
    return dict(lower=None,upper=None) if pair is None else dict(lower=str(pair[0]),upper=str(pair[1]))


class _Box:
    def __init__(self,obs):
        self.N=N=obs['n']*S
        t=21*S
        self.cells=[[(max(0,z-t),min(N,z+t)) for z in row] for row in obs['pairs']]
        self.C=(max(0,obs['C']-t),min(N//4,obs['C']+t))
        self.I=(obs['I']-t,obs['I']+t)
        total=[sum(cell[i] for row in self.cells for cell in row) for i in (0,1)]
        self.valid=(self.C[0]<=self.C[1] and total[0]<=N<=total[1] and
                    all(a<=b for row in self.cells for a,b in row))

    def baseline(self):
        return _bounds([F(a+b,self.N) for a,b in zip(self.C,self.I)],SINGLE) if self.valid else None

    def rates(self,m):
        def one(event):
            a,b=[tuple(sum(row[2*event][i]+row[2*event+1][i]
                      for row,j in zip(self.cells,m['assignment']) if (j==m['k']-1)==flag) for i in range(2))
                 for flag in (False,True)]
            x0,x1=a
            y0,y1=b
            if x0+y0==0:
                return None
            return tuple((50+319*f)/(319+50*m['k']) for f in (F(y0,x1+y0),F(y1,x0+y1)))
        return one(1),one(0)

    def span(self,W):
        out=[0,0]
        for row,w in zip(self.cells,W):
            for limits,v in zip(row,w):
                out[0]+=v*limits[v<0]
                out[1]+=v*limits[v>=0]
        return out

    def maximum(self,base):
        """Extrema for base minus all members. Indices are free for each leaf."""
        lower=upper=None
        for ticks in catalog():
            lo=hi=0
            for row,w in zip(self.cells,base):
                ls=[];us=[]
                for v in weights(ticks):
                    a=b=0
                    for x,y,lim in zip(w,v,row):
                        diff=x-y
                        a+=diff*lim[diff<0]
                        b+=diff*lim[diff>=0]
                    ls.append(a)
                    us.append(b)
                lo+=max(ls)
                hi+=max(us)
            if lower is None or lo>lower: lower=lo
            if upper is None or hi>upper: upper=hi
        return lower,upper

    def compare(self,neg):
        gain=[F(neg[i]+self.I[i]*D,self.N*D) for i in range(2)]
        margin=[gain[i]-GAMMA*F(self.I[i]+self.C[1-i],self.N) for i in range(2)]
        return _bounds(gain,H,-1),_bounds(margin,H+GAMMA*SINGLE,-1)


def _gate(margin,baseline):
    if margin is not None:
        if margin[0]>=0 and baseline[0]>0:
            return 'PROCEED'
        if margin[1]<0:
            return 'RETAIN'
    return 'INCONCLUSIVE'


def opportunity(c,screen):
    validate(screen,c,'screen')
    b=_Box(screen)
    gain=margin=None
    if b.valid:
        neg=b.maximum([(0,0,0,0)]*c['leaves'])
        gain,margin=b.compare(neg)
    inc=b.baseline()
    return dict(action=_gate(margin,inc),gain=ends(gain),margin=ends(margin),baseline=ends(inc),
                family_size=parameters(c['leaves'])['family_size'])


def assess(c,m,obs):
    validate(obs,c,'test')
    b=_Box(obs)
    inc=b.baseline()
    gain=margin=relative=None
    bounds=dict.fromkeys(('risk','excess','recall','false_alarm'))
    if b.valid:
        W=_selected(m)
        loss=b.span(W)
        bounds['risk']=_bounds([F(x+y*D,b.N*D) for x,y in zip(loss,b.C)],SINGLE)
        bounds['excess']=_bounds([F(x,b.N*D) for x in b.maximum(W)],H)
        bounds['recall'],bounds['false_alarm']=b.rates(m)
        gain,margin=b.compare((-loss[1],-loss[0]))
        if inc[0]>0:
            ratios=[u/v for u in gain for v in inc]
            relative=(min(ratios),min(F(1),max(ratios)))
    certs={}
    for key,values in bounds.items():
        limit=F(LIMITS[key])
        status='INCONCLUSIVE'
        if values is not None:
            lo,hi=values
            good,bad=(lo>=limit,hi<limit) if key=='recall' else (hi<=limit,lo>limit)
            status='CERTIFIED' if good else 'REJECTED' if bad else status
        certs[key]=dict(**ends(values),limit=str(limit),status=status)
    for k in ('central','local'):
        certs[k]=dict(lower='0',upper=LIMITS[k],limit=LIMITS[k],delta='0',status='CERTIFIED')
    certs['local']['ratio']=str(RATIO)
    verdict=dict(PROCEED='CERTIFIED',RETAIN='REJECTED',INCONCLUSIVE='INCONCLUSIVE')
    certs['improvement']=dict(**ends(relative),limit=str(GAMMA),status=verdict[_gate(margin,inc)])
    passed=sum(v['status']=='CERTIFIED' for v in certs.values())
    reject=any(v['status']=='REJECTED' for v in certs.values())
    return dict(certificates=certs,passed=passed,all_seven=passed==7,deployable=False,
                action='SHADOW_REVIEW' if passed==7 else 'RETAIN' if reject else 'INCONCLUSIVE',
                baseline=ends(inc),gain=ends(gain),margin=ends(margin),
                coverage=parameters(c['leaves'])['coverage'])
