"""Phase 12.17. Exact fitting and two historical replays of the unmodified CertHead 2.1.0 library.

The historical verifier follows the Phase 12.14 interface. The finite exercise
uses artificial tables only. It makes no release of protected training data.
"""
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations_with_replacement, product
from pathlib import Path
import json

_VERSION = "2.1.0"
_ARCHIVE = "3f91a281078ae67ec1ed8dbdd86ab96762f103fd59e68bf92f80bbf6d630eb29"
_CRITERIA = ("risk", "excess", "central", "local", "recall", "false_alarm",
             "improvement", "cost_saving", "capacity")
_GRID, _OUTPUTS = 4, 3
_RISK, _FACTOR = F(1, 5), 4
# Every pruning of the balanced four-cell tree, represented by right endpoints.
_PRUNINGS = ((4,), (2, 4), (1, 2, 4), (2, 3, 4), (1, 2, 3, 4))


def _require(condition, message):
    if not condition:
        raise ValueError("Stable assessment stopped. " + message)


def _digest(record):
    data = json.dumps(record, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True, allow_nan=False).encode("ascii")
    return sha256(data).hexdigest()


def _version():
    import certhead
    _require(certhead.__version__ == _VERSION, "Expected CertHead 2.1.0")


def example():
    """A balanced artificial binary population in two distinct fixed tables."""
    return dict(format="certhead.head.table/1", public_artificial=True,
                fit=[[99, 1], [91, 9], [8, 92], [2, 98]],
                assessment=[[48, 2], [46, 4], [5, 45], [1, 49]], ratio=4)


def _validate(data):
    _require(type(data) is dict and set(data) == set(example())
             and data["format"] == "certhead.head.table/1"
             and data["public_artificial"] is True,
             "Expected an explicitly public artificial count table")
    _require(type(data["ratio"]) is int and 1 <= data["ratio"] <= 64,
             "The response ratio must be an integer from 1 to 64")
    for role in ("fit", "assessment"):
        table = data[role]
        _require(type(table) is list and len(table) == 4
                 and all(type(row) is list and len(row) == 2
                         and all(type(v) is int and 0 <= v <= 1_000_000 for v in row)
                         for row in table)
                 and 1 <= sum(map(sum, table)) <= 1_000_000,
                 "Expected four [negative, positive] rows with total size 1 to 1000000")


def _minimum(counts, ratio):
    """Direct search over all books, prunings and leaf assignments."""
    best = None
    trials = 0
    for k in range(1, _OUTPUTS + 1):
        denominator = (ratio + k - 1) * _GRID**2
        for ticks in combinations_with_replacement(range(_GRID+1), k):
            # Sum the squared deviations over all possible response messages.
            loss = [[sum((ratio if j == z else 1) * (t - _GRID*y)**2
                         for z, t in enumerate(ticks)) for y in (0, 1)] for j in range(k)]
            for ends in _PRUNINGS:
                groups = [tuple(sum(row[y] for row in counts[i:h]) for y in (0, 1))
                          for i, h in zip((0, *ends[:-1]), ends)]
                for assigned in product(range(k), repeat=len(ends)):
                    trials += 1
                    cost = sum(n0 * loss[j][0] + n1 * loss[j][1]
                               for j, (n0, n1) in zip(assigned, groups))
                    key = (F(cost, denominator), len(ends), k, ticks)
                    if best is None or key < best:
                        best = key
    _require(trials == 5740, "Incomplete enumeration")
    return best, trials


def _kernel(model, ratio):
    """Return the index distribution conditional on each public input cell."""
    ticks, segments = model["ticks"], model["segments"]
    k = len(ticks)
    _require(1 <= k <= _OUTPUTS and ticks == sorted(ticks)
             and all(type(t) is int and 0 <= t <= _GRID for t in ticks), "Decoder")
    ends = tuple(s[1] for s in segments)
    _require(ends in _PRUNINGS, "Pruning")
    rows = []
    for i, h, assigned in segments:
        _require(type(i) is int and type(h) is int and i == len(rows)
                 and type(assigned) is int and 0 <= assigned < k, "Assignment")
        law = [F(ratio if z == assigned else 1, ratio+k-1) for z in range(k)]
        _require(sum(law) == 1 and min(law) > 0, "Message distribution")
        rows.extend([law] * (h-i))
    return rows


def _risk(table, ticks, kernel):
    """Average over the table and the exact conditional randomized response."""
    return sum(count * p * (F(t, _GRID)-y)**2
               for counts, row in zip(table, kernel, strict=True)
               for y, count in enumerate(counts)
               for t, p in zip(ticks, row, strict=True)) / sum(map(sum, table))


def assess(data):
    """Fit a binary score on public artificial counts. Evaluate on another fixed table."""
    _validate(data)
    _version()
    from certhead.optimizer import optimize
    ratio = data["ratio"]
    fit, test = data["fit"], data["assessment"]
    model = optimize(fit, 4, _GRID, _OUTPUTS, ratio)
    ticks = model["ticks"]
    law = _kernel(model, ratio)
    optimum, trials = _minimum(fit, ratio)
    train = _risk(fit, ticks, law)
    _require((F(model["objective"]), len(model["segments"]), len(ticks), tuple(ticks)) == optimum
             and train * sum(map(sum, fit)) == optimum[0], "Fitting disagreement")
    held = _risk(test, ticks, law)
    # All input cells count, including unobserved ones. Decoder ticks may repeat.
    worst = max(p / q for r in law for s in law for p, q in zip(r, s, strict=True))
    _require(worst in (1, ratio), "Unexpected likelihood ratio")
    return dict(format="certhead.head.finding/1", version=_VERSION,
                input_sha256=_digest(data), training_size=sum(map(sum, fit)),
                assessment_size=sum(map(sum, test)), response_ratio=ratio,
                decoder=[str(F(t, _GRID)) for t in ticks], segments=model["segments"],
                channel=[[str(v) for v in row] for row in law],
                training_risk=str(train), assessment_risk=str(held), risk_limit=str(_RISK),
                privacy_ratio=int(worst), privacy_limit=_FACTOR,
                risk_met=held <= _RISK, privacy_met=worst <= _FACTOR,
                joint_support=held <= _RISK and worst <= _FACTOR,
                enumerated_assignments=trials, directed_message_checks=16*len(ticks),
                scope="Exact mean squared score error on a fixed artificial assessment table.",
                observation="One randomized index from the fixed prediction head.",
                central_privacy_claim=False, external_replication=False,
                field_validation=False, operating_permission=False)


def _period(event, row, receipt):
    reports = event["reports"]
    index = event["focus"]
    _require(type(index) is int and 0 <= index < len(reports) and
             index == row["head"] == receipt["head"] and
             row["name"] == event["name"] == receipt["name"] and
             row["n"] == event["n"] and row["decision"] == event["action"] and
             receipt["tip"] == event["event_id"] and event["deployable"] is False,
             "Mismatched assessment or decision receipt")
    for report in reports:
        checks = report["certificates"]
        passed = sum(v["status"] == "CERTIFIED" for v in checks.values())
        _require(set(checks) == set(_CRITERIA) and report["passed"] == passed and
                 report["all_nine"] is (passed == 9) and report["deployable"] is False,
                 "Candidate report differs from the nine criteria")
    focus = reports[index]
    _require(event["passed"] == row["passed"] == focus["passed"] and
             row["eligible"] == [j for j,r in enumerate(reports) if r["all_nine"]],
             "Candidate selection disagrees with the reports")
    return dict(row, event_id=event["event_id"], certificates=focus["certificates"],
                opened=receipt["opened"], expires=receipt["expires"],
                improvement_margin=focus["margin"], baseline=focus["baseline"])


def history():
    """Recompute the original v2.1.0 historical verification and all nine checks."""
    _version()
    from certhead import review20
    record = review20.verify(expected_id=_ARCHIVE)
    _require(record["evidence_id"] == _ARCHIVE and
             _digest({k:v for k,v in record.items() if k != "evidence_id"}) == _ARCHIVE,
             "Unexpected historical evidence")
    h, protocol, summary = record["history"], record["protocol"], record["summary"]
    _require(h["complete"] is True and h["deployable"] is False and
             h["plan"]["deployment"] is False and protocol["deployable"] is False and
             record["deployable"] is False and record["replay_privacy_spend"] == 0,
             "Unexpected replay authority or spending")
    periods = [_period(event, row, receipt) for event, row, receipt in zip(
        h["events"], summary["history"], record["receipts"]["decisions"], strict=True)]
    _require(len(periods) == 5 and periods[-1]["event_id"] == h["tip"] and
             sum(p["issued"] for p in periods) == summary["served"] and
             sum(p["n"] for p in periods) == summary["assessed"] and
             summary["requests"] == summary["served"] + summary["blocked"],
             "Incomplete historical replay")
    return dict(format="certhead.stable.result/1", version=_VERSION,
                evidence_id=record["evidence_id"], protocol_id=record["protocol_id"],
                journal_id=record["journal_id"], history_id=h["tip"],
                plan_id=protocol["plan_id"], criterion_names=list(_CRITERIA),
                summary={k:v for k,v in summary.items() if k != "history"}, periods=periods,
                scope=protocol["scope"], ttl_seconds=h["plan"]["ttl_seconds"],
                label_delay_seconds=protocol["spec"]["label_delay"],
                replay_privacy_spend=record["replay_privacy_spend"], verified=True,
                deployable=False, field_validation=False, operating_permission=False,
                limitations=[
                    "Historical wind measurements with simulated service timing and charges.",
                    "The performance bounds concern fixed assessment cohorts and release noise.",
                    "The privacy bounds require the original mechanisms and trust assumptions.",
                    "Historical actions confer no present authority and no guarantee for other tasks."
                ])


_SDK_FILE = "4c24103588296ebfe58e1ea0d05e674969c119c98a7fa7ea5b050b433b19ce5e"
_SDK_PLAN = "8c4c775df0c825b7be5307eb424efac91bf9769b3e2122b0a9b4a871aa6dbb07"
_SDK_TIP = "aedb0b7c0546987d2086332ba49f40c1a87089b4a241fa54ec4c504e268368ed"
_SDK_REPORT = "9e24f3adb0a3bcb808eb01d1b3223719386150597ed701e8419469a6cfbab790"


def frozen():
    """Verify the separate artificial Task run without a ledger, random draws or inference."""
    _version()
    from certhead import verify_renewal
    path = Path(__file__).resolve().parent / "data" / "history.json"
    _require(sha256(path.read_bytes()).hexdigest() == _SDK_FILE, "Different Task evidence")
    trace = verify_renewal(path, expected_id=_SDK_TIP)
    _require(trace["complete"] is True and trace["deployable"] is False
             and trace["plan"]["deployment"] is False and _digest(trace["plan"]) == _SDK_PLAN
             and trace["tip"] == _SDK_TIP and len(trace["events"]) == 2,
             "Different Task plan or history")
    periods = []
    for event in trace["events"]:
        i = event["focus"]
        _require(event["deployable"] is False and i == 0 and len(event["reports"]) == 2,
                 "Unexpected Task evaluation")
        for candidate in event["reports"]:
            checks = candidate["certificates"]
            passed = sum(v["status"] == "CERTIFIED" for v in checks.values())
            _require(set(checks) == set(_CRITERIA) and candidate["passed"] == passed
                     and candidate["all_nine"] is (passed == 9)
                     and candidate["deployable"] is False, "Unexpected Task checks")
        periods.append(dict(name=event["name"], n=event["n"], head=i, action=event["action"],
                            passed=event["passed"], candidates=len(event["reports"]),
                            certificates=event["reports"][i]["certificates"]))
    summary = dict(format="certhead.artificial.history/1", stable=_VERSION,
                   plan_id=_SDK_PLAN, history_id=_SDK_TIP, periods=periods,
                   screen=trace["base"]["gate"]["action"], artificial=True,
                   field_validation=False, operating_permission=False)
    _require(_digest(summary) == _SDK_REPORT, "Unexpected Task report")
    return dict(summary, version=_VERSION, evidence_sha256=_SDK_FILE,
                verified=True, deployable=False, replay_privacy_spend=0,
                scope="Two fixed artificial cohorts with separate noisy assessments.")
