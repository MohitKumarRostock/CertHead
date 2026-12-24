"""Cross-check the public wind record without installing or importing CertHead.

Run with python -I inspect_wind.py PATH_TO_PUBLISHED_WHEEL. The calculations
start with the released interval endpoints and simulated event times. They do
not reconstruct the fit or interval derivations, prove privacy or grant live
authorization. Running this project tool alone cannot establish independence.
"""
import argparse
from collections import Counter
from datetime import date
from fractions import Fraction as F
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
from zipfile import BadZipFile, ZipFile

WHEEL_SHA256 = "f6603785354450a4e7bf313f1a5f2f3f836e662ce86c1ccfa8549db9f7b86d90"
LIMITS = dict(risk="1/10", excess="1/100", central="1", local="2", recall="7/10",
              false_alarm="1/5", improvement="1/20", cost_saving="0", capacity="9/20")
DAY = 86400


class WindMismatch(ValueError):
    """An explicit contradiction in the released decision or timing evidence."""


def check(condition):
    if not condition:
        raise WindMismatch("Wind record mismatch")


def endpoints(pair):
    lo, hi = F(pair["lower"]), F(pair["upper"])
    check(lo <= hi)
    return lo, hi


def classify(report):
    """Compare all nine bounds to the registered criteria using exact fractions."""
    certs = report["certificates"]
    check(certs.keys() == LIMITS.keys() and report["deployable"] is False)
    check(certs["central"]["delta"] == certs["local"]["delta"] == "0")
    check(certs["local"]["ratio"] == "369/50")
    count = 0
    for key, bound in certs.items():
        check(bound["limit"] == LIMITS[key])
        lo, hi = endpoints(bound)
        limit = F(LIMITS[key])
        if key == "improvement":  # Paired margin against the 5% target.
            lo, hi = endpoints(report["margin"])
            passed, failed = lo >= 0 and F(report["baseline"]["lower"]) > 0, hi < 0
        elif key == "recall":
            passed, failed = lo >= limit, hi < limit
        elif key == "cost_saving":
            passed, failed = lo > limit, hi <= limit
        else:
            passed, failed = hi <= limit, lo > limit
        status = "CERTIFIED" if passed else "REJECTED" if failed else "INCONCLUSIVE"
        check(bound["status"] == status)
        count += passed
    check(report["passed"] == count and report["all_nine"] is (count == 9))
    return count


def decisions(history, windows):
    """Reconstruct this study's active path, including its two-cohort switch."""
    plan = history["plan"]
    check(history["deployable"] is False and history["complete"] is True)
    check(plan["minimum_gain"] == "1/1000" and plan["ttl_seconds"] == 95 * DAY)
    check(len(history["base"]["models"]) == 12 and len(windows) == 5)
    current = challenger = None
    rows = []
    for event, period, window in zip(history["events"], plan["periods"], windows, strict=True):
        check(event["name"] == window["name"] == period["name"])
        check(event["n"] == period["n"] == event["assessment"]["n"])
        check(event["policy"] == period["policy"] == plan["design"]["policy"])
        check(event["deployable"] is False and event["state"] == "ACTIVE")
        reports = event["reports"]
        check(len(reports) == 12)
        scores = [classify(report) for report in reports]
        eligible = [i for i, score in enumerate(scores) if score == 9]
        check(eligible == event["choice"]["eligible"] and eligible)

        def rank(i):
            report = reports[i]
            return (F(report["operating"]["cost"]["upper"]),
                    F(report["certificates"]["risk"]["upper"]), i)

        check(min(eligible, key=rank) == event["choice"]["index"])
        check(current == event["previous_focus"])
        if current is None:
            check(not event["comparisons"])
            current, action = min(eligible, key=rank), "CERTIFY"
        else:
            comparisons = event["comparisons"]
            check(sorted(c["index"] for c in comparisons) == [i for i in eligible if i != current])
            winners = []
            for item in comparisons:
                better = endpoints(item["gain"])[0] > F(plan["minimum_gain"])
                check(item["positive"] is better)
                if better:
                    winners.append(item["index"])
            if challenger in winners:
                current, challenger, action = challenger, None, "REPLACE"
            else:
                challenger, action = min(winners, key=rank, default=None), "RENEW"
        check(current in eligible and type(event["focus"]) is int and current == event["focus"])
        check(event["passed"] == 9 and event["action"] == action and event["pending"] == challenger)
        rows.append((current, action, window["end"] + window["delay"]))
    check([r[0] for r in rows] == [6, 6, 0, 0, 0])
    check([r[1] for r in rows] == ["CERTIFY", "RENEW", "REPLACE", "RENEW", "RENEW"])
    return rows


def replay(history, protocol, receipts, journal):
    """Reconstruct the simulated clock and compare all request and join records."""
    spec = protocol["spec"]
    check(protocol["requirements"] == LIMITS and spec["label_delay"] == 2 * DAY)
    rows = decisions(history, spec["windows"])
    entries = [json.loads(line) for line in journal.splitlines()]
    approvals = [v for _, kind, v in entries if kind == "assessment"]
    check(approvals == receipts["decisions"])
    for approval, (head, _, start), event in zip(approvals, rows, history["events"], strict=True):
        check(approval["head"] == head and approval["decided"] == start)
        check(approval["expires"] == start + 95 * DAY and approval["tip"] == event["event_id"])
    requests, expired, states = {}, Counter(), Counter()
    flags = joined = 0
    last = 0
    for _, kind, record in entries:
        at = record["decided"] if kind == "assessment" else record["at"]
        check(last <= at <= spec["finish"])
        last = at
        if kind == "assessment":
            continue
        if kind == "join":
            request = requests[record["request"]]
            check(request["state"] == "ACTIVE" and request["joined"] is None)
            check(at == request["at"] + spec["label_delay"])
            request["joined"] = at
            joined += 1
            continue
        check(kind == "request" and at not in requests and record["joined"] is None)
        active = next((a for a in reversed(approvals) if a["decided"] <= at), None)
        state = "PENDING" if active is None else "EXPIRED" if at >= active["expires"] else "ACTIVE"
        check(record["state"] == state and record["head"] == (active and active["head"]))
        if active:
            check(record["tip"] == active["tip"])
        symbol = record["symbol"]
        if state == "ACTIVE":
            ticks = history["base"]["models"][record["head"]]["ticks"]
            check(type(symbol) is int and 0 <= symbol < len(ticks))
            flags += ticks[symbol] >= 10
        else:
            check(symbol is None)
        if state == "EXPIRED":
            expired[at // DAY] += 1
        requests[at] = record
        states[state] += 1
    check(list(requests) == spec["requests"] and list(requests.values()) == receipts["requests"])
    first = (date(2015, 6, 6) - date(1970, 1, 1)).days
    check(expired == {day: 4 for day in range(first, first + 9)})
    check(states == {"PENDING": 370, "ACTIVE": 1525, "EXPIRED": 36})
    assessed = sum(e["n"] for e in history["events"])
    reports = sum(len(e["reports"]) for e in history["events"])
    check(assessed == 258392 and flags == 377 and joined == states["ACTIVE"])
    return dict(assessed=assessed, reports=reports, certificates_checked=reports * len(LIMITS),
                heads=[r[0] for r in rows], decisions=[r[1] for r in rows],
                passed=[e["passed"] for e in history["events"]], journal_entries=len(entries),
                requests=len(requests), pending=states["PENDING"], served=states["ACTIVE"],
                joined=joined, review_flags=flags, expired=states["EXPIRED"], expired_days=len(expired))


def inspect_wheel(path):
    data = Path(path).read_bytes()
    if sha256(data).hexdigest() != WHEEL_SHA256:
        raise ValueError("Wheel hash mismatch")
    with ZipFile(BytesIO(data)) as wheel:
        prefix = "certhead/borne_run/"
        args = [json.loads(wheel.read(prefix + name + ".json"))
                for name in ("history", "protocol", "receipts")]
        return replay(*args, wheel.read(prefix + "journal.txt"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("wheel", type=Path)
    try:
        print(json.dumps(inspect_wheel(parser.parse_args().wheel), indent=2))
    except (OSError, BadZipFile, LookupError, ValueError, TypeError, ArithmeticError):
        print("Cross-check stopped. Check the published wheel and its SHA-256.", file=sys.stderr)
        raise SystemExit(1)
