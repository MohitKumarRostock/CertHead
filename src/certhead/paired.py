"""Binary finite-pool comparisons from one noisy assessment histogram.

Implements the paired bounds and stopping rules of Kumar & Kargaran,
arXiv:2612.36569v1, Section 6. No record access, noise generation or
calibration occurs here. Coverage requires a simultaneous count error
bound for the stated target, sampling design and release.
"""

from copy import deepcopy
from fractions import Fraction as F

from .optimizer import books, optimize


def _positive(value, name):
    if type(value) is not int or value < 1:
        raise ValueError(f"{name} must be a positive integer")


def _rational(value, name, minimum=0):
    if isinstance(value, bool) or not isinstance(value, (int, F)) or value < minimum:
        raise ValueError(f"{name} must be an integer or Fraction at least {minimum}")
    return F(value)


def validate_anchor(anchor, n_leaves, leaf_cap, grid, outputs, *, catalog=None):
    """Check membership in the given balanced tree and public decoder catalog.

    A model is specified by ticks and segments only. The tree, grid and channel
    are common to every model. A stored optimizer objective is never trusted.
    """
    for name, x in (("n_leaves", n_leaves), ("leaf_cap", leaf_cap),
                    ("grid", grid), ("outputs", outputs)):
        _positive(x, name)
    if n_leaves & (n_leaves - 1):
        raise ValueError("The number of finest leaves must be a power of two")
    if not isinstance(anchor, dict):
        raise ValueError("Expected a model with ticks and segments")
    ticks = anchor.get("ticks")
    if (not isinstance(ticks, (tuple, list)) or not 1 <= len(ticks) <= outputs
            or any(type(t) is not int or not 0 <= t <= grid for t in ticks)
            or any(x > y for x, y in zip(ticks, ticks[1:]))):
        raise ValueError("Expected a nondecreasing book of permitted integer ticks")
    if catalog is not None and tuple(ticks) not in books(grid, outputs, catalog):
        raise ValueError("Anchor codebook is outside the explicit catalog")
    segments = anchor.get("segments")
    if not isinstance(segments, (tuple, list)) or not 1 <= len(segments) <= leaf_cap:
        raise ValueError("Anchor must have between one and leaf_cap segments")
    cursor = 0
    for segment in segments:
        if (not isinstance(segment, (tuple, list)) or len(segment) != 3
                or any(type(v) is not int for v in segment)):
            raise ValueError("Each segment needs integer start, end and index")
        start, end, index = segment
        size = end - start
        # Aligned dyadic intervals are exactly the nodes of this complete tree.
        if (start != cursor or end > n_leaves or size <= 0
                or size & (size - 1) or start % size):
            raise ValueError("Segments must form an ordered binary tree pruning")
        if not 0 <= index < len(ticks):
            raise ValueError("Anchor index outside the codebook")
        cursor = end
    if cursor != n_leaves:
        raise ValueError("Anchor segments must cover all finest leaves")


def _losses(ticks, grid, ratio):
    """One integer loss pair per response index and their shared denominator."""
    b = ratio.denominator
    extra = ratio.numerator - b
    z0 = b * sum(t * t for t in ticks)
    z1 = b * sum((grid - t) ** 2 for t in ticks)
    costs = [(z0 + extra * t * t, z1 + extra * (grid - t) ** 2) for t in ticks]
    return costs, grid**2 * (b * len(ticks) + extra)


def _coefficients(anchor, grid, ratio):
    costs, denom = _losses(anchor["ticks"], grid, ratio)
    rows = [costs[j] for lo, hi, j in anchor["segments"] for _ in range(lo, hi)]
    return rows, denom


def _terminal_scores(counts, width, anchor_rows, anchor_den, costs, den):
    """Compute both paired objectives in count units on a common integer scale.

    For one assigned index, add signed differences times noisy counts and
    absolute differences times width. Take absolute values BEFORE merging
    finest leaves. The anchor can assign different actions inside a merged node.
    """
    d = len(counts)
    lower, upper = [None] * (2 * d), [None] * (2 * d)
    centers, radii = [0] * (2 * d), [0] * (2 * d)
    for j, (z0, z1) in enumerate(costs):
        for v, ((c0, c1), (a0, a1)) in enumerate(zip(counts, anchor_rows), d):
            x = a0 * den - z0 * anchor_den
            y = a1 * den - z1 * anchor_den
            centers[v] = width.denominator * (x * c0 + y * c1)
            radii[v] = width.numerator * (abs(x) + abs(y))
        for v in range(d - 1, 0, -1):
            centers[v] = centers[2 * v] + centers[2 * v + 1]
            radii[v] = radii[2 * v] + radii[2 * v + 1]
        for v in range(1, 2 * d):
            lo, hi = centers[v] - radii[v], centers[v] + radii[v]
            if j == 0 or lo > lower[v][0]:
                lower[v] = (lo, j)
            if j == 0 or hi > upper[v][0]:
                upper[v] = (hi, j)
    return lower, upper


def _maximize(terminal, cap):
    """Backpointers are terminal indices at s=1 and left leaf counts otherwise."""
    d = len(terminal) // 2
    rows = [None] * (2 * d)
    for v in range(2 * d - 1, 0, -1):
        row = [None, terminal[v]]
        if v < d:
            left, right = rows[2 * v], rows[2 * v + 1]
            a, b = len(left) - 1, len(right) - 1
            for s in range(2, min(cap, a + b) + 1):
                splits = range(max(1, s - b), min(a, s - 1) + 1)
                # max returns the first maximizer, hence the smallest split.
                row.append(max(((left[i][0] + right[s-i][0], i) for i in splits),
                               key=lambda pair: pair[0]))
        rows[v] = row
    leaves = max(range(1, len(rows[1])), key=lambda s: rows[1][s][0])
    return rows[1][leaves][0], leaves, rows


def _witness(ticks, leaves, rows):
    segments = []

    def visit(v, lo, hi, s):
        j = rows[v][s][1]
        if s == 1:
            segments.append([lo, hi, j])
        else:
            mid = (lo + hi) // 2
            visit(2 * v, lo, mid, j)
            visit(2 * v + 1, mid, hi, s - j)

    visit(1, 0, len(rows) // 2, leaves)
    return {"ticks": list(ticks), "segments": segments}


def paired_bounds(counts, n, width, leaf_cap, grid, outputs, ratio, anchor, *, catalog=None):
    """Bound the largest risk reduction over this finite family relative to anchor.

    counts contains signed (noisy_zero, noisy_one) pairs in finest-leaf order.
    n is the original assessment size, never the sum of noisy counts. width is
    omega in count units. On the joint event, every count differs from n times
    its target proportion by at most width. ratio is the response weight ratio.
    An explicit catalog restricts both the anchor and the competing predictors.

    The two endpoint strings represent exact fractions, clipped to [0,1] after
    maximization. The witnesses attain the respective *unclipped* maxima.
    The upper witness need not improve on the anchor. No grid allowance is
    included here.
    """
    _positive(n, "n")
    width = _rational(width, "width")
    ratio = _rational(ratio, "ratio", 1)
    if (not isinstance(counts, (tuple, list))
            or any(not isinstance(row, (tuple, list)) or len(row) != 2
                   or any(type(c) is not int for c in row) for row in counts)):
        raise ValueError("Expected signed integer pairs for the finest leaves")
    validate_anchor(anchor, len(counts), leaf_cap, grid, outputs, catalog=catalog)
    anchor_rows, anchor_den = _coefficients(anchor, grid, ratio)
    best, result = {}, {}
    for ticks in books(grid, outputs, catalog):
        costs, den = _losses(ticks, grid, ratio)
        scale = n * width.denominator * anchor_den * den
        scores = _terminal_scores(counts, width, anchor_rows, anchor_den, costs, den)
        for side, terminal in zip(("lower", "upper"), scores):
            value, leaves, rows = _maximize(terminal, leaf_cap)
            gain = F(value, scale)
            key = (-gain, leaves, len(ticks), ticks)
            if side not in best or key < best[side]:
                best[side] = key
                result[side] = str(min(F(1), max(F(0), gain)))
                result[side + "_witness"] = _witness(ticks, leaves, rows)
    return result


def paired_rules(counts, n, width, leaf_cap, grid, outputs, ratio, anchor,
                 gamma, allowance=0, *, catalog=None):
    """Evaluate rules 0 and 2 without accessing reserved training records.

    gamma must be positive. The default allowance is zero for the finite grid.
    Set a nonzero value only with an independently justified approximation
    bound. Each rule reports its chosen anchor and B(anchor) + allowance.
    A true train flag describes the prescribed branch, not proof of benefit.
    """
    gamma = _rational(gamma, "gamma")
    if not gamma:
        raise ValueError("gamma must be positive")
    allowance = _rational(allowance, "allowance")
    args = counts, n, width, leaf_cap, grid, outputs, ratio
    public = paired_bounds(*args, anchor, catalog=catalog)
    fit = optimize(counts, leaf_cap, grid, outputs, ratio, catalog=catalog)
    if _coefficients(anchor, grid, F(ratio)) == _coefficients(fit, grid, F(ratio)):
        assessment = deepcopy(public)
    else:
        assessment = paired_bounds(*args, fit, catalog=catalog)

    def decision(name, bound):
        upper = F(bound["upper"]) + allowance
        return {"anchor": name, "upper": str(upper), "train": upper >= gamma}

    rule0 = decision("public", public)
    # Compare clipped finite bounds. The common allowance does not affect ties.
    if F(assessment["upper"]) < F(public["upper"]):
        rule2 = decision("assessment", assessment)
    else:
        rule2 = rule0.copy()
    return {"public": public, "assessment": assessment, "fit": fit,
            "rule0": rule0, "rule2": rule2}
