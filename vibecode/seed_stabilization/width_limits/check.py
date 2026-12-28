"""Checks single seeds with a SAT solver.  Shares no code with halves.cpp.

  python check.py blank 131 13102211023102211023023      rows needed with dead cells beside the seed
  python check.py any 322022110231022110222033           ... with anything beside it
  python check.py walls 20310102310130013                ... with nothing ever alive outside its columns
  python check.py --die-later die_later.txt              seeds that cannot go on forever between walls

A seed is one digit per column: 0 both dead, 1 A live, 2 B live, 3 both live.  Needs python-sat.
"""
import itertools, sys
from pysat.solvers import Cadical153

ROOM = 14   # columns the filling may spread to on each side (any, blank)

def solve(seed, rows, mode, closed=True):
    """Is there a filling?  closed: empty below `rows` rows.  Otherwise only ask for that many rows, the last one unchecked."""
    room = 0 if mode == 'walls' else ROOM
    n, h = len(seed) + 2 * room, rows + 2          # row 0 is A, row 1 is B
    s, v = Cadical153(), lambda r, c: r * n + c + 1
    for c in range(n):
        inside = room <= c < n - room
        if inside or mode != 'any':
            d = int(seed[c - room]) if inside else 0
            for r in (0, 1): s.add_clause([v(r, c) if d >> r & 1 else -v(r, c)])
    for r in range(1, h + 1 if closed else h - 1):
        for c in range(-1, n + 1):
            near = [v(r + i, c + j) for i in (-1, 0, 1) for j in (-1, 0, 1) if (i or j) and 0 <= c + j < n and r + i < h]
            cell = 0 <= c < n and r < h
            if cell:                               # a live cell has 2 or 3 live neighbours
                for four in itertools.combinations(near, 4): s.add_clause([-v(r, c)] + [-x for x in four])
                for x in near: s.add_clause([-v(r, c)] + [y for y in near if y != x])
            for three in itertools.combinations(near, 3):   # exactly 3 live neighbours: must be live
                s.add_clause(([v(r, c)] if cell else []) + [-x for x in three] + [y for y in near if y not in three])
    ok = s.solve(); s.delete(); return ok

def rows_needed(seed, mode, most=14): return next((k for k in range(most + 1) if solve(seed, k, mode)), None)
def dies(seed, mode, most=16): return next((k for k in range(1, most + 1) if not solve(seed, k, mode, False)), None)

if __name__ == '__main__':
    if len(sys.argv) < 3: sys.exit(__doc__)
    if sys.argv[1] == '--die-later':
        seeds = open(sys.argv[2]).read().split(); after = [dies(s, 'walls') for s in seeds]
        print(len(seeds), 'seeds;', sum(a is not None for a in after), 'cannot go on; rows until they fail:', {k: after.count(k) for k in sorted(set(after), key=str)})
    else:
        for seed in sys.argv[2:]:
            k = rows_needed(seed, sys.argv[1]); print(seed, len(seed), 'columns:', f'needs {k} rows' if k is not None else 'not finished in 14 rows')
