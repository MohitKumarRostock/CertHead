"""Independent exact calculation for the two archived artificial composition reports."""
from collections import defaultdict
from fractions import Fraction as Q
from hashlib import sha256
from itertools import product
import json
from math import prod
from pathlib import Path

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
BITS = tuple(product((0, 1), repeat=5))
POSITIONS = range(5)
BASE = (0, 0, 1, 1)
ALTERNATE = (1, 0, 1, 1)
SCORES = (Q(1, 4), Q(3, 4))


def check(condition, what):
    if not condition:
        raise ValueError(what)


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(obj):
    return sha256(canonical(obj).encode("ascii")).hexdigest()


def expect(obj, **fields):
    check(canonical({k: obj[k] for k in fields}) == canonical(fields),
          "Mismatch in " + ", ".join(fields))


def read(path):
    def unique(items):
        check(len(items) == len(dict(items)), "Duplicate key")
        return dict(items)
    return json.loads(path.read_bytes(), object_pairs_hook=unique)


def report(name, cap):
    request = read(EXAMPLES / "inputs" / (name + ".json"))
    data = read(EXAMPLES / "reports" / (name + ".json"))
    expect(request, kind="joint", format="certhead.unified.request/1",
           data={"study": "composition", "ratio_limit": str(cap)})
    expect(data, input_sha256=digest(request), kind="joint", mode="exact_composition",
           report_sha256=digest({k: v for k, v in data.items() if k != "report_sha256"}),
           operating_permission=False, field_validation=False, external_replication=False)
    return data


def channel(g, z):
    return Q(4 if z == g else 1, 5)


def population(result):
    raw = result["head_input"]
    expect(raw, fit=[[99, 1], [91, 9], [8, 92], [2, 98]],
           assessment=[[49, 1], [50, 0], [0, 50], [1, 49]], public_artificial=True,
           ratio=4, format="certhead.head.table/1")

    def mse(rows):
        return sum(n * channel(BASE[j], z) * (s-y)**2 for j, row in enumerate(rows)
                   for y, n in enumerate(row) for z, s in enumerate(SCORES)) / sum(map(sum, rows))

    fitted, held = mse(raw["fit"]), mse(raw["assessment"])
    kernel = [[channel(g, z) for z in (0, 1)] for g in BASE]
    ratios = [p/q for r, t in product(kernel, repeat=2) for p, q in zip(r, t)]
    check(max(ratios) == 4 and held <= Q(1, 5), "Head criteria")
    expect(result["head"], version="2.1.0", input_sha256=digest(raw),
           training_size=400, assessment_size=200, training_risk=str(fitted),
           assessment_risk=str(held), decoder=list(map(str, SCORES)),
           segments=[[0, 2, 0], [2, 4, 1]], channel=[list(map(str, r)) for r in kernel],
           response_ratio=4, directed_message_checks=len(ratios), privacy_ratio=4,
           privacy_limit=4, risk_limit="1/5", privacy_met=True, risk_met=True,
           joint_support=True, operating_permission=False, central_privacy_claim=False)
    # Joint probability of disagreement, primary error and alternative error.
    atoms = defaultdict(Q)
    for j, row in enumerate(raw["assessment"]):
        for y, n in enumerate(row):
            for z in (0, 1):
                atoms[int(z != BASE[j]), int(z != y), int(ALTERNATE[j] != y)] += n*kernel[j][z]/200
    register = [[atoms[e, x, y]*1000 for x, y in ((0, 0), (1, 1), (1, 0), (0, 1))]+[0]
                for e in (0, 1)]
    check(sum(atoms.values()) == 1 and all(int(k) == k for r in register for k in r),
          "Probability register")
    expect(result["intervention"]["input"], counts=[list(map(int, r)) for r in register],
           responses=2, allowance=0, name="composition")
    return atoms, str(held)


def instructions(name):
    """Enumerate all subsets of marked positions before thinning the priority rule."""
    law = {}
    for flags in BITS:
        if name == "instruction_optimum":
            calls = [Q(0)]*5
            keep = Q(1, 2)/(1-Q(17, 25)**5)
            for marks in BITS[1:]:
                mass = prod(channel(f, m) for f, m in zip(flags, marks))
                for i in POSITIONS:
                    if marks[i]:
                        calls[i] += keep*mass/sum(marks)
        else:
            calls = [Q(24+9*f-sum(flags[:i]+flags[i+1:]), 250) for i, f in enumerate(flags)]
        check(min(calls) > 0 and sum(calls) <= Q(3, 4), "Call probabilities")
        law[flags] = calls+[1-sum(calls)]
    return law


def flip(bits, i):
    return bits[:i]+(1-bits[i],)+bits[i+1:]


def transcript(record, law):
    """Compute both full joint masses for each comparison, including the skip output."""
    joint = {}
    for g in BITS:
        for z in BITS:
            flags = tuple(x ^ y for x, y in zip(g, z))
            mass = prod(channel(x, y) for x, y in zip(g, z))
            joint[g, z] = [mass*p for p in law[flags]]
        check(sum(sum(joint[g, z]) for z in BITS) == 1, "Transcript mass")
    maximum, local, count = Q(0), Q(0), 0
    # Pool over the other four inputs uniformly to compute focal call rates.
    call = defaultdict(Q)
    for g, i, z in product(BITS, POSITIONS, BITS):
        left, right = joint[g, z], joint[flip(g, i), z]
        call[i, g[i], z[i]] += left[i]/16
        for p, q in zip(left, right):
            check(q > 0 and p <= Q(record["ratio"])*q, "Transcript inequality")
            maximum = max(maximum, p/q)
            count += 1
    for f, i in product(BITS, POSITIONS):
        local = max(local, *(p/q for p, q in zip(law[f], law[flip(f, i)])))
    check(count == 30720 and local <= 4, "Number of checks or instruction bound")
    # The reported disagreement witness is realized by taking all true indices zero.
    witness = record["attainment"]
    z = tuple(witness["disagreements"])
    i = witness["flipped_position"]-1
    o = (1, 2, 3, 4, 5, "skip").index(witness["output"])
    check(i in POSITIONS and joint[BITS[0], z][o]/joint[flip(BITS[0], i), z][o] == maximum,
          "Transcript witness")
    expect(witness, conditional=[str(law[z][o]), str(law[flip(z, i)][o])],
           message_factor=str(channel(0, z[i])/channel(1, z[i])))
    a, b = call[0, 0, 1]/channel(0, 1), call[0, 0, 0]/channel(0, 0)
    for i, g, z in product(POSITIONS, (0, 1), (0, 1)):
        check(call[i, g, z] == channel(g, z)*(a if g != z else b), "Focal selection law")
    check(0 <= b <= a <= 4*b and 4*(1-b)/(1-a) <= maximum, "No-call event")
    encoded = [list(map(str, law[f])) for f in BITS]
    expect(record, eligible=str(a), ineligible=str(b), checks=960,
           ratio=str(maximum), instruction_ratio=str(local),
           table=encoded, table_sha256=digest(encoded))
    return a, b, maximum, local, count


def evaluate(record, name, atoms, intervention):
    a, b, ratio, local, checks = transcript(record, instructions(name))
    primary = alternative = error = missed = cost = Q(0)
    excess = [Q(0), Q(0)]
    for (e, x, y), mass in atoms.items():
        rate = a if e else b
        primary += mass*x
        alternative += mass*y
        cost += mass*rate
        missed += mass*(1-rate)*x
        error += mass*((1-rate)*x + rate*(y if e else x))
        excess[e] += mass*(x-Q(1, 5))
    bound = -4*excess[1]/excess[0]
    check(cost <= Q(1, 10) and excess[0] < 0 < excess[1] and bound == Q(79, 19),
          "Mean capacity or necessary ratio")
    gain = primary-error
    slacks = [Q(1, 5)-error, (1-cost)/5-missed, gain-cost/50-Q(1, 250),
              alternative-error-Q(1, 250)]
    margin = min(slacks)
    check(margin > 0 and ratio > bound and
          slacks[1] == -excess[0]*(1-b)-excess[1]*(1-a), "Strict requirements")
    expect(record, rule=name, error=str(error), no_call_error=str(missed/(1-cost)),
           slacks=list(map(str, slacks)), margin=str(margin))
    if name == "instruction_optimum":
        # The other eligibility maps give nonpositive improvement.
        gains = [sum(m*(x-y) for (flag, x, y), m in atoms.items() if e == flag) for e in (0, 1)]
        check(gains[0] < 0 and sum(gains) < 0 and a == 4*b and cost == Q(1, 10)
              and excess[1]+excess[0]/4 > 0 and margin == slacks[1], "Instruction optimum")
        expect(intervention["finding"]["revised_rule"], mask=[0, 1], mixture=["0", "0", "1"],
               eligible=str(a), ineligible=str(b), slacks=record["slacks"],
               table_sha256=record["table_sha256"])
        expect(intervention["laws"]["revised_rule"], table=record["table"],
               table_sha256=record["table_sha256"], mean_call_rate=str(cost),
               probability_ratio=str(local))
    return dict(rule=name, transcript_checks=checks, ratio=str(ratio), error=str(error),
                no_call_error=str(missed/(1-cost)), gain=str(gain), mean_calls=str(cost),
                slacks=record["slacks"], margin=str(margin), strict_lower_bound=str(bound))


def main():
    caps = (Q(4), Q(21, 5))
    reports = [report(n, cap) for n, cap in zip(("joint", "joint_relaxed"), caps)]
    results = [d["result"] for d in reports]
    common = [{k: v for k, v in d.items() if k != "transcript"} for d in results]
    check(canonical(common[0]) == canonical(common[1]), "Different experiments")
    result = common[0]
    atoms, mse = population(result)
    expect(result, necessary_strict_lower_bound="79/19",
           optimized_over_all_joint_rules=False, operating_permission=False)
    names = ("instruction_optimum", "linear")
    check(len(result["rules"]) == 2, "Expected two rules")
    rules = [evaluate(rec, name, atoms, result["intervention"])
             for rec, name in zip(result["rules"], names)]
    statuses = []
    for d, cap in zip(reports, caps):
        feasible = [r for r in rules if Q(r["ratio"]) <= cap and Q(r["margin"]) > 0]
        chosen = (max(feasible, key=lambda r: Q(r["margin"])) if feasible else
                  min(rules, key=lambda r: Q(r["ratio"])))
        check(feasible or cap <= Q(79, 19), "No infeasibility proof")
        statuses.append("requirements_met" if feasible else "transcript_limit_failed")
        expect(d["decision"], status=statuses[-1])
        expect(d["result"]["transcript"], rule=chosen["rule"], ratio=chosen["ratio"],
               margin=chosen["margin"], ratio_limit=str(cap), joint_support=bool(feasible),
               privacy_met=Q(chosen["ratio"]) <= cap)
    print(json.dumps(dict(head_mse=mse, rules=rules, decisions=statuses,
                          operating_permission=False), indent=2))


if __name__ == "__main__":
    main()
