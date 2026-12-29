"""One-sided necessary checks for a finite intervention on a table of paired answers."""
from . import _margins as m


def _limits(n, j):
    """Necessary integer gain and upper limit on double errors for j eligible cases."""
    w = n + 3*j
    minimum = 3*w//200 + 1
    if minimum > j:
        return minimum, -1
    overall = (n*w - (3*n + 15*j)*minimum - 1)//(5*w)
    uncalled = ((3*n + 14*j)*n - 1)//(5*(3*n + 10*j)) - minimum
    return minimum, max(-1, min(overall, uncalled))


def _test(rows, mask, n, r, worst_shared, primary, total_gain):
    j = sum(sum(row) for bit, row in zip(mask, rows) if bit == "1")
    good, bad, other = (sum(row[k] for bit, row in zip(mask, rows) if bit == "1")
                        for k in (2, 3, 4))
    gain = good - bad
    # Each eligible correction can become a harm. A distinct double error
    # can become a harm after those two-unit reductions have been exhausted.
    flips = min(r, good)
    worst_gain = gain - 2*flips - min(r-flips, other)
    need, ceiling = _limits(n, j)
    reasons = []
    if worst_shared > ceiling:
        reasons.append("no_possible_shared_count" if ceiling < 0 else "shared_errors")
    if worst_gain < need:
        reasons.append("primary_saving")
    # With positive gain, both nominal slacks are largest at the greatest
    # eligible rate 2n/[5(n+3j)]. Their upper bounds must be positive.
    if gain > 0:
        w = n + 3*j
        if n*w - 5*w*primary + 2*n*gain <= 0:
            reasons.append("overall_error")
        if 100*n*gain - 250*w*total_gain - n*w <= 0:
            reasons.append("alternative_saving")
    return dict(eligible=j, minimum_gain=need, worst_gain=worst_gain,
                shared_ceiling=ceiling, reasons=reasons)


def screen(data):
    """Exclude impossible count tables. An unresolved result requires full assessment."""
    n = m.validate(data)
    rows, r = data["counts"], data["allowance"]
    totals = [sum(pair) for pair in zip(*rows)]
    correct, same, corrections, harms, other = totals
    shared = same + other
    available = correct if data["responses"] == 2 else n - shared
    worst = shared + min(r, available)
    masks = {key:_test(rows, key, n, r, worst, shared+corrections, corrections-harms)
             for key in m.MASKS}
    excluded = all(entry["reasons"] for entry in masks.values())
    return dict(format="certhead.screen/1", input_sha256=m.digest(data),
                status="family_excluded" if excluded else "unresolved",
                cases=n, allowance=r, recorded_shared=shared, worst_shared=worst,
                size_ceiling=max(_limits(n, j)[1] for j in range(n+1)),
                finite_ceiling="342/1801", masks=masks,
                scope="Fixed instruction law, one eligibility change, private position or skip. "
                      "Only the stated finite constraints apply. Counts and fitted rules are outside this guarantee.",
                interpretation=("Each eligibility map violates a necessary condition." if excluded else
                                "No exclusion established. Run the full assessment before drawing a conclusion."),
                external_replication=False, field_validation=False, operating_permission=False)
