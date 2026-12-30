# Modified by the CertHead project for aggregate evaluation, Phase 12.37. See NOTICE.
"""Exact laws of the observable in a single fixed service decision."""
from fractions import Fraction
from ._margins import check, digest
from ._margins import FLAGS
from ._direct import _parse


def _maximum(rows, outcomes, denominator):
    best = Fraction(0)
    witness = None
    for x, masses in rows.items():
        check(sum(masses)==denominator, "Unnormalized observation law")
        for i in range(5):
            y = x[:i]+(1-x[i],)+x[i+1:]
            for key,a,b in zip(outcomes,masses,rows[y],strict=True):
                check(b>0 or a==0,"Unbounded likelihood ratio")
                if b and a*best.denominator > best.numerator*b:
                    best = Fraction(a,b)
                    witness = dict(left=list(x),right=list(y),event=key,
                                   left_probability=str(Fraction(a,denominator)),
                                   right_probability=str(Fraction(b,denominator)))
    return dict(factor=str(best),witness=witness)


def _ratios(rule, blocked):
    # A block consists of two disjoint halves. In the focal half the other
    # five calls can be coarsened to a single event of constant mass 1/2.
    _,(scale, messages, _, _) = _parse(rule, blocked)
    kernel = dict(messages)
    keys = ["call_"+str(i+1) for i in range(5)]+["other_half" if blocked else "skip"]
    pairs = [key+"_"+str(bit) for key in keys[:5] for bit in (0,1)]+keys[5:]
    marginal, selected = {}, {}
    for x in kernel:
        row = [0]*6
        detailed = [0]*11
        for z,law in messages:
            weight = 4**sum(a==b for a,b in zip(x,z,strict=True))
            for i,value in enumerate(law):
                row[i] += weight*value
                detailed[2*i+z[i] if i<5 else 10] += weight*value
        marginal[x],selected[x] = row,detailed
    denominator = 5**5*scale
    return dict(instruction_given_reports=_maximum(kernel,keys,scale),
                instruction_only=_maximum(marginal,keys,denominator),
                instruction_and_selected_report=_maximum(selected,pairs,denominator))


def disclosure(result):
    blocked = result["schedule"]=="blocks"
    laws = _ratios(result["rule"],blocked)
    privacy = result["privacy"]
    check(laws["instruction_given_reports"]["factor"]==privacy["instruction_factor"],
          "Conditional kernel mismatch")
    # Every bit is released in the joint view. Summing over the instruction
    # recovers the bit event with probabilities 4/5 and 1/5.
    check(privacy["factor"]=="4","Unexpected randomized response channel")
    laws["all_reports_and_instruction"] = dict(factor="4",witness=dict(
        left=[1,0,0,0,0],right=[0,0,0,0,0],event="first_report_is_one",
        left_probability="4/5",right_probability="1/5"))
    return dict(format="certhead.aggregate.disclosure/1",
                  positions=privacy["positions"],laws=laws,
                  adjacency="One assigned signal changes, except instruction_given_reports where one randomized report changes.",
                  convention="Witnesses show five focal positions. For blocks the other five inputs are fixed. Calls are one-based. A final _0 or _1 denotes the selected report.",
                  scope="One fixed rule and one decision. No guarantee for text, counts, fitting, answers, logs, timing or repeated queries.",
                  **FLAGS)
