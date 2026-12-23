"""A deterministic sensitivity analysis of released binary counts.

The public positive total is a hypothetical constraint, not a second release.
All outputs are conditional diagnostics, never a certificate or a fitted head.
"""
from fractions import Fraction as F
from itertools import combinations, product


def _vertices(column, total):
    """Integer vertices minimizing the L1 error at a given class total."""
    cap = tuple(max(0, x) for x in column)
    extra = total - sum(cap)
    if extra == 0:
        return [cap]
    if extra > 0:
        return sorted(tuple(x + extra * (i == p) for i, x in enumerate(cap))
                      for p in range(len(cap)))
    # At most one coordinate can be strictly between its two bounds.
    active = [i for i, c in enumerate(cap) if c]
    out = set()
    for pivot in active:
        others = [i for i in active if i != pivot]
        for bits in range(1 << len(others)):
            v = [0] * len(column)
            for j, i in enumerate(others):
                if (bits >> j) & 1:
                    v[i] = cap[i]
            remaining = total - sum(v)
            if 0 <= remaining <= cap[pivot]:
                v[pivot] = remaining
                out.add(tuple(v))
    return sorted(out)


def _books():
    for tick in range(11):
        yield (tick,)
    yield from combinations(range(11), 2)


def _subsets(row):
    totals = [0]
    for x in row:
        totals += [v+x for v in totals]
    return totals


def _oracle(a, b):
    """Minimize the exact scaled loss by independent assignments for each book."""
    # For scores l/10 < h/10, choose h if 20*b > (l+h)*(a+b).
    # Equal losses go to l. The threshold depends only on the sum of ticks.
    by_sum = [0]*20
    for i, (x, y) in enumerate(zip(a, b)):
        if y:
            by_sum[min(19, (20*y-1)//(x+y))] |= 1 << i
    for s in range(18, 0, -1):
        by_sum[s] |= by_sum[s+1]
    na, nb = sum(a), sum(b)
    best = min((t*t*na+(10-t)**2*nb, (t,), 0) for t in range(11))
    costs = {}
    for s, m in enumerate(by_sum[1:], 1):
        if m not in costs:
            costs[m] = sum(v for i,v in enumerate(a) if (m>>i)&1), sum(v for i,v in enumerate(b) if (m>>i)&1)
        fa, tp = costs[m]
        for l in range(max(0, s-10), (s+1)//2):
            h = s-l
            value = l*l*na+(10-l)**2*nb + (h-l)*(s*fa+(s-20)*tp)
            if value < best[0]:
                best = value, (l,h), m
    return best


def _coeff(ticks, neg, pos):
    l, h = ticks[0], ticks[-1]
    return l*l*neg + (10-l)**2*pos, h*h-l*l, (10-h)**2-(10-l)**2


def analyze_face(assessment, positives, ticks, mask):
    """Analyze an on-device tenths-grid head on one fixed assessment.

    assessment is a released {n, pairs} table, ordered [negative, positive].
    positives is a public or hypothetical total. The high score triggers review.
    The minimax calculation is diagnostic only. Never select a model from it.
    """
    n = assessment['n']
    pairs = assessment['pairs']
    if (type(n) is not int or type(positives) is not int or not 0 < positives < n
        or not 1 <= len(pairs) <= 8 or any(len(row) != 2 for row in pairs)
        or any(type(x) is not int for row in pairs for x in row)):
        raise ValueError('Need 1 to 8 signed integer pairs and two nonempty classes')
    ticks = tuple(ticks)
    if (any(type(x) is not int for x in ticks) or ticks not in _books()
        or type(mask) is not int or not 0 <= mask < (1 if len(ticks)==1 else 1 << len(pairs))):
        raise ValueError('Expected a grid constant or a distinct ordered pair and valid mask')
    negatives = n-positives
    u, v = zip(*pairs)
    neg, pos = _vertices(u, negatives), _vertices(v, positives)
    worlds = [(a,b,_oracle(a,b)) for a,b in product(neg,pos)]
    fp = {a:_subsets(a) for a in neg}
    tp = {b:_subsets(b) for b in pos}
    base, c, d = _coeff(ticks, negatives, positives)
    def stats(world):
        a,b,oracle = world
        fa,hit = fp[a][mask], tp[b][mask]
        loss = base+c*fa+d*hit
        return loss-oracle[0], hit, fa, loss
    worlds.sort(key=stats, reverse=True)
    denom = 100*n
    def witness(world, reason):
        a,b,(cost,book,m) = world
        gap, hit, fa, loss = stats(world)
        return dict(reason=reason, pairs=[list(row) for row in zip(a,b)],
                    distance=sum(abs(x-p)+abs(y-q) for (x,y),p,q in zip(pairs,a,b)),
                    risk=str(F(loss,denom)), excess=str(F(gap,denom)),
                    oracle=dict(ticks=list(book),mask=m,risk=str(F(cost,denom))),
                    recall=str(F(hit,positives)) if len(ticks)==2 else None,
                    false_alarm=str(F(fa,negatives)) if len(ticks)==2 else None)
    largest = stats(worlds[0])[0]
    examples = [witness(worlds[0], 'worst_excess'),
                witness(min(worlds,key=lambda w:(stats(w)[1],-stats(w)[0])), 'lowest_recall'),
                witness(min(worlds,key=lambda w:(stats(w)[0],-stats(w)[1])), 'lowest_vertex_excess')]
    # Evaluate difficult vertices first. A discarded candidate already exceeds
    # an attained worst-case value and cannot minimize the maximum.
    rows = [(fp[a],tp[b],oracle[0]) for a,b,oracle in worlds]
    best, winners, heads = largest, [], 0
    for book in _books():
        offset, x, y = _coeff(book, negatives, positives)
        for m in range(1 if len(book)==1 else 1 << len(pairs)):
            heads += 1
            worst = 0
            for f,t,opt in rows:
                gap = offset + x*f[m] + y*t[m] - opt
                if gap > best:
                    break
                if gap > worst:
                    worst = gap
            else:
                if worst < best:
                    best, winners = worst, []
                winners.append(dict(ticks=list(book),mask=m))
    return dict(positives=positives, negatives=negatives, heads=heads, diagnostic_only=True,
                incumbent=dict(ticks=list(ticks),mask=mask),
                vertices=dict(negative=len(neg),positive=len(pos),pairs=len(rows)),
                minimum_l1=examples[0]['distance'], witnesses=examples,
                minimax_excess=str(F(best,denom)), minimizers=winners,
                incumbent_worst_excess=str(F(largest,denom)))
