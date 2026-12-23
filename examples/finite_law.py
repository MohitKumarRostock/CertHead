"""Reproduce Table 1 of Kumar & Kargaran, arXiv:2612.36569v1.

Run "python -m examples.finite_law" from the project root. This is a
deterministic calculation on a known probability law. It accesses no
protected data and draws no noise.

The fixture and reference solutions are pinned here:
https://github.com/MohitKumarRostock/certified-private-task-adaptation/blob/fe20e938ebb77215d01a4341c9e207f865d810cc/results/tree_checks_result.json
https://github.com/MohitKumarRostock/certified-private-task-adaptation/blob/fe20e938ebb77215d01a4341c9e207f865d810cc/docs/experiments.md#exact-finite-law-fixtures
"""

from fractions import Fraction as F

from certhead.optimizer import books, optimize


# H = 0,...,7 in the public tree's finest-leaf order. Keep both zero-mass
# cells because deleting them would change the tree and its prunings.
WEIGHTS = (1, 1, 2, 0, 2, 0, 1, 1)
TARGETS = (0, 0, 1, 1, 0, 0, 1, 1)
COUNTS = tuple((w * (1 - y), w * y) for w, y in zip(WEIGHTS, TARGETS))
GRID, OUTPUTS, RATIO = 10, 4, F(4)
# A common denominator of ten encodes the 209 books on fifths using even
# ticks and the sole extra book (1/2) using tick 5. No other books enter.
CATALOG = tuple(tuple(2 * t for t in book) for book in books(5, OUTPUTS)) + ((5,),)


def _best(cap):
    """Minimize over the 209 grid books and the extra singleton (1/2)."""
    fit = optimize(COUNTS, cap, GRID, OUTPUTS, RATIO, catalog=CATALOG)
    risk = F(fit["objective"]) / sum(WEIGHTS)
    book = tuple(F(t, GRID) for t in fit["ticks"])
    return risk, book, fit["segments"]


def replay():
    """Return exact risks, reductions, decoders and pruning witnesses."""
    rows = []
    for cap in range(1, 5):
        risk, book, segments = _best(cap)
        gain = rows[0]["risk"] - risk if rows else F(0)
        rows.append({"cap": cap, "risk": risk, "gain": gain,
                     "book": book, "segments": segments})
    return rows


def main():
    print(f"Table 1   |   Exact finite law   |   Response ratio {RATIO}   |   {len(CATALOG)} codebooks")
    print("Leaf cap   Leaves used   Minimum risk   Gain over one leaf   Decoder")
    for row in replay():
        book = ", ".join(map(str, row["book"]))
        print(f"{row['cap']:>8}   {len(row['segments']):>11}   {str(row['risk']):>12}"
              f"   {str(row['gain']):>18}   [{book}]")


if __name__ == "__main__":
    main()
