"""Exact fitting on a balanced binary partition tree from signed noisy counts."""

from fractions import Fraction
from itertools import combinations_with_replacement


def _positive_int(value, name):
    if type(value) is not int or value < 1:
        raise ValueError(f"{name} must be a positive integer")


def _ratio(value):
    if isinstance(value, bool) or not isinstance(value, (int, Fraction)) or value < 1:
        raise ValueError("ratio must be an integer or Fraction at least one")
    return Fraction(value)


def books(grid, outputs, catalog=None):
    """Return a generator over the public books in length and tick order.

    With no explicit catalog, generate the complete grid one book at a time.
    An explicit list or tuple replaces that grid family. Repeated ticks within
    a book are allowed. Validate the entire collection before using any book.
    """
    _positive_int(grid, "grid")
    _positive_int(outputs, "outputs")
    if catalog is None:
        return (ticks for k in range(1, outputs + 1)
                for ticks in combinations_with_replacement(range(grid + 1), k))
    if not isinstance(catalog, (tuple, list)) or not catalog:
        raise ValueError("catalog must be a nonempty list or tuple of books")
    unique = set()
    for ticks in catalog:
        if (not isinstance(ticks, (tuple, list)) or not 1 <= len(ticks) <= outputs
                or any(type(t) is not int or not 0 <= t <= grid for t in ticks)
                or any(a > b for a, b in zip(ticks, ticks[1:]))):
            raise ValueError("Expected a nondecreasing book of permitted integer ticks")
        book = tuple(ticks)
        if book in unique:
            raise ValueError("Duplicate codebook in catalog")
        unique.add(book)
    ordered = sorted(unique, key=lambda book: (len(book), book))
    return (book for book in ordered)


def moments(ticks, grid, ratio, index):
    """Return the mean and second moment of the decoded randomized response."""
    _positive_int(grid, "grid")
    ratio = _ratio(ratio)
    if type(index) is not int or not 0 <= index < len(ticks):
        raise ValueError("index must select a codebook entry")
    if any(type(t) is not int or not 0 <= t <= grid for t in ticks):
        raise ValueError("each tick must be an integer between 0 and grid")
    # Multiplying response weights by the denominator gives integer weights.
    base = ratio.denominator
    extra = ratio.numerator - base
    weight = base * len(ticks) + extra
    first = base * sum(ticks) + extra * ticks[index]
    second = base * sum(t * t for t in ticks) + extra * ticks[index] ** 2
    return Fraction(first, weight * grid), Fraction(second, weight * grid**2)


def _tree(counts):
    """Heap numbering puts the root at 1 and the finest leaves at n,...,2n-1."""
    n = len(counts)
    if not n or n & (n - 1):
        raise ValueError("counts must have a positive power-of-two length")
    if any(not isinstance(row, (list, tuple)) or len(row) != 2
           or any(type(c) is not int for c in row) for row in counts):
        raise ValueError("each row must contain two integer counts")
    nodes = [None] * n + list(counts)
    for v in range(n - 1, 0, -1):
        a, b = nodes[2 * v]
        c, d = nodes[2 * v + 1]
        nodes[v] = (a + c, b + d)
    return nodes


def _prune(nodes, cap, ticks, grid, base, extra):
    """For this book, minimize integer loss numerators for each exact leaf count."""
    n = len(nodes) // 2
    zero = [t * t for t in ticks]
    one = [(grid - t) ** 2 for t in ticks]
    common0, common1 = base * sum(zero), base * sum(one)
    losses = [(common0 + extra * z, common1 + extra * o)
              for z, o in zip(zero, one)]
    # Row entry s stores (cost, choice). For s=1 the choice is the response
    # index. For s>1 it is the number of leaves in the left subtree.
    rows = [None] * (2 * n)
    for v in range(2 * n - 1, 0, -1):
        a, b = nodes[v]
        leaf = min((a * z + b * o, j) for j, (z, o) in enumerate(losses))
        row = [None, leaf]
        if v < n:
            left, right = rows[2 * v], rows[2 * v + 1]
            max_left, max_right = len(left) - 1, len(right) - 1
            for s in range(2, min(cap, max_left + max_right) + 1):
                lo, hi = max(1, s - max_right), min(s - 1, max_left)
                row.append(min((left[i][0] + right[s - i][0], i)
                               for i in range(lo, hi + 1)))
        rows[v] = row
    cost, leaves = min((rows[1][s][0], s) for s in range(1, len(rows[1])))
    return cost, leaves, rows


def _segments(rows, leaves):
    result = []

    def visit(v, start, end, s):
        choice = rows[v][s][1]
        if s == 1:
            result.append([start, end, choice])
            return
        mid = (start + end) // 2
        visit(2 * v, start, mid, choice)
        visit(2 * v + 1, mid, end, s - choice)

    visit(1, 0, len(rows) // 2, leaves)
    return result


def optimize(counts, leaf_cap, grid, outputs, ratio, *, catalog=None):
    """Fit a pruning, index assignment and decoder on the public tick grid.

    Counts are (target-zero, target-one) pairs in finest-leaf order. The
    objective is total expected squared loss, with negative counts retained.
    An explicit catalog restricts the search to those public codebooks.
    Ties prefer fewer leaves, then shorter books, then lexicographic tick order.
    Segments give the start, exclusive end and assigned zero-based index.
    """
    _positive_int(leaf_cap, "leaf_cap")
    candidates = books(grid, outputs, catalog)
    ratio = _ratio(ratio)
    nodes = _tree(counts)
    base = ratio.denominator
    extra = ratio.numerator - base
    best = None
    for ticks in candidates:
        k = len(ticks)
        denominator = (k * base + extra) * grid**2
        cost, leaves, rows = _prune(nodes, leaf_cap, ticks, grid, base, extra)
        key = (Fraction(cost, denominator), leaves, k, ticks)
        if best is None or key < best:
            best = key
            segments = _segments(rows, leaves)
    return {"ticks": list(best[3]), "segments": segments, "objective": str(best[0])}
