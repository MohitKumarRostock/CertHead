"""Independent small-case arithmetic and regression tests on fixed public records."""

import json
from fractions import Fraction as F
from itertools import product
from math import comb
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit_math as audit
import replay


class Arithmetic(unittest.TestCase):
    def test_referral(self):
        counts = [sum(replay.review(flag, coin) for coin in range(1845)) for flag in (False, True)]
        self.assertEqual(counts, [200, 1476])
        self.assertEqual(F(counts[1], counts[0]), F(369, 50))
        self.assertLess(F(1845 - counts[0], 1845 - counts[1]), F(369, 50))
        for bad in (-1, 1845, True, 1.0):
            with self.assertRaises(ValueError):
                replay.review(True, bad)

    def test_calibration_by_direct_summation(self):
        for n in range(12):
            for p in (F(1, 5), F(1, 20)):
                masses = [comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(n + 1)]
                for k in range(-3, n + 1):
                    direct = sum(m * audit.noise(k - j) for j, m in enumerate(masses))
                    self.assertEqual(direct, audit.expectation(n, p, k))
                size = sum(m * audit.probability(n, p, j) for j, m in enumerate(masses))
                self.assertEqual(size, F(1, 20))

    def test_replacement(self):
        # Change one reviewed, unreviewed success or unreviewed failure outcome.
        for n in range(1, 12):
            for d in range(n + 1):
                for u in range(n - d + 1):
                    p = audit.service(n, d, u)
                    for e, v in ((d, u + 1), (d + 1, u - 1), (d + 1, u)):
                        if 0 <= v <= n - e:
                            q = audit.service(n, e, v)
                            self.check_private(p, q)

    def check_private(self, p, q):
        self.assertLessEqual(max(p, q), F(8, 3) * min(p, q))
        self.assertLessEqual(1 - min(p, q), F(8, 3) * (1 - max(p, q)))

    def test_paired(self):
        r = F(8, 3)
        for x in [F(j, 19) * r ** k for j in range(1, 20) for k in range(5)]:
            q = audit.envelope(x)
            self.assertEqual(q, min(1 - r ** (-i) + x * r ** (-2 * i) for i in range(8)))
            self.check_private(q, audit.envelope(r * x))
        # Equal-probability discordances make the paired mean saving exactly zero.
        outcomes = [audit.paired(seq)[1] for seq in product(("GB", "BG"), repeat=6)]
        self.assertLessEqual(sum(outcomes) / len(outcomes), F(1, 20))

    def test_recorded_prefix(self):
        prefix = "0" * 63 + "1"
        self.assertEqual(audit.prefix_bit(F(1, 2 ** 256), prefix), 0)
        self.assertEqual(audit.prefix_bit(F(2, 2 ** 256), prefix), 1)
        with self.assertRaises(ValueError):
            audit.prefix_bit(F(3, 2 ** 257), prefix)
        with self.assertRaises(ValueError):
            audit.prefix_bit(F(1, 2), prefix[:-1])

    def test_oracle_targets(self):
        for n, minimum in ((577, 488), (200, 169)):
            self.assertGreater(audit.risk_floor(F(n - minimum + 1, n)), F(1, 20))
            self.assertLessEqual(audit.risk_floor(F(n - minimum, n)), F(1, 20))


class Evidence(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = replay.inputs(replay.DATA)
        cls.results = replay.replay()

    def test_rfc(self):
        r = self.results["11.8"]
        self.assertEqual(r["population"]["review"], F(7552, 46125))
        self.assertEqual(r["population"]["risk"], F(738, 38573))
        self.assertEqual(r["simulation"]["agreeing_model"], 368)
        self.assertEqual(r["simulation"]["approval"], 1)

    def test_context(self):
        s = self.results["11.9"]["schedule"]
        self.assertEqual((s["first_only"], s["second_only"]), (21, 26))
        self.assertEqual(s["methods"]["lexical"]["hits"], 467)
        self.assertEqual(s["methods"]["flan"]["hits"], 98)
        t = self.results["11.9"]["support"]
        self.assertEqual((t["first_only"], t["second_only"]), (42, 9))
        self.assertEqual(t["methods"]["MiniLM"]["oracle_risk"], F(966231, 4815520))

    def test_complete_sections(self):
        r = self.results["11.10"]
        self.assertEqual(r["challenges"], 16200)
        self.assertEqual([m["admitted"] for m in r["methods"].values()], [1539, 1556, 1620])
        self.assertEqual((r["correct_only_mini"], r["correct_only_lexical"]), (35, 52))
        self.assertTrue(r["methods"]["mini"]["equal_tasks"]["meets_limits"])
        self.assertFalse(r["methods"]["mini"]["equal_manuals"]["meets_limits"])
        a, b = r["assessments"]["A"], r["assessments"]["B"]
        self.assertEqual((a["reviews"], a["unreviewed_failures"], a["approval"]), (387, 37, 0))
        self.assertEqual((b["reviews"], b["unreviewed_failures"], b["approval"]), (358, 38, 0))
        self.assertEqual(b["lexical"]["net"], "-2164/46125")
        self.assertEqual(b["direct"]["net"], "-44903/230625")

    def test_changed_records(self):
        changed = dict(self.data)
        changed["11.10/decision.json"] = b"{}"
        with self.assertRaisesRegex(ValueError, "Decision mismatch"):
            replay.manuals(changed)
        changed = dict(self.data)
        draw = json.loads(changed["11.8/public_draw.json"])
        draw["outcome"] = 0
        changed["11.8/public_draw.json"] = json.dumps(draw).encode()
        with self.assertRaisesRegex(ValueError, "RFC decision mismatch"):
            replay.rfc(changed)


if __name__ == "__main__":
    unittest.main(verbosity=2)
