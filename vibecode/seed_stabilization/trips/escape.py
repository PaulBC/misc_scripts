"""Takes the homes that ./trips could not get out of, and looks again with up to 15 rows.  Needs python-sat.

  python escape.py OUT

Dead end: nothing goes on from it when seen 16 rows deep.  Otherwise it looks for a trip, dead below row 15, to another home from which something still goes on, 16 rows deep.
Prints how few columns such a trip can move, and how few rows it can have if it may move up to 21 columns (19 between the homes).  STUCK means there is none within 21 columns.
The longest piece of crystal is only measured up to 24 columns, so 24 means 24 or more.
Written from the rule of Life, and shares no code with trips.cpp."""
import collections, itertools, os, signal, sys
from multiprocessing import Pool
from pysat.solvers import Cadical153
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'hard_seeds'))
from forcing import crystal_run

SEEN, ROWS, HOME, FAR = 16, 15, 4, 21
AROUND = [(p, sum(p)) for p in itertools.product((0, 1), repeat=8)]
def look(job):
    x, y, seed = job; n = len(seed); height = SEEN + 3; cell = lambda r, c: r * n + c + 1; sat = Cadical153()      # rows: 0 = A, 1 = B, r + 1 = row r
    for c, d in enumerate(map(int, seed)): sat.add_clause([cell(0, c) if d & 1 else -cell(0, c)]); sat.add_clause([cell(1, c) if d & 2 else -cell(1, c)])
    for c, column in enumerate((x, y)):
        for r in range(2, height): sat.add_clause([cell(r, c) if r < 2 + HOME and column >> (r - 2) & 1 else -cell(r, c)])
    for r in range(1, height - 1):
        for c in range(1, n - 1):
            near = [cell(r + i, c + j) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j]
            for p, live in AROUND:
                if live != 2: sat.add_clause([-a if on else a for a, on in zip(near, p)] + [cell(r, c) if live == 3 else -cell(r, c)])
    if not sat.solve(): return job, None, None
    def trip(move, rows): return sat.solve([-cell(r, c) for c in (move, move + 1) for r in range(2 + HOME, height)] + [-cell(r, c) for c in range(2, move) for r in range(2 + rows, height)])
    near = next((m for m in range(1, FAR + 1) if trip(m, ROWS)), 0)
    return job, near, near and next(rows for rows in range(HOME, ROWS + 1) if any(trip(m, rows) for m in range(1, FAR + 1)))

if __name__ == '__main__':
    jobs = sorted({(int(a), int(b), seed) for a, b, _, seed in map(str.split, open(sys.argv[1]))})
    with Pool(initializer=signal.signal, initargs=(signal.SIGINT, signal.SIG_IGN)) as pool:
        try: found = pool.map(look, jobs, 1)
        except KeyboardInterrupt: sys.exit(130)
    out = [f for f in found if f[1]]; print(len(jobs), 'homes,', sum(f[1] is None for f in found), 'of them dead ends,', len(out), 'reach another')
    print('columns moved:', dict(sorted(collections.Counter(f[1] for f in out).items()))); print('fewest rows:', dict(sorted(collections.Counter(f[2] for f in out).items())))
    for (x, y, seed), near, rows in found:
        if near and rows > 10: print('MORE THAN 10 ROWS', rows, x, y, seed, '| longest piece of crystal in the seed:', crystal_run(seed))
        if near == 0: print('STUCK', x, y, seed, '| longest piece of crystal in the seed:', crystal_run(seed))
