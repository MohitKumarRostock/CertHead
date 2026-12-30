"""Replay four CertHead 2.2.0 decisions from published SNLI counts offline.

The reference values are in language.json. The verifier must reject a copy
of the base record with a single altered cost margin. No inference is run.
"""
from copy import deepcopy
from fractions import Fraction as F
from importlib.metadata import version
import json
from pathlib import Path
import sys

VERSION = "2.2.0"
SCENARIOS = (
    ("base", "instruction_only", "0"),
    ("fee_088", "instruction_only", "0.088"),
    ("fee_089", "instruction_only", "0.089"),
    ("site_disclosed", "instruction_and_supplier", "0"),
)
FLAGS = ("operating_permission", "commercial_clearance", "field_validation",
         "external_replication", "release_authorized")


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def reference():
    data = json.loads(Path(__file__).with_name("language.json").read_text(encoding="utf-8"))
    require(data["version"] == VERSION, "Different reference version")
    rows = [(r["overlap"], r["errors"], r["judgments"]) for r in data["snli_validation_N0"]]
    require(rows == [("low", 60, 1127), ("high", 61, 1020)], "Different SNLI counts")
    require([F(g["error"]) for g in data["case"]["groups"]] ==
            [F(k, n) for _, k, n in rows], "Counts and error probabilities disagree")
    require(tuple((r["name"], r["observer"], r["extra_per_1000_calls"])
                  for r in data["scenarios"]) == SCENARIOS, "Different scenarios")
    return data


def common_results(record):
    c = F(record["allocation"]["call_rate"])
    d = {key: F(item["margin"]) for key, item in record["minima"].items()}
    # The uncalled margin is weighted by the probability of receiving no call.
    return {
        "call_probability": str(c),
        "maximum_forecast_mse": str(F(1, 5) - d["loss"]),
        "maximum_failure": str(F(1, 5) - d["overall"]),
        "maximum_failure_given_no_call": str(F(1, 5) - d["uncalled"] / (1 - c)),
        "minimum_failures_prevented_per_1000_requests": str(1000 * d["gross"]),
    }


def replay(joint, data, row):
    case, terms = data["case"], data["terms"]
    fee = F(terms["per_call"]) + F(row["extra_per_1000_calls"]) / 1000
    agreement = dict(terms, observer=row["observer"], per_call=str(fee))
    record = joint.issue(case, agreement)
    receipt = joint.verify(case, agreement, record)
    require(receipt["verified"] is True and receipt["record_sha256"] == record["record_sha256"],
            "Record did not verify")
    require(all(item[key] is False for item in (record, receipt) for key in FLAGS),
            "Unexpected permission or validation claim")
    require(common_results(record) == data["expected_common"], "Different risk or call results")
    observed = {k: receipt[k] for k in ("factor", "privacy_met", "qualifying", "status")}
    minima = {}
    for site in ("primary", "alternative"):
        minima[site] = 1000 * F(record["minima"][site]["margin"])
        observed[site + "_saving_per_1000_requests"] = str(minima[site])
    require(observed == row["expected"], "Different decision, disclosure or saving")
    require(receipt["robust_supported"] is (observed["status"] == "supported"),
            "Inconsistent support flag")
    return agreement, record, dict(observed, verified=True, operating_permission=False,
                                   minimum_saving_per_1000_requests=str(min(minima.values())))


def altered_record(joint, case, agreement, record):
    changed = deepcopy(record)
    changed["minima"]["primary"]["margin"] = "0"
    try:
        joint.verify(case, agreement, changed)
    except ValueError as exc:
        require(str(exc) == "Certificate differs from its verified implications",
                "The altered record failed for an unexpected reason")
        return
    raise ValueError("The verifier accepted the altered record")


def main():
    checks = dict.fromkeys([name for name, _, _ in SCENARIOS] + ["altered_record"], "blocked")
    report = {"study": "certhead-snli-2.2.0/1", "checks": checks, "observations": {}}
    try:
        report["certhead_ai"] = version("certhead-ai")
        if report["certhead_ai"] != VERSION or sys.version_info < (3, 10):
            raise RuntimeError("Python 3.10 or later and certhead-ai 2.2.0 are required")
        import certhead
        from certhead import joint
        if certhead.__version__ != VERSION:
            raise RuntimeError("Unexpected CertHead import")
        data = reference()
    except (OSError, ImportError, RuntimeError) as error:
        report.update(result="blocked", detail=str(error))
    except (KeyError, TypeError, ValueError, ArithmeticError) as error:
        report.update(result="fail", detail=str(error))
    else:
        for row in data["scenarios"]:
            name = row["name"]
            try:
                agreement, record, result = replay(joint, data, row)
                report["observations"][name] = result
                checks[name] = "pass"
                if name == "base":
                    report["common"] = common_results(record)
                    name = "altered_record"
                    altered_record(joint, data["case"], agreement, record)
                    checks[name] = "pass"
            except Exception as error:
                checks[name] = "fail"
                report.setdefault("discrepancies", {})[name] = str(error)
        report["result"] = "pass" if all(v == "pass" for v in checks.values()) else "fail"
    print(json.dumps(report, indent=2))
    return {"pass": 0, "fail": 1, "blocked": 2}[report["result"]]


if __name__ == "__main__":
    sys.exit(main())
