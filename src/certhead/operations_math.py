"""Joint evidence for model selection under an expected workload limit."""
from fractions import Fraction as F
from itertools import combinations, product

from . import upgrade_math as u
from .privacy import laplace_noise

S=u.S
RADIUS=21*S
WEIGHTS=('miss','false_alarm','review','capacity')


def policy(values):
    if type(values) is not dict or set(values)!=set(WEIGHTS):
        raise ValueError('Specify miss, false_alarm and review costs and a capacity')
    a,b,r,q=(F(str(values[k])) for k in WEIGHTS)
    if min(a,b,r)<0 or a+b+r==0 or not 0<=q<=1:
        raise ValueError('Use nonnegative costs and a workload fraction in [0,1]')
    return dict(zip(WEIGHTS,map(str,(a,b,r,q))))


def profile(L):
    base=u.parameters(L)
    return dict(screen_coordinates=4*L+2,train_coordinates=4*L,test_coordinates=4*L+4,
                radius=RADIUS,coverage=str(1-F(8*L+6,1000)),screen_sensitivity=3*S,
                train_sensitivity=2*S,test_sensitivity=3*S,family_size=base['family_size'])


def emit(rows,c,role):
    if role!='test':
        return u.release(rows,c,role)
    ticks=c['incumbent']['ticks']
    J=[0,0]
    def stream():
        for leaf,y,b,idx in rows:
            J[b]+=S//8 if ticks[idx]>=10 else -S//8
            yield leaf,y,b,idx
    obs=u.release(stream(),c,'test')
    return dict(obs,J=[z+laplace_noise(F(1,3*S)) for z in J])


def _training_loss(groups,book):
    return sum(u._scalar(v,w) for v,w in zip(groups,u.weights(book)))


def fit_candidates(public,training):
    """One fitted codebook for each surjective assignment, in canonical order."""
    L=len(public['pairs'])
    mixed=[[a*training['n']+max(0,b)*public['n'] for a,b in zip(x,y,strict=True)]
           for x,y in zip(public['pairs'],training['pairs'],strict=True)]
    choices=[]
    for k in (2,3):
        books=[low+(high,) for low in combinations(range(10),k-1) for high in range(10,21)]
        for idx in product(range(k),repeat=L):
            if len(set(idx))<k:
                continue
            groups=[[sum(row[i] for row,j in zip(mixed,idx) if j==a) for i in range(4)] for a in range(k)]
            ticks=min(books,key=lambda t:_training_loss(groups,t))
            choices.append(dict(k=k,assignment=list(idx),ticks=list(ticks)))
    return choices


def _projection(obs):
    """Coefficient box after grouping by leaf and true event."""
    region=u._Box(obs)
    if not region.valid:
        return None
    return [tuple(r[j][s]+r[j+1][s] for s in (0,1))
            for r in region.cells for j in (0,2)]


def _extreme(bounds,N,w,upper):
    # Fractional knapsack with a known total. Start at the lower endpoints.
    rest=N-sum(a for a,b in bounds)
    value=sum(a*c for c,(a,b) in zip(w,bounds,strict=True))
    for i in sorted(range(len(w)),key=w.__getitem__,reverse=upper):
        fill=min(rest,bounds[i][1]-bounds[i][0])
        value+=w[i]*fill
        rest-=fill
        if not rest:
            break
    if rest:
        raise ValueError('Inconsistent joint mass')
    return value


def operating(c,m,obs):
    region=_projection(obs)
    names=('fn','fp','workload','cost','incumbent','saving')
    if region is None:
        return {n:u.ends(None) for n in names}
    N=obs['n']*S
    miss,fp,review,_=(F(c['policy'][k]) for k in WEIGHTS)
    worst=max(miss,fp+review)
    alerted=sum(t>=10 for t in c['incumbent']['ticks'])
    base=F(alerted,2)
    coeffs={k:[] for k in names}
    for idx in m['assignment']:
        p=F(50+319*int(idx==m['k']-1),319+50*m['k'])
        for b in (0,1):
            fn=b*(1-p)
            false=(1-b)*p
            cost=miss*fn+fp*false+review*p
            incumbent=miss*b*(1-base)+fp*(1-b)*base+review*base
            for key,v in zip(names,(fn,false,p,cost,incumbent,incumbent-cost)):
                coeffs[key].append(v)
    # Recover the centered alert probability of the incumbent. The two signed
    # auxiliary counts are part of the same vector mechanism as the moments.
    adjust=[F(0),F(0)]
    if alerted==1:
        for z,w in zip(obs['J'],(fp+review,review-miss)):
            w*=F(4*319,419)
            adjust[0]+=z*w-abs(w)*RADIUS
            adjust[1]+=z*w+abs(w)*RADIUS
    out={}
    for name,w in coeffs.items():
        lo,hi={'cost':(0,worst),'incumbent':(0,worst),'saving':(-worst,worst)}.get(name,(0,1))
        pair=[]
        for upper in (False,True):
            z=_extreme(region,N,w,upper)
            if name in ('incumbent','saving'):
                z+=adjust[upper]
            pair.append(min(F(hi),max(F(lo),F(z,N))))
        out[name]=u.ends(pair)
    return out


def _decide(pair,limit,strict_gain):
    status='INCONCLUSIVE'
    if pair['lower'] is not None:
        low,high=F(pair['lower']),F(pair['upper'])
        passed,failed=(low>0,high<=0) if strict_gain else (high<=F(limit),low>F(limit))
        status='CERTIFIED' if passed else 'REJECTED' if failed else status
    return dict(pair,limit=limit,status=status)


def assess(c,model,obs):
    reduced={k:v for k,v in obs.items() if k!='J'}
    if (type(obs.get('J')) is not list or len(obs['J'])!=2 or
        any(type(v) is not int for v in obs['J'])):
        raise ValueError('Bad reference alert sums')
    original=u.assess(c,model,reduced)
    op=operating(c,model,obs)
    cert=dict(original['certificates'],cost_saving=_decide(op['saving'],'0',True),
              capacity=_decide(op['workload'],c['policy']['capacity'],False))
    passed=sum(v['status']=='CERTIFIED' for v in cert.values())
    reject=any(v['status']=='REJECTED' for v in cert.values())
    return dict(original,certificates=cert,operating=op,coverage=profile(c['leaves'])['coverage'],
                passed=passed,all_nine=passed==9,action='SHADOW_REVIEW' if passed==9 else
                'RETAIN' if reject else 'INCONCLUSIVE')


def choose(reports):
    eligible=[i for i,r in enumerate(reports) if r['all_nine']]
    winner=None
    if eligible:
        winner=min(eligible,key=lambda i:(F(reports[i]['operating']['cost']['upper']),
                   F(reports[i]['certificates']['risk']['upper']),i))
    action=('SHADOW_REVIEW' if eligible else 'RETAIN'
            if all(r['action']=='RETAIN' for r in reports) else 'INCONCLUSIVE')
    return dict(index=winner,action=action,eligible=eligible)
