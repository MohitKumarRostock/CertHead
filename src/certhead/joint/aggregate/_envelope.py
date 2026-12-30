"""Finite-register service assessment. Exact arithmetic throughout."""
from fractions import Fraction as F
from itertools import combinations, product
from math import lcm
from . import _direct
from ._margins import check
from ._interval import interval

NAMES = ("loss", "overall", "uncalled", "primary", "alternative", "gross")
TYPES = ((0, 0), (1, 1), (1, 0), (0, 1))
SHARES = (F(1, 4), F(3, 4))


def dump(obj):
    if isinstance(obj, F):
        return str(obj)
    if isinstance(obj, dict):
        return {k:dump(v) for k,v in obj.items()}
    if isinstance(obj, (tuple, list)):
        return [dump(v) for v in obj]
    return obj


def dot(x, y):
    return sum((a*b for a,b in zip(x, y, strict=True)), F())


def interpolate(a, b, t):
    return {k:(1-t)*a[k]+t*b[k] for k in a}


def records(rule, groups, blocked):
    """Condition on the focal position and convolve the other four eligibility laws."""
    totals = [sum(map(sum,g)) for g in groups]
    u = [(1+3*F(sum(g[1]),n))/5 for g,n in zip(groups,totals)]
    p,q = [list(map(F,rule[k])) for k in ("p","q")]
    out = []
    for j in range(6):
        size = [5-j,j]
        v = dict.fromkeys("LcPDXCH", F())
        for d,number in enumerate(size):
            if number == 0:
                continue
            coeff = [F(1)]
            for source,other in enumerate(size):
                for _ in range(other-(d==source)):
                    r = u[source]
                    coeff = [(1-r)*x+r*y for x,y in zip(coeff+[0],[0]+coeff)]
            a,b = dot(coeff,p[1:]),dot(coeff,q[:5])
            for signal,row in enumerate(groups[d]):
                w = F(1+3*signal,5)
                call, switch = w*a+(1-w)*b, w*a
                for n,(y,z) in zip(row,TYPES,strict=True):
                    mass = F(number*n,5*totals[d])
                    sq = [(F(t,4)-y)**2 for t in rule["ticks"]]
                    v["L"] += mass*dot([1-w,w],sq)
                    v["c"] += mass*call
                    v["P"] += mass*y
                    v["D"] += mass*(y-z)
                    v["X"] += mass*(1-call)*y
                    v["C"] += mass*switch*y*(1-z)
                    v["H"] += mass*switch*(1-y)*z
        out.append(v)
    check(out == _direct.mixed(rule, groups, blocked), "Enumeration of messages disagrees")
    return out


def arms(v, name, delay):
    c = v["c"]
    if name == "loss":
        return (F(1,5)-v["L"],)
    if name == "uncalled":
        return ((1-c)/5-v["X"],)
    fee = F(1,250)
    base = dict(overall=F(1,5)-v["P"], primary=-fee-c/50,
                alternative=-v["D"]-fee, gross=0)[name]
    return (base+v["C"]-v["H"]-delay*c, base-v["H"])


def minimum(lines):
    """Minimize the maximum of at most two arms on a finite convex hull."""
    value,i = min((max(a),i) for i,a in enumerate(lines))
    chosen = i,i,F()
    if len(lines[0]) == 2:
        for i,j in combinations(range(len(lines)),2):
            x,y = lines[i]
            a,b = lines[j]
            if (x-y)*(a-b) >= 0:
                continue
            t = (x-y)/(x-y-a+b)
            crossing = (1-t)*x+t*a
            if crossing < value:
                value,chosen = crossing,(i,j,t)
    i,j,t = chosen
    check(max((1-t)*x+t*y for x,y in zip(lines[i],lines[j]))==value, "Invalid lower witness")
    # Independent optimality condition: a convex combination of arms is at
    # least value at every vertex. This proof is for the stated hull only.
    low,high = F(),F(1)
    for line in lines:
        x,y = line[0],line[-1]
        if x > y:
            low = max(low,(value-y)/(x-y))
        elif x < y:
            high = min(high,(value-y)/(x-y))
        else:
            check(y >= value, "Invalid constant lower bound")
    check(low <= high, "Missing supporting combination")
    return value,i,j,t,low


def vertices():
    out = [(tuple(F(i==j) for j in range(6))) for i in (2,3)]
    for s in SHARES:
        for i,j in combinations(range(6),2):
            if i < 5*s < j:
                w = [F()]*6
                w[i] = (j-5*s)/(j-i)
                w[j] = 1-w[i]
                out.append(tuple(w))
    check(len(out)==18, "Composition vertices")
    return sorted(out)


def signal(rule, groups, blocked, delay):
    raw = records(rule,groups,blocked)
    V = vertices()
    bounds,witnesses = {},{}
    for name in NAMES:
        lines = [arms(v,name,delay) for v in raw]
        per_vertex = [tuple(dot(w,a) for a in zip(*lines)) for w in V]
        value,i,j,t,mix = minimum(per_vertex)
        law = [(1-t)*x+t*y for x,y in zip(V[i],V[j])]
        _direct.check_bound(lines,value,law)
        bounds[name] = [value,value]
        witnesses[name] = dict(law=law,share=dot(law,range(6))/5,first_arm_weight=mix)
    calls = [dot(w,[x["c"] for x in raw]) for w in V]
    return dict(bounds=bounds,witnesses=witnesses,call_rate=[min(calls),max(calls)],
                composition_records=raw,vertices=len(V),inference="exact register")


def availability(counts, m, g):
    """Mass on observed losses, given a primary-missing signal. Both miss rates equal m."""
    out = [[F()]*4 for _ in range(2)]
    for n,(a,b) in zip(counts,TYPES,strict=True):
        for r,s,mass in ((0,0,1-2*m+g),(1,0,m-g),(0,1,m-g),(1,1,g)):
            y,z = r or a,s or b
            out[r][y if y==z else 3-y] += n*mass
    scale = lcm(*(x.denominator for row in out for x in row))
    return [[int(scale*x) for x in row] for row in out]


def access(rule, counts, form, blocked, delay, miss, common):
    regions = []
    if form == "paired":
        options = [[x] for x in counts]
    else:
        for row in counts:
            N,n,x = (row[0],*row) if form=="census" else row
            regions.append((x,interval(N,n,x,40)[1]))
        options = [[[row[0]-x,x,0,0] for x in sorted(set(region))]
                   for row,region in zip(counts,regions)]
    ranges = sorted(set([max(F(),2*miss-1),common]))
    grid = list(product(SHARES,ranges,ranges))
    completions = list(product(*options))
    vectors,labels = [],[]
    for completion in completions:
        endpoints = {}
        for g0,g1 in product(ranges,repeat=2):
            tables = [availability(row,miss,g) for row,g in zip(completion,(g0,g1))]
            rows = records(rule,tables,blocked)
            check(all(v==interpolate(rows[0],rows[5],F(j,5)) for j,v in enumerate(rows)),
                  "Variable companion law")
            endpoints[g0,g1] = rows[0],rows[5]
        for s,g0,g1 in grid:
            vectors.append(interpolate(*endpoints[g0,g1],s))
            labels.append(dict(share=s,common=[g0,g1],paired=completion))
    bounds,worst,rates = {},{},{}
    partial = len(completions)>1
    for name in NAMES:
        lines = [arms(v,name,delay) for v in vectors]
        lo,i,j,t,weight = minimum(lines)
        # One fixed nuisance point must work for every possible completion
        # to establish violation. The reverse minimax order gives an upper bound.
        hi,k = min((max(max(line) for line in lines[k::len(grid)]),k) for k in range(len(grid)))
        check(hi>=lo,"Reversed limits")
        bounds[name] = [lo,hi if partial else lo]
        rates[name] = interpolate(vectors[i],vectors[j],t)
        worst[name] = dict(first=labels[i],second=labels[j],second_weight=t,
                           first_arm_weight=weight)
        if partial:
            worst[name]["upper_grid"] = grid[k]
    calls = [v["c"] for v in vectors]
    return dict(bounds=bounds,witnesses=worst,lower_rates=rates,call_rate=[min(calls),max(calls)],
                vertices=len(vectors),error_regions=regions,relaxation=partial,
                inference=("Simultaneous coverage at least 19/20 under prespecified simple random sampling "
                           "without replacement within both strata. Lower and upper bounds may be conservative."
                           if form=="sample" else "exact register"))


def decision(bounds):
    def passes(k,i):
        return bounds[k][i]>=0 if k=="loss" else bounds[k][i]>0
    failed = [k for k in NAMES[:-1] if not passes(k,1)]
    if failed:
        return "violated","The fixed rule fails the following requirements under admissible conditions: "+", ".join(failed)+"."
    unclear = [k for k in NAMES[:-1] if not passes(k,0)]
    if unclear:
        return "unresolved","Evidence does not settle every requirement. Inconclusive margins include "+", ".join(unclear)+"."
    return "supported","All five requirements hold within the declared evidence and operating assumptions."
