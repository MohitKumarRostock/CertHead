"""Public catalog validation and agreement across fitting and paired decisions."""

import unittest
from fractions import Fraction as F
from types import GeneratorType

from certhead.optimizer import books, optimize
from certhead.paired import paired_bounds, paired_rules, validate_anchor
from examples.finite_law import COUNTS


class CatalogTest(unittest.TestCase):
    def test_canonical_books_and_repeated_ticks(self):
        source = [[1, 1], (0, 1), [2], (0,), [0, 0]]
        generated = books(2, 2, source)
        self.assertIsInstance(generated, GeneratorType)
        self.assertEqual(list(generated), [(0,), (2,), (0, 0), (0, 1), (1, 1)])
        self.assertEqual(list(books(1, 2)), [(0,), (1,), (0, 0), (0, 1), (1, 1)])
        fit = optimize(((9, 1), (1, 9)), 2, 2, 2, F(3), catalog=((1, 1),))
        self.assertEqual(fit, {"ticks": [1, 1], "segments": [[0, 2, 0]], "objective": "5"})

    def test_invalid_books(self):
        for catalog in ([], (), {}, "01", {1}, [0], [[]], ["01"], [[0, 1, 2]],
                        [[-1]], [[3]], [[1.0]], [[True]], [[1, 0]], [[1], (1,)]):
            with self.subTest(catalog=catalog), self.assertRaises(ValueError):
                list(books(2, 2, catalog))
        for grid, outputs in ((0, 1), (1, 0), (1.5, 2), (True, 1)):
            with self.assertRaises(ValueError):
                list(books(grid, outputs, [[0]]))

    def test_restricted_anchor_membership(self):
        anchor = {"ticks": [1], "segments": [[0, 1, 0]]}
        args = ((1, 1),), 2, 0, 1, 2, 2, F(2), anchor
        validate_anchor(anchor, 1, 1, 2, 2, catalog=((1,),))
        # Exact membership matters even if a repeated book has the same law.
        for catalog in ([[1, 1]], [[0], [2]], [[1], [1]], [[1], [2, 1]]):
            with self.subTest(catalog=catalog):
                with self.assertRaises(ValueError):
                    validate_anchor(anchor, 1, 1, 2, 2, catalog=catalog)
                with self.assertRaises(ValueError):
                    paired_bounds(*args, catalog=catalog)
                with self.assertRaises(ValueError):
                    paired_rules(*args, F(1, 2), catalog=catalog)

    def test_restricted_search_for_both_anchors(self):
        # Constant zero incurs risk 1, constant 1/2 incurs 1/4. The unrestricted
        # grid also permits constant one, excluded from this catalog.
        anchor = {"ticks": [0], "segments": [[0, 1, 0]]}
        args = ((0, 20),), 20, 1, 1, 4, 2, F(4), anchor
        result = paired_rules(*args, F(4, 5), catalog=[(2,), [0]])
        self.assertEqual(result["public"]["lower"], "7/10")
        self.assertEqual(result["public"]["upper"], "4/5")
        for key in ("lower_witness", "upper_witness"):
            self.assertEqual(result["public"][key]["ticks"], [2])
        self.assertEqual(result["fit"]["ticks"], [2])
        self.assertEqual(result["assessment"]["upper"], "0")
        self.assertEqual(result["rule0"], {"anchor": "public", "upper": "4/5", "train": True})
        self.assertEqual(result["rule2"], {"anchor": "assessment", "upper": "0", "train": False})
        self.assertEqual(paired_bounds(*args)["upper"], "1")

    def test_complete_catalog_does_not_change_ties_or_bounds(self):
        catalog = tuple(reversed(list(books(3, 3))))
        counts = ((8, -1), (1, 6), (2, 2), (0, 3))
        args = counts, 19, F(2, 3), 3, 3, 3, F(5, 2)
        anchor = {"ticks": [1, 2], "segments": [[0, 2, 0], [2, 4, 1]]}
        default = paired_rules(*args, anchor, F(1, 8))
        supplied = paired_rules(*args, anchor, F(1, 8), catalog=catalog)
        self.assertEqual(supplied, default)

    def test_table_1_catalog_on_a_common_grid(self):
        # Encode fifths and the extra singleton (1/2) on one tenths grid.
        catalog = [tuple(2 * t for t in book) for book in books(5, 4)] + [(5,)]
        self.assertEqual(len(catalog), 210)
        for cap, expected in enumerate((F(1, 4), F(1, 4), F(57, 250), F(4, 25)), 1):
            fit = optimize(COUNTS, cap, 10, 4, F(4), catalog=catalog)
            self.assertEqual(F(fit["objective"]) / 8, expected)
            validate_anchor(fit, 8, cap, 10, 4, catalog=catalog)


if __name__ == "__main__":
    unittest.main()
