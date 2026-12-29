"""A fixed artificial experiment connecting a stable head to a private intervention."""
from fractions import Fraction as F
from . import _policy as law
from . import _margins as m
from . import stable


def population():
    data = stable.example()
    data["assessment"] = [[49,1],[50,0],[0,50],[1,49]]
    head = stable.assess(data)
    m.check(head["decoder"]==["1/4","3/4"] and head["joint_support"], "Changed original head")
    groups = [[0]*5 for _ in range(2)]
    for i,classes in enumerate(data["assessment"]):
        g = int(i>=2)
        alternative = int(i!=1)
        for z,probability in enumerate(head["channel"][i]):
            copies = 4 if z==g else 1
            m.check(F(probability)==F(copies,5), "Different randomized response")
            for y,size in enumerate(classes):
                category = ((0 if z==y else 1) if z==alternative else
                            (2 if y==alternative else 3))
                groups[z^g][category] += copies*size
    m.check(groups==[[596,4,4,196,0],[1,49,149,1,0]],"Joint register changed")
    counts = dict(format="certhead.counts.review/1",name="composition",responses=2,
                  allowance=0,counts=groups)
    return data,head,counts


def linear():
    """Per-position probabilities (24 + 9*bit - number of other disagreements)/250."""
    result = []
    for bits in law.BITS:
        calls = [F(24+10*bit-sum(bits),250) for bit in bits]
        result.append(calls+[1-sum(calls)])
    return result


def check_rule(table, counts, name):
    region = m.Region(counts,1000,"01")
    a,b,ratio = law.audit(table,region.u)
    slacks = region.direct(a,b,0)
    bound = F(1)
    comparisons = 0
    witness = None
    # For a fixed message vector z, let e_i = z_i XOR g_i. Signals are eligibility.
    # Flipping g_i multiplies the forward message likelihood by 4 or 1/4.
    for k,bits in enumerate(law.BITS):
        for i,bit in enumerate(bits):
            neighbor = k ^ (16>>i)
            multiplier = F(1,4) if bit else F(4)
            for o,(p,q) in enumerate(zip(table[k],table[neighbor],strict=True)):
                comparisons += 1
                if q == 0:
                    m.check(p==0,"Unsupported neighbor")
                    continue
                actual = multiplier*p/q
                if actual>bound:
                    bound = actual
                    witness = dict(disagreements=list(bits),flipped_position=i+1,
                                   output=(o+1 if o<5 else "skip"),
                                   conditional=[str(p),str(q)],message_factor=str(multiplier))
    m.check(comparisons==960 and bound<=4*ratio, "Composition check")
    # In either direction the no-call event for the focal position is also observable.
    m.check(bound>=4*(1-b)/(1-a), "No-call lower bound")
    m.check(slacks[1]==F(152,1000)*(1-b)-F(158,1000)*(1-a), "Uncalled slack")
    encoded = [list(map(str,v)) for v in table]
    return dict(rule=name,eligible=str(a),ineligible=str(b),error=str(F(1,5)-slacks[0]),
                no_call_error=str(F(1,5)-slacks[1]/(1-region.u*a-(1-region.u)*b)),
                instruction_ratio=str(ratio),ratio=str(bound),attainment=witness,
                slacks=list(map(str,slacks)),margin=str(min(slacks)),checks=comparisons,
                table=encoded,table_sha256=m.digest(encoded))


def calculate(limit, assess_counts):
    m.check(F(1)<=limit<=16, "Expected a transcript ratio between 1 and 16")
    data,head,counts = population()
    finite = assess_counts(counts)
    best = finite["finding"]["revised_rule"]
    m.check(best["mask"]==[0,1],"Different optimum")
    table = finite["laws"]["revised_rule"]["table"]
    optimized = check_rule([list(map(F,row)) for row in table],counts,"instruction_optimum")
    m.check(optimized["slacks"]==best["slacks"],"Inconsistent margin")
    other = check_rule(linear(),counts,"linear")
    tested = [optimized,other]
    feasible = [t for t in tested if F(t["ratio"])<=limit and F(t["margin"])>0]
    # Prefer the best margin among successful witnesses. Otherwise report the
    # lower-disclosure witness as a diagnostic only.
    selected = (max(feasible,key=lambda t:F(t["margin"])) if feasible else
                min(tested,key=lambda t:F(t["ratio"])))
    state = "requirements_met" if feasible else (
        "transcript_limit_failed" if limit<=F(79,19) else "unresolved")
    return state, dict(head_input=data,head=head,intervention=finite,
                       necessary_strict_lower_bound="79/19",rules=tested,
                       transcript=dict(rule=selected["rule"],ratio=selected["ratio"],
                                       margin=selected["margin"],ratio_limit=str(limit),
                                       privacy_met=F(selected["ratio"])<=limit,
                                       joint_support=bool(feasible)),
                       optimized_over_all_joint_rules=False,operating_permission=False)
