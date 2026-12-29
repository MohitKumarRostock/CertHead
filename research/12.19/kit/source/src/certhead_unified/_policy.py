"""Exact checks of the two selected instructions, independent of the optimizer."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import comb

from . import _margins as m

BITS = tuple(product(range(2), repeat=5))
ROLES = ("best_recorded_rule", "revised_rule")
ONE = F(1)


@lru_cache(maxsize=12)
def share(bit, others):
    """Probability of selection before thinning, summed by the number of other marks."""
    total = F(0)
    for i in range(others+1):
        for j in range(5-others):
            num = (comb(others,i)*comb(4-others,j)*4**(i+4-others-j))
            total += F(num, 5**4 * (1+i+j))
    return F(1+3*bit,5)*total


def law(u, weights):
    """Reconstruct the 32 probability rows in lexicographic input order."""
    skip, uniform, priority = weights
    m.check(min(weights) >= 0 and sum(weights)==1, "Mixture must be convex")
    thin = F(1,2)/(1-((4-3*u)/5)**5)
    rows = []
    for bits in BITS:
        p = [uniform/10 + priority*thin*share(bit,sum(bits)-bit) for bit in bits]
        rows.append(p+[1-sum(p)])
    return rows


def audit(rows, u):
    """Check the entire six-output distribution, including zero-probability events."""
    m.check(len(rows)==32,"Expected all 32 patterns")
    seen = {}
    maximum = ONE
    for i, bits in enumerate(BITS):
        p = rows[i]
        m.check(len(p)==6 and min(p)>=0 and sum(p)==1 and p[5]>=F(1,4),"Instruction mass or cap")
        for k, bit in enumerate(bits):
            key = sum(bits),bit
            m.check(seen.setdefault(key,p[k])==p[k], "Instruction symmetry")
            q = rows[i ^ (16 >> k)]
            for x,y in zip(p,q,strict=True):
                m.check(x<=4*y, "One-bit privacy bound")
                if y:
                    maximum = max(maximum, x/y)
    m.check(all(seen[k,1]>=seen[k,0] for k in range(1,5)), "Eligibility priority")
    idle = [rows[(1<<k)-1][-1] for k in range(6)]
    m.check(idle == sorted(idle,reverse=True), "Monotone use")
    a,b = [sum(comb(4,k)*u**k*(1-u)**(4-k)*seen[k+e,e] for k in range(5))
           for e in (1,0)]
    m.check(0<=b<=a<=4*b and u*a+(1-u)*b<=F(1,10),"Mean use")
    return a,b,maximum


def key_of(rule):
    mask = m.array(rule["mask"],2)
    return "".join(str(m.integer(v,0,1)) for v in mask)


def inspect_rule(data, rule, score, original=None):
    m.fields(rule, ("mask","eligible","ineligible","mixture","directed_checks","table_sha256","slacks"))
    region = m.Region(data,m.validate(data),key_of(rule))
    u = region.u
    weights = tuple(m.rational(v) for v in m.array(rule["mixture"],3))
    rows = law(u, weights)
    a,b,ratio = audit(rows,u)
    m.check((a,b)==(m.rational(rule["eligible"]),m.rational(rule["ineligible"])),"Different rates")
    table = [list(map(str,row)) for row in rows]
    m.check(m.digest(table)==rule["table_sha256"] and
            m.integer(rule["directed_checks"],960,960)==960, "Different table")
    slacks = region.direct(a,b,data["allowance"])
    m.check(rule["slacks"]==list(map(str,slacks)) and min(slacks)==score,"Incorrect rule margin")
    if original is not None:
        m.check(min(region.direct(a,b,0))==original, "Not an original maximizer")
    return dict(eligible_fraction=str(u), mean_call_rate=str(u*a+(1-u)*b),
                probability_ratio=str(ratio), ratio_limit=4, directed_checks=960,
                table=table, table_sha256=m.digest(table))


def inspect(data, finding, proof):
    """Validate a complete finding, including the laws and the recorded maximizing vertices."""
    receipt = m.verify(data,proof)
    m.fields(finding, ("format","name","cases","input_sha256","columns","first_failure",
                       "recorded_margin","corner_rules","selected_allowance","margin_table",
                       *ROLES,"family_support","all_recorded_optima_supported",
                       "external_replication","field_validation","operating_permission"))
    r = data["allowance"]
    n = m.validate(data)
    first = receipt["first_failure"]
    level = m.rational(proof["checks"]["0"]["L"]["value"])
    expected = dict(format="certhead.counts.finding/1",name=data["name"],cases=n,
                    input_sha256=receipt["input_sha256"],first_failure=first,
                    columns=["worst_recorded_optimum","best_recorded_optimum","reoptimized_family"],
                    selected_allowance=r,recorded_margin=str(level),
                    margin_table={k:[v["A"],v["B"]["value"],v["L"]["value"]]
                                  for k,v in proof["checks"].items()},
                    family_support=r<first[2],all_recorded_optima_supported=r<first[0],
                    operating_permission=False,external_replication=False,field_validation=False)
    m.check(m.digest(expected)==m.digest({k:finding[k] for k in expected}),"Inconsistent finding")
    actual = set()
    for t in finding["corner_rules"]:
        m.fields(t,("mask","eligible","ineligible"))
        actual.add((key_of(t),m.rational(t["eligible"]),m.rational(t["ineligible"])))
    corners = {(k,a,b) for k in m.MASKS
               for a,b in m.corners(m.Region(data,n,k).nominal_domain(level))}
    m.check(corners==actual and len(corners)==len(finding["corner_rules"]), "Different maximizing set")
    laws = {role:inspect_rule(data,finding[role],F(receipt["selected"][j]),
                              level if j==1 else None) for j,role in enumerate(ROLES,1)}
    return dict(input=data, finding=finding, proof=proof, verification=receipt, laws=laws)
