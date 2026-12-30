# Modified by the CertHead project for aggregate evaluation, Phase 12.37. See NOTICE.
"""Conditional sensitivity to additional intervention costs on a fixed verified rule."""
from fractions import Fraction as F
from math import lcm
import re
from . import _envelope as env
from . import _direct
from ._margins import check, rational, digest
from ._margins import FLAGS

FORMAT = "certhead.aggregate.cost/1"
COMPARATORS = ("primary", "alternative")


def _constant(row, h, v):
    c = F(row["call"])
    check(0 < c <= F(1, 10), "Unexpected call rate")
    saving = min(F(row[name]) for name in COMPARATORS)
    return _point(row, {name:F(row[name])-h-v*c for name in COMPARATORS},
                  saving-v*c, (saving-h)/c)


def _point(ref, savings, h_limit, v_limit):
    blockers = [k for k in ("loss","overall","uncalled")
                if (F(ref[k]) < 0 if k == "loss" else F(ref[k]) <= 0)]
    failure = [k for k in COMPARATORS if savings[k] <= 0]
    return dict(passes=not (blockers or failure), fixed_failures=blockers,
                saving_failures=failure, signed_savings=savings,
                request_limit=None if blockers or h_limit<=0 else h_limit,
                call_limit=None if blockers or v_limit<=0 else v_limit)


def _signal(result, ref, h, v):
    # The maximum call rate and the smallest gross saving need not occur together.
    raw = [{k:F(z) for k,z in row.items()} for row in result["composition_records"]]
    rows = env.vertices()
    c = [r["c"] for r in raw]
    delay = F(result["delay"])
    savings, witness, ratios = {}, {}, []
    for name in COMPARATORS:
        lines = [tuple(z-h-v*r["c"] for z in env.arms(r,name,delay)) for r in raw]
        hull = [tuple(env.dot(w,col) for col in zip(*lines)) for w in rows]
        value,i,j,t,_ = env.minimum(hull)
        law = [(1-t)*a+t*b for a,b in zip(rows[i],rows[j])]
        _direct.check_bound(lines, value, law)
        witness[name] = dict(composition=law, call_rate=env.dot(law,c))
        savings[name] = value
        for w,arms in zip(rows,hull):
            rate = env.dot(w,c)
            check(0 < rate <= F(1,10),"Unexpected rate at a composition vertex")
            # Only the first arm can support a positive primary saving.
            ratios.append((arms[0]+v*rate)/rate)
    logical_limit = min(ratios)
    check((logical_limit>v)==(min(savings.values())>0),"Inconsistent charge threshold")
    point = _point(ref, savings, min(savings.values())+h, logical_limit)
    point["witness"] = witness
    return point


def _points(rec, h, v):
    result=rec["report"]["result"]
    proj=rec["projection"]
    if proj is not None:
        points={key:_constant(proj[key],h,v) for key in ("low","high")}
        lo,hi=points["low"]["passes"],points["high"]["passes"]
        check(lo or not hi,"Cost condition is not downward closed")
        support="all" if hi else "some" if lo else "none"
        base=proj["status"]
    else:
        bounds=result["bounds"]
        check(all(a==b for a,b in bounds.values()),"Incomplete register")
        ref={k:value[0] for k,value in bounds.items()}
        if result["form"]=="signal":
            point=_signal(result,ref,h,v)
        else:
            check(result["form"]=="paired" and len(set(result["call_rate"]))==1,"Expected fixed calls")
            point=_constant(dict(ref,call=result["call_rate"][0]),h,v)
        points={"complete":point}
        support="all" if point["passes"] else "none"
        base="all" if rec["report"]["decision"]["status"]=="supported" else "none"
    order=["none","some","all"]
    check(order.index(support)<=order.index(base),"Costs cannot improve support")
    if h==v==0:
        check(support==base,"Zero additional costs change the conclusion")
    return points,base,support


def _match(points, key, text):
    # Only a computed positive limit can be returned. No conversion of text.
    for point in points.values():
        bound = point[key]
        if bound is not None and str(bound)==text:
            return bound
    raise ValueError("Long charge must equal an exact limit at the other supplied charge")


def _crossed_request(rec, text):
    """Both charges can be long after switching between two sample endpoints.

    If c is the common call rate and S is a zero-charge request limit, the
    boundary is h+c*v=S. Scale c and both S values to integers by B. Then
    B*h and B*c*v have the same reduced denominator d on either boundary.
    Substituting successive limits preserves d, initially less than 10**120.
    The other literal must still match a recomputed limit exactly.
    """
    proj = rec["projection"]
    check(proj is not None, "Two long charges require distinct sample endpoints")
    c = F(proj["low"]["call"])
    check(c==F(proj["high"]["call"]), "Different call rates at endpoints")
    points,_,_ = _points(rec,F(),F())
    limits = {p["request_limit"] for p in points.values()}
    check(None not in limits and len(limits)==2, "Two positive distinct limits required")
    B = lcm(c.denominator,*(t.denominator for t in limits))
    # h = k/(B*d), with 0 < k < B*max(limits)*d. Bound both digit
    # strings before any integer conversion, even for malformed inputs.
    digits = 120+len(str(max(B,int(B*max(limits)))))
    check(len(text)<=2*digits+1, "Excessive charge length")
    parts = text.split("/")
    check(len(parts)<=2 and all(len(p)<=digits and re.fullmatch("[1-9][0-9]*",p)
                               for p in parts), "Positive rational required")
    h = F(text)
    check(str(h)==text and (B*h).denominator < 10**120, "Invalid boundary charge")
    return h


def charges(rec, per_request, per_call):
    def ordinary(text):
        if type(text) is str and len(text)>120:
            return None
        x = rational(text)
        check(x>=0, "Additional charges must be nonnegative")
        return x
    h,v = map(ordinary,(per_request,per_call))
    if h is None and v is None:
        h = _crossed_request(rec,per_request)
    if h is None:
        h = _match(_points(rec,F(),v)[0],"request_limit",per_request)
    elif v is None:
        v = _match(_points(rec,h,F())[0],"call_limit",per_call)
    points,base,support = _points(rec,h,v)
    return dict(format=FORMAT,
        charges=dict(per_request=per_request,per_call=per_call),original=base,qualifying=support,
        points=env.dump(points),units="Failure units. Additional charges apply to intervention only.",
        scope=("Fixed rule, evidence and operating set. The other charge stays fixed at its supplied value. "
               "Limits are strict. Null means no nonnegative value qualifies for that coordinate. "
               "No monetary, prospective or operating claim."), **FLAGS)
