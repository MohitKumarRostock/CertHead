"""Evaluate a fixed private decision rule on public aggregate evidence only."""
from copy import deepcopy
from ._costs import charges
from ._disclosure import disclosure
from ._evaluation import _counts
from ._margins import FLAGS, check, digest, fields, same
from ._service import evaluate

__version__ = "0.2.0rc1"
REQUEST = "certhead.aggregate.request/1"


def demo():
    """Construct a small artificial census from two arbitrary group sizes."""
    return dict(format=REQUEST, data=dict(
        source="public_aggregate", public=True, form="census",
        counts=[[n, n//30] for n in (83, 97)],
        parameters=dict(miss="1/8", common_max="1/64"),
        delay="1/32", schedule="expected", decoder=dict(ticks=[0, 2])))


def assess(document, *, per_request="0", per_call="0"):
    """Compute exact conditional margins and extra-cost sensitivity."""
    fields(document, ("format", "data"))
    check(document["format"] == REQUEST, "Expected an aggregate request")
    data = deepcopy(document["data"])
    status, reason, result = evaluate(data)
    decision = dict(status=status, explanation=reason)
    projection = frontier = None
    if data["form"] in ("census", "sample"):
        projection, frontier = _counts(data, result)
        check(status == "unresolved" or (status, projection["status"]) in
              (("supported", "all"), ("violated", "none")), "Incompatible decisions")
    base = dict(report=dict(decision=decision, result=result), projection=projection)
    report = dict(format="certhead.aggregate.report/1", version=__version__,
                  source_sha256=digest(document), decision=decision, result=result,
                  projection=projection, frontier=frontier, disclosure=disclosure(result),
                  cost=charges(base, per_request, per_call),
                  scope="One fixed rule and one decision. No authority to deploy or distribute.",
                  **FLAGS)
    report["report_sha256"] = digest(report)
    return report


def verify(document, report, *, per_request="0", per_call="0"):
    """Replay the entire calculation with independently specified charges."""
    expected = assess(document, per_request=per_request, per_call=per_call)
    same(expected, report, "Record differs from replay")
    return dict(format="certhead.aggregate.receipt/1", version=__version__,
                verified=True, source_sha256=expected["source_sha256"],
                report_sha256=expected["report_sha256"], **FLAGS)
