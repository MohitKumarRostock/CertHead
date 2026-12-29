"""Regression tests for the standalone finite policy check. No files are modified."""
from copy import deepcopy
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from check_policy import check_all, m, verify_counts


def reject(counts, report):
    try:
        verify_counts(counts, report)
    except (ValueError, TypeError, ArithmeticError, LookupError):
        return
    raise AssertionError("Inconsistent record accepted")


def example(name):
    name += ".json"
    return (m.read_document(HERE.parent / "counts" / name),
            m.read_document(HERE.parent / "examples" / "reports" / name))


def run():
    suite = check_all()
    m.check((suite["pairs_checked"], suite["distinct_counts"]) == (11, 10), "Example count")
    primary = suite["receipts"]["joint"]
    relaxed = suite["receipts"]["joint_relaxed"]
    m.check(primary["finite_sha256"] == relaxed["finite_sha256"] and
            primary["report_sha256"] != relaxed["report_sha256"], "Scope separation")
    for receipt in suite["receipts"].values():
        m.check(receipt["complete_assessment_checked"] is False and
                receipt["operating_permission"] is False and
                sorted(receipt["instruction_checks"].values()) == [960, 960], "Receipt")
    tests = [
        ("tie", ("operating_permission",), True),
        ("tie", ("operating_permission",), 0),
        ("tie", ("field_validation",), True),
        ("tie", ("decision", "status"), "family_excluded"),
        ("tie", ("result", "finding", "selected_allowance"), 0),
        ("tie", ("result", "proof", "checks", "0", "A"), "123"),
        ("tie", ("result", "proof", "operating_permission"), True),
        ("tie", ("result", "verification", "operating_permission"), True),
        ("tie", ("result", "verification", "first_failure", 0), 3),
        ("tie", ("result", "laws", "best_recorded_rule", "ratio_limit"), 5),
        ("tie", ("result", "laws", "revised_rule", "table", 0, 1), "7"),
        ("orders", ("result", "language", "operating_permission"), True),
        ("orders", ("result", "laws", "best_recorded_rule", "table", 15, 5), "4"),
        ("joint", ("result", "intervention", "laws", "revised_rule", "directed_checks"), 959),
        ("joint", ("result", "operating_permission"), True),
        ("joint_relaxed", ("result", "intervention", "finding", "operating_permission"), True)
    ]
    for name, path, value in tests:
        counts, report = example(name)
        block = report
        for key in path[:-1]:
            block = block[key]
        block[path[-1]] = value
        # Recompute the envelope digest so a stale digest cannot account for rejection.
        report["report_sha256"] = m.digest({k: v for k, v in report.items() if k != "report_sha256"})
        reject(counts, report)
    counts, report = example("tie")
    modified = deepcopy(counts)
    modified["counts"][0][0] += 1
    reject(modified, report)
    reject(counts, m.read_document(HERE.parent / "examples" / "reports" / "head.json"))
    report["report_sha256"] = "0"*64
    reject(counts, report)
    print(json.dumps(dict(pairs_checked=suite["pairs_checked"],
                          altered_reports_with_recomputed_digest_rejected=len(tests),
                          different_counts_rejected=True, unsupported_kind_rejected=True,
                          stale_digest_rejected=True, operating_permission=False), indent=2))


if __name__ == "__main__":
    run()
