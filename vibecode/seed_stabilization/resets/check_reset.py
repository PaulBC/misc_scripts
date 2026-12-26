"""Checks resets without the C++ code: python check_reset.py 0212311103300230200030032 ...

Written from the still-life rule alone.  Six rows below the seed, then empty.  Every one of the 4,096 ways to fill the first two columns is followed
by itself to the end of the stretch.  It is a reset if all those that get there allow the same last two columns.  Takes about 10 seconds per stretch.
"""
import sys
from functools import lru_cache

ROWS = 6


def column(digit, x):
    return [digit & 1, digit >> 1] + [x >> i & 1 for i in range(ROWS)] + [0, 0]


def stable(a, b, c):
    for r in range(1, ROWS + 3):            # row B, rows 1 to 6, and the first empty row
        n = sum(a[r - 1:r + 2]) + sum(c[r - 1:r + 2]) + b[r - 1] + b[r + 1]
        if b[r] != (n == 3 or (n == 2 and b[r])):
            return False
    return True


@lru_cache(None)
def following(d, x, y):
    a, b = column(d[0], x), column(d[1], y)
    return tuple(z for z in range(1 << ROWS) if stable(a, b, column(d[2], z)))


def outcomes(w):
    d = [int(c) for c in w]
    sets = {frozenset([(x, y)]) for x in range(1 << ROWS) for y in range(1 << ROWS)}
    for i in range(2, len(d)):
        t = tuple(d[i - 2:i + 1])
        sets = {s for s in (frozenset((y, z) for x, y in q for z in following(t, x, y)) for q in sets) if s}
    return len(sets)


for w in sys.argv[1:]:
    n = outcomes(w)
    print(w, "is a reset" if n == 1 else "gets stuck" if n == 0 else f"is not a reset: {n} different outcomes", flush=True)
