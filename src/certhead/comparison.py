"""Fitted and family-wide gain tests for bounded risks, following §5.2.

All computations are postprocessing. Supply integers, Fractions or exact
decimal/rational strings. The returned dictionaries use rational strings so
that JSON round trips preserve decisions at equality.

Let B* and C* be the baseline and candidate infimum risks and R be the
risk of a fitted member of C. For valid simultaneous input bounds,

    L_B - U_fit <= B* - R <= B* - C* <= U_B - L_C.

A singleton baseline is allowed. For a larger baseline class the risk of
one fitted baseline gives an upper bound on B* but its lower endpoint
generally cannot serve as L_B. Likewise, an interval for a single
candidate cannot establish a lower bound on the entire candidate class.

The caller must match the loss, target, scaling and evaluation law, identify
the classes (including their privacy restrictions), and justify joint
coverage. Comparing independently released artifacts does not account for
the privacy cost of generating those artifacts.
"""
from collections.abc import Mapping
from fractions import Fraction as F


def _nonnegative(x, name):
    if type(x) not in (int, str, F):
        raise ValueError(f"{name} must be an integer, fraction or exact numeric string")
    try:
        q = F(x)
    except (ValueError, ZeroDivisionError):
        raise ValueError(f"Invalid rational value for {name}") from None
    if q < 0:
        raise ValueError(f"{name} must be nonnegative")
    return q


def _endpoint(x, name):
    q = _nonnegative(x, name)
    if q > 1:
        raise ValueError(f"{name} must lie in [0, 1]")
    return q


def union_failure(*failures):
    """Sum the failure budgets of distinct events as an exact Fraction.

    No independence is required. Count a shared event once only if it
    simultaneously covers all uses. For two separately certified families,
    summing the two failure bounds is conservative even on shared samples.
    """
    total = sum((_nonnegative(d, "failure") for d in failures), F(0))
    if total >= 1:
        raise ValueError("The total failure budget must be below one")
    return total


def class_widths(*, sigma, eta, rho, approximation=0):
    """One-sided class endpoint slacks as in Appendix A.1, equation (43).

    The finite proxy optimum differs from the target class optimum by
    between zero and h = approximation (e.g. a proved grid allowance).
    Suppose the noisy minimum differs from that proxy optimum by at most
    sigma + eta, covering uniform sampling and objective errors. For
    endpoints formed by subtracting eta + rho + h and adding eta + sigma
    to the noisy minimum, 'minus' bounds optimum minus lower endpoint
    and 'plus' bounds upper endpoint minus optimum. Here rho is the
    one-sided sampling allowance for the lower bound. Clipping endpoints
    to [0,1] preserves these bounds. Include any further outward rounding
    or optimization error separately if the endpoints use it.
    """
    s = _nonnegative(sigma, "sigma")
    e = _nonnegative(eta, "eta")
    p = _nonnegative(rho, "rho")
    h = _nonnegative(approximation, "approximation")
    return {"minus": str(h + s + 2*e + p), "plus": str(h + 2*s + 2*e)}


def gain_widths(*, baseline_minus, baseline_plus, candidate_minus, fitted_plus,
                train_excess, extra_failure=0):
    """Prepare sufficient-condition inputs for compare(..., widths=...).

    Supply simultaneous upper bounds on these five slacks:

        baseline_minus   B* - L_B
        baseline_plus    U_B - B*
        candidate_minus  C* - L_C
        fitted_plus      U_fit - R
        train_excess     R - C*

    For an approximate finite-family private fit the last term can use
    2*training_error + optimization_tolerance, plus an approximation
    allowance if C is larger. Account for all additional events needed
    for the slacks with extra_failure, beyond compare's endpoint failure.
    Widths may exceed one. They describe sufficient conditions on the
    unknown true gain and never change the observed decision.
    """
    return {
        "baseline_minus": str(_nonnegative(baseline_minus, "baseline_minus")),
        "baseline_plus": str(_nonnegative(baseline_plus, "baseline_plus")),
        "candidate_minus": str(_nonnegative(candidate_minus, "candidate_minus")),
        "fitted_plus": str(_nonnegative(fitted_plus, "fitted_plus")),
        "train_excess": str(_nonnegative(train_excess, "train_excess")),
        "extra_failure": str(union_failure(extra_failure)),
    }


def _conditions(widths, gamma, failure):
    if not isinstance(widths, Mapping):
        raise ValueError("Expected widths from gain_widths()")
    try:
        data = gain_widths(**widths)
    except TypeError:
        raise ValueError("Expected widths from gain_widths()") from None
    combined = union_failure(failure, data["extra_failure"])
    fit_threshold = gamma + F(data["baseline_minus"]) + F(data["fitted_plus"])
    class_threshold = fit_threshold + F(data["train_excess"])
    exclusion = gamma - F(data["baseline_plus"]) - F(data["candidate_minus"])
    # Thresholds outside [-1,1] indicate unattainable sufficient conditions.
    # Clipping them could turn an impossible condition into a possible one.
    return {
        **data,
        "certify_if_fitted_gain_at_least": str(fit_threshold),
        "certify_if_class_gain_at_least": str(class_threshold),
        "exclude_if_class_gain_below": str(exclusion),
        "failure": str(combined),
        "coverage": str(1 - combined),
    }


def compare(*, baseline_lower, baseline_upper, candidate_lower, fitted_upper,
            gain, failure, widths=None):
    """Compare a fitted candidate and its family with a declared baseline.

    Supply L_B, U_B, L_C, U_fit and a positive requested reduction gain.
    failure bounds the probability that any required endpoint fails.
    Use union_failure to combine individual error allocations if needed.
    Any extension of C must already be reflected in candidate_lower.

    CERTIFIED means the fitted candidate improves on the baseline optimum
    by at least gain. EXCLUDED rules out that much improvement for every
    member of C. UNRESOLVED supports neither conclusion. The reported
    coverage is a lower bound on simultaneous coverage, unconditional
    on which decision was returned. This is distinct from a privacy budget.

    With widths from gain_widths(), the output also reports sufficient
    true-gain thresholds and their separate joint coverage. The two
    certification conditions include equality. Exclusion is strict.

    Example using two endpoints with a joint failure bound of 1/20:

    >>> compare(baseline_lower="0.20", baseline_upper="0.22",
    ...         candidate_lower="0.15", fitted_upper="0.19",
    ...         gain="0.01", failure="1/20")["decision"]
    'CERTIFIED'
    """
    lb = _endpoint(baseline_lower, "baseline_lower")
    ub = _endpoint(baseline_upper, "baseline_upper")
    lc = _endpoint(candidate_lower, "candidate_lower")
    fit = _endpoint(fitted_upper, "fitted_upper")
    gamma = _nonnegative(gain, "gain")
    delta = union_failure(failure)
    if gamma == 0:
        raise ValueError("The requested gain must be positive")
    if lb > ub or lc > fit:
        raise ValueError("Inconsistent risk endpoints")
    lower, upper = lb - fit, ub - lc
    if lower >= gamma:
        decision = "CERTIFIED"
    elif upper < gamma:
        decision = "EXCLUDED"
    else:
        decision = "UNRESOLVED"
    result = {
        "decision": decision,
        "gain_lower": str(lower),
        "gain_upper": str(upper),
        "gain": str(gamma),
        "failure": str(delta),
        "coverage": str(1 - delta),
    }
    if widths is not None:
        result["widths"] = _conditions(widths, gamma, delta)
    return result
