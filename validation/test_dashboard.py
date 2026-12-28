"""Register checks use in-memory fixtures, never the public register."""
import unittest
from itertools import permutations
from dashboard import render


def report(issue, **kwargs):
    row = dict(issue=issue, date="2026-12-24", relationship="Independent",
               consent=True, state="Verified", review_comment=1, outcomes={"V2": "Fail"})
    row.update(kwargs)
    return row


def trial(issue, application=1, encoder=1, shadow=False, **kwargs):
    return report(issue, application_id=application, encoder_id=encoder, site_shadow=shadow,
                  outcomes={"V8": "Pass"}, **kwargs)


class RegisterTests(unittest.TestCase):
    def test_empty_targets_and_existing_reports(self):
        for rows in ([], [report(1, outcomes={"V8": "Pass"})]):
            table = render(rows)
            self.assertIn("Independent reproduction reports | 0 | 5", table)
            self.assertIn("Independent method reviews | 0 | 2", table)
            self.assertIn("External applications | 0 | 2", table)
            self.assertIn("Industrial shadow evaluations | 0 | 1", table)

    def test_independent_target_criteria(self):
        checks = dict(V1="Pass", V2="Fail", V4="Pass", V3="Fail", V5="Pass")
        rows = [
            report(1, outcomes=checks), report(2, outcomes={"V5": "Fail"}),
            report(3, outcomes={"V1": "Pass", "V2": "Pass"}),
            report(4, outcomes=checks, relationship="Collaborating"),
            report(5, outcomes=checks, state="Withdrawn"),
            report(6, outcomes=checks, state="Disputed"),
            report(7, outcomes=checks, state="Submitted", review_comment=None),
            report(8, outcomes=checks, relationship="Undetermined"),
            report(9, outcomes=dict(V1="Pass", V2="Pass", V4="Blocked", V3="Inconclusive")),
        ]
        table = render(rows)
        self.assertIn("Independent reproduction reports | 1 | 5", table)
        self.assertIn("Independent method reviews | 2 | 2", table)

    def test_application_matching_and_shadow_overlap(self):
        first = trial(1, 1, 1)
        second = trial(2, 1, 2)
        third = trial(3, 2, 1, shadow=True, relationship="Collaborating")
        for collision in (second, third):
            table = render([first, collision])
            self.assertIn("External applications | 1 | 2", table)
        self.assertIn("Industrial shadow evaluations | 0 | 1", render([first, second]))
        for order in permutations([first, second, third]):
            table = render([*order, trial(4, 2, 1, shadow=True)])
            self.assertIn("External applications | 2 | 2", table)
            self.assertIn("Industrial shadow evaluations | 1 | 1", table)

    def test_application_fields_require_review(self):
        for invalid in ({"site_shadow": 1}, {"application_id": True}, {"encoder_id": 0},
                        {"encoder_id": "private"}, {"state": "Disputed"},
                        {"relationship": "Undetermined"}, {"outcomes": {"V3": "Pass"}},
                        {"outcomes": {"V8": "Fail"}}, {"outcomes": {"V8": "Inconclusive"}}):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                render([trial(1) | invalid])
        with self.assertRaises(ValueError):
            render([report(1, outcomes={"V8": "Pass"}, application_id=1)])

    def test_outcomes_and_independence(self):
        table = render([
            report(1), report(2, state="Disputed"), report(3, state="Withdrawn"),
            report(4, relationship="Collaborating"), report(5, relationship="Undetermined"),
            report(6, state="Submitted", review_comment=None),
            report(7, outcomes={"V2": "Inconclusive", "V7": "Pass", "V4": "Blocked"}),
        ])
        self.assertIn("6</strong><span>Active reports", table)
        self.assertIn("4</strong><span>Verified reports", table)
        self.assertIn("2</strong><span>Verified independent reports", table)
        self.assertIn("V2 · Model selection | 2 | 0 | 1 | 1 | 0", table)
        self.assertIn("V4 · Evidence integrity | 1 | 0 | 0 | 0 | 1", table)
        self.assertIn("V7 · Lifecycle | 1 | 1 | 0 | 0 | 0", table)

    def test_invalid_submissions(self):
        for invalid in ({"consent": False}, {"consent": 1}, {"review_comment": None},
                        {"issue": "1|payload"}, {"raw_data": "forbidden"},
                        {"relationship": "Maintainer"}, {"date": "2026-04-31"},
                        {"outcomes": {"V9": "Pass"}}, {"outcomes": {"V2": "Not run"}},
                        {"outcomes": {"V1": "CERTIFY"}}, {"state": "Unknown"}):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                render([report(1) | invalid])
        with self.assertRaises(ValueError):
            render([report(4), report(4)])

    def test_phase_four_distinguishes_success_from_complete_evaluation(self):
        passed = dict(V1="Pass", V2="Pass", V4="Pass")
        rows = [report(1, outcomes=passed), report(2, outcomes=passed | {"V4": "Fail"}),
                report(3, outcomes={"V1": "Blocked"}), report(4, outcomes={"V5": "Pass"}),
                report(5, outcomes=passed, relationship="Collaborating"),
                report(6, outcomes=passed, state="Submitted", review_comment=None)]
        table = render(rows)
        self.assertIn("All three checks passed | 1 |", table)
        self.assertIn("Complete with a failure | 1 |", table)
        self.assertIn("Partial or unresolved | 1 |", table)
        self.assertIn("Independent reproduction reports | 2 | 5", table)
