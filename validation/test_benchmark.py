"""Offline tests for the public reproduction helper, using synthetic fixtures."""
from pathlib import Path
from subprocess import CompletedProcess
import unittest

from benchmark import DECISIONS, EXPECTED, HEADS, WHEEL, require_match, require_rejection


class ReproductionChecks(unittest.TestCase):
    def test_release_pin(self):
        here = Path(__file__).resolve().parent
        self.assertEqual(WHEEL, (here / "wheel.txt").read_text().strip())
        self.assertIn(WHEEL.split("sha256:")[1], (here.parent / "RELEASE.md").read_text())

    def test_replay(self):
        history = [dict(head=h, decision=d) for h, d in zip(HEADS, DECISIONS)]
        baseline = dict(EXPECTED, history=history)
        require_match(baseline)
        for change in (dict(history=history[1:]), dict(reports=59), dict(deployable=True),
                       dict(replay_privacy_spend=False), dict(passed=[9.0] * 5),
                       dict(history=history[:-1] + [dict(head=False, decision="RENEW")])):
            with self.subTest(change=change), self.assertRaises(ValueError):
                require_match(baseline | change)

    def test_specific_rejection(self):
        reason = "Mismatch in evidence content"
        require_rejection(CompletedProcess([], 1, stderr=reason))
        for status, message in ((0, reason), (1, "File not found"), (-9, reason)):
            with self.assertRaises(ValueError):
                require_rejection(CompletedProcess([], status, stderr=message))
