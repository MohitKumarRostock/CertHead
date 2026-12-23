"""Integer sufficient statistics and exact bounds for a two-output bounded regressor."""
from fractions import Fraction as F
from itertools import combinations
from math import factorial

from .core import _digest
from .privacy import rounded, laplace_noise

Q, GRID = 16000, 20
S = Q*Q
DEN = 419*GRID*GRID
RATIO = F(369,50)
FLIP = F(50,419)
LIMITS = dict(risk='1/10',excess='1/100',central='1',local='2',recall='7/10',false_alarm='1/5')


def parameters(leaves):
    if type(leaves) is not int or leaves not in (2,4):
        raise ValueError('Choose two or four leaves')
    if sum(F(6**i,factorial(i)) for i in range(16)) <= 400:
        raise ArithmeticError('Exponential lower bound failed')
    d=4*leaves+1
    return dict(radius=18*S,coordinates=d,coverage=str(1-F(d,400)),
                train_sensitivity=2*S,test_sensitivity=3*S)


def target(value,scale,critical):
    """Use raw units for critical status before target quantization."""
    if type(value) is bool:
        raise ValueError('Provide a physical target')
    physical=F(str(value))
    cap=F(scale)
    y=max(F(0),min(F(1),physical/cap))
    return y,int(physical>=F(critical))


def accumulate(rows,leaves,*,second):
    """Trusted intermediate only. Each row is (leaf, normalized y, event)."""
    cells=[[0]*4 for _ in range(leaves)]
    total=n=0
    for i,y,event in rows:
        if type(i) is not int or not 0<=i<leaves or event not in (0,1) or not 0<=y<=1:
            raise ValueError('Invalid routed record')
        j=rounded(Q*F(y))
        cells[i][2*event]+=Q*(Q-j)
        cells[i][2*event+1]+=Q*j
        if second:
            total+=j*j
        n+=1
    return dict(n=n,pairs=cells,T=total if second else None)


def release(rows,c,*,assessment):
    dims=c['leaves']
    u=accumulate(rows,dims,second=assessment)
    if u['n']!=c['n_test' if assessment else 'n_train']:
        raise ValueError('Role size mismatch')
    rate=F(1,(3 if assessment else 2)*S)
    return dict(n=u['n'],pairs=[[z+laplace_noise(rate) for z in row] for row in u['pairs']],
                T=u['T']+laplace_noise(rate) if assessment else None)


def validate(data,c,*,assessment):
    if (set(data)!={'pairs','n','T'} or type(data['n']) is not int or
        data['n']!=c['n_test' if assessment else 'n_train'] or
        type(data['pairs']) is not list or len(data['pairs'])!=c['leaves'] or
        any(type(p) is not list or len(p)!=4 or any(type(z) is not int for z in p)
            for p in data['pairs']) or
        (type(data['T']) is not int if assessment else data['T'] is not None)):
        raise ValueError('Invalid released regression vector')


def _weights(a,b):
    # Coefficients of the reduced risk multiplied by DEN.
    v=369*a*a+50*b*b
    return (v,v-2*GRID*(369*a+50*b))


def choices(leaves):
    for a,b in combinations(range(GRID+1),2):
        ab=(_weights(a,b),_weights(b,a))
        for mask in range(1<<leaves):
            yield a,b,mask,tuple(w for i in range(leaves) for w in ab[(mask>>i)&1])
    for k in range(GRID+1):
        yield k,k,0,_weights(k,k)*leaves


def _collapsed(pairs):
    return [z for a,b,c,d in pairs for z in (a+c,b+d)]


def _dot(w,z):
    return sum(a*b for a,b in zip(w,z))


def _rates(pairs,mask):
    neg=sum(a+b for a,b,_,_ in pairs)
    pos=sum(c+d for _,_,c,d in pairs)
    fp=sum(a+b for i,(a,b,c,d) in enumerate(pairs) if (mask>>i)&1)
    tp=sum(c+d for i,(a,b,c,d) in enumerate(pairs) if (mask>>i)&1)
    return neg,pos,fp,tp


def fit(training,c):
    """Minimize reduced loss with event-aware selection. T cancels from all differences."""
    validate(training,c,assessment=False)
    pairs=[[max(0,v) for v in row] for row in training['pairs']]
    z=_collapsed(pairs)
    decision=F(c['threshold'])/F(c['scale'])
    items=[(_dot(w,z),a,b,mask) for a,b,mask,w in choices(c['leaves'])]
    best=min(items)[0]
    # 2 DEN units per mass. The rate cushions are predeclared design preferences.
    routes=[_rates(pairs,mask) for mask in range(1<<c['leaves'])]
    cut=decision*GRID
    feasible=[]
    for loss,a,b,mask in items:
        if not a<cut<=b:
            continue
        neg,pos,fp,tp=routes[mask]
        hit=2*GRID**2*(50*pos+319*tp)-2*DEN*72//100*pos
        alarm=2*DEN*18//100*neg-2*GRID**2*(50*neg+319*fp)
        gap=DEN//100*(neg+pos)-loss+best
        merit=min(hit,alarm,gap)
        feasible.append((-merit,loss,-tp,fp,a,b,mask))
    if not feasible:
        raise ValueError('No decoder separates the review threshold')
    negative,loss,_,_,a,b,mask=min(feasible)
    return dict(ticks=[a,b],mask=mask,reduced=str(F(loss,DEN*S)),best=str(F(best,DEN*S)),
                slack=str(F(-negative,2*DEN*S)),candidate_size=len(feasible),comparator_size=len(items))


def public_metrics(counts,model):
    """Development-only metrics on rounded public targets. No private access."""
    neg,pos,fp,tp=_rates(counts['pairs'],model['mask'])
    if not neg or not pos:
        raise ValueError('Public tuning requires both high and ordinary events')
    n=counts['n']
    z=_collapsed(counts['pairs'])
    scored=[(_dot(w,z),a,b,m) for a,b,m,w in choices(len(counts['pairs']))]
    best=min(scored)[0]
    loss=next(v for v,a,b,m in scored if [a,b]==model['ticks'] and model['mask']==m)
    risk=F(loss+DEN*counts['T'],DEN*n*S)
    gap=F(loss-best,DEN*n*S)
    recall=FLIP+(1-2*FLIP)*tp/pos
    alarm=FLIP+(1-2*FLIP)*fp/neg
    margin=min(F(1,10)-risk,(F(1,100)-gap)/2,(recall-F(7,10))*pos/(n*S),
               (F(1,5)-alarm)*neg/(n*S))
    return dict(risk=str(risk),excess=str(gap),recall=str(recall),false_alarm=str(alarm),margin=str(margin))


class _Box:
    """Exact affine extrema over the continuous count box intersected with fixed mass."""
    def __init__(self,obs,radius):
        self.n=obs['n']*S
        vals=[z for row in obs['pairs'] for z in row]
        self.lo=[max(0,z-radius) for z in vals]
        self.hi=[min(self.n,z+radius) for z in vals]
        self.t=(max(0,obs['T']-radius),min(self.n,obs['T']+radius))
        self.valid=(all(a<=b for a,b in zip(self.lo,self.hi)) and
                    sum(self.lo)<=self.n<=sum(self.hi) and self.t[0]<=self.t[1])
        self.remaining=self.n-sum(self.lo)

    def extrema(self,weights):
        w=[v for i in range(0,len(weights),2) for v in weights[i:i+2]*2]
        order=sorted(range(len(w)),key=w.__getitem__)
        base=_dot(self.lo,w)
        def fill(indices):
            left=self.remaining
            value=base
            for i in indices:
                put=min(left,self.hi[i]-self.lo[i])
                value+=put*w[i]
                left-=put
                if left==0:
                    break
            return value
        return fill(order),fill(reversed(order))

    def rate(self,flag,mask):
        # Enclose the two count sums, without assuming a public prevalence.
        def total(values,bit):
            return sum(x for j,x in enumerate(values) if (j%4)//2==flag and (mask>>(j//4))&1==bit)
        x0,x1=total(self.lo,0),total(self.hi,0)
        y0,y1=total(self.lo,1),total(self.hi,1)
        if x0+y0==0:
            return None
        return (FLIP+(1-2*FLIP)*y0/(x1+y0),FLIP+(1-2*FLIP)*y1/(x0+y1))


def intervals(obs,c,model):
    validate(obs,c,assessment=True)
    box=_Box(obs,c['calibration']['radius'])
    if not box.valid:
        return dict.fromkeys(('risk','excess','recall','false_alarm','baseline','gain'))
    n=box.n
    a,b=model['ticks']
    fixed=next(w for x,y,m,w in choices(c['leaves']) if (a,b,model['mask'])==(x,y,m))
    h=F(1,Q)
    single=h-h*h/4
    def safe(lo,hi,floor=0):
        return tuple(max(F(floor),min(F(1),x)) for x in (lo,hi))
    def absolute(weights,den):
        lo,hi=box.extrema(weights)
        return safe(F(lo+den*box.t[0],n*den)-single,F(hi+den*box.t[1],n*den)+single)
    def diff(v,u):
        return tuple(a-b for a,b in zip(v,u))
    gaps=[box.extrema(diff(fixed,w)) for x,y,m,w in choices(c['leaves'])]
    lo,hi=map(max,zip(*gaps))
    excess=safe(F(lo,n*DEN)-h,F(hi,n*DEN)+h)
    # Fixed public mean need not fall on the decoder grid.
    v=F(c['baseline'])
    den=v.denominator**2
    const=(v.numerator**2,v.numerator**2-2*v.numerator*v.denominator)*c['leaves']
    lo,hi=box.extrema(tuple(x*DEN-y*den for x,y in zip(const,fixed)))
    gain=safe(F(lo,n*DEN*den)-h,F(hi,n*DEN*den)+h,-1)
    return dict(risk=absolute(fixed,DEN),excess=excess,baseline=absolute(const,den),gain=gain,
                recall=box.rate(1,model['mask']),false_alarm=box.rate(0,model['mask']))


def _endpoints(values):
    if values is None:
        return dict(lower=None,upper=None)
    return dict(lower=str(values[0]),upper=str(values[1]))


def assess(obs,c,model,lock):
    bounds=intervals(obs,c,model)
    certs={}
    for key in ('risk','excess','recall','false_alarm'):
        values=bounds[key]
        limit=F(LIMITS[key])
        status='INCONCLUSIVE'
        if values is not None:
            lo,hi=values
            good,bad=(lo>=limit,hi<limit) if key=='recall' else (hi<=limit,lo>limit)
            status='CERTIFIED' if good else 'REJECTED' if bad else status
        certs[key]=dict(**_endpoints(values),limit=str(limit),status=status)
    for kind in ('central','local'):
        certs[kind]=dict(lower='0',upper=LIMITS[kind],limit=LIMITS[kind],delta='0',status='CERTIFIED')
    certs['local']['ratio']=str(RATIO)
    passed=sum(v['status']=='CERTIFIED' for v in certs.values())
    body=dict(lock_id=lock['lock_id'],assessment_id=_digest(obs),certificates=certs,passed=passed,
              coverage=c['calibration']['coverage'],all_six=passed==6,deployable=False,
              baseline=_endpoints(bounds['baseline']),gain=_endpoints(bounds['gain']))
    return dict(body,release_id=_digest(body))
