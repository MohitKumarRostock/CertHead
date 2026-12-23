"""Regime C. Exact private tree selection on a separate fixed-size design role.

The caller reserves this role and verifies disjointness before opening records.
This module returns only public constants and selected split descriptions.
"""
from fractions import Fraction as F
from math import ceil
import secrets

from .core import canonical, _label
from .tree import PublicTree, _items, _vector

_VERSION = 'private-coordinate-design-1'
_POSITIVE = 6
_TICKS = tuple((4+j)*2.0**(i-2) for i in range(-14,10) for j in range(4))
_GRID = tuple(-t for t in reversed(_TICKS)) + (0.0,) + _TICKS
_ALLOCATIONS = {1:(F(1),), 2:(F(3,5),F(2,5)), 3:(F(1,2),F(3,10),F(1,5))}


def _schedule(n, dimension, max_depth, budget):
    if (type(n) is not int or n<1 or type(dimension) is not int or dimension<1
            or type(max_depth) is not int or max_depth not in _ALLOCATIONS):
        raise ValueError('Expected positive n, dimension and an integer depth cap from 1 to 3')
    try:
        epsilon = F(str(budget))
    except (ValueError, ZeroDivisionError, OverflowError):
        raise ValueError('Expected a positive design budget') from None
    if epsilon<=0:
        raise ValueError('Expected a positive design budget')
    cap = min(F(1),epsilon)
    depth = min(max_depth,1 if n<512 else 2 if n<2048 else 3)
    # exp(eps / (2 sensitivity)) >= 1 + eps / (2 sensitivity).
    scales = [ceil(2*_POSITIVE/(cap*x)) for x in _ALLOCATIONS[depth]]
    return dict(format=_VERSION,n=n,dimension=dimension,max_depth=max_depth,
                depth=depth,budget=str(epsilon),epsilon_upper=str(cap),
                mechanism='integer exponential mechanism per level',delta='0',
                positive_weight=_POSITIVE,grid='signed-quarter-octaves-v1',
                thresholds_per_coordinate=len(_GRID),weight_denominators=scales)


def _scores(bins, labels):
    """One negative cost per cut, minimizing over both classification polarities."""
    import numpy as np
    d = bins.shape[1]
    k = len(_GRID)
    positive = bins[labels==1]
    negative = bins[labels==0]
    scores = np.empty((d,k),dtype=np.int64)
    # A bin is the index of the first cut >= value. Index k means above all cuts.
    for j in range(d):
        p = np.cumsum(np.bincount(positive[:,j],minlength=k+1)[:k],dtype=np.int64)
        m = np.cumsum(np.bincount(negative[:,j],minlength=k+1)[:k],dtype=np.int64)
        left_high = m + _POSITIVE*(len(positive)-p)
        right_high = len(negative)-m + _POSITIVE*p
        scores[j] = -np.minimum(left_high,right_high)
    return scores


def _masses(values, counts, denominator):
    """Stream exact unnormalized integer group weights, with a common denominator."""
    first,last = int(values[0]),int(values[-1])
    previous = first
    weight = denominator**(last-first)
    for value,count in zip(values,counts):
        gap = int(value)-previous
        # Before the step, weight still contains at least 'gap' factors of d.
        if gap:
            weight = weight//(denominator**gap)*(denominator+1)**gap
        yield int(value),int(count),weight*int(count)
        previous = int(value)


def _choose(scores, denominator):
    """No floating-point probability or truncation. An empty node is uniform."""
    import numpy as np
    values,counts = np.unique(scores,return_counts=True)
    total = sum(w for _,_,w in _masses(values,counts,denominator))
    draw = secrets.randbelow(total)
    for value,count,weight in _masses(values,counts,denominator):
        if draw < weight:
            offset = draw//(weight//count)
            return int(np.flatnonzero(scores==value)[offset])
        draw -= weight
    raise ArithmeticError('Invalid private draw')


def design(embeddings, targets, *, max_depth=3, budget='1'):
    """Choose a fixed bank tree privately, without a public sample or fitted probe.

    n and embedding width are fixed externally. All row validation and intermediate
    computations stay inside the trusted process. No accounting happens here.
    """
    import numpy as np
    source = _items(embeddings,'embeddings')
    target = _items(targets,'targets')
    if not source or len(target)!=len(source):
        raise ValueError('Provide one binary target per design row')
    vectors = [_vector(row) for row in source]
    width = len(vectors[0])
    spec = _schedule(len(source),width,max_depth,budget)
    if any(len(x)!=width for x in vectors):
        raise ValueError('Inconsistent embedding width')
    labels = np.asarray([int(_label(y,'binary')) for y in target],dtype=np.int8)
    bins = np.searchsorted(np.asarray(_GRID),np.asarray(vectors,dtype=np.float64),
                           side='left').astype(np.int32)
    del vectors
    splits = []
    level = [np.arange(len(labels))]
    for denominator in spec['weight_denominators']:
        children = []
        for indices in level:
            scores = _scores(bins[indices],labels[indices])
            j,t = divmod(_choose(scores,denominator),len(_GRID))
            splits.append((j,_GRID[t]))
            left = bins[indices,j]<=t
            children.extend((indices[left],indices[~left]))
        level = children
    spec['tree'] = PublicTree(width,splits).to_dict()
    return spec


class PrivateMap:
    """Reconstruct a released design for the head without NumPy or private inputs."""
    __slots__ = ('tree',)

    def __init__(self, spec):
        try:
            if type(spec) is not dict:
                raise ValueError
            expected = _schedule(spec['n'],spec['dimension'],spec['max_depth'],spec['budget'])
            tree = PublicTree.from_dict(spec['tree'])
            if (tree.depth != expected['depth'] or tree.dimension!=expected['dimension']
                    or any(t not in _GRID for _,t in tree.splits)):
                raise ValueError
            expected['tree'] = tree.to_dict()
            if canonical(expected)!=canonical(spec):
                raise ValueError
        except (TypeError,KeyError,ValueError,OverflowError):
            raise ValueError('Invalid private tree release') from None
        self.tree = tree

    def __call__(self, embedding):
        values = _vector(embedding)
        if len(values)!=self.tree.dimension:
            raise ValueError('Incompatible fixed encoder')
        return values
