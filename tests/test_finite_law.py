"""Check the exact Table 1 results and independently enumerate descriptions."""

import unittest
from fractions import Fraction as F
from itertools import combinations_with_replacement, product

from examples.finite_law import COUNTS, TARGETS, WEIGHTS, replay


def _prunings(lo, hi, budget):
    yield [(lo, hi)]
    if budget > 1 and hi - lo > 1:
        mid = (lo + hi) // 2
        for left in _prunings(lo, mid, budget - 1):
            for right in _prunings(mid, hi, budget - len(left)):
                yield left + right


def _enumerate():
    # Enumerate assignments independently of the tree optimizer. All risk
    # numerators within one book share an integer denominator.
    best = [None] * 5
    tested = 0
    books = [(5, ticks) for k in range(1, 5)
             for ticks in combinations_with_replacement(range(6), k)]
    books.append((2, (1,)))
    for spans in _prunings(0, 8, 4):
        s = len(spans)
        masses = [(sum(a for a, _ in COUNTS[i:j]), sum(b for _, b in COUNTS[i:j]))
                  for i, j in spans]
        for grid, ticks in books:
            k = len(ticks)
            costs = [[sum((4 if z == action else 1) * (t - grid*y)**2
                          for z, t in enumerate(ticks)) for y in (0, 1)]
                     for action in range(k)]
            options = [[a*x + b*y for x, y in costs] for a, b in masses]
            total = min(map(sum, product(*options)))
            tested += k**s
            risk = F(total, 8 * grid**2 * (k + 3))
            if best[s] is None or risk < best[s]:
                best[s] = risk
    return len(books), tested, [min(best[1:cap+1]) for cap in range(1, 5)]


class FiniteLawTest(unittest.TestCase):
    def test_table_1_and_witnesses(self):
        self.assertEqual(WEIGHTS, (1, 1, 2, 0, 2, 0, 1, 1))
        self.assertEqual(TARGETS, (0, 0, 1, 1, 0, 0, 1, 1))
        # Retained results use heap node IDs. Here each corresponding interval
        # is represented by its start, exclusive end and zero-based action.
        expected = [
            (1, F(1, 4), F(0), (F(1, 2),), [[0, 8, 0]]),
            (2, F(1, 4), F(0), (F(1, 2),), [[0, 8, 0]]),
            (3, F(57, 250), F(11, 500), (F(1, 5), F(3, 5)),
             [[0, 4, 1], [4, 6, 0], [6, 8, 1]]),
            (4, F(4, 25), F(9, 100), (F(1, 5), F(4, 5)),
             [[0, 2, 0], [2, 4, 1], [4, 6, 0], [6, 8, 1]]),
        ]
        self.assertEqual([(r["cap"], r["risk"], r["gain"], r["book"], r["segments"])
                          for r in replay()], expected)

    def test_all_descriptions(self):
        books, tested, minima = _enumerate()
        self.assertEqual((books, tested), (210, 208_509))
        self.assertEqual(minima, [row["risk"] for row in replay()])


if __name__ == "__main__":
    unittest.main()
