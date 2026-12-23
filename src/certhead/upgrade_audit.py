"""Independent checks of CertHead 1.7 using only released integer coordinates.

No CertHead imports or record readers. Authenticate the complete transcript,
design and code separately. See UPGRADE_AUDIT.md for assumptions and proof.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, product
from json import dumps
from math import factorial, comb

_Q = 16000
_S = 419 * _Q**2
_D = 400 * 419 * 469  # common denominator for all endpoint losses
_RAD = 21 * _S
_DIFF = F(1, _Q)
_SINGLE = 1 - (1 - F(1, 2*_Q))**2
_LIMITS = dict(risk=F(1,10), excess=F(1,100), central=F(1), local=F(2),
               recall=F(7,10), false_alarm=F(1,5))


def _require(ok, label):
    if not ok:
        raise ValueError('Independent upgrade audit disagrees on ' + label)


def _compare(record, expected, label):
    # Compare the required fields with their exact JSON types and values.
    _require(type(record) is dict and expected.keys() <= record.keys(), label)
    data = {k:record[k] for k in expected}
    _require(dumps(data,allow_nan=False,sort_keys=True) ==
             dumps(expected,allow_nan=False,sort_keys=True),label)


def _profile(c):
    count = c['leaves']
    _require(type(count) is int and count in (2,3,4),'leaf count')
    _compare(c,dict(grid=20,Q=_Q,ratio='369/50'),'numerical profile')
    for name in ('n_screen','n_train','n_test'):
        _require(type(c[name]) is int and c[name]>0,name)
    gamma = F(c['gamma'])
    _require(gamma==F(1,20) and c['gamma']==str(gamma),'requested improvement')
    # Taylor lower sums witness the two exponential comparisons.
    _require(sum(F(2**j,factorial(j)) for j in range(8))>F(369,50),'local budget')
    _require(sum(F(7**j,factorial(j)) for j in range(16))>1000,'joint tail')
    coverage = 1-F(2*(4*count+2),1000)
    _require(coverage>=F(19,20),'joint coverage')
    if 'incumbent' in c:
        ticks = c['incumbent']['ticks']
        _require(type(ticks) is list and len(ticks)==2 and
                 all(type(x) is int and 5<=x<=15 for x in ticks),'incumbent tick range')
    if 'requirements' in c:
        _compare(c['requirements'],{k:str(v) for k,v in
                 dict(_LIMITS,improvement=gamma).items()},'fixed limits')
    if 'calibration' in c:
        _compare(c['calibration'],dict(coordinates=4*count+2,coverage=str(coverage),
                radius=_RAD,family_size=_count(count),screen_sensitivity=3*_S,
                train_sensitivity=2*_S,test_sensitivity=3*_S),'noise calibration')
    return count,gamma,coverage


def _count(leaves):
    return sum(comb(21,k)*k**leaves for k in (1,2,3))


def _read(c,role,obj):
    _require(type(obj) is dict and set(obj)=={'n','pairs','C','I'},role+' fields')
    _compare(obj,dict(n=c['n_'+role]),role+' size')
    pairs = obj['pairs']
    _require(type(pairs) is list and len(pairs)==c['leaves'] and
             all(type(row) is list and len(row)==4 and
                 all(type(z) is int for z in row) for row in pairs),role+' entries')
    for key in ('C','I'):
        _require(obj[key] is None if role=='train' else type(obj[key]) is int,role+' moment')


def _channel(ticks):
    """Compute endpoint risks minus shared target squares by direct expectation."""
    size = len(ticks)
    if size==1:
        distributions = [(1,)]
    else:
        distributions = [tuple(369 if i==j else 50 for j in range(size)) for i in range(size)]
    for probabilities in distributions:
        factor = _D//(400*sum(probabilities))
        yield tuple(factor*sum(p*((tick-y)**2 - (y-10)**2)
                               for tick,p in zip(ticks,probabilities))
                    for y in (0,10,10,20))


@lru_cache(maxsize=1)
def _books():
    """Only public, immutable coefficients are cached."""
    return tuple((ticks,tuple(_channel(ticks))) for k in (1,2,3)
                 for ticks in combinations(range(21),k))


def _training(obj):
    # Select the best feasible operating margin first. This part depends on
    # assignments and k only, so it need not be recomputed for each decoder.
    rows = [tuple(max(0,v) for v in row) for row in obj['pairs']]
    plans = []
    for k in (2,3):
        for idx in product(range(k),repeat=len(rows)):
            if len(set(idx))<k:
                continue
            rates = []
            for j in (0,2):
                mass = [row[j]+row[j+1] for row in rows]
                total = sum(mass)
                alert = sum(n for n,i in zip(mass,idx) if i==k-1)
                rates.append(F(369*alert+50*(total-alert),(319+50*k)*total)
                             if total else F(50,319+50*k))
            fp,tp = rates
            plans.append((max(0,F(18,25)-tp,fp-F(9,50)),k,idx))
    optimum = min(p[0] for p in plans)
    selected = None
    for gap,k,idx in plans:
        if gap!=optimum:
            continue
        # Pool the cells by assigned symbol rather than by input leaf.
        aggregates = [tuple(sum(row[j] for row,a in zip(rows,idx) if a==i)
                            for j in range(4)) for i in range(k)]
        for ticks,weights in _books():
            if len(ticks)!=k or not ticks[-2]<10<=ticks[-1]:
                continue
            cost = sum(x*y for pair,w in zip(aggregates,weights) for x,y in zip(pair,w))
            key = (cost,k,ticks,idx)
            if selected is None or key<selected:
                selected = key
    cost,k,ticks,idx = selected
    choices = tuple(_channel(ticks))
    result = dict(ticks=list(ticks),assignment=list(idx),k=k,shortfall=str(optimum),
                  reduced=str(F(cost,_D*_S)))
    return result,tuple(choices[i] for i in idx)


def _rectangle(obj):
    total = _S*obj['n']
    box = tuple(tuple((max(0,x-_RAD),min(total,x+_RAD)) for x in row)
                for row in obj['pairs'])
    coord = [pair for row in box for pair in row]
    c = (max(0,obj['C']-_RAD), min(total//4,obj['C']+_RAD))
    i = (obj['I']-_RAD,obj['I']+_RAD)
    if (any(lo>hi for lo,hi in coord+[c]) or sum(lo for lo,_ in coord)>total or
            sum(hi for _,hi in coord)<total):
        return None
    return box,c,i


def _span(weights,box):
    """Use centers and half-widths with exact integer arithmetic."""
    center = width = 0
    for coefficients,row in zip(weights,box):
        for w,(lo,hi) in zip(coefficients,row):
            center += w*(lo+hi)
            width += abs(w)*(hi-lo)
    return (center-width)//2,(center+width)//2


def _maximum(box,anchor):
    """Bounds for max over the full family of (anchor minus candidate) cost.

    Compute both endpoints by optimizing each leaf index independently for
    each codebook. This is exact for the product box, including unused codes.
    """
    packets = [tuple((a,lo+hi,hi-lo) for a,(lo,hi) in zip(weights,row))
               for weights,row in zip(anchor,box)]
    best = None
    for ticks,coeffs in _books():
        lo_sum = hi_sum = 0
        for row in packets:
            low = high = None
            for candidate in coeffs:
                center = width = 0
                for b,(a,mid,diff) in zip(candidate,row):
                    center += (a-b)*mid
                    width += abs(a-b)*diff
                if low is None or center-width>low:
                    low = center-width
                if high is None or center+width>high:
                    high = center+width
            lo_sum += low
            hi_sum += high
        if best is None:
            best = lo_sum,hi_sum
        else:
            best = max(lo_sum,best[0]),max(hi_sum,best[1])
    return best[0]//2,best[1]//2


def _rates(box,idx,k,event):
    # The alert is the last score. Group by whether it was assigned before RR.
    groups = [[0,0],[0,0]]
    for row,a in zip(box,idx):
        group = groups[int(a==k-1)]
        for low,high in row[2*event:2*event+2]:
            group[0] += low
            group[1] += high
    if groups[0][0]+groups[1][0]==0:
        return None
    corners = [F(50*x+369*y,(319+50*k)*(x+y)) for x,y in product(*groups)]
    return min(corners),max(corners)


def _clip(pair,error,floor):
    lo,hi = pair
    return tuple(max(F(floor),min(F(1),v)) for v in (lo-error,hi+error))


def _limits(obj,gamma,fitted=None):
    region = _rectangle(obj)
    if region is None:
        return dict.fromkeys(('risk','excess','gain','margin','baseline','recall',
                              'false_alarm','improvement'))
    box,c,i = region
    total = obj['n']*_S
    base = _clip([F(a+b,total) for a,b in zip(c,i)],_SINGLE,0)
    out = dict(baseline=base)
    if fitted is None:
        reduction = _maximum(box,[(0,)*4]*len(box))
    else:
        model,anchor = fitted
        lo,hi = _span(anchor,box)
        out['risk'] = _clip([F(_D*a+b,_D*total) for a,b in zip(c,(lo,hi))],_SINGLE,0)
        reduction = -hi,-lo
        excess = _maximum(box,anchor)
        out['excess'] = _clip([F(x,_D*total) for x in excess],_DIFF,0)
        for event,name in enumerate(('false_alarm','recall')):
            out[name] = _rates(box,model['assignment'],len(model['ticks']),event)
    gain = _clip([F(_D*a+b,_D*total) for a,b in zip(i,reduction)],_DIFF,-1)
    # C enters with a negative coefficient. I enters with coefficient 1-gamma.
    margin = _clip([((1-gamma)*a-gamma*b+F(x,_D))/total
                    for a,b,x in zip(i,reversed(c),reduction)],_DIFF+gamma*_SINGLE,-1)
    relative = None
    if base[0]>0:
        ratios = [a/b for a,b in product(gain,base)]
        relative = min(ratios),min(F(1),max(ratios))
    out.update(gain=gain,margin=margin,improvement=relative)
    return out


def _decision(values):
    margin = values['margin']
    if margin is not None:
        if margin[0]>=0 and values['baseline'][0]>0:
            return 'PROCEED'
        if margin[1]<0:
            return 'RETAIN'
    return 'INCONCLUSIVE'


def _interval(pair):
    if pair is None:
        return dict(lower=None,upper=None)
    return dict(lower=str(pair[0]),upper=str(pair[1]))


def _verdict(name,pair,limit,values):
    if name=='improvement':
        return {'PROCEED':'CERTIFIED','RETAIN':'REJECTED',
                'INCONCLUSIVE':'INCONCLUSIVE'}[_decision(values)]
    if pair is None:
        return 'INCONCLUSIVE'
    outcomes = {x>=limit if name=='recall' else x<=limit for x in pair}
    if len(outcomes)>1:
        return 'INCONCLUSIVE'
    return 'CERTIFIED' if True in outcomes else 'REJECTED'


def check(c,screen,gate,training=None,model=None,assessment=None,report=None):
    """Audit a published opportunity screen alone or an entire trial."""
    leaves,gamma,coverage = _profile(c)
    _read(c,'screen',screen)
    size = _count(leaves)
    result = dict(checked=True,enumerated=size,replay_privacy_spend=0,deployable=False)
    early = _limits(screen,gamma)
    action = _decision(early)
    _compare(gate,dict(action=action,gain=_interval(early['gain']),
                       margin=_interval(early['margin'])),'pretraining screen')
    if 'family_size' in gate:
        _compare(gate,dict(family_size=size),'screen family')
    if 'baseline' in gate:
        _compare(gate,dict(baseline=_interval(early['baseline'])),'screen baseline')
    supplied = [x is not None for x in (training,model,assessment,report)]
    if not any(supplied):
        return result
    _require(action=='PROCEED' and all(supplied),'training only after a positive screen')
    _read(c,'train',training)
    _read(c,'test',assessment)
    winner,anchor = _training(training)
    _compare(model,{k:v for k,v in winner.items() if k in model or k in ('ticks','assignment')},
             'training choice')
    values = _limits(assessment,gamma,(winner,anchor))
    values.update(central=(F(0),F(1)),local=(F(0),F(2)))
    rules = dict(_LIMITS,improvement=gamma)
    certs = report['certificates']
    _require(set(certs)==set(rules),'seven certificates')
    outcomes = []
    for key,limit in rules.items():
        status = _verdict(key,values[key],limit,values)
        outcomes.append(status)
        cert = dict(_interval(values[key]),limit=str(limit),status=status)
        if key in ('central','local'):
            cert['delta'] = '0'
        if key=='local':
            cert['ratio'] = '369/50'
        _compare(certs[key],cert,key+' certificate')
    passed = outcomes.count('CERTIFIED')
    disposition = ('SHADOW_REVIEW' if passed==7 else
                   'RETAIN' if 'REJECTED' in outcomes else 'INCONCLUSIVE')
    _compare(report,dict(gain=_interval(values['gain']),margin=_interval(values['margin']),
                         baseline=_interval(values['baseline']),coverage=str(coverage),
                         passed=passed,all_seven=passed==7,action=disposition,
                         deployable=False),'final comparison')
    return result
