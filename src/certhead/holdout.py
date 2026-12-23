"""Train privately and assess a fixed, disjoint test set with binary targets.

The only evaluation law is uniform on the assessment records. The joint
confidence event controls the assessment release for every predictor, so it
also covers the trained head, the best one-leaf comparator, the best allowed
pruning and all paired improvements. No sampling model is imposed.
"""
from dataclasses import replace
from fractions import Fraction as F

from . import statistics as st
from .bounds import clip, optimum_record, release_radius
from .comparison import compare
from .core import VERSION, _finish, _loss_info, _model, _read, _stats_check
from .optimizer import books, moments, optimize
from .paired import paired_bounds
from .pool import _class_bounds


def _check(spec, tree):
    spec.check_size(tree)
    if spec.mode not in ("probability", "classification") or spec.layout != "leaves":
        raise ValueError("A fixed holdout requires binary targets and layout='leaves'")


def _fit_head(training, spec):
    return optimize(training["pairs"], spec.max_leaves, spec.grid, spec.max_outputs,
                    spec.ratio, catalog=spec.catalog)


def _paired_root_lower(spec, pairs, fitted_rows, t, n):
    """Lower-bound the fitted gain over the best one-leaf predictor.

    The same simultaneous count event covers every signed loss difference.
    A one-leaf predictor uses the same index in every cell. Subtract the
    fitted loss before taking absolute values so common errors cancel. The
    result can be negative even when the fitted model belongs to the class.
    """
    fitted = [(nu, 1 - 2*mu + nu) for mu, nu in fitted_rows]
    ratio = spec.ratio
    best = None
    for ticks in books(spec.grid, spec.max_outputs, spec.catalog):
        for j in range(len(ticks)):
            mu, nu = moments(ticks, spec.grid, ratio, j)
            root0, root1 = nu, 1 - 2*mu + nu
            total = F(0)
            for (a, b), (c0, c1) in zip(pairs, fitted):
                d0, d1 = root0 - c0, root1 - c1
                total += a*d0 + b*d1 - t*(abs(d0) + abs(d1))
            if best is None or total < best:
                best = total
    return best / n


def fit_fixed_holdout(*, encoder, tree, contract, train, assessment):
    """Fit on one noisy count table, then assess on another disjoint table.

    Supply two nonempty iterables of (stable_id, input, binary_target).
    Public role sizes, membership, encoder, tree and contract must be fixed
    independently of the protected values. The fitted head is fixed before
    iterating over assessment. Both tables use the configured mechanism and
    independent randomness, with the budget of the corresponding role.

    An optional gain is assessed against the best one-leaf predictor in
    the declared finite family. A separate attainable-improvement test
    compares the returned head with the finite-family optimum. All risk
    statements concern this test set only, averaging over prediction
    randomness. They do not establish performance on future records.
    """
    _check(contract, tree)
    seen = set()

    def release(rows, is_assessment):
        budget = contract.assessment_epsilon if is_assessment else contract.train_epsilon
        return st.release(_read(rows, encoder, tree, contract, seen),
                          leaves=tree.leaves, Q=1, budget=budget, assessment=is_assessment,
                          layout="leaves", mechanism=contract.mechanism)

    training = release(train, False)
    head = _fit_head(training, contract)
    test = release(assessment, True)
    evidence = dict(version=VERSION, scope="fixed_holdout", contract=contract.to_dict(),
                    tree=tree.to_dict(), training=training, assessment=test)
    return _assess(evidence, contract, tree, head)


def replay(e, spec, tree):
    """Recompute the fitted head and every bound without reading any records."""
    keys = {"version", "scope", "tree", "contract", "training", "assessment"}
    if set(e) != keys or e["scope"] != "fixed_holdout" or e["version"] != VERSION:
        raise ValueError("Malformed fixed-holdout evidence")
    _check(spec, tree)
    _stats_check(e["training"], tree.leaves, spec, False)
    _stats_check(e["assessment"], tree.leaves, spec, True)
    return _assess(e, spec, tree, _fit_head(e["training"], spec))


def _assess(e, spec, tree, head):
    model = _model(spec, tree, head)
    pairs, n = e["assessment"]["pairs"], e["assessment"]["n"]
    delta = 1 - spec.confidence
    params = st.parameters(tree.leaves, 1, spec.assessment_epsilon, True,
                           "leaves", spec.mechanism)
    t = release_radius(params, delta)
    paired = paired_bounds(pairs, n, t, spec.max_leaves, spec.grid, spec.max_outputs,
                           spec.ratio, head, catalog=spec.catalog)
    calculation = dict(failure={"assessment_noise": str(delta)}, noise_radius=t,
                       sampling_radius="0", omega=str(t), returned="training",
                       training_objective=head["objective"], returned_bounds=paired)

    # Signed noisy counts are always divided by the public assessment size.
    # Binary squared losses have nonnegative coefficients. On the shared
    # count event, shifts of ±t bracket the loss at every finest leaf.
    rows, low, high = _loss_info(model)
    total, error = F(0), F(0)
    for (mu, nu), (a, b) in zip(rows, pairs):
        c0, c1 = nu, 1 - 2*mu + nu
        total += c0*a + c1*b
        error += t*(c0 + c1)
    lower = min(high, max(low, (total - error) / n))
    upper = min(high, max(low, (total + error) / n))
    family_lo, family_hi = _class_bounds(pairs, n, F(t), spec)
    if family_lo > upper:
        # Outside the joint event the noisy interval can conflict with the
        # deterministic loss range. Keep the reported interval ordered.
        family_lo = F(0)
        calculation["fallback"] = "Class lower and fitted upper conflict. Using zero as class lower."
    opt = optimum_record(spec, family_lo, min(family_hi, upper), upper,
                         paired=F(paired["upper"]), benchmark="finite")
    opt.update(paired_grid_lower=paired["lower"], paired_grid_upper=paired["upper"],
               separate_upper=str(clip(upper - family_lo)))

    # Only the leaf limit changes. The root can use every permitted decoder
    # and index, including randomized predictors with a constant input law.
    root = replace(spec, max_leaves=1)
    lb, ub = _class_bounds(pairs, n, F(t), root)
    opt.update(root_lower=str(lb), root_upper=str(ub),
               paired_baseline_gain_lower=str(_paired_root_lower(spec, pairs, rows, t, n)))
    if spec.gain is not None:
        result = compare(baseline_lower=lb, baseline_upper=ub, candidate_lower=family_lo,
                         fitted_upper=upper, gain=spec.gain, failure=delta)
        # Same simultaneous event. Preserve the separate endpoints so that
        # the gain from pairing is inspectable. Clients use the stronger bound.
        opt["separate_baseline"] = dict(result)
        joint_lower = max(F(result["gain_lower"]), F(opt["paired_baseline_gain_lower"]))
        if joint_lower <= F(result["gain_upper"]):
            result.update(gain_lower=str(joint_lower))
            if joint_lower >= spec.gain:
                result["decision"] = "CERTIFIED"
        else:
            calculation["baseline_fallback"] = "Separate and paired endpoints conflict."
        opt["baseline"] = dict(result, name="Best one-leaf predictor in the catalog",
                               lower=str(lb), upper=str(ub), benchmark="finite")
    return _finish(spec, tree, model, e, lower, upper, total / n, opt, calculation)
