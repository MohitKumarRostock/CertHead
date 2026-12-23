"""Simultaneous intervals on one screen and up to five fixed labeled cohorts.

All releases, fits, decoder channels and the risk-comparison family are unchanged.
Only the uncertainty region and the prospective lifecycle decisions change.
"""
from fractions import Fraction as F
from math import factorial
from . import upgrade_math as u, operations_math as op

S=u.S
RADIUS=24*S
COVERAGE='24/25'
MAX_PERIODS=5


def profile(L):
    p=op.profile(L)
    m=p['screen_coordinates']+MAX_PERIODS*p['test_coordinates']
    witness=sum(F(8**i,factorial(i)) for i in range(20))
    if 1-m/witness<F(COVERAGE):
        raise ArithmeticError('Insufficient simultaneous coverage')
    return dict(p,coverage=COVERAGE,radius=RADIUS,max_periods=MAX_PERIODS,max_coordinates=m)


class _Box(u._Box):
    """Use v1.7 linear extrema with the wider predeclared integer intervals."""
    def __init__(self,obs):
        self.N=N=obs['n']*S
        t=RADIUS
        self.cells=[[(max(0,z-t),min(N,z+t)) for z in row] for row in obs['pairs']]
        self.C=(max(0,obs['C']-t),min(N//4,obs['C']+t))
        self.I=(obs['I']-t,obs['I']+t)
        total=[sum(cell[i] for row in self.cells for cell in row) for i in (0,1)]
        self.valid=(self.C[0]<=self.C[1] and total[0]<=N<=total[1] and
                    all(a<=b for row in self.cells for a,b in row))


def opportunity(c,screen):
    u.validate(screen,c,'screen')
    b=_Box(screen)
    gain=margin=None
    if b.valid:
        gain,margin=b.compare(b.maximum([(0,0,0,0)]*c['leaves']))
    inc=b.baseline()
    return dict(action=u._gate(margin,inc),gain=u.ends(gain),margin=u.ends(margin),
                baseline=u.ends(inc),family_size=profile(c['leaves'])['family_size'])


def _seven(c,m,obs):
    u.validate(obs,c,'test')
    b=_Box(obs)
    inc=b.baseline()
    gain=margin=relative=None
    bounds=dict.fromkeys(('risk','excess','recall','false_alarm'))
    if b.valid:
        W=u._selected(m)
        loss=b.span(W)
        bounds['risk']=u._bounds([F(x+y*u.D,b.N*u.D) for x,y in zip(loss,b.C)],u.SINGLE)
        bounds['excess']=u._bounds([F(x,b.N*u.D) for x in b.maximum(W)],u.H)
        bounds['recall'],bounds['false_alarm']=b.rates(m)
        gain,margin=b.compare((-loss[1],-loss[0]))
        if inc[0]>0:
            ratios=[u/v for u in gain for v in inc]
            relative=(min(ratios),min(F(1),max(ratios)))
    certs={}
    for key,values in bounds.items():
        limit=F(u.LIMITS[key])
        status='INCONCLUSIVE'
        if values is not None:
            lo,hi=values
            good,bad=(lo>=limit,hi<limit) if key=='recall' else (hi<=limit,lo>limit)
            status='CERTIFIED' if good else 'REJECTED' if bad else status
        certs[key]=dict(**u.ends(values),limit=str(limit),status=status)
    for k in ('central','local'):
        certs[k]=dict(lower='0',upper=u.LIMITS[k],limit=u.LIMITS[k],delta='0',status='CERTIFIED')
    certs['local']['ratio']=str(u.RATIO)
    verdict=dict(PROCEED='CERTIFIED',RETAIN='REJECTED',INCONCLUSIVE='INCONCLUSIVE')
    certs['improvement']=dict(**u.ends(relative),limit=str(u.GAMMA),status=verdict[u._gate(margin,inc)])
    passed=sum(v['status']=='CERTIFIED' for v in certs.values())
    reject=any(v['status']=='REJECTED' for v in certs.values())
    return dict(certificates=certs,passed=passed,all_seven=passed==7,deployable=False,
                action='SHADOW_REVIEW' if passed==7 else 'RETAIN' if reject else 'INCONCLUSIVE',
                baseline=u.ends(inc),gain=u.ends(gain),margin=u.ends(margin),
                coverage=COVERAGE)


def _projection(obs):
    """Coefficient box after grouping by leaf and true event."""
    region=_Box(obs)
    if not region.valid:
        return None
    return [tuple(r[j][s]+r[j+1][s] for s in (0,1))
            for r in region.cells for j in (0,2)]


def operating(c,m,obs):
    region=_projection(obs)
    names=('fn','fp','workload','cost','incumbent','saving')
    if region is None:
        return {n:u.ends(None) for n in names}
    N=obs['n']*S
    miss,fp,review,_=(F(c['policy'][k]) for k in op.WEIGHTS)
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
            z=op._extreme(region,N,w,upper)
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
    original=_seven(c,model,reduced)
    op=operating(c,model,obs)
    cert=dict(original['certificates'],cost_saving=_decide(op['saving'],'0',True),
              capacity=_decide(op['workload'],c['policy']['capacity'],False))
    passed=sum(v['status']=='CERTIFIED' for v in cert.values())
    reject=any(v['status']=='REJECTED' for v in cert.values())
    return dict(original,certificates=cert,operating=op,coverage=profile(c['leaves'])['coverage'],
                passed=passed,all_nine=passed==9,action='SHADOW_REVIEW' if passed==9 else
                'RETAIN' if reject else 'INCONCLUSIVE')


def paired(c,obs,old,new):
    """Expected cost of old minus new on the very same assessment records."""
    region=_projection(obs)
    if region is None:
        return u.ends(None)
    N=obs['n']*S
    def weights(model):
        m,f,r=(F(c['policy'][k]) for k in op.WEIGHTS[:3])
        for idx in model['assignment']:
            p=F(369 if idx==model['k']-1 else 50,319+50*model['k'])
            yield (f+r)*p
            yield m*(1-p)+r*p
    w=[a-b for a,b in zip(weights(old),weights(new),strict=True)]
    return u.ends([op._extreme(region,N,w,end)/N for end in (False,True)])
