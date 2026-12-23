"""Enumerate distinct assignments of the v0.6 binary response family on its full tree."""
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import combinations
from .assurance import Requirements
from .refinement import minimum_false_alarm
from .privacy import rr_ratio
from .design_math import _costs, _better, CountSet
from .operating_math import JointSet


@dataclass(frozen=True)
class OperatingRequirements(Requirements):
    recall: object
    false_alarm: object

    def __post_init__(self):
        super().__post_init__()
        for key in ('recall','false_alarm'):
            x=F(str(getattr(self,key)))
            if not 0<=x<=1:
                raise ValueError('Recall and false alarm limits must be in [0,1]')
            object.__setattr__(self,key,x)

    def to_dict(self):
        return dict(super().to_dict(),recall=str(self.recall),false_alarm=str(self.false_alarm))


EXAMPLE=OperatingRequirements('0.10','0.01',1,2,'0.70','0.20')


def _req(x):
    return x if isinstance(x,OperatingRequirements) else OperatingRequirements(**x)


def preflight(requirements=EXAMPLE):
    """Necessary privacy and binary-channel compatibility. Does not read any records."""
    p=_req(requirements)
    r=F(p.local[4:-1]) if isinstance(p.local,str) else rr_ratio(min(F(2),p.local))
    r=min(F('7.38'),r)
    u,v=p.recall,p.false_alarm
    floor=minimum_false_alarm(u,r)
    impossible=(u>0 and v<1 and (v==0 or u==1))
    required=None if impossible else max(F(1),u/v if v else F(1),(1-v)/(1-u) if u<1 else F(1))
    ok=u==0 or v==1 or (u<=r/(r+1) and v>=1/(r+1))
    reason='INCOMPATIBLE_PRIVACY' if floor>v else 'INCOMPATIBLE_CHANNEL' if not ok else 'POSSIBLE'
    return dict(channel_ratio=str(r),min_false_alarm=str(floor),min_ratio=str(required) if required else None,
                max_recall_high=str(r/(r+1)),min_false_alarm_high=str(1/(r+1)),
                compatible=bool(ok),reason=reason,recall=str(u),false_alarm=str(v))


def _bit(mask,i):
    return (mask>>i)&1


def _coef(ticks,mask,cells,r):
    if r is None:
        rows,d=[(t*t,(10-t)**2) for t in ticks],100
    else:
        rows,d=_costs(ticks,10,r)
    return tuple(v for i in range(cells) for v in rows[_bit(mask,i)]),d


def _books():
    for t in range(11):
        yield (t,)
    yield from combinations(range(11),2)


def _probs(mask,m,r):
    if r is None:
        return tuple(F(_bit(mask,i)) for i in range(m))
    return tuple((r if _bit(mask,i) else 1)/(r+1) for i in range(m))


def _training_rates(pairs,probs):
    vals=[]
    for y in (1,0):
        w=[max(0,z[y]) for z in pairs]
        vals.append(sum(x*y for x,y in zip(w,probs))/sum(w) if sum(w) else None)
    return tuple(vals)


def _ranking(rates,p):
    recall,fpr=rates
    dr=F(1) if recall is None else max(F(0),p.recall-recall)
    df=F(1) if fpr is None else max(F(0),fpr-p.false_alarm)
    return max(dr,df),dr+df


def _train_dict(rates):
    return {k:str(v) if v is not None else None for k,v in zip(('recall','false_alarm'),rates)}


def select(training,ratio,requirements):
    """Use noisy training counts only. Assessment is deliberately absent from this API."""
    p=_req(requirements)
    r=F(ratio) if ratio is not None else None
    pairs=training['pairs']
    m=len(pairs)
    weights=[max(0,v) for z in pairs for v in z]
    mass=sum(weights)
    endpoints=[('none',F(11,10),_training_rates(pairs,[F(0)]*m)),
               ('all',F(0),_training_rates(pairs,[F(1)]*m))]
    higher=[_training_rates(pairs,_probs(i,m,r)) for i in range(1<<m)]
    # A decision is determined by its high-score assignment, independent of
    # the actual two values in the codebook. Cache all operating priorities.
    def mode_order(option):
        return _ranking(option[2],p),option[0]
    fixed=min(endpoints,key=mode_order)
    choices=[min(fixed,('higher',None,rates),key=mode_order) for rates in higher]
    best=None
    heads=rules=0
    for ticks in _books():
        binary=len(ticks)>1
        active=range(1<<m) if binary else range(1)
        for mask in active:
            heads+=1
            coeff,d=_coef(ticks,mask,m,r)
            loss=F(sum(x*y for x,y in zip(weights,coeff)),d*max(1,mass))
            rules+=2+int(binary)
            mode,threshold,rates=choices[mask] if binary else fixed
            if threshold is None:
                threshold=F(ticks[-1],10)
            gap=_ranking(rates,p)
            rank=(*gap,loss,len(ticks),ticks,mask,mode)
            if best is None or rank<best:
                winner=dict(ticks=list(ticks),mask=mask,mode=mode,threshold=str(threshold),
                            training=_train_dict(rates),train_loss=str(loss) if mass else None,
                            selection='TRAINING_ELIGIBLE' if not gap[0] else 'CLOSEST_TRAINING_RULE')
                best=rank
    return dict(**winner,heads=heads,rules=rules)


def _s(values):
    return None if values is None else list(map(str,values))


def _flags(ticks,mask,m,r,threshold):
    if F(ticks[0],10)>=threshold:
        return 'all',(F(1),)*m
    if F(ticks[-1],10)<threshold:
        return 'none',(F(0),)*m
    return 'higher',_probs(mask,m,r)


def _operating(locked,training,region,r):
    ticks,mask=locked['ticks'],locked['mask']
    selected=F(locked['threshold'])
    cuts={F(0),F(1,2),F(11,10),selected}
    if len(ticks)>1:
        cuts.add(F(ticks[1],10))
    rows=[]
    for t in sorted(cuts):
        mode,p=_flags(ticks,mask,region.cells,r,t)
        rec=fpr=review=None
        if region.feasible:
            rec=_s(region.conditional(p,1))
            fpr=_s(region.conditional(p,0))
            review=_s(region.interval([a for a in p for _ in range(2)]))
        rows.append(dict(threshold=str(t),selected=t==selected,mode=mode,
            training=_train_dict(_training_rates(training['pairs'],p)),
            recall=rec,false_alarm=fpr,flagged=review))
    return rows


def _envelope(assessment,calibration,r,locked):
    """All candidate scores and paired gaps on the same region, including the anchor."""
    m=len(assessment['pairs'])
    anchor,ad=_coef(locked['ticks'],locked['mask'],m,r)
    region=JointSet(assessment,calibration)
    old=CountSet(assessment,calibration['radius'])
    if not region.feasible:
        return region,dict(risk=['0','1'],family=['0','1'],excess=['0','1'],witnesses=[],
                 baseline=dict(risk=['0','1'],excess=['0','1']))
    risk=region.interval(anchor,ad)
    opt=[None,None]
    delta=[None,None]
    old_gap=[None,None]
    witnesses=[None,None]
    for ticks in _books():
        for mask in range((1<<m) if len(ticks)>1 else 1):
            coeff,d=_coef(ticks,mask,m,r)
            gap=tuple(x*d-y*ad for x,y in zip(anchor,coeff))
            scores=region.extrema(coeff)
            diffs=region.extrema(gap)
            prior=old.extrema(gap)
            for j in (0,1):
                if _better(scores[j],d,opt[j],True):
                    opt[j]=scores[j],d
                if _better(diffs[j],d*ad,delta[j],False):
                    delta[j]=diffs[j],d*ad
                    witnesses[j]=dict(mask=mask,ticks=list(ticks))
                if _better(prior[j],d*ad,old_gap[j],False):
                    old_gap[j]=prior[j],d*ad
    def units(v):
        return _s(F(x,d*region.n) for x,d in v)
    baseline=dict(risk=_s(old.interval(anchor,ad)),excess=units(old_gap))
    return region,dict(risk=_s(risk),family=units(opt),excess=units(delta),
                       witnesses=witnesses,baseline=baseline)
