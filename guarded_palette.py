"""Construct and verify dominating colorings in grouped bipartite graphs."""
from typing import NamedTuple


class Certificate(NamedTuple):
    left: tuple[int, ...]
    right: tuple[int, ...]
    representatives: tuple[int, ...]


def _graph(groups, neighborhoods, k):
    if type(k) is not int or k < 2:
        raise ValueError("k must be an integer of at least two")
    groups = tuple(groups)
    for g in groups:
        hash(g)
    edges = []
    for neighborhood in neighborhoods:
        row = set()
        for i in neighborhood:
            if type(i) is not int or not 0 <= i < len(groups):
                raise ValueError("invalid left index")
            row.add(i)
        edges.append(row)
    return groups, edges


def construct(groups, neighborhoods, k):
    """Try a sufficient condition, returning a Certificate or None."""
    groups, edges = _graph(groups, neighborhoods, k)
    if len(groups) < k or len(edges) < k - 1:
        return None
    private = [[] for _ in groups]
    for j, row in enumerate(edges):
        if len({groups[i] for i in row}) == 1:
            for i in row:
                private[i].append(j)
    labels, representatives = {}, []
    for i, g in enumerate(groups):
        if g not in labels and len(private[i]) >= k - 1:
            labels[g] = len(labels)
            representatives.append(i)
            if len(labels) == k:
                break
    if len(labels) < k:
        return None
    left = tuple(labels.get(g, 0) for g in groups)
    right = [-1] * len(edges)
    for color, i in enumerate(representatives):
        for j, v in enumerate(private[i][:k - 1]):
            right[v] = j + (j >= color)
    for j, row in enumerate(edges):
        if right[j] >= 0:
            continue
        seen = {left[i] for i in row}
        if len(seen) == k:
            return None
        c = 0
        while c in seen:
            c += 1
        right[j] = c
    return Certificate(left, tuple(right), tuple(representatives))


def verify(groups, neighborhoods, k, candidate):
    """Check all color and representative constraints, not the search strategy."""
    groups, edges = _graph(groups, neighborhoods, k)
    if not isinstance(candidate, Certificate):
        return False
    a, b, reps = candidate
    if not all(type(t) is tuple for t in candidate):
        return False
    if len(a) != len(groups) or len(b) != len(edges) or len(reps) != k:
        return False
    if any(type(c) is not int or not 0 <= c < k for c in a + b):
        return False
    if any(type(i) is not int or not 0 <= i < len(a) or a[i] != c
           for c, i in enumerate(reps)):
        return False
    seen = [set() for _ in reps]
    for j, row in enumerate(edges):
        for i in row:
            c = a[i]
            if b[j] == c:
                return False
            if i == reps[c]:
                seen[c].add(b[j])
    return all(len(s) == k - 1 for s in seen)
