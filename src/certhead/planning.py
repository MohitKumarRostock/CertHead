"""Deterministic configuration search using only labeled public examples."""
from dataclasses import replace
from fractions import Fraction as F
from itertools import product

from .bounds import grid_requirement
from .core import _label, _loss_info, _model
from .optimizer import optimize
from .population import _error
from .privacy import rounded
from .tree import PublicTree, _items, _vector


def _options(values, name):
    if isinstance(values, (str, bytes)):
        raise ValueError(f"Supply {name} as a nonempty collection")
    try:
        seq = tuple(values)
    except TypeError:
        raise ValueError(f"Invalid {name}") from None
    if not seq:
        raise ValueError(f"No {name} supplied")
    return seq


def _integers(values, name, low, high):
    seq = _options(values, name)
    if any(type(v) is not int or not low <= v <= high for v in seq):
        raise ValueError(f"Expected integer {name} in [{low}, {high}]")
    return sorted(set(seq))


def _names(values, default, name, allowed):
    seq = (default,) if values is None else _options(values, name)
    if any(type(v) is not str or v not in allowed for v in seq):
        raise ValueError(f"Unknown {name}")
    return sorted(set(seq))


def _ratios(values, contract):
    ceiling = contract.ratio
    if values is None:
        return [ceiling]
    result = set()
    for value in _options(values, "ratios"):
        if type(value) not in (F, str, int):
            raise ValueError("Use exact rational response ratios")
        try:
            r = F(value)
        except (ValueError, ZeroDivisionError):
            raise ValueError("Invalid response ratio") from None
        if not 1 <= r <= ceiling:
            raise ValueError("Every ratio must be between one and the configured response ratio")
        if r != ceiling:
            # Apply Contract's own bounds on explicitly specified log ratios.
            replace(contract, input_epsilon=f"log({r})")
        result.add(r)
    return sorted(result)


def _split(encoder, public, mode):
    design, validation = [], []
    seen = set()
    width = dimension = None
    for i, row in enumerate(_items(public, "public examples")):
        if not isinstance(row, (list, tuple)) or len(row) not in (2, 3):
            raise ValueError("Expected public (id, input, target) or (input, target) rows")
        if width is None:
            width = len(row)
        if len(row) != width:
            raise ValueError("Use one public row format throughout")
        if width == 3:
            key = row[0]
            if not isinstance(key, str) or not key.strip() or key in seen:
                raise ValueError("Public row IDs must be unique nonempty strings")
            seen.add(key)
        x, y = row[-2:]
        h = _vector(encoder(x))
        if dimension is None:
            dimension = len(h)
        if not h or len(h) != dimension:
            raise ValueError("Public embeddings must share one positive dimension")
        part = validation if i % 5 == 0 else design
        part.append((h, _label(y, mode)))
    if not design or not validation:
        raise ValueError("Supply at least two ordered public examples")
    return design, validation


def _public_counts(routed, leaves, scale):
    # The two pseudo-counts give squared loss at the rounded target plus
    # a model-independent constant. No private release or noise is involved.
    pairs = [[0, 0] for _ in range(leaves)]
    for i, y in routed:
        j = rounded(y * scale)
        pairs[i][0] += scale - j
        pairs[i][1] += j
    return pairs


def _loss(pairs, validation, tree, spec, ratio):
    head = optimize(pairs, spec.max_leaves, spec.grid, spec.max_outputs, ratio)
    table, _, _ = _loss_info(_model(spec, tree, head))
    total = F(0)
    for i, y in validation:
        mu, nu = table[i]
        total += y*y - 2*mu*y + nu
    return total / len(validation)


def plan_public(encoder, public, contract, *, depths=(1, 2, 3), leaf_caps=(2, 4),
                grids=(5, 10), ratios=None, mechanisms=None, layouts=None,
                expected_n=1000, scope="population"):
    """Return (selected contract, design-only tree, JSON-ready search record).

    Supply genuinely public rows in fixed order. Every fifth row starting
    at zero is reserved for scoring. The others build each tree and fit a
    provisional head. The score adds a conservative release-noise penalty
    for expected_n records per role to channel-averaged validation loss.
    This ranking is a planning heuristic. It certifies no future accuracy.

    Only explicitly requested alternatives may change the input ratio,
    layout or mechanism. A fixed holdout requires binary labels and leaves.
    Explicit catalogs are unsupported. See PLANNING.md for assumptions.
    """
    if contract.catalog is not None:
        raise ValueError("Public planning requires a full grid. Explicit catalogs are unsupported.")
    if type(expected_n) is not int or expected_n < 1:
        raise ValueError("expected_n must be a positive integer per role")
    if scope not in ("population", "fixed_holdout"):
        raise ValueError("Use population or fixed_holdout scope")
    depths = _integers(depths, "depths", 0, 10)
    leaf_caps = _integers(leaf_caps, "leaf caps", 1, 1024)
    grids = _integers(grids, "grids", 1, 1000)
    if contract.mode == "classification":
        grids = [1]  # binary predictions have no other permissible grid
    ratios = _ratios(ratios, contract)
    mechanisms = _names(mechanisms, contract.mechanism, "mechanisms", ("geometric", "laplace"))
    layouts = _names(layouts, contract.layout, "layouts", ("leaves", "nodes"))
    if scope == "fixed_holdout" and (contract.mode == "regression" or layouts != ["leaves"]):
        raise ValueError("Fixed holdout requires binary targets and layouts=('leaves',)")

    design, validation = _split(encoder, public, contract.mode)
    candidates, skipped = [], []
    # Match the seven-event population allocation, or allow for both
    # hypothetical noise events when planning a fixed holdout.
    delta = (1 - contract.confidence) / (7 if scope == "population" else 2)
    best = None
    chosen = None
    ceiling = contract.ratio
    for depth in depths:
        tree = PublicTree.from_public((x for x, _ in design), depth,
                                      targets=(y for _, y in design))
        train = [(tree.route(x), y) for x, y in design]
        test = [(tree.route(x), y) for x, y in validation]
        tables, losses, penalties = {}, {}, {}
        for cap, grid, ratio, mechanism, layout in product(
                leaf_caps, grids, ratios, mechanisms, layouts):
            fields = dict(depth=depth, max_leaves=cap, grid=grid, ratio=str(ratio),
                          mechanism=mechanism, layout=layout)
            epsilon = contract.input_epsilon if ratio == ceiling else f"log({ratio})"
            spec = replace(contract, max_leaves=cap, grid=grid, input_epsilon=epsilon,
                           mechanism=mechanism, layout=layout)
            try:
                spec.check_size(tree)
            except ValueError as error:
                skipped.append(dict(fields, reason=str(error)))
                continue

            # With zero noise, layouts represent the same public objective.
            # Mechanisms can differ in the rounding scale for regression.
            q = spec.scale
            if q not in tables:
                tables[q] = _public_counts(train, tree.leaves, q)
            fit_key = (q, cap, grid, ratio)
            if fit_key not in losses:
                losses[fit_key] = _loss(tables[q], test, tree, spec, ratio)
            loss = losses[fit_key]
            penalty_key = (cap, mechanism, layout)
            if penalty_key not in penalties:
                penalties[penalty_key] = tuple(
                    _error(spec, tree, {"n": expected_n}, assess, delta)[1]
                    for assess in (False, True))
            tr_error, as_error = penalties[penalty_key]
            penalty = 2*tr_error + as_error
            score = loss + penalty
            row = dict(fields, validation_loss=str(loss), training_eta=str(tr_error),
                       assessment_eta=str(as_error), noise_penalty=str(penalty),
                       score=str(score), max_outputs=spec.max_outputs,
                       summary_supported=spec.max_outputs >= grid_requirement(cap, ratio))
            candidates.append(row)
            order = (score, ratio, depth, cap, grid, mechanism, layout)
            if best is None or order < best:
                best, chosen = order, (spec, tree, row)
    if chosen is None:
        raise ValueError("No feasible candidate. Check leaf limits and the contract search size.")
    spec, tree, selected = chosen
    record = dict(scope=scope, expected_n=expected_n, n_design=len(design),
                  n_validation=len(validation), validation_index="i % 5 == 0",
                  noise_failure_per_role=str(delta), selected=dict(selected),
                  candidates=candidates, skipped=skipped)
    return spec, tree, record
