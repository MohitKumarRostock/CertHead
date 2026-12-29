"""Assess a fixed artificial language experiment through the three pinned packages."""
import argparse
from fractions import Fraction as Q
from hashlib import sha256
from itertools import product
import json
from math import prod
from pathlib import Path
import sys

import certhead_unified as u


VARIANTS = ("orders", "orders_swap")
BITS = tuple(product((0, 1), repeat=5))


def check(ok, message):
    if not ok:
        raise ValueError(message)


def digest(value):
    return sha256(u.canonical(value)).hexdigest()


def registers(cache):
    request = u.example("orders")
    source = "score_replay" if cache is None else "local_inference"
    request["data"]["source"] = source
    report = u.assess(request, cache=cache)
    evidence = report["result"]["language"]
    check(report["mode"] == source and evidence["reran_models"] is (cache is not None),
          "Unexpected source of token scores")
    # Local inference verifies both full registers. Consume stored bytes only on equality.
    data = {}
    for name in VARIANTS:
        register = u.load(Path(u.__file__).parent / "data" / (name+"_scores.json"))
        check(digest(register) == evidence["register_sha256"][name], "Changed scores")
        cases = register["cases"]
        check([c["id"] for c in cases] == [f"Q{i:02d}" for i in range(1, 31)],
              "Case identities or order changed")
        data[name] = cases
    return dict(input=request, report=report), data


def cell(case):
    return 2*case["code"] + int(case["primary"]["answer"] == 2)


def counts(cases):
    table = [[0, 0] for _ in range(4)]
    for case in cases:
        wrong = int(case["primary"]["answer"] != case["reference"])
        table[cell(case)][wrong] += 1
    return table


def paired(name, cases, weights):
    """Integrate over the transmitted bit. The five units per case are probability mass."""
    rows = [[0]*5 for _ in range(2)]
    both = wrong = 0
    for c in cases:
        x, y = (c[role]["answer"] != c["reference"] for role in ("primary", "alternative"))
        same = c["primary"]["answer"] == c["alternative"]["answer"]
        both += int(x and y)
        wrong += int(x)
        col = int(x) if same else {(True, False): 2, (False, True): 3, (True, True): 4}[x, y]
        for z, mass in enumerate(weights[cell(c)]):
            rows[z][col] += mass
    check(sum(map(sum, rows)) == 5*len(cases) and
          sum(r[1]+r[4] for r in rows) == 5*both, "Pair weighting")
    request = dict(format="certhead.counts.review/1", name="pipeline_"+name,
                   responses=3, allowance=0, counts=rows)
    return request, both, wrong


def observation(weights, result):
    """Check both directions for each adjacent assignment and all 192 transcripts."""
    rule = result["finding"]["revised_rule"]
    table = result["laws"]["revised_rule"]["table"]
    check(digest(table) == rule["table_sha256"] and len(table) == 32, "Instruction digest")
    mask = rule["mask"]
    conditional = dict(zip(BITS, (list(map(Q, row)) for row in table), strict=True))
    check(all(len(row) == 6 and min(row) >= 0 and sum(row) == 1
              for row in conditional.values()), "Instruction mass")
    # A change within the same assigned class leaves both factors unchanged.
    kernel = sorted(set(weights), reverse=True)
    check(kernel == [(4, 1), (1, 4)], "Expected two classes of randomized response")
    joint = {}
    for g, z in product(BITS, repeat=2):
        mass = Q(prod(kernel[k][v] for k, v in zip(g, z)), 5**5)
        flags = tuple(mask[v] for v in z)
        joint[g, z] = [mass*p for p in conditional[flags]]
    check(all(sum(sum(joint[g, z]) for z in BITS) == 1 for g in BITS), "Transcript mass")
    checks = zeros = 0
    witness = None
    for g, i, z in product(BITS, range(5), BITS):
        other = g[:i]+(1-g[i],)+g[i+1:]
        for output, (p, q) in enumerate(zip(joint[g, z], joint[other, z])):
            checks += 1
            check(p <= 4*q, "Message and instruction exceed the ratio limit")
            if not q:
                zeros += 1
            elif p == 4*q and witness is None:
                witness = dict(assigned=list(g), flipped_position=i+1, messages=list(z),
                               instruction=output+1 if output < 5 else "skip",
                               joint_probabilities=[str(p), str(q)])
    check(checks == 30720 and witness is not None, "Missing checks or attainment")
    return dict(ratio=4, ratio_limit=4, privacy_met=True, directed_checks=checks,
                both_masses_zero=zeros, attainment=witness,
                assigned_by_cell=[kernel.index(w) for w in weights], mask=mask,
                instruction_uses_only_messages=True,
                always_skip=all(r[-1] == 1 for r in conditional.values()))


def study(name, fit, test):
    request = u.example("head")
    request["data"].update(fit=fit, assessment=counts(test))
    head = u.assess(request)
    model = head["result"]
    weights = [tuple(5*Q(p) for p in row) for row in model["channel"]]
    check(all(sorted(row) == [1, 4] for row in weights), "Nonintegral probability weights")
    pairs, both, wrong = paired(name, test, [tuple(map(int, row)) for row in weights])
    finite = u.assess(pairs)
    result = finite["result"]
    transcript = observation(weights, result)
    margin = min(map(Q, result["finding"]["revised_rule"]["slacks"]))
    floor = Q(both, len(test))
    check(len(test) == 15 and margin == Q(result["verification"]["selected"][2]) and
          margin <= Q(1, 5)-floor, "Inconsistent intervention bound")
    summary = dict(head_status=head["decision"]["status"], squared_error=model["assessment_risk"],
                   intervention_status=finite["decision"]["status"], margin=str(margin),
                   primary_wrong=wrong, both_wrong=both, held_out=len(test),
                   error_floor=str(floor), transcript_ratio=transcript["ratio"],
                   always_skip=transcript["always_skip"],
                   joint_support=bool(model["joint_support"] and margin > 0 and transcript["privacy_met"]))
    return dict(head=dict(input=request, report=head), intervention=dict(input=pairs, report=finite),
                transcript=transcript, summary=summary)


def calculate(cache=None):
    language, data = registers(cache)
    train = data["orders"][::2]
    fit = counts(train)
    variants = {name: study(name, fit, data[name][1::2]) for name in VARIANTS}
    original, swap = [variants[n]["head"]["report"]["result"] for n in VARIANTS]
    check(all(original[k] == swap[k] for k in ("channel", "decoder", "segments", "training_risk")),
          "The fitted head changed between variants")
    design = dict(fit_ids=[c["id"] for c in train], fit_source="orders",
                  assessment_ids=[c["id"] for c in data["orders"][1::2]],
                  cell="2 * code + indicator(primary answer index equals 2)",
                  target="The primary answer differs from the reference.",
                  signal="Transmitted index Z", weight_units_per_case=5,
                  weights="Exact channel probabilities. The 75 units represent 15 requests.",
                  scope="Five independent transmissions and one instruction from a fixed rule. "
                        "One assigned index may change.",
                  floor="Both candidate answers are wrong. Selecting either answer incurs error.",
                  limits="No guarantee for fitting, prompts, scores, logs, answers or future requests. "
                         "The paired variants share the same artificial requests.")
    report = dict(format="certhead.pipeline/1", mode=language["report"]["mode"],
                  design=design, language=language, variants=variants, central_privacy_claim=False,
                  field_validation=False, external_replication=False, operating_permission=False)
    report["report_sha256"] = digest(report)
    return report


def main(argv):
    parser = argparse.ArgumentParser(prog="certhead-unified pipeline", description=__doc__, allow_abbrev=False)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--out", metavar="NEW", help="Write the complete assessment to a new file")
    action.add_argument("--verify", metavar="FILE", help="Compare a complete assessment with a fresh run")
    parser.add_argument("--full",action="store_true",help="Print a full linked record. Default stdout is a summary.")
    parser.add_argument("--cache", metavar="DIR", help="Rerun both models using verified local files")
    args = parser.parse_args(argv)
    try:
        if args.full and (args.out is not None or args.verify is not None):
            raise ValueError("Use --full alone for stdout or --out NEW for a complete record.")
        if args.verify is not None:
            received = u.load(args.verify)
            check(type(received) is dict and received.get("format")=="certhead.pipeline/1",
                  "Full pipeline record required. Use pipeline --out NEW and supply that file to --verify.")
            mode = "score_replay" if args.cache is None else "local_inference"
            check(received["mode"] == mode, "Verification requires the original score source")
        report = calculate(args.cache)
        if args.verify is not None:
            from .evidence import pipeline_as, release
            report = pipeline_as(report, release(received["language"]["report"]))
        summary = dict(mode=report["mode"], report_sha256=report["report_sha256"],
                       variants={k:v["summary"] for k,v in report["variants"].items()},
                       operating_permission=False)
        if args.verify is not None:
            check(u.canonical(report) == u.canonical(received), "Pipeline replay differs")
            summary["verified"] = True
        if args.out is not None:
            u.save(args.out, report)
        print(json.dumps(report if args.full else summary, indent=2, sort_keys=True))
        return 0
    except (ArithmeticError, ImportError, LookupError, OSError, RuntimeError, TypeError, ValueError) as exc:
        print("Pipeline assessment stopped. "+str(exc), file=sys.stderr)
        return 2
