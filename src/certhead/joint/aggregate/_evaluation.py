# Modified by the CertHead project for aggregate evaluation, Phase 12.37. See NOTICE.
from ._frontier import profile
from ._margins import check, same
from ._service import evaluate


def _counts(data, result):
    """Recompute the two endpoints in the complete-table engine, including strictness."""
    regions = result["error_regions"]
    diagnosis = profile(data, result["decoder"]["ticks"], regions)
    tests = {}
    endpoints = {}
    for index, (label, key) in enumerate((("low","best"), ("high","worst"))):
        point = diagnosis[key]
        counts = [[row[0], k] for row,k in zip(data["counts"],point["counts"],strict=True)]
        if data["form"] == "census":
            outcome = result
        else:
            fixed = dict(data, counts=counts, form="census")
            outcome = evaluate(fixed)[2]
            same(outcome["rule"], result["rule"], "Changed rule at endpoint")
        for lo,hi in list(outcome["bounds"].values()) + [outcome["call_rate"]]:
            check(lo == hi, "Incomplete endpoint")
        margins = {name:pair[0] for name,pair in outcome["bounds"].items()}
        margins["call"] = outcome["call_rate"][0]
        check(all(point[k] == margins[k] for k in ("loss","uncalled","call")), "Endpoint disagreement")
        from fractions import Fraction as F
        passes = F(margins["loss"]) >= 0 and all(F(margins[k]) > 0
                       for k in ("overall","uncalled","primary","alternative"))
        check(point["supported"] == passes, "Operating comparison differs")
        tests[label] = passes
        endpoints[label] = margins
    status = "all" if tests["high"] else "some" if tests["low"] else "none"
    check(status == diagnosis["classification"], "Joint status differs")
    return dict(status=status, regions=regions, **endpoints), diagnosis
