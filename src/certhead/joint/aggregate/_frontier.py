"""Joint support for RC3 census and sample services, under the published fixed design.

Use profile only after validating the request with RC3. Pass the resulting score ticks
and error regions unchanged. This diagnostic does not validate sampling or issue
a certificate. Probability limits are strict thresholds, before clipping to the domain.
"""
from fractions import Fraction as F
from math import comb


def _check(test, reason):
    if not test:
        raise ValueError(reason)


def _integers(row, length):
    return (type(row) in (list, tuple) and len(row) == length
            and all(type(x) is int for x in row))


def _prob(value):
    _check(type(value) is str and 1 <= len(value) <= 120, "Expected probability string")
    try:
        p = F(value)
    except (ValueError, ZeroDivisionError):
        raise ValueError("Expected exact probability") from None
    _check(str(p) == value and 0 <= p <= 1, "Expected canonical probability")
    return p


def _allocation(m, schedule):
    # RC3 Table 1 of the qualification study. Each entry is for one position.
    # The other four reports are independent Bernoulli variables under this law.
    u = (1 + 3*m)/5
    p = (3124, 1996, 1504, 1216, 1024)
    q = (1024 if schedule == "blocks" else 781, 499, 376, 304, 256)

    def mean(row):
        return sum(comb(4, j) * u**j * (1-u)**(4-j) * row[j] for j in range(5))/10240

    a, b = mean(p), mean(q)
    c = u*a + (1-u)*b
    _check(0 < c <= F(1, 10), "Call constraint")
    return a, b, c


def profile(data, ticks, regions):
    """Evaluate a fixed rule on a rectangular error region from a verified RC3 report.

    The caller must verify data, ticks and the sampling region together before use.
    'best' and 'worst' are endpoints for joint qualification only. The returned
    slack is not the worst monetary saving or a probability of success.
    """
    _check(type(data) is dict and data.get("form") in ("census", "sample"),
           "Expected census or sample")
    sample = data["form"] == "sample"
    _check(data.get("schedule") in ("blocks", "expected"), "Unknown schedule")
    _check(_integers(ticks, 2) and 0 <= ticks[0] < ticks[1] <= 4, "Score ticks")
    counts = data.get("counts")
    _check(type(counts) in (list, tuple) and len(counts) == 2, "Expected two rows")
    _check(type(regions) in (list, tuple) and len(regions) == 2, "Expected two regions")
    for row, region in zip(counts, regions):
        _check(_integers(row, 3 if sample else 2) and _integers(region, 2), "Count types")
        size, observed = row[0], row[-1]
        reviewed = row[1] if sample else size
        _check(1 <= size <= (5000 if sample else 10_000_000) and 0 <= observed <= reviewed <= size,
               "Count ranges")
        _check(region[0] == observed and observed <= region[1] <= size-reviewed+observed,
               "Inconsistent error region")
    parameters = data.get("parameters")
    _check(type(parameters) is dict, "Missing access parameters")
    m = _prob(parameters.get("miss"))
    g = _prob(parameters.get("common_max"))
    eta = _prob(data.get("delay"))
    _check(max(0, 2*m-1) <= g <= m, "Joint absence range")
    a, b, c = _allocation(m, data["schedule"])
    t0, t1 = (F(t, 4) for t in ticks)
    call_present = (a+4*b)/5
    call_missing = (4*a+b)/5
    fixed = F(1, 250) + c/50
    tau = F(1, 5)

    def prediction(e):
        # Conditional mean squared loss for present/correct, present/wrong, absent.
        right = (4*t0**2+t1**2)/5
        wrong = (4*(1-t0)**2+(1-t1)**2)/5
        missing = ((1-t0)**2+4*(1-t1)**2)/5
        return (1-m)*((1-e)*right+e*wrong)+m*missing

    def endpoint(index):
        errors = [r[index] for r in regions]
        e0, e1 = (F(k, row[0]) for k, row in zip(errors, counts))
        low, high = sorted(((3*e0+e1)/4, (e0+3*e1)/4))
        loss = tau-max(prediction(low), prediction(high))
        uncalled = (tau*(1-c) - m*(1-call_missing)
                    - (1-m)*high*(1-call_present))
        blockers = []
        if loss < 0:
            blockers.append("loss")
        if uncalled <= 0:
            blockers.append("uncalled")
        required_risk = m+(1-m)*high-tau
        required = max(fixed, required_risk)
        binding = ("primary" if fixed > required_risk else
                   "overall" if fixed < required_risk else "both")
        coefficient = 3*a*(1-high)/5
        slack = coefficient*(m-g)-c*eta-required
        return dict(
            counts=errors, supported=not blockers and slack > 0,
            fixed_blockers=blockers, binding=binding,
            error_min=str(low), error_max=str(high), loss=str(loss),
            uncalled=str(uncalled), coefficient=str(coefficient), call=str(c),
            required=str(required), slack=str(slack),
            delay_limit=None if blockers else str(eta + slack/c),
            common_limit=None if blockers or not coefficient else str(g + slack/coefficient),
            equal_increase_limit=None if blockers else str(slack/(coefficient+c)))

    best, worst = endpoint(0), endpoint(1)
    _check(best["supported"] or not worst["supported"], "Qualification is not downward closed")
    classification = "all" if worst["supported"] else "some" if best["supported"] else "none"
    return dict(classification=classification, best=best, worst=worst, operating_permission=False)
