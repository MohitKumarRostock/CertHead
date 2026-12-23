"""Fit and assess on a fixed sample of binary targets from a single release.

The evaluation law is uniform on the supplied records. The result uses the
simultaneous finest-leaf count event of Appendix B and the paired inequalities
of Section 6. Its confidence is over the release noise only.
"""
from fractions import Fraction as F

from . import statistics as st
from .bounds import clip, optimum_record, release_radius
from .core import VERSION, _finish, _loss_info, _model, _read, _stats_check
from .optimizer import optimize
from .paired import paired_bounds
from .pool import _class_bounds


def _check(spec, tree):
    spec.check_size(tree)
    if spec.mode not in ("probability", "classification") or spec.layout != "leaves":
        raise ValueError("A fixed sample requires binary targets and layout='leaves'")


def fit_sample(*, encoder, tree, contract, records):
    """Return a bundle for the empirical law on a single fixed sample.

    Supply one iterable of (stable_id, input, binary_target) triples. The
    sample size is public. The public encoder, tree and contract are fixed
    before reading the records. Only the assessment budget is used. The
    same noisy counts determine the fitted model and all certificate bounds.
    An optional contract.gain concerns replacements in the finite catalog.
    This procedure gives no coverage for unseen inputs or a larger pool.
    """
    _check(contract, tree)
    counts = st.release(
        _read(records, encoder, tree, contract, set()), leaves=tree.leaves, Q=1,
        budget=contract.assessment_epsilon, assessment=True, layout="leaves",
        mechanism=contract.mechanism,
    )
    evidence = dict(version=VERSION, scope="fixed_sample", contract=contract.to_dict(),
                    tree=tree.to_dict(), assessment=counts, training=None)
    return replay(evidence, contract, tree)


def replay(e, spec, tree):
    """Reconstruct a fit and its bounds from the released integer counts."""
    keys = {"version", "scope", "contract", "tree", "assessment", "training"}
    if (set(e) != keys or e["scope"] != "fixed_sample" or e["version"] != VERSION
            or e["training"] is not None):
        raise ValueError("Malformed fixed-sample evidence")
    _check(spec, tree)
    stats = e["assessment"]
    _stats_check(stats, tree.leaves, spec, True)
    pairs, n = stats["pairs"], stats["n"]
    delta = 1 - spec.confidence
    params = st.parameters(tree.leaves, 1, spec.assessment_epsilon, True, "leaves",
                           spec.mechanism)
    t = release_radius(params, delta)
    args = (spec.max_leaves, spec.grid, spec.max_outputs, spec.ratio)
    head = optimize(pairs, *args, catalog=spec.catalog)
    model = _model(spec, tree, head)
    bounds = paired_bounds(pairs, n, t, *args, head, catalog=spec.catalog)
    calculation = dict(failure={"assessment_noise": str(delta)}, sampling_radius="0",
                       noise_radius=t, omega=str(t), returned="assessment",
                       returned_bounds=bounds)

    # On the same count event, shifting each count by ±t brackets every
    # risk because the two loss coefficients are nonnegative. The statement
    # holds for every predictor, including the minimizer chosen above.
    table, low, high = _loss_info(model)
    estimate, penalty = F(0), F(0)
    for (mu, nu), (a, b) in zip(table, pairs):
        c0, c1 = nu, 1 - 2*mu + nu
        estimate += c0*a + c1*b
        penalty += t*(c0 + c1)
    lower = min(high, max(low, (estimate - penalty) / n))
    upper = min(high, max(low, (estimate + penalty) / n))
    family_lower, family_upper = _class_bounds(pairs, n, F(t), spec)
    if family_lower > upper:
        # Incompatible on the simultaneous event. Keep valid interval order
        # even for an arbitrarily unlikely noise realization.
        family_lower = F(0)
        calculation["fallback"] = "Class lower and fitted upper conflict. Using zero as class lower."
    optimality = optimum_record(spec, family_lower, min(family_upper, upper), upper,
                                paired=F(bounds["upper"]), benchmark="finite")
    optimality.update(paired_grid_lower=bounds["lower"], paired_grid_upper=bounds["upper"],
                      separate_upper=str(clip(upper - family_lower)))
    return _finish(spec, tree, model, e, lower, upper, estimate / n, optimality, calculation)
