"""Independent checks of integer releases and normalized reduced losses."""

import json
import unittest
from fractions import Fraction as F
from itertools import combinations_with_replacement, product
from unittest.mock import patch

from certhead.optimizer import optimize
from certhead.statistics import evaluate, parameters, release, second, solve


def _prunings(node, leaves):
    yield [node]
    if node < leaves:
        for left in _prunings(2 * node, leaves):
            for right in _prunings(2 * node + 1, leaves):
                yield left + right


def _brute(stats, leaves, Q, leaf_cap, grid, outputs, ratio):
    """Enumerate every pruning, book, assignment and realized randomized output."""
    best = None
    for k in range(1, outputs + 1):
        for ticks in combinations_with_replacement(range(grid + 1), k):
            costs = {}
            for v, (a, b) in enumerate(stats["pairs"], 1):
                for j in range(k):
                    cost = 0
                    for z, t in enumerate(ticks):
                        p = (ratio if j == z else 1) / (ratio + k - 1)
                        g = F(t, grid)
                        cost += p * (a * g**2 + b * ((1 - g)**2 - 1))
                    costs[v, j] = cost
            for nodes in _prunings(1, leaves):
                if len(nodes) > leaf_cap:
                    continue
                for indices in product(range(k), repeat=len(nodes)):
                    cost = sum(costs[item] for item in zip(nodes, indices))
                    key = cost / (stats["n"] * Q**2), len(nodes), k, ticks
                    if best is None or key < best:
                        best = key
    return best


class TestIntegerRelease(unittest.TestCase):
    def test_sensitivity_and_dimension(self):
        for layout, Q, assessment, sensitivity, coordinates in [
            ("nodes", 4, False, 96, 14), ("nodes", 4, True, 112, 15),
            ("nodes", 1, True, 7, 15), ("leaves", 1, True, 2, 8),
            ("leaves", 1, False, 2, 8), ("leaves", 4, False, 32, 8),
            ("leaves", 4, True, 48, 9),
        ]:
            with self.subTest(layout=layout, Q=Q, assessment=assessment):
                self.assertEqual(parameters(4, Q, 2, assessment, layout), {
                    "sensitivity": sensitivity, "coordinates": coordinates,
                    "beta": str(F(sensitivity, sensitivity + 2)),
                })

    def test_rounding_aggregation_and_order(self):
        records = [(0, F(0)), (1, F(1, 8)), (2, F(3, 8)), (3, F(1))]
        finest = [[16, 0], [12, 4], [8, 8], [0, 16]]
        for layout in ("nodes", "leaves"):
            for assessment in (False, True):
                expected = ([[36, 28], [28, 4], [8, 24]] if layout == "nodes" else []) + finest
                with patch("certhead.statistics.noise", return_value=0) as noise:
                    stats = release(iter(records), leaves=4, Q=4, budget=2,
                                    assessment=assessment, layout=layout)
                self.assertEqual(json.loads(json.dumps(stats)), {
                    "pairs": expected, "n": 4, "T": 21 if assessment else None,
                })
                params = parameters(4, 4, 2, assessment, layout)
                self.assertEqual(noise.call_count, params["coordinates"])
                self.assertTrue(all(call.args == (F(params["beta"]),)
                                    for call in noise.call_args_list))
                if assessment:
                    self.assertEqual(second(stats, Q=4, layout=layout), F(21, 64))

    def test_independent_integer_noise_and_shared_T(self):
        with patch("certhead.statistics.noise", side_effect=range(-3, 4)):
            stats = release([(1, F(1))], leaves=2, Q=1, budget=1,
                            assessment=True, layout="nodes")
        self.assertEqual(stats, {"n": 1, "pairs": [[-3, -1], [-1, 0], [1, 3]], "T": 4})
        self.assertEqual(second(stats, Q=1, layout="nodes"), F(4))
        with patch("certhead.statistics.noise", side_effect=[1, -3, 2, 0]) as noise:
            stats = release([(1, F(1))], leaves=2, Q=1, budget=1,
                            assessment=True, layout="leaves")
        self.assertEqual(noise.call_count, 4)
        self.assertIsNone(stats["T"])
        self.assertEqual(second(stats, Q=1, layout="leaves"), F(-2))

    def test_invalid_inputs(self):
        for records in [[], [(2, 1)], [(-1, 0)], [(0, F(-1, 10))], [(1, F(11, 10))]]:
            with self.assertRaises(ValueError):
                release(records, leaves=2, Q=2, budget=1, assessment=False, layout="leaves")
        for args in [(3, 1, 1, False, "leaves"), (2, 0, 1, False, "nodes"),
                     (2, 1, 0, False, "nodes"), (2, 1, 1, True, "wrong")]:
            with self.assertRaises(ValueError):
                parameters(*args)
        with self.assertRaises(ValueError):
            second({"n": 2, "T": None}, Q=1, layout="nodes")


class TestReducedObjective(unittest.TestCase):
    def test_explicit_public_catalog(self):
        kwargs = dict(leaves=2, Q=1, leaf_cap=2, grid=4, outputs=3, ratio=F(5))
        for layout in ("nodes", "leaves"):
            pairs = [[0, 10], [0, 10]]
            if layout == "nodes":
                pairs.insert(0, [0, 20])
            stats = {"n": 20, "pairs": pairs, "T": 20}
            self.assertEqual(solve(stats, layout=layout, **kwargs)["ticks"], [4])
            fitted = solve(stats, layout=layout, catalog=[[2, 2], [0], [2]], **kwargs)
            self.assertEqual(fitted, {"ticks": [2], "segments": [[0, 2, 0]],
                                      "objective": "-3/4"})
            for invalid in ([], [[1], [1]], [[2, 1]], [[5]], [[1, 1, 2, 3]]):
                with self.assertRaises(ValueError):
                    solve(stats, layout=layout, catalog=invalid, **kwargs)

    def test_exhaustive_signed_inconsistent_nodes(self):
        for pairs, cap, ratio in [
            ([[5, -7]], 1, F(1)),
            ([[7, 7], [2, -2], [-3, 7]], 2, F(7, 2)),
            ([[3, 1], [6, 8], [1, 2], [-2, 4], [7, 2], [3, 6], [7, -4]], 3, F(5, 2)),
            ([[-1, 1], [5, 1], [0, 2], [5, 1], [1, 6], [1, 7], [10, 0]], 4, F(9)),
        ]:
            leaves = (len(pairs) + 1) // 2
            stats = {"n": 7, "pairs": pairs, "T": -100}
            args = dict(leaves=leaves, Q=3, leaf_cap=cap, grid=2, outputs=3, ratio=ratio)
            fitted = solve(stats, layout="nodes", **args)
            self.assertEqual(
                (F(fitted["objective"]), len(fitted["segments"]),
                 len(fitted["ticks"]), tuple(fitted["ticks"])),
                _brute(stats, **args),
            )
            head = dict(fitted, grid=2, ratio=str(ratio))
            self.assertEqual(evaluate(stats, head, leaves=leaves, Q=3, layout="nodes"),
                             F(fitted["objective"]))

    def test_inconsistent_parent_uses_reduced_cost(self):
        stats = {"n": 10, "pairs": [[1, 9], [0, 0], [0, 0]], "T": 15}
        args = dict(leaves=2, Q=1, layout="nodes", leaf_cap=2, grid=1, outputs=2, ratio=4)
        head = solve(stats, **args)
        # Summing a per-leaf B offset would choose the children instead.
        self.assertEqual(head, {"ticks": [1], "segments": [[0, 2, 0]], "objective": "-4/5"})
        self.assertEqual(F(head["objective"]) + second(stats, Q=1, layout="nodes"), F(7, 10))
        self.assertEqual(solve(dict(stats, T=-999), **args), head)

    def test_leaf_solver_equivalence(self):
        for counts in [[[0, 0]] * 4, [[10, 0], [-1, 7], [0, 8], [11, -3]],
                       [[10**30, 10**30 + 1]]]:
            stats = {"n": 43, "pairs": counts, "T": None}
            ratio = F(5, 2)
            args = dict(leaf_cap=3, grid=4, outputs=3, ratio=ratio)
            old = optimize(counts, **args)
            meta = dict(leaves=len(counts), Q=1, layout="leaves")
            fitted = solve(stats, **meta, **args)
            self.assertEqual(fitted["ticks"], old["ticks"])
            self.assertEqual(fitted["segments"], old["segments"])
            reduced = evaluate(stats, dict(fitted, grid=4, ratio=ratio), **meta)
            self.assertEqual(reduced, F(fitted["objective"]))
            self.assertEqual(reduced + second(stats, Q=1, layout="leaves"),
                             F(old["objective"]) / stats["n"])

    def test_consistent_layouts_and_direct_squared_loss(self):
        records = [(0, F(1, 4)), (1, F(0)), (2, F(1)), (3, F(3, 4)), (3, F(1, 2))]
        head = dict(ticks=[1, 3], grid=4, ratio="3", segments=[[0, 2, 0], [2, 4, 1]])
        risk = sum((3 if z == int(i >= 2) else 1) * (y - F(t, 4))**2
                   for i, y in records for z, t in enumerate(head["ticks"])) / (4 * len(records))
        results = []
        for layout in ["nodes", "leaves"]:
            meta = dict(leaves=4, Q=4, layout=layout)
            with patch("certhead.statistics.noise", return_value=0):
                stats = release(records, **meta, assessment=True, budget=1)
            self.assertEqual(evaluate(stats, head, **meta) + second(stats, Q=4, layout=layout),
                             risk)
            results.append(solve(stats, **meta, leaf_cap=3, grid=4, outputs=3, ratio=F(3)))
        self.assertEqual(*results)

    def test_invalid_prunings(self):
        stats = {"n": 1, "pairs": [[0, 0]] * 4, "T": None}
        for segments in [[], [[0, 4, 2]], [[0, 3, 0], [3, 4, 1]],
                         [[0, 1, 0], [1, 3, 1], [3, 4, 0]], [[0, 2, 0], [1, 4, 1]]]:
            with self.assertRaises(ValueError):
                evaluate(stats, dict(ticks=[0, 1], grid=1, ratio=3, segments=segments),
                         leaves=4, Q=1, layout="leaves")


if __name__ == "__main__":
    unittest.main()
