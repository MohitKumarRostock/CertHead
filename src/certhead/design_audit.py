"""Independent checks for a small binary Brier design search.

Only the released tables and public configuration enter the checks. All
probabilities, losses, comparisons and dual bounds use exact arithmetic.
Evidence replay does not attest to data provenance or noise generation.
"""
from fractions import Fraction as F
from itertools import combinations_with_replacement, product


def _check(condition, key):
    if not condition:
        raise ValueError(f"Independent design audit failed at {key}")


class _CountBox:
    """Check count intervals using linear programming duality.

    Write c=lo+z. Each coordinate of z lies in [0,width], and their sum
    equals r = n-sum(lo). At price p for one count, a lower bound on a·z
    is p*r + sum(width[j]*min(a[j]-p, 0)). An upper bound follows by
    replacing min by max. Both envelopes reach their optima at a price
    equal to some coefficient a[j]. Counts below or above the threshold
    take their endpoints. At the threshold, integer capacities can fill
    the remaining integral count exactly.
    """

    def __init__(self, counts, n, t):
        _check(type(n) is int and n > 0 and type(t) is int and t >= 0, "count parameters")
        _check(len(counts) and all(type(c) is int for c in counts), "integer coordinates")
        lo = tuple(max(0, c-t) for c in counts)
        hi = tuple(min(n, c+t) for c in counts)
        _check(sum(lo) <= n <= sum(hi) and all(l <= h for l,h in zip(lo,hi)),
               "infeasible count box")
        self.lo = lo
        self.width = tuple(h-l for h,l in zip(hi,lo))
        self.remaining = n - sum(lo)

    def extrema(self, coefficients):
        """The minimum and maximum *total* weighted count."""
        _check(len(coefficients) == len(self.lo), "coefficient count")
        base = 0
        capacities = {}
        for a,l,w in zip(coefficients,self.lo,self.width):
            base += a*l
            capacities[a] = capacities.get(a,0) + w
        best_lower = best_upper = None
        for price in capacities:
            lower = upper = base + self.remaining*price
            for a,w in capacities.items():
                if a < price:
                    lower += (a-price)*w
                elif a > price:
                    upper += (a-price)*w
            if best_lower is None or lower > best_lower:
                best_lower = lower
            if best_upper is None or upper < best_upper:
                best_upper = upper
        return best_lower, best_upper


def _loss_rows(ticks, grid, ratio):
    """Directly integrate each squared loss against a row of the channel."""
    p, q = ratio.numerator, ratio.denominator
    size = len(ticks)
    den = (p+(size-1)*q)*grid*grid
    rows = tuple(tuple(sum((p if i == j else q)*(t-y*grid)**2
                           for i,t in enumerate(ticks)) for y in (0,1))
                 for j in range(size))
    return rows, den


def _table(table):
    n, pairs = table["n"], table["pairs"]
    _check(type(n) is int and n > 0 and table["T"] is None, "binary release")
    _check(len(pairs) and all(len(row) == 2 for row in pairs), "histogram shape")
    counts = tuple(x for row in pairs for x in row)
    _check(all(type(c) is int for c in counts), "signed integer histogram")
    return counts, n


def _tail(evidence, coordinates, radius):
    budget, confidence = F(evidence["central"]), F(evidence["confidence"])
    _check(budget > 0 and 0 < confidence < 1, "budget or confidence")
    _check(type(radius) is int and radius >= 0, "radius")
    beta = 2 / (2 + budget)
    # A replacement changes at most two released unit counts. Check that
    # the radius proves the tail bound *and* that no smaller radius does.
    # Bernoulli's inequality on (1/beta)**radius rejects enormous
    # nonminimal reported radii before attempting an exact power.
    _check((1+radius*budget/2)*(1+beta)*(1-confidence) < 2*coordinates,
           "geometric radius")
    upper = 2 * coordinates * beta**(radius+1) / (1+beta)
    _check(upper <= 1-confidence and (radius == 0 or upper/beta > 1-confidence),
           "geometric tail")
    if upper.denominator.bit_length() > 1024:
        # Keep the summary printable even for very small budgets.
        upper = min(1-confidence, F(-(-upper*10**15 // 1), 10**15))
    return upper


def _prunings(width, leaves, start=0):
    """Enumerate dyadic prunings in the prescribed left-split tie order."""
    if leaves == 1:
        yield ((start, start+width),)
        return
    half = width//2
    for left in range(max(1, leaves-half), min(half, leaves-1)+1):
        for a in _prunings(half, left, start):
            for b in _prunings(half, leaves-left, start+half):
                yield a+b


def _plans(groups, cap, k):
    """Map a pruning and assignment back to the unaggregated public cells."""
    cells = sum(map(len, groups))
    for count in range(1, cap+1):
        for spans in _prunings(len(groups), count):
            for choices in product(range(k), repeat=count):
                actions = [None]*cells
                segments = []
                for (a,b), j in zip(spans, choices):
                    for group in groups[a:b]:
                        for cell in group:
                            actions[cell] = j
                    segments.append([a,b,j])
                yield tuple(actions), segments


def _books(family):
    q, k, catalog = family["grid"], family["outputs"], family["catalog"]
    if catalog is None:
        for length in range(1,k+1):
            yield from combinations_with_replacement(range(q+1), length)
    else:
        ticks = [tuple(t) for t in catalog]
        _check(ticks and len(set(ticks)) == len(ticks), "catalog")
        for t in ticks:
            _check(1 <= len(t) <= k and all(type(x) is int and 0 <= x <= q for x in t)
                   and tuple(sorted(t)) == t, "decoder ticks")
        yield from sorted(ticks, key=lambda t:(len(t),t))


def _descriptions(family, cells):
    groups, cap = family["groups"], family["cap"]
    _check(len(groups) and not (len(groups) & (len(groups)-1)) and all(groups),
           "nonempty complete tree")
    order = [i for group in groups for i in group]
    _check(all(type(i) is int for i in order) and sorted(order) == list(range(cells)),
           "groups must partition the released cells")
    _check(all(type(family[x]) is int and family[x] > 0 for x in ("cap","outputs","grid"))
           and cap <= len(groups), "search dimensions")
    ratio = F(family["ratio"])
    _check(ratio >= 1, "response ratio")
    size = 0
    for ticks in _books(family):
        if size != len(ticks):
            size = len(ticks)
            # The audit is deliberately exhaustive, intended for small trees.
            # Cache only assignments, never a full table for all codebooks.
            plans = tuple(_plans(groups,cap,size)) if size**cap <= 1024 else None
        rows, den = _loss_rows(ticks, family["grid"], ratio)
        for actions, segments in plans or _plans(groups,cap,size):
            coefficients = tuple(v for j in actions for v in rows[j])
            yield ticks, segments, coefficients, den


def _fit(family, train, n):
    best = None
    for ticks, segments, coeff, den in _descriptions(family, len(train)//2):
        cost = sum(v*x for v,x in zip(coeff,train))
        key = (F(cost,n*den), len(segments), len(ticks), ticks)
        if best is None or key < best:
            # Prunings with the same leaf count and assignments with the same
            # book arrive in deterministic tie order, so keep the first.
            best = key
            choice = dict(ticks=list(ticks), segments=segments, loss=coeff, den=den)
    return choice | {"train":best[0]}


def _score(family, anchor, box, n, witnesses):
    """Aggregate minima and paired maxima over every member of one family."""
    count = 0
    ref, scale = anchor["loss"], anchor["den"]
    wanted = [(i,tuple(w["ticks"]),w["segments"]) for i,w in enumerate(witnesses)
              if w["id"] == family["id"]]
    found = {}
    for ticks, segments, coeff, den in _descriptions(family, len(ref)//2):
        count += 1
        lo, hi = box.extrema(coeff)
        lower, upper = F(lo,n*den), F(hi,n*den)
        diff = tuple(a*den-b*scale for a,b in zip(ref,coeff))
        dl, dh = box.extrema(diff)
        low_gap, high_gap = F(dl,n*den*scale), F(dh,n*den*scale)
        for i,book,spans in wanted:
            if ticks == book and segments == spans:
                found[i] = (low_gap,high_gap)[i]
        if count == 1:
            min_lo, min_hi, max_lo, max_hi = lower, upper, low_gap, high_gap
        else:
            min_lo = min(min_lo, lower)
            min_hi = min(min_hi, upper)
            max_lo = max(max_lo, low_gap)
            max_hi = max(max_hi, high_gap)
    return count, (min_lo,min_hi), (max_lo,max_hi), found


def _number(value):
    _check(type(value) is str, "exact rational string")
    return F(value)


def _interval(actual, expected, key):
    _check(tuple(map(_number,actual)) == expected, key)


def _integer_model(model):
    _check(all(type(x) is int for x in model["ticks"])
           and all(type(x) is int for row in model["segments"] for x in row),
           "integer ticks and segments")


def _floor(box,n):
    # Evaluate the unrestricted optimum at each cell's lower counts.
    # Every original nonnegative loss dominates its lower-count version.
    total = F(0)
    for a,b in zip(box.lo[::2],box.lo[1::2]):
        if a+b:
            p = F(b,a+b)
            total += a*p*p + b*(1-p)**2
    return total/n


def _privacy(evidence, report, family, fit):
    """Rebuild message probabilities from the reachable rows of the channel."""
    central = F(evidence["central"])
    source = evidence.get("source")
    if source is not None:
        contract = source["contract"]
        _check(contract["layout"] == "leaves" and contract["mechanism"] == "geometric"
               and contract["mode"] == "probability"
               and F(contract["train_epsilon"]) == F(contract["assessment_epsilon"]) == central
               and source["training"] == evidence["training"]
               and source["assessment"] == evidence["assessment"], "reused counts")
    # Under replacement the count-vector l1 sensitivity is at most 2.
    # With beta=2/(2+central), 2 log(1/beta) <= central by log(1+x) <= x.
    k = len(fit["ticks"])
    r = F(family["ratio"])
    rows = {}
    for _,_,j in fit["segments"]:
        weights = [r if i == j else F(1) for i in range(k)]
        rows[j] = tuple(v/sum(weights) for v in weights)
    likelihood = max(max(col)/min(col) for col in zip(*rows.values()))
    assigned = next(row[j] for j,row in rows.items())
    other = next((v for j,row in rows.items() for i,v in enumerate(row) if i != j), None)
    fields = dict(central=str(central), incremental_epsilon="0" if source else str(central),
                  local_ratio=str(likelihood), assigned_probability=str(assigned),
                  other_probability=None if other is None else str(other),
                  n_train=evidence["training"]["n"], n_assessment=evidence["assessment"]["n"],
                  confidence=str(F(evidence["confidence"])), cells=len(evidence["training"]["pairs"]))
    for key,value in fields.items():
        if key in report:
            _check(report[key] == value, key)
    if "requirements" in evidence:
        limits = evidence["requirements"]
        local = limits["local"]
        if isinstance(local,str) and local.startswith("log(") and local.endswith(")"):
            cap = F(local[4:-1])
        else:
            # The positive Taylor series gives an independent lower bound
            # on exp(epsilon). The design schema caps ratios at 10**8.
            x = min(F(20),F(local))
            _check(x >= 0,"local epsilon")
            cap = term = F(1)
            for j in range(1,151):
                term *= x/j
                cap += term
        _check(all(F(f["ratio"]) <= cap for f in evidence["families"])
               and likelihood <= cap, "local ceiling")
        if "checks" in report:
            expected = "CERTIFIED" if central <= F(limits["central"]) else "REJECTED"
            _check(report["checks"]["central"] == expected
                   and report["checks"]["local"] == "CERTIFIED", "privacy decisions")
    return likelihood


def _policy(evidence, report):
    """Check outcome statements when the full policy is supplied."""
    if "requirements" not in evidence:
        return
    limits = evidence["requirements"]
    if "requirements" in report:
        _check(report["requirements"] == limits, "reported policy")
    if "checks" not in report:
        return
    checks = report["checks"]
    for key in ("risk","excess"):
        if key in limits:
            lo,hi = map(_number,report[key])
            limit = F(limits[key])
            expected = ("REJECTED" if lo > limit else
                        "CERTIFIED" if hi <= limit else "INCONCLUSIVE")
            _check(checks[key] == expected,key+" decision")
    if "decision" in report:
        states = [checks[k] for k in ("risk","excess","central","local")]
        decision = ("CERTIFIED" if all(s == "CERTIFIED" for s in states) else
                    "REJECTED" if "REJECTED" in states else "INCONCLUSIVE")
        _check(report["decision"] == decision,"overall decision")
        if "deployable" in report:
            deployable = decision == "CERTIFIED" and evidence["use"] == "operational"
            _check(report["deployable"] is deployable,"provisioning gate")


def _audit(evidence, report):
    train, size = _table(evidence["training"])
    test, n = _table(evidence["assessment"])
    _check(len(train) == len(test), "training and assessment shape")
    families = {f["id"]:f for f in evidence["families"]}
    candidates = {c["id"]:c for c in report["candidates"]}
    _check(families and all(type(i) is str and i for i in families)
           and len(families) == len(evidence["families"]) and set(candidates) == set(families)
           and len(candidates) == len(report["candidates"]), "family IDs")

    # Do not use the claimed model or any assessment counts in selection.
    fitted = {i:_fit(f,train,size) for i,f in families.items()}
    winner = min(fitted, key=lambda i:(fitted[i]["train"], F(families[i]["ratio"]),
                                        len(fitted[i]["segments"]), i))
    _check(report["winner"] == winner, "training-only winner")
    likelihood = _privacy(evidence,report,families[winner],fitted[winner])
    radius = report["radius"]
    tail = _tail(evidence, len(test), radius)
    box = _CountBox(test, n, radius)
    if "floor" in report:
        _check(_number(report["floor"]) == _floor(box,n), "unrestricted risk floor")
    witnesses = report.get("witnesses",())
    if "witnesses" in report:
        _check(len(witnesses)==2, "paired witnesses")
        for witness in witnesses:
            _integer_model(witness)
    attained = {}
    total = 0
    bounds, gaps = [], []
    for i,f in families.items():
        candidate, fit = candidates[i], fitted[i]
        for key in f.keys() & candidate.keys():
            _check(candidate[key] == f[key], "family parameter "+key)
        _check(_number(candidate["train"]) == fit["train"], "training score "+i)
        model = candidate["model"]
        _integer_model(model)
        for key in ("ticks", "segments"):
            _check(model[key] == fit[key], "fitted "+key+" "+i)
        risk = tuple(F(x,n*fit["den"]) for x in box.extrema(fit["loss"]))
        _interval(candidate["risk"],risk,"risk "+i)
        if i == winner:
            _interval(report["risk"],risk,"winning risk")
        count, bound, gap, found = _score(f, fitted[winner], box, n, witnesses)
        if "descriptions" in candidate:
            _check(candidate["descriptions"] == count, "description count "+i)
        attained.update(found)
        total += count
        bounds.append(bound)
        gaps.append(gap)
        _interval(candidate["family"],bound,"family endpoints "+i)
    _interval(report["family"],tuple(map(min,zip(*bounds))),"union endpoints")
    endpoints = tuple(map(max,zip(*gaps)))
    _interval(report["excess"],endpoints,"paired excess")
    if witnesses:
        _check(attained == dict(enumerate(endpoints)), "paired witness attainment")
    if "description_count" in report:
        _check(report["description_count"] == total, "total description count")
    _policy(evidence,report)
    return dict(families=len(families), descriptions=total, winner=winner,
                joint_failure_upper=str(tail), radius=radius, verified=True,
                likelihood_ratio=str(likelihood),central=str(F(evidence["central"])))


def audit_design(evidence, report):
    """Exhaustively cross-check a small search on two noisy binary histograms.

    This supplements the canonical release verifier. It checks the minimizer,
    risk and class endpoints, paired excess, channel rows, geometric tail,
    and accounting parameters.
    It neither replays ledger transactions nor authenticates the inputs.
    """
    try:
        return _audit(evidence,report)
    except (KeyError,TypeError,IndexError,ArithmeticError) as exc:
        raise ValueError("Malformed design evidence or report") from exc
