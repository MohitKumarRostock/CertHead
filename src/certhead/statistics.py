"""Integer releases and exact minimization of the reduced objective.

The public sample size and target scale Q give every released integer the
same normalizer n * Q**2. The shared assessment second moment is separate
from the pruning objective, even when noisy nodes disagree with their children.
"""

from fractions import Fraction

from .optimizer import _positive_int, _ratio, _segments, _tree, books
from .privacy import beta, laplace_noise, noise, rounded


def _shape(leaves, Q, layout):
    _positive_int(leaves, "leaves")
    _positive_int(Q, "Q")
    if leaves & (leaves - 1):
        raise ValueError("leaves must be a power of two")
    if layout == "nodes":
        return 2 * leaves - 1, leaves.bit_length()
    if layout == "leaves":
        return leaves, 1
    raise ValueError("layout must be 'nodes' or 'leaves'")


def _derived_second(Q, layout):
    return Q == 1 and layout == "leaves"


def parameters(leaves, Q, budget, assessment, layout, mechanism="geometric"):
    """Public replacement sensitivity, release dimension and noise parameter."""
    count, path = _shape(leaves, Q, layout)
    if type(assessment) is not bool:
        raise ValueError("assessment must be a boolean")
    budget = Fraction(budget)
    if budget <= 0:
        raise ValueError("budget must be positive")
    separate = assessment and not _derived_second(Q, layout)
    # Each record contributes Q**2 on each released node of its path.
    # Replacing one record changes the single second moment by at most Q**2.
    sensitivity = (2 * path + int(separate)) * Q**2
    params = {"sensitivity": sensitivity, "coordinates": 2 * count + int(separate)}
    if mechanism == "geometric":
        params["beta"] = str(beta(sensitivity, budget))
    elif mechanism == "laplace":
        params["rate"] = str(budget / sensitivity)
    else:
        raise ValueError("mechanism must be 'geometric' or 'laplace'")
    return params


def release(records, *, leaves, Q, budget, assessment, layout, mechanism="geometric"):
    """Privatize (finest leaf, target) records at a fixed public sample size.

    Pairs are in breadth-first order for 'nodes' and left-to-right order for
    'leaves'. Noise is independent across released integers, including T.
    The Laplace option floors the continuous noisy sums in integer units.
    Q = 2**1074 preserves all binary64 targets in [0, 1] exactly.
    """
    params = parameters(leaves, Q, budget, assessment, layout, mechanism)
    if mechanism == "laplace":
        draw, p = laplace_noise, Fraction(params["rate"])
    else:
        draw, p = noise, Fraction(params["beta"])
    pairs = [[0, 0] for _ in range(leaves)]
    n = total = 0
    for index, y in records:
        if type(index) is not int or not 0 <= index < leaves:
            raise ValueError("Invalid finest leaf index")
        y = Fraction(y)
        if not 0 <= y <= 1:
            raise ValueError("Target must be in [0, 1]")
        j = rounded(Q * y)
        pairs[index][0] += Q * (Q - j)
        pairs[index][1] += Q * j
        total += j * j
        n += 1
    if not n:
        raise ValueError("At least one record is required")
    if layout == "nodes":
        # Aggregate before adding independent noise to each node.
        pairs = _tree(pairs)[1:]
    noisy_pairs = [[a + draw(p), b + draw(p)] for a, b in pairs]
    separate = assessment and not _derived_second(Q, layout)
    return {"n": n, "pairs": noisy_pairs, "T": total + draw(p) if separate else None}


def _normalizer(stats, Q):
    _positive_int(stats["n"], "n")
    _positive_int(Q, "Q")
    return stats["n"] * Q**2


def second(stats, *, Q, layout):
    """Return the normalized assessment second moment, with no clipping."""
    scale = _normalizer(stats, Q)
    if layout not in ("nodes", "leaves"):
        raise ValueError("Unknown layout")
    if _derived_second(Q, layout):
        # For a binary target, Y**2 = Y. Every finest leaf occurs exactly once.
        value = sum(b for _, b in stats["pairs"])
    else:
        value = stats["T"]
    if type(value) is not int:
        raise ValueError("An assessment second moment is required")
    return Fraction(value, scale)


def _nodes(stats, leaves, Q, layout):
    """One-based heap. Only reconstruct parents for a finest-leaf release."""
    count, _ = _shape(leaves, Q, layout)
    pairs = stats["pairs"]
    if len(pairs) != count:
        raise ValueError("Number of released pairs does not match the public layout")
    if layout == "leaves":
        return _tree(pairs)
    if any(not isinstance(row, (list, tuple)) or len(row) != 2
           or any(type(x) is not int for x in row) for row in pairs):
        raise ValueError("Expected pairs of integer sums")
    return [None] + list(pairs)


def _weights(ticks, grid, ratio):
    """Integer numerators for nu and w = nu - 2*mu with a common denominator."""
    base = ratio.denominator
    extra = ratio.numerator - base
    total = base * len(ticks) + extra
    first = base * sum(ticks)
    second_sum = base * sum(t * t for t in ticks)
    weights = []
    for t in ticks:
        nu = second_sum + extra * t * t
        w = nu - 2 * grid * (first + extra * t)
        weights.append((nu, w))
    return weights, total * grid**2


def _prune_reduced(nodes, leaf_cap, weights):
    """Minimize signed reduced cost for each subtree and exact leaf count."""
    n = len(nodes) // 2
    rows = [None] * len(nodes)
    for v in range(len(nodes) - 1, 0, -1):
        a, b = nodes[v]
        # For a one-leaf subtree the choice is the assigned response index.
        leaf = min((a * nu + b * w, j) for j, (nu, w) in enumerate(weights))
        row = [None, leaf]
        if v < n:
            left, right = rows[2 * v], rows[2 * v + 1]
            nl, nr = len(left) - 1, len(right) - 1
            for s in range(2, min(leaf_cap, nl + nr) + 1):
                # For s > 1 the choice is the number of leaves on the left.
                lo, hi = max(1, s - nr), min(s - 1, nl)
                row.append(min((left[i][0] + right[s-i][0], i)
                               for i in range(lo, hi + 1)))
        rows[v] = row
    cost, size = min((rows[1][s][0], s) for s in range(1, len(rows[1])))
    return cost, size, rows


def solve(stats, *, leaves, Q, layout, leaf_cap, grid, outputs, ratio, catalog=None):
    """Find the minimum normalized reduced objective over the public codebooks.

    An explicit catalog replaces the complete grid family.
    Ties prefer fewer retained leaves, shorter books, then smaller tick tuples.
    Within a fixed table entry they prefer the lowest index or left leaf count.
    """
    _positive_int(leaf_cap, "leaf_cap")
    candidates = books(grid, outputs, catalog)
    ratio = _ratio(Fraction(ratio))
    nodes = _nodes(stats, leaves, Q, layout)
    scale = _normalizer(stats, Q)
    best = None
    for ticks in candidates:
        weights, denominator = _weights(ticks, grid, ratio)
        cost, size, rows = _prune_reduced(nodes, leaf_cap, weights)
        key = (Fraction(cost, denominator * scale), size, len(ticks), ticks)
        if best is None or key < best:
            best = key
            segments = _segments(rows, size)
    return {"ticks": list(best[3]), "segments": segments, "objective": str(best[0])}


def evaluate(stats, head, *, leaves, Q, layout):
    """Evaluate a fixed pruning on released sums. Add second() for total risk."""
    nodes = _nodes(stats, leaves, Q, layout)
    scale = _normalizer(stats, Q)
    ticks, grid = head["ticks"], head["grid"]
    _positive_int(grid, "grid")
    if not ticks or any(type(t) is not int or not 0 <= t <= grid for t in ticks):
        raise ValueError("Invalid decoder ticks")
    weights, denominator = _weights(ticks, grid, _ratio(Fraction(head["ratio"])))
    cost = cursor = 0
    for start, end, index in head["segments"]:
        if (any(type(x) is not int for x in (start, end, index))
                or start != cursor or not start < end <= leaves
                or not 0 <= index < len(ticks)):
            raise ValueError("Invalid or noncontiguous pruning segment")
        width = end - start
        if width & (width - 1) or start % width:
            raise ValueError("Pruning segment must correspond to a tree node")
        a, b = nodes[(leaves + start) // width]
        nu, w = weights[index]
        cost += a * nu + b * w
        cursor = end
    if cursor != leaves:
        raise ValueError("Pruning must cover every finest leaf")
    return Fraction(cost, denominator * scale)
