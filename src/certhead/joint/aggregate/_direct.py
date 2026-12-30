"""Exact finite verification by enumeration of messages and instructions.

The verifier uses no routines from the principal assessment implementation.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import lcm, prod
import re


_KEYS = ("L", "c", "P", "D", "X", "C", "H")
_OUTCOMES = ((0, 0), (1, 1), (1, 0), (0, 1))
_FIVE = range(5)


def _require(condition, message):
    if not condition:
        raise ValueError("Direct check: " + message)


def _vector(row, n):
    _require(type(row) in (list, tuple) and len(row) == n, "unexpected vector")
    return tuple(row)


def _integers(row, n, upper=None):
    xs = _vector(row, n)
    _require(all(type(x) is int and 0 <= x and (upper is None or x <= upper)
                 for x in xs), "integer outside the permitted range")
    return xs


def _prob(x):
    _require(type(x) in (F, int) or
             (type(x) is str and len(x) <= 120 and
              re.fullmatch(r'[0-9]+(?:/[1-9][0-9]*)?', x)),
             "exact probability required")
    y = F(x)
    _require(0 <= y <= 1, "invalid probability")
    return y


def _inspect(law, paired):
    """Check the whole instruction, including unused positions and skip."""
    n = 10 if paired else 5
    comparisons = 0
    for bits, row in law.items():
        for j in range(n):
            other = bits[:j] + (1-bits[j],) + bits[j+1:]
            neighbor = law[other]
            if not bits[j] and not paired:
                _require(neighbor[5] <= row[5], "use decreases with eligibility")
            for x, y in zip(row, neighbor, strict=True):
                _require(x <= 4*y, "instruction violates factor four")
                comparisons += 1
    _require(comparisons == (102400 if paired else 960), "comparison count")
    return comparisons


@lru_cache(maxsize=32)
def _law(mask, p, q, paired):
    _require(p[0] == q[5] == 0, "nonzero entry for an absent status")
    scale = lcm(*(v.denominator for v in p+q))
    rows = {}
    for bits in product((0, 1), repeat=5):
        h = sum(bits)
        _require(h in (0, 5) or p[h] >= q[h], "priority")
        row = tuple(int(scale*(p[h] if bit else q[h])) for bit in bits)
        mass = sum(row)
        _require(2*mass <= scale, "batch capacity")
        _require(not paired or 2*mass == scale, "paired capacity requires half per group")
        rows[bits] = row + (scale-mass,)
    if paired:
        # The only possible actions select one of ten positions. A selected
        # position in the other batch is the skip event of the focal batch.
        law = {a+b: rows[a][:5]+rows[b][:5] for a,b in product(rows, repeat=2)}
        _require(all(sum(line) == scale for line in law.values()), "block normalization")
    else:
        law = rows
    count = _inspect(law, paired)

    # For each joint message and instruction, only the changed position
    # contributes a different channel weight. The nine (or four) other
    # factors are strictly positive and cancel. Keep the action factor to
    # include all zero-probability actions in the directed comparisons.
    weights = ((4,1),(1,4))
    joint = 0
    n = 10 if paired else 5
    for z in product((0, 1), repeat=n):
        action = law[tuple(mask[report] for report in z)]
        for report in z:
            for val in action:
                a, b = (val*w for w in weights[report])
                _require(a <= 4*b and b <= 4*a, "joint observation")
                joint += 2
    _require(joint == 2*count, "joint comparison count")

    # The probability of each action in a paired block is independent of
    # the other group's flags. Marginalizing its five possible calls
    # recovers the displayed skip probability in the focal group.
    messages = tuple((z, rows[tuple(mask[i] for i in z)])
                     for z in product((0, 1), repeat=5))
    return scale, messages, count, joint


def _parse(rule, paired):
    _require(type(paired) is bool, "boolean schedule flag required")
    _require(type(rule) is dict and {"bits", "ticks", "mask", "p", "q"} <= rule.keys(),
             "missing instruction fields")
    bits, ticks, mask = (_integers(rule[k], 2, v) for k,v in
                         (("bits", 1), ("ticks", 4), ("mask", 1)))
    _require(bits == mask == (0, 1), "expected identity assignment and eligibility")
    _require(ticks[0] < ticks[1], "increasing decoder required")
    p, q = (tuple(_prob(i) for i in _vector(rule[k], 6)) for k in ("p", "q"))
    return ticks, _law(mask, p, q, paired)


def check_law(rule, paired=False):
    """Validate capacity, priority and privacy, returning directed check counts."""
    _, (_, _, count, joint) = _parse(rule, paired)
    n = 10 if paired else 5
    return dict(positions=n, eligibility_vectors=2**n, actions=10 if paired else 6,
                instruction_checks=count, joint_checks=joint)


def _masses(group):
    rows = [_integers(row, 4) for row in _vector(group, 2)]
    n = sum(map(sum, rows))
    _require(n > 0, "empty group")
    # Entry z,i is 5*n times the probability of reporting z and having
    # paired loss category i. First accumulate the joint mass for this
    # register rather than deriving any conditional selection rate.
    counts = tuple(tuple(4*same+other for same,other in
                         zip(rows[z], rows[1-z], strict=True)) for z in (0,1))
    total = tuple(map(sum, counts))
    _require(sum(total) == 5*n, "report normalization")
    return counts, total, 5*n


def mixed(rule, groups, paired=False):
    """Exact per-request quantities for j=0,...,5 positions of the second group."""
    ticks, (scale, messages, _, _) = _parse(rule, paired)
    left, right = map(_masses, _vector(groups, 2))
    results = []
    for j in range(6):
        # Fix one order within the batch. The action is permutation
        # equivariant and the focal request is uniformly selected.
        domains = [left]*(5-j) + [right]*j
        denom = 5*scale*prod(d[2] for d in domains)
        norm = sq16 = calls = primary = diff = missed = fixes = harms = 0
        for z, row in messages:
            totals = [d[1][msg] for d,msg in zip(domains, z, strict=True)]
            for i, msg in enumerate(z):
                other = prod(totals[k] for k in _FIVE if k != i)
                masses = domains[i][0][msg]
                for action, rate in enumerate(row):
                    for units, (y, w) in zip(masses, _OUTCOMES, strict=True):
                        freq = other*rate*units
                        norm += freq
                        sq16 += freq*(ticks[msg]-4*y)**2
                        primary += freq*y
                        diff += freq*(y-w)
                        if i == action:
                            calls += freq
                            if msg:
                                fixes += freq*y*(1-w)
                                harms += freq*w*(1-y)
                        else:
                            missed += freq*y
        _require(norm == denom, "batch normalization")
        _require(10*calls <= denom, "mean use limit")
        _require(not paired or 10*calls == denom, "paired use")
        _require(0 <= fixes+harms <= calls, "substitution mass")
        values = [F(sq16, 16*denom)] + [F(v,denom) for v in
                  (calls, primary, diff, missed, fixes, harms)]
        results.append(dict(zip(_KEYS, values, strict=True)))
    return results


def _number(x):
    _require(type(x) in (int, F), "integer or Fraction required")
    return F(x)


def _support(arms, value, boundary, left):
    """Eliminate a slope s and find a mixture t of two supporting arms.

    At count j require y_j + t(x_j-y_j) >= value + s(j-boundary).
    The mean constraint makes the expected correction on the right
    nonnegative for s >= 0 at a lower boundary or s <= 0 at an upper one.
    """
    lower, upper, constraints = [], [], []
    (lower if left else upper).append((F(0), F(0)))
    for j, terms in enumerate(arms):
        offset = j-boundary
        b, a = terms[-1]-value, terms[0]-terms[-1]
        if offset:
            (lower if offset < 0 else upper).append((b/offset, a/offset))
        else:
            constraints.append((b, a))
    for (b0,a0), (b1,a1) in product(lower, upper):
        constraints.append((b1-b0, a1-a0))
    low, high = F(0), F(1)
    for b, a in constraints:   # b + a*t >= 0
        if a > 0:
            low = max(low, -b/a)
        elif a < 0:
            high = min(high, -b/a)
        elif b < 0:
            return False
    return low <= high


def check_bound(arms, v, w, lo=F(5,4), hi=F(15,4)):
    """Verify a sharp minimum of one or two affine arms over count laws.

    lo and hi bound the mean number of second-group positions, not a fraction.
    First verify attainment by w, then a dual lower bound for all feasible laws.
    """
    rows = _vector(arms, 6)
    _require(type(rows[0]) in (list, tuple) and len(rows[0]) in (1,2), "arm count")
    lines = [tuple(map(_number, _vector(row, len(rows[0])))) for row in rows]
    value = _number(v)
    law = list(map(_number, _vector(w, 6)))
    _require(min(law) >= 0 and sum(law) == 1, "invalid witness law")
    mean = sum(j*p for j,p in enumerate(law))
    lo, hi = _number(lo), _number(hi)
    _require(0 <= lo <= mean <= hi <= 5, "mean outside the count bounds")
    attained = max(sum(p*z for p,z in zip(law, arm, strict=True))
                   for arm in zip(*lines, strict=True))
    _require(attained == value, "witness does not attain the claim")
    _require(_support(lines, value, lo, True) or _support(lines, value, hi, False),
             "no supporting lower bound")
    return True
