# guarded-palette

Build a proper coloring of a bipartite graph in which each color has a
left-side representative adjacent to every other color. The algorithm
uses user-supplied groups to make some right-side choices independent.

Python 3.10+, standard library only. Run these examples from the checkout.

```python
>>> from guarded_palette import construct, verify
>>> groups = ['red', 'red', 'blue', 'green']
>>> neighborhoods = [[0,1], [0], [2], [2], [3], [3], [1,2]]
>>> result = construct(groups, neighborhoods, 3)
>>> result.representatives
(0, 2, 3)
>>> verify(groups, neighborhoods, 3, result)
True

```

The groups are any hashable keys for the left vertices, in order. Each
right vertex is described by its iterable of zero-based left neighbors.
Repeated indices in one neighborhood do not add edges. A certificate
stores the left colors, right colors, and left representative indices,
all zero-based. Colors are numbered from zero to `k-1`, with `k >= 2`.
Reiterable inputs let you run the independent verifier on the same graph.

## Why it works

A right vertex is private to a group if it has at least one neighbor and
all of its neighbors are in that group. Pick one left vertex in each of
the first k different qualifying groups, where qualification requires at
least k-1 private neighbors of that vertex. Give those groups distinct
colors, and use color zero for all remaining groups. Each representative
can now distribute the other k-1 colors on its own private neighbors.
There is no collision across groups. Color each unused right vertex with
a color not used by its neighbors.

If fewer than k groups qualify, or if an unused right vertex sees all
k colors, the function returns `None`. This is **not** a certificate of
impossibility. In particular, changing the choice or order of groups may
help. If at least k groups qualify and no right vertex touches k groups,
this construction always succeeds. Time and memory are linear in input
size, assuming constant-time hashing and comparison.

Run `python -B -m unittest -v` and `python -B -m doctest README.md`.
The tests include all 2,401 small graphs of a specified family, randomized
grouped designs, malformed certificates, and invalid inputs.

MIT license.
