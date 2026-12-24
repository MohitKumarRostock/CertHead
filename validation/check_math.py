"""Phase 1 reference for V3. No CertHead imports, data downloads or private releases.

Use an independently derived solution before reading this file if you are
submitting an independent calculation. The public inputs and the evaluation
criteria are in docs/validation.md, experiment V3.
"""
from fractions import Fraction as F
from itertools import combinations, combinations_with_replacement
from math import factorial
import json


def partitions(leaves):
    """Enumerate boundaries. Only aligned, power-of-two blocks are tree nodes."""
    for cuts in combinations(range(1, 8), leaves - 1):
        bounds = (0, *cuts, 8)
        cells = list(zip(bounds, bounds[1:]))
        if all(b-a in (1, 2, 4, 8) and a % (b-a) == 0 for a, b in cells):
            yield cells


def finite_law():
    weights = (1, 1, 2, 0, 2, 0, 1, 1)
    labels = (0, 0, 1, 1, 0, 0, 1, 1)
    # Everything is in tenths. Even ticks are fifths, 5 is the extra singleton.
    catalog = [(5,)] + [book for k in range(1, 5)
                       for book in combinations_with_replacement(range(0, 11, 2), k)]
    best = [F(1)] * 4
    for book in catalog:
        k = len(book)
        # For a fixed decoder and partition, each leaf's index can be
        # minimized separately. Sum losses over outputs before minimizing.
        errors = [[sum((4 if z == j else 1) * (t - 10*y)**2
                       for z, t in enumerate(book)) for y in (0, 1)]
                  for j in range(k)]
        denominator = sum(weights) * (k + 3) * 100
        for s in range(1, 5):
            for cells in partitions(s):
                numerator = 0
                for start, stop in cells:
                    numerator += min(sum(weights[i] * row[labels[i]]
                                         for i in range(start, stop)) for row in errors)
                best[s-1] = min(best[s-1], F(numerator, denominator))
    risks = [min(best[:cap]) for cap in range(1, 5)]
    if len(catalog) != 210 or risks != [F(1, 4), F(1, 4), F(57, 250), F(4, 25)]:
        raise ValueError("Finite-law risk mismatch")
    return list(map(str, risks))


def industrial_channel(k):
    rows = [[F(369 if i == j else 50, 369 + 50 * (k-1))
             for j in range(k)] for i in range(k)]
    max_ratio = max(max(col) / min(col) for col in zip(*rows))
    # Positive Taylor terms give a rational lower bound for exp(2).
    lower = sum(F(2**i, factorial(i)) for i in range(10))
    if not all(sum(row) == 1 for row in rows) or not max_ratio == F(369, 50) < lower:
        raise ValueError("Channel check failed")
    return {"outputs": k, "row_sums": list(map(lambda r: str(sum(r)), rows)),
            "max_likelihood_ratio": str(max_ratio)}


if __name__ == "__main__":
    print(json.dumps({"risk_by_cap": finite_law(),
                      "channels": [industrial_channel(k) for k in (2, 3)]}, indent=2))
