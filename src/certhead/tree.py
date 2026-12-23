"""Deterministic partitions of fixed encoder outputs built on public data."""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Set
from dataclasses import dataclass
from math import fsum, isfinite
from numbers import Integral, Real


def _items(value, name: str) -> tuple:
    if not isinstance(value, (str, bytes, Mapping, Set)):
        try:
            return tuple(value)
        except TypeError:
            pass
    raise ValueError(f"{name} must be an ordered collection")


def _integer(value, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, Integral):
        raise ValueError(f"{name} must be an integer")
    return int(value)


def _number(value) -> float:
    if isinstance(value, Real):
        try:
            x = float(value)
            if isfinite(x):
                return x
        except OverflowError:
            pass
    raise ValueError("Embedding values, thresholds and targets must be finite real numbers")


def _vector(values) -> tuple[float, ...]:
    return tuple(_number(x) for x in _items(values, "embedding"))


def _midpoint(low: float, high: float) -> float:
    # Avoid overflow on opposite extremes and rounding up to the right endpoint.
    mid = low / 2 + high / 2 if low < 0 < high else low + (high - low) / 2
    return mid if low <= mid < high else low


def _median_split(rows, indices) -> tuple[int, float]:
    """Use the widest coordinate and the most balanced feasible cut."""
    def spread(j):
        values = [rows[i][j] for i in indices]
        return max(values) - min(values)

    feature = max(range(len(rows[0])), key=spread)
    ordered = sorted(rows[i][feature] for i in indices)
    n = len(ordered)
    cuts = (i for i in range(1, n) if ordered[i - 1] < ordered[i])
    cut = min(cuts, key=lambda i: abs(2 * i - n), default=None)
    if cut is None:
        return feature, ordered[0]
    return feature, _midpoint(ordered[cut - 1], ordered[cut])


def _split(rows, indices, targets) -> tuple[int, float]:
    if not indices:
        return 0, 0.0
    if targets is None or all(targets[i] == targets[indices[0]] for i in indices):
        return _median_split(rows, indices)

    # CART reduction in squared error, up to a positive node-wide constant.
    # Sorting by target within ties makes the calculation independent of row order.
    n = len(indices)
    mean = fsum(targets[i] for i in indices) / n
    best_score, best = 0.0, None
    for j in range(len(rows[0])):
        ordered = sorted((rows[i][j], targets[i]) for i in indices)
        centered_sum = 0.0
        for k in range(1, n):
            low, y = ordered[k - 1]
            centered_sum += y - mean
            high = ordered[k][0]
            if low == high:
                continue
            score = centered_sum ** 2 / (k * (n - k))
            if score > best_score:
                best_score, best = score, (j, _midpoint(low, high))
    return best if best is not None else _median_split(rows, indices)


@dataclass(frozen=True)
class PublicTree:
    """A complete binary tree. Internal nodes are in zero-based heap order.

    Each split is a (feature, threshold) pair. Values at or below the
    threshold go left. Leaves are numbered left to right starting from zero.
    """

    dimension: int
    splits: tuple[tuple[int, float], ...]

    def __post_init__(self) -> None:
        dimension = _integer(self.dimension, "dimension")
        if dimension < 1:
            raise ValueError("dimension must be positive")
        splits = _items(self.splits, "splits")
        n = len(splits) + 1
        if n & (n - 1) or n > 2**10:
            raise ValueError("splits must describe a complete tree of depth 0 through 10")
        checked = []
        for split in splits:
            pair = _items(split, "split")
            if len(pair) != 2:
                raise ValueError("Each split must contain a feature and a threshold")
            feature = _integer(pair[0], "feature")
            if not 0 <= feature < dimension:
                raise ValueError("Split feature outside the embedding dimension")
            checked.append((feature, _number(pair[1])))
        object.__setattr__(self, "dimension", dimension)
        object.__setattr__(self, "splits", tuple(checked))

    @property
    def depth(self) -> int:
        return self.leaves.bit_length() - 1

    @property
    def leaves(self) -> int:
        return len(self.splits) + 1

    def route(self, embedding: Iterable[float]) -> int:
        vector = _vector(embedding)
        if len(vector) != self.dimension:
            raise ValueError(f"Expected an embedding of dimension {self.dimension}")
        node = 0
        while node < len(self.splits):
            feature, threshold = self.splits[node]
            node = 2 * node + 1 + (vector[feature] > threshold)
        return node - len(self.splits)

    def to_dict(self) -> dict:
        return {"dimension": self.dimension, "splits": [list(s) for s in self.splits]}

    @classmethod
    def from_dict(cls, data: Mapping) -> PublicTree:
        if not isinstance(data, Mapping) or set(data) != {"dimension", "splits"}:
            raise ValueError("Expected a tree with dimension and splits")
        return cls(data["dimension"], data["splits"])

    @classmethod
    def from_public(
        cls, embeddings: Iterable[Iterable[float]], depth: int,
        targets: Iterable[float] | None = None,
    ) -> PublicTree:
        """Build a fixed tree from independent public reference data only.

        With public targets, use least-squares CART splits. Otherwise, or
        without a positive gain, split near the median on a widest coordinate.
        Constant nodes route all reference rows left. Empty branches retain
        deterministic splits so that the tree always has the requested depth.
        """
        depth = _integer(depth, "depth")
        if not 0 <= depth <= 10:
            raise ValueError("depth must be between 0 and 10")
        rows = [_vector(row) for row in _items(embeddings, "embeddings")]
        if not rows or not rows[0]:
            raise ValueError("At least one nonempty public embedding is required")
        dimension = len(rows[0])
        if any(len(row) != dimension for row in rows):
            raise ValueError("All public embeddings must have the same dimension")
        y = None
        if targets is not None:
            y = [_number(t) for t in _items(targets, "targets")]
            if len(y) != len(rows) or any(not 0 <= t <= 1 for t in y):
                raise ValueError("Provide one public target in [0, 1] per embedding")

        splits = []
        level = [list(range(len(rows)))]
        for _ in range(depth):
            next_level = []
            for indices in level:
                feature, threshold = _split(rows, indices, y)
                splits.append((feature, threshold))
                left, right = [], []
                for i in indices:
                    (left if rows[i][feature] <= threshold else right).append(i)
                next_level.extend((left, right))
            level = next_level
        return cls(dimension, tuple(splits))
