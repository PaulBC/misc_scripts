"""A second, separate version of the proof in any_length.cpp, for 3 to 6 rows.  Standard library only, and as plain as possible.

  python check_small.py 5          a few seconds; 6 takes about 20

A slice is two neighbouring columns, rows 1 to K.  right[slice, digits] is the set of slices one column further right that can follow it.
For an ending of the seed, ANY holds the slices at its left edge from which the filling can go on to the right for ever, and FEW those that can do so with nothing live beyond column 4.
ANY and FEW are worked out by definition, by trying every next column.  Nothing is packed into bits or done in parallel."""
import itertools, sys
K = int(sys.argv[1]) if len(sys.argv) > 1 else 4; LIMIT = 4
COLUMNS = list(itertools.product((0, 1), repeat=K))
def stable(x, y, z, digits):
    """is column y stable in rows B to K-1 between columns x and z?  digits: the seed above the three columns"""
    a, b, c = ((d & 1, d >> 1) + col for d, col in zip(digits, (x, y, z)))
    for r in range(1, K + 1):
        n = sum(a[r - 1:r + 2]) + sum(c[r - 1:r + 2]) + b[r - 1] + b[r + 1]
        if (n not in (2, 3)) if b[r] else (n == 3): return False
    return True
follow = {}
def step(good, digits):
    """slices x, y under digits[0], digits[1] with some z under digits[2] so that y is stable and (y, z) is in good"""
    if digits not in follow: follow[digits] = {(x, y): [z for z in COLUMNS if stable(x, y, z, digits)] for x in COLUMNS for y in COLUMNS}
    return frozenset(s for s, zs in follow[digits].items() if any((s[1], z) in good for z in zs))
dead = (0,) * K; blank = (0, 0, 0)
any_ = frozenset(itertools.product(COLUMNS, repeat=2))
while True:                                             # blank columns for ever: drop slices that get stuck until nothing changes
    new = step(any_, blank)
    if new == any_: break
    any_ = new
few = frozenset([(dead, dead)])                         # columns 5 and 6
for _ in range(LIMIT): few = step(few, blank)           # now columns 1 and 2
todo = {(d, 0, step(any_, (d, 0, 0)), step(few, (d, 0, 0))): str(d) for d in (1, 2, 3)}; done = set(); length = 1
while todo:
    length += 1; new = {}
    for (d1, d2, a, f), word in todo.items():
        for d in range(4):
            A, F = step(a, (d, d1, d2)), step(f, (d, d1, d2))
            if not A: continue                          # no filling at all: such a seed isn't possible
            if not F: print(f'{LIMIT} columns are not enough for {d}{word}'); sys.exit(1)
            if A == F: continue                         # settled, whatever is further left
            key = (d, d1, A, F)
            if key not in done: done.add(key); new[key] = str(d) + word
    todo = new; print(f'endings of {length} columns: {len(todo)} not settled')
print(f'PROVED for {K} rows: {LIMIT} columns past the end are enough for every seed')
