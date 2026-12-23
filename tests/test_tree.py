import json
import math
import sys
import unittest
from array import array
from dataclasses import FrozenInstanceError

from certhead.tree import PublicTree


class PublicTreeTests(unittest.TestCase):
    def test_heap_order_and_threshold_equality(self):
        tree = PublicTree(2, ((1, 2), (0, -1), (0, 3)))
        self.assertEqual((tree.depth, tree.leaves), (2, 4))
        points = [(-1, 2), (0, 2), (3, 3), (4, 3)]
        self.assertEqual([tree.route(x) for x in points], [0, 1, 2, 3])

    def test_zero_depth_and_validating_unused_coordinates(self):
        tree = PublicTree.from_public([[0, 1]], 0)
        self.assertEqual((tree.depth, tree.leaves, tree.splits), (0, 1, ()))
        self.assertEqual(tree.route(array("d", [2.5, -3])), 0)
        for point in [[], [0], [0, 0, 0], [0, math.nan], [0, math.inf], "12", [1, "0"]]:
            with self.subTest(point=point), self.assertRaises(ValueError):
                tree.route(point)

    def test_serialization_and_immutability(self):
        data = {"dimension": 2, "splits": [[1, 0.25]]}
        tree = PublicTree.from_dict(data)
        self.assertEqual(tree.to_dict(), data)
        data["splits"][0][1] = 10
        tree.to_dict()["splits"][0][0] = 0
        self.assertEqual(tree.splits, ((1, 0.25),))
        with self.assertRaises(FrozenInstanceError):
            tree.dimension = 4
        self.assertEqual(PublicTree.from_dict(json.loads(json.dumps(tree.to_dict()))), tree)

    def test_widest_coordinate_balanced_cut(self):
        rows = [(0, 2), (0, -4), (1, 4), (1, -2)]
        tree = PublicTree.from_public((array("d", row) for row in rows), 2)
        self.assertEqual(tree.splits, ((1, 0.0), (1, -3.0), (1, 3.0)))
        self.assertEqual([tree.route(row) for row in rows], [2, 0, 3, 1])

    def test_cart_uses_labels_and_ignores_input_order(self):
        rows = [(20, 0), (40, 0), (10, 1), (30, 1)]
        targets = [0.2, 0.1, 0.9, 0.8]
        tree = PublicTree.from_public(rows, 2, targets)
        self.assertEqual(tree.splits, ((1, 0.5), (0, 30), (0, 20)))
        self.assertEqual(tree, PublicTree.from_public(reversed(rows), 2, reversed(targets)))
        self.assertEqual(PublicTree.from_public(rows, 1, [0, 0, 1, 1]).splits, ((1, 0.5),))
        self.assertEqual(PublicTree.from_public(rows, 1, [1] * 4),
                         PublicTree.from_public(rows, 1))

    def test_duplicates_constants_and_empty_subtrees(self):
        rows = [[2], [2], [2], [4]]
        tree = PublicTree.from_public(rows, 1)
        self.assertEqual([tree.route(x) for x in rows], [0, 0, 0, 1])
        constant = PublicTree.from_public([[5], [5]], 10, [0, 1])
        self.assertEqual((constant.depth, constant.leaves), (10, 1024))
        self.assertEqual(constant.route([5]), 0)
        self.assertTrue(0 <= constant.route([6]) < constant.leaves)
        self.assertEqual(constant, PublicTree.from_public([[5]], 10))

    def test_finite_extremes_and_adjacent_floats(self):
        for low, high in [(-sys.float_info.max, sys.float_info.max),
                          (math.nextafter(1.0, 0.0), 1.0)]:
            tree = PublicTree.from_public([[low], [high]], 1)
            self.assertEqual((tree.route([low]), tree.route([high])), (0, 1))
            json.dumps(tree.to_dict(), allow_nan=False)

    def test_invalid_tree(self):
        for data in [None, {}, {"dimension": 1}, {"dimension": 1, "splits": [], "x": 0}]:
            with self.subTest(data=data), self.assertRaises(ValueError):
                PublicTree.from_dict(data)
        for dimension, splits in [
            (True, []), (0, []), (1.5, []), (2, [(0, 1), (1, 2)]),
            (1, [(-1, 3)]), (1, [(1, 3)]), (1, [(0.5, 3)]),
            (1, [(0, math.inf)]), (1, [(0, math.nan)]), (1, [(0,)]), (1, None),
        ]:
            with self.subTest(dimension=dimension, splits=splits), self.assertRaises(ValueError):
                PublicTree(dimension, splits)

    def test_invalid_public_data(self):
        for rows in [[], [[]], [1, 2], [[0], []], [[math.nan]], [[math.inf]], [[1j]]]:
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                PublicTree.from_public(rows, 1)
        for targets in [[], [0, 1], [-0.1], [1.001], [math.nan], [-math.inf], ["1"]]:
            with self.subTest(targets=targets), self.assertRaises(ValueError):
                PublicTree.from_public([[1]], 0, targets)
        for depth in [-1, 11, True, 1.0]:
            with self.subTest(depth=depth), self.assertRaises(ValueError):
                PublicTree.from_public([[1]], depth)


if __name__ == "__main__":
    unittest.main()
