"""Verify only the finite intervention in a unified assessment against trusted counts."""
import argparse
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import verify as m
import policy

STUDIES = {
    "finite": ("tie", "adjustment", "inspection", "main", "hidden", "delayed", "stress"),
    "language": ("orders", "orders_swap"),
    "joint": ("joint", "joint_relaxed")
}
MODES = {"finite": ("aggregate", "public_pairs"),
         "language": ("score_replay", "local_inference"),
         "joint": ("exact_composition",)}
FLAGS = ("operating_permission", "external_replication", "field_validation")
FINITE = ("input", "finding", "proof", "verification", "laws")
LIMIT = ("Finite margins and two instruction laws only. This check does not verify "
         "source observations, model outputs, prediction heads or joint transcripts.")


def canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=True,
                      allow_nan=False, separators=(",", ":")).encode("ascii")


def withheld(x):
    if isinstance(x, dict):
        for key, value in x.items():
            if key in FLAGS:
                m.check(value is False, "Permission or validation flag must be false")
            withheld(value)
    elif isinstance(x, list):
        for item in x:
            withheld(item)


def intervention(report):
    m.fields(report, ("format", "kind", "mode", "decision", "scope", "input_sha256",
                      "report_sha256", "versions", "result", *FLAGS))
    m.check(report["format"] == "certhead.unified.assessment/1", "Assessment version")
    kind = report["kind"]
    m.check(kind in MODES and report["mode"] in MODES[kind], "No applicable finite assessment")
    m.check(m.digest({k: v for k, v in report.items() if k != "report_sha256"})
            == report["report_sha256"], "Changed report")
    withheld(report)
    result = report["result"]
    if kind == "joint":
        m.check(result["operating_permission"] is False and
                result["head"]["operating_permission"] is False, "Joint permissions")
        result = result["intervention"]
    elif kind == "language":
        m.check(result["language"]["operating_permission"] is False, "Language permission")
        result = {k: v for k, v in result.items() if k != "language"}
    m.fields(result, FINITE)
    return result


def decision(selected):
    low, high, family = map(m.rational, selected)
    if family <= 0:
        return "family_excluded"
    if high <= 0:
        return "revision_required"
    return "some_original_optima" if low <= 0 else "all_original_optima"


def verify_counts(counts, report):
    m.validate(counts)
    subset = intervention(report)
    m.check(canonical(counts) == canonical(subset["input"]), "Different count register")
    actual = policy.inspect(counts, subset["finding"], subset["proof"])
    m.check(canonical(actual) == canonical(subset), "Finite verification or instruction law differs")
    check = actual["verification"]
    status = decision(check["selected"])
    if report["kind"] != "joint":
        m.check(report["decision"]["status"] == status, "Inconsistent finite decision")
    return dict(format="certhead.finite.policy.receipt/1", scope=LIMIT,
                counts_sha256=check["input_sha256"], finite_sha256=m.digest(actual),
                report_sha256=report["report_sha256"], kind=report["kind"],
                finite_status=status, margins=check["selected"],
                first_failure=check["first_failure"],
                instruction_checks={k: v["directed_checks"] for k, v in actual["laws"].items()},
                complete_assessment_checked=False, operating_permission=False,
                external_replication=False, field_validation=False)


def read_pair(counts, report):
    return verify_counts(m.read_document(counts), m.read_document(report))


def check_all():
    root = HERE.parent
    records = {}
    for kind, names in STUDIES.items():
        for name in names:
            filename = name + ".json"
            item = read_pair(root / "counts" / filename, root / "examples" / "reports" / filename)
            m.check(item["kind"] == kind, "Example kind")
            records[name] = item
    return dict(scope=LIMIT, receipts=records, pairs_checked=len(records),
                distinct_counts=len({r["counts_sha256"] for r in records.values()}),
                complete_assessment_checked=False, operating_permission=False)


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--all", action="store_true", help="Check the 11 supplied count and report pairs")
    p.add_argument("counts", nargs="?", type=Path)
    p.add_argument("report", nargs="?", type=Path)
    args = p.parse_args()
    if (args.all and (args.counts or args.report)) or (not args.all and not (args.counts and args.report)):
        p.error("Provide COUNTS REPORT or --all")
    try:
        receipt = check_all() if args.all else read_pair(args.counts, args.report)
    except (ValueError, TypeError, ArithmeticError, LookupError, RecursionError, OSError) as exc:
        print("Finite check stopped. " + str(exc), file=sys.stderr)
        return 2
    print(json.dumps(receipt, sort_keys=True, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
