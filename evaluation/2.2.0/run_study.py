"""Offline reproduction of three synthetic CertHead 2.2.0 decisions and three controls.

The script contains reference results. Save any independent predictions first.
Run with python -I run_study.py in a fresh environment with the published wheel.
"""
from copy import deepcopy
from importlib import metadata
import json
import sys


VERSION = "2.2.0"
FLAGS = ("operating_permission", "external_replication", "field_validation",
         "commercial_clearance", "release_authorized")
# Minimum saving against the primary procedure in failure units per request.
TIGHT = "108821516423/2852126720000000"
WIDE = "-19351744041/167772160000000"
# Evidence, agreement, decision, qualifying laws, privacy factor, minimum saving.
CASES = (
    ("tighter", "terms", "supported", "all", "17/8", TIGHT),
    ("separate", "terms", "unresolved", "some", "17/8", WIDE),
    ("tighter", "supplier", "excluded", "all", "infinity", TIGHT),
)
CONTROLS = ("altered_record", "changed_case", "changed_terms")


def matches(record, receipt, status, qualifying, factor, saving):
    """Check the issued record and the separately verified receipt."""
    return (
        receipt["verified"] is True
        and all(item["status"] == status
                and item["qualifying"] == qualifying
                and item["privacy_met"] is (factor == "17/8")
                and item["robust_supported"] is (status == "supported")
                and all(item[key] is False for key in FLAGS)
                for item in (record, receipt))
        and receipt["record_sha256"] == record["record_sha256"]
        and receipt["factor"] == record["disclosure"]["factor"] == factor
        and record["minima"]["primary"]["margin"] == saving
    )


def rejection(joint, record, control):
    """Change one element of an otherwise verified example."""
    case = joint.example("separate" if control == "changed_case" else "tighter")
    terms = joint.example("supplier" if control == "changed_terms" else "terms")
    copy = deepcopy(record)
    expected = "Request or terms changed"
    if control == "altered_record":
        copy["minima"]["primary"]["margin"] = "0"
        expected = "Certificate differs from its verified implications"
    try:
        joint.verify(case, terms, copy)
    except ValueError as error:
        return str(error) == expected
    return False


def evaluate(joint, checks):
    baseline = None
    for data, agreement, *reference in CASES:
        name = data + "_" + agreement
        try:
            record = joint.issue(joint.example(data), joint.example(agreement))
            receipt = joint.verify(joint.example(data), joint.example(agreement), record)
            passed = matches(record, receipt, *reference)
        except OSError:
            continue  # A local file problem leaves this check blocked.
        except Exception:
            passed = False
        checks[name] = "pass" if passed else "fail"
        if passed and name == "tighter_terms":
            baseline = record

    if baseline is not None:
        for name in CONTROLS:
            try:
                passed = rejection(joint, baseline, name)
            except OSError:
                continue
            except Exception:
                passed = False
            checks[name] = "pass" if passed else "fail"


def main():
    names = [a + "_" + b for a, b, *_ in CASES]
    checks = dict.fromkeys(["installation", *names, *CONTROLS], "blocked")
    version = None
    try:
        found = metadata.version("certhead-ai")
        if found in ("2.1.0", VERSION):
            version = found
        else:
            version = "other"
        if found == VERSION and sys.version_info >= (3, 10):
            import certhead
            from certhead import joint
            if certhead.__version__ == VERSION:
                checks["installation"] = "pass"
                evaluate(joint, checks)
    except Exception:
        # Installation failures leave the prerequisite and dependent checks blocked.
        pass

    outcome = "fail" if "fail" in checks.values() else (
        "blocked" if "blocked" in checks.values() else "pass")
    family = {"darwin": "macOS", "linux": "Linux", "win32": "Windows"}
    print(json.dumps({
        "study": "certhead-joint-2.2.0/1",
        "os": family.get(sys.platform, "other"),
        "python": ".".join(map(str, sys.version_info[:3])),
        "certhead_ai": version,
        "checks": checks,
        "result": outcome,
    }, indent=2))
    return {"pass": 0, "fail": 1, "blocked": 2}[outcome]


if __name__ == "__main__":
    sys.exit(main())
