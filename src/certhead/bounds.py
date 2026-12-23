"""Rational, outward numerical bounds for Sections 4-7. No float tail decisions."""
from fractions import Fraction as F
from functools import lru_cache
from math import comb, isqrt
from collections import Counter

def clip(v):
    return min(F(1), max(F(0), F(v)))


def ceil(x):
    return -(-x.numerator // x.denominator)


def _atanh(z):
    # 2 atanh(z) with 0 <= z <= 1/3. Sum a positive series and bound
    # the omitted positive terms by a geometric series.
    total = F(0)
    term = 2*z
    for i in range(22):
        total += term / (2*i+1)
        term *= z*z
    return total, total + term/(45*(1-z*z))


_LOG2 = _atanh(F(1,3))


@lru_cache(maxsize=1024)
def log_bracket(x):
    """Rational enclosure of ln(x), x>=1. Reduce to [1,2] before series."""
    x = F(x)
    if x < 1:
        raise ValueError("Log bound requires an argument >= 1")
    k = x.numerator.bit_length() - x.denominator.bit_length()
    if x < 1 << k:
        k -= 1
    u = x / (1 << k)
    a,b = _atanh((u-1)/(u+1))
    return a + k*_LOG2[0], b + k*_LOG2[1]


def sampling(n, multiplier, delta, correction=1):
    """sqrt(correction ln(multiplier/delta)/(2n)), rounded up."""
    if type(n) is not int or n < 1 or multiplier < 1 or not 0 < delta < 1 or not 0 < correction <= 1:
        raise ValueError("Invalid concentration parameters")
    x = log_bracket(F(multiplier)/F(delta))[1]*F(correction)/(2*n)
    return F(isqrt(x.numerator*10**28 // x.denominator)+1, 10**14)


def radius(beta, coordinates, delta):
    """Integer t proving 2p beta^(t+1)/(1+beta) <= delta."""
    b,d = F(beta), F(delta)
    if not 0 < b < 1 or type(coordinates) is not int or coordinates<1 or not 0 < d < 1:
        raise ValueError("Invalid geometric tail parameters")
    a = log_bracket(2*coordinates/((1+b)*d))[1]
    c = log_bracket(1/b)[0]
    return max(0, ceil(a/c)-1)


def release_radius(params, delta):
    """Simultaneous integer-coordinate error. Flooring preserves [-t,t] for integer t."""
    p = params["coordinates"]
    if "rate" in params:
        if not 0 < F(delta) < 1 or F(params["rate"]) <= 0:
            raise ValueError("Invalid Laplace tail parameters")
        return ceil(log_bracket(F(p)/F(delta))[1]/F(params["rate"]))
    return radius(params["beta"],p,delta)


def grid_requirement(m, r):
    r = F(r)
    if r == 1:
        return 1
    return min(m, max(2, ceil((r*r+3)/2)-1))


def grid_allowance(spec):
    required=grid_requirement(spec.max_leaves,spec.ratio)
    if spec.max_outputs < required:
        return None
    if spec.catalog is not None:
        # Contract has already verified uniqueness and nondecreasing grid membership.
        counts=Counter(map(len,spec.catalog))
        if any(counts[k]!=comb(spec.grid+k,k) for k in range(1,required+1)):
            return None
    return F(1,4*spec.grid**2)


def family_size(depth, cap, grid, outputs, catalog=None):
    """Both Eq. 12 Catalan upper bound and tree-specific description count."""
    shapes = [0,1]
    for level in range(depth):
        old = shapes
        shapes = [0,1]
        for s in range(2,min(1 << (level+1),cap)+1):
            shapes.append(sum(old[i]*old[s-i] for i in range(max(1,s-len(old)+1),min(s,len(old)))))
    num=Counter(map(len,catalog)) if catalog is not None else None
    counts = [comb(grid+k,k) if num is None else num[k] for k in range(1,outputs+1)]
    catalan = exact = 0
    for s in range(1,cap+1):
        assignments = sum(num*k**s for k,num in enumerate(counts,1))
        exact += shapes[s]*assignments
        catalan += comb(2*s-2,s-1)//s * assignments
    return {"codebooks":sum(counts),"tree_descriptions":exact,"catalan_upper":catalan}


def optimum_record(spec, lower, upper, fit_upper, train_upper=None, paired=None, gain=None,
                   benchmark="finite"):
    """Separate the finite, all-summary and original-representation benchmarks."""
    target = spec.gain if gain is None else F(gain)
    h = grid_allowance(spec)
    ass = clip(fit_upper-lower)
    if paired is not None:
        ass = min(ass,clip(paired))
    excess = min(ass,train_upper) if train_upper is not None else ass
    expanded = None if h is None else clip(excess+h)
    summary_lower = None if h is None else clip(lower-h)
    if benchmark == "summaries" and expanded is None:
        raise ValueError("Grid too short for the all-summary benchmark")
    relevant = expanded if benchmark == "summaries" else excess
    # W*<=Var(Y)<=1/4. Only use a smaller gap when explicitly supplied
    # with a public justification. No implication that the gap is zero.
    gap = min(F(1,4),spec.summary_gap) if spec.summary_gap is not None else F(1,4)
    if spec.ratio==1:
        gap=F(0)
    original = clip(fit_upper) if expanded is None else min(clip(fit_upper),clip(expanded+gap))
    return {
        "family_lower":str(lower),"family_upper":str(upper),
        "training_upper":None if train_upper is None else str(clip(train_upper)),
        "assessment_upper":str(ass),"excess_upper":str(excess),
        "summary_optimum_lower":None if summary_lower is None else str(summary_lower),
        "summary_upper":None if expanded is None else str(expanded),
        "summary_privacy":"log("+str(spec.ratio)+")",
        "full_representation_excess_upper":str(original),
        "summary_gap_allowance":str(gap),
        "gap_basis":("Input-independent channel at zero privacy budget" if spec.ratio==1 else
                     spec.gap_basis if spec.summary_gap is not None else "Universal variance bound"),
        "grid_penalty":None if h is None else str(h),
        "max_outputs":spec.max_outputs,
        "required_outputs":grid_requirement(spec.max_leaves,spec.ratio),
        "benchmark":benchmark,"gain":None if target is None else str(target),
        "gain_decision":("NOT_REQUESTED" if target is None else
                         "EXCLUDED" if relevant < target else "UNRESOLVED"),
    }
