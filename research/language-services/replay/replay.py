"""Read only the packaged public records. No fitting, network access or new draws."""

import argparse
import csv
import hashlib
import io
import json
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from audit_math import (HIGH, LOW, MAX_REVIEW, MAX_RISK, REFERRAL_RATIO, check,
                        paired, performance, prefix_bit, risk_floor, service)

DATA = HERE / "data"
MANIFEST = "3ba29b21a1ac42fe59ada2e75d4328a37c34cb7a7eb67d8f061515fea614476d"


def inputs(root):
    manifest = (root / "SHA256SUMS").read_bytes()
    check(hashlib.sha256(manifest).hexdigest() == MANIFEST, "Unexpected evidence manifest")
    files = {}
    for line in manifest.decode("ascii").splitlines():
        expected, name = line.split("  ", 1)
        raw = (root / name).read_bytes()
        check(hashlib.sha256(raw).hexdigest() == expected, "Changed evidence file " + name)
        files[name] = raw
    return files


def rows(raw):
    return list(csv.DictReader(io.StringIO(raw.decode("ascii"), newline=""), strict=True))


def review(rejected, coin):
    check(type(coin) is int and 0 <= coin < 1845, "Invalid referral coin")
    return coin < (1476 if rejected else 200)


def rfc(data):
    """Phase 11.8. Verify the compressed census and reconstruct the simulated requests."""
    census = json.loads(data["11.8/census.json"])
    excluded = set(census["omitted"])
    ids = [i for i in range(census["first"], census["last"] + 1) if i not in excluded]
    check(len(ids) == 7880 and census["admitted"] == [1, 0, 0, 0, 0]
          and census["wrong"] == [0] * 5, "Unexpected census structure")
    digest = hashlib.sha256(b"key,fault,admitted,wrong\n")
    for key in ids:
        for j, (a, b) in enumerate(zip(census["admitted"], census["wrong"])):
            digest.update(f"{key},{j},{a},{b}\n".encode("ascii"))
    check(digest.hexdigest() == census["sha256"], "RFC census mismatch")

    draws = json.loads(data["11.8/draws.json"])
    lab = rows(data["11.8/lab.csv"])
    check(len(draws) == len(lab) == 1000, "Missing RFC draw")
    d = u = agreed = 0
    incidents = Counter()
    for i, ((index, roll, kind, coin), row) in enumerate(zip(draws, lab)):
        check(0 <= index < len(ids) and 0 <= roll < 100 and 0 <= kind < 4, "Malformed RFC draw")
        r = {key: int(value) for key, value in row.items()}
        event = 1 + kind if roll < 8 else 0
        incidents[event] += 1
        check((i, ids[index], event) == (r["index"], r["key"], r["incident"]), "RFC key mismatch")
        check(r["bound"] == r["repair"] == r["direct"] == int(event == 0), "Unequal final answers")
        check(r["agrees"] == r["agree"] == int(r["raw"] == 1), "Inconsistent agreement")
        agreed += r["agree"]
        sent = review(event != 0, coin)
        failed = not sent and event != 0
        check((r["D"], r["U"]) == (sent, failed), "RFC outcome mismatch")
        d += sent
        u += failed
    check(incidents == {0: 917, 1: 17, 2: 21, 3: 26, 4: 19}, "Incident counts changed")
    prob = service(len(draws), d, u)
    recorded = json.loads(data["11.8/public_draw.json"])
    integer = int(recorded["uniform_hex"], 16)
    check(0 <= integer < prob.denominator, "Invalid original uniform integer")
    bit = int(integer < prob.numerator)
    check((d, u, bit) == (160, 17, 1) and bit == recorded["outcome"], "RFC decision mismatch")
    return dict(issued=len(ids), altered_returns=4 * len(ids), population=performance(F(2, 25)),
                simulation=dict(n=len(draws), verified=incidents[0], direct=incidents[0],
                                agreeing_model=agreed, reviews=d, unreviewed_failures=u,
                                conditional_probability=float(prob), approval=bit))


def context(data):
    """Phase 11.9. Replay descriptive comparisons from aligned indicator vectors."""
    policies = json.loads(data["11.9/policies.json"])
    out = {}
    for name, n, model, base in (("schedule", 577, "augmented", "lexical"),
                                  ("support", 200, "MiniLM", "lexical")):
        arms = policies[name]
        methods = {}
        for key, arm in arms.items():
            hit, withheld = arm["hit"], arm["withheld"]
            check(len(hit) == len(withheld) == n and set(hit + withheld) <= set("01"),
                  "Invalid indicator vector")
            h, z = hit.count("1"), withheld.count("1")
            k = sum(a == b == "1" for a, b in zip(hit, withheld))
            policy = performance(F(z, n), F(n - z - h + k, n))
            floor = risk_floor(F(n - h, n))
            if policy["review"] <= MAX_REVIEW:
                check(policy["risk"] >= floor, "Policy beats the oracle")
            methods[key] = dict(hits=h, withheld=z, hits_withheld=k, oracle_risk=floor, **policy)
        pairs = Counter(zip(arms[model]["hit"], arms[base]["hit"]))
        out[name] = dict(n=n, methods=methods, comparison=[model, base],
                         first_only=pairs["1", "0"], second_only=pairs["0", "1"])
    return out


def register(cases, key):
    """Give equal weight to tasks, then equal weight to manuals and their tasks."""
    docs = defaultdict(list)
    for row in cases:
        docs[row["doc"]].append(int(row[key] == "R"))
    z = [F(sum(v), len(v)) for v in docs.values()]
    withheld = sum(sum(v) for v in docs.values())
    return dict(admitted=len(cases) - withheld, withheld=withheld,
                equal_tasks=performance(F(withheld, len(cases))),
                equal_manuals=performance(sum(z) / len(z)),
                manuals_over_workload_limit=sum(performance(v)["review"] > MAX_REVIEW for v in z))


def experiment(cases, tape, compare_cost):
    check(len(tape["draws"]) == 2000, "Wrong sample size")
    d = u = 0
    pairs = {"lexical": [], "direct": []}
    for i, coin in tape["draws"]:
        check(type(i) is int and 0 <= i < len(cases), "Invalid task index")
        row = cases[i]
        candidate = row["mini"]
        sent = review(candidate == "R", coin)
        d += sent
        u += not sent and candidate != "G"
        if compare_cost:
            for key, values in pairs.items():
                values.append(candidate + row[key])
    q = service(len(tape["draws"]), d, u)
    result = dict(reviews=d, unreviewed_failures=u, workload_risk_probability=float(q))
    if compare_cost:
        for key, values in pairs.items():
            mean, probability, counts = paired(values)
            result[key] = dict(net=str(mean), component=float(probability), pairs=counts)
            q = min(q, probability)
    result.update(joint_probability=float(q), approval=prefix_bit(q, tape["uniform256"]))
    return result


def manuals(data):
    """Phase 11.10. Rebuild decisions from the original row order and random tape."""
    cases = rows(data["11.10/cases.csv"])
    tape = json.loads(data["11.10/tape.json"])
    check(tape["n"] == len(cases) == len({(c["doc"], c["q"]) for c in cases}) == 1733,
          "Missing or duplicated task")
    check(len({c["doc"] for c in cases}) == 61, "Wrong number of manuals")
    for c in cases:
        check(c["service"] == "1" and c["reference"] in {"0", "1"}, "Missing parser result")
        eligible = c["reference"] == "1"
        check(c["direct"] == ("G" if eligible else "R"), "Direct status mismatch")
        for key, depth in (("mini", "depth_m"), ("lexical", "depth_l")):
            wanted = int(c[depth])
            check((1 <= wanted <= int(c["titles"])) if eligible else wanted == 0, "Invalid depth")
            check(c[key] == ("G" if 1 <= wanted <= 5 else "R"), "Ranking status mismatch")
        check(int(c["corrupt"]) == 10 * eligible and c["accepted_corrupt"] == "0",
              "Unexpected integrity challenge result")
    decisions = {j: experiment(cases, tape[j], j == "B") for j in ("A", "B")}
    check(decisions == json.loads(data["11.10/decision.json"]), "Decision mismatch")
    arms = {k: register(cases, k) for k in ("mini", "lexical", "direct")}
    return dict(n=len(cases), manuals=61, methods=arms,
                challenges=sum(int(c["corrupt"]) for c in cases),
                correct_only_mini=sum(c["mini"] == "G" and c["lexical"] == "R" for c in cases),
                correct_only_lexical=sum(c["mini"] == "R" and c["lexical"] == "G" for c in cases),
                draws_per_assessment=2000, assessments=decisions)


def replay():
    data = inputs(DATA)
    check(F(1476, 1845) == HIGH and F(200, 1845) == LOW, "Referral mismatch")
    check(max(HIGH / LOW, (1 - LOW) / (1 - HIGH)) == REFERRAL_RATIO, "Privacy ratio mismatch")
    return {"scope": "Public laboratory replay. No new draw or field approval.",
            "limits": dict(review=MAX_REVIEW, risk=MAX_RISK),
            "11.8": rfc(data), "11.9": context(data), "11.10": manuals(data)}


def report(result):
    def rates(r):
        return f"review {float(r['review']):.2%}, risk {float(r['risk']):.2%}, cost {float(r['cost']):.4f}"

    print("CertHead | Recorded public experiments")
    print("Limits are 20% review and 5% failure among unreviewed requests.\n")
    m = result["11.10"]
    print("11.10  Complete procedure sections | 1,733 tasks in 61 manuals")
    for key, label in (("mini", "MiniLM"), ("lexical", "TF-IDF"), ("direct", "Direct")):
        a = m["methods"][key]
        print(f"  {label:<7} {a['admitted']} correct admissions, {rates(a['equal_tasks'])}")
    print("  MiniLM review with equal manual weights",
          f"{float(m['methods']['mini']['equal_manuals']['review']):.2%}")
    print("  Recorded decisions on separate 2,000-request simulations")
    for key, row in m["assessments"].items():
        tag = "approved" if row["approval"] else "not approved"
        print(f"    {key}  {tag}, {row['reviews']} reviews, {row['unreviewed_failures']} unreviewed failures")
    print("  A tested workload and risk. B also required savings against both alternatives.\n")
    print("11.9   Fixed proposals | descriptive comparisons only")
    for task, key, label in (("schedule", "lexical", "Schedule, conventional"),
                             ("schedule", "augmented", "Schedule, with MiniLM"),
                             ("support", "lexical", "One support citation, TF-IDF"),
                             ("support", "MiniLM", "One support citation, MiniLM")):
        population = result["11.9"][task]
        row = population["methods"][key]
        print(f"  {label:<29} {row['hits']}/{population['n']} hits, "
              f"risk {float(row['risk']):.2%}, oracle floor {float(row['oracle_risk']):.2%}")
    x = result["11.8"]
    print("\n11.8   RFC date lookup | uniform requests and 8% simulated retrieval faults")
    print("  Verified repair and direct extraction agree,", rates(x["population"]))
    s = x["simulation"]
    tag = "approved" if s["approval"] else "not approved"
    print(f"  Recorded simulation {tag}, {s['reviews']} reviews, "
          f"{s['unreviewed_failures']} unreviewed failures in {s['n']} requests.")
    print("\nCosts use 1 per review and 20 per unreviewed failure.")
    print(result["scope"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--json", action="store_true", help="Print machine-readable results")
    args = parser.parse_args()
    result = replay()
    if args.json:
        print(json.dumps(result, default=str, indent=2, sort_keys=True))
    else:
        report(result)
