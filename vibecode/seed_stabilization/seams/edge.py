"""A crystal edge never retreats, unless the seam is in its very last row.

The seed has D columns of skew crystal, and everything to the right of them is free, in the seed and in the rows below.
If rows 1 and 2 can both be filled, which cells of row 1 can differ from the crystal? All 9 positions of the edge are tried.

python edge.py
"""
from itertools import combinations
from pysat.solvers import Cadical153


def crystal(r, c):
    block, x = divmod(c, 3)
    top = (1 + block) % 3                                  # each block is a row lower and 3 columns further right
    return (r % 3 == top and x in (1, 2)) or (r % 3 == (top + 1) % 3 and x in (0, 1))


def can_differ(D, cut, b, rows, right=8):
    """Rows b-1 and b are the seed, with crystal in columns cut-D to cut-1. Counts columns back from the edge: -1 is the last."""
    left, end = cut - D - rows - 2, cut + right
    v = {}
    for r in range(b - 1, b + rows + 1):
        for c in range(left, end + 1):
            v[r, c] = len(v) + 1
    sat = Cadical153()
    for r in (b - 1, b):
        for c in range(cut - D, cut):
            sat.add_clause([v[r, c] if crystal(r, c) else -v[r, c]])
    for r in range(b, b + rows):
        for c in range(left + 1, end):
            near, me = [v[r + i, c + j] for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j], v[r, c]
            for s in combinations(near, 4):
                sat.add_clause([-me] + [-x for x in s])
            for x in near:
                sat.add_clause([-me] + [y for y in near if y != x])
            for s in combinations(near, 3):
                sat.add_clause([me] + [-x for x in s] + [x for x in near if x not in s])
    assert sat.solve()
    return {c - cut for c in range(cut - D, cut) if sat.solve(assumptions=[-v[b + 1, c] if crystal(b + 1, c) else v[b + 1, c]])}


if __name__ == '__main__':
    for D in (9, 12, 18, 24):
        for rows in (1, 2):
            q = set().union(*(can_differ(D, cut, b, rows) for cut in range(3) for b in range(3)))
            print(f'crystal of {D} columns, {rows} row{"s" * (rows > 1)} below: forced in the last', -1 - max((c for c in q if c < -1), default=-D - 1),
                  'columns' + (', except the very last one' if -1 in q else ''))
