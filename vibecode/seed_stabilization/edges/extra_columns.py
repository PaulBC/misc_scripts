"""How many columns beyond its own does a seed need?  Needs python-sat.

  python extra_columns.py 3302 3302000221        the fewest extra columns on the left and on the right, for each seed (digits 0-3)
  python extra_columns.py --all 4                every seed of that width with no blank column at either end
  python extra_columns.py --file seeds.txt       one seed per line

Each side is measured with up to 8 extra columns allowed on the other.  A seed counts as possible if rows B to 24 can all be stable, with anything allowed below."""
import collections, itertools, sys
from multiprocessing import Pool
from pysat.solvers import Cadical153
DEEP, MOST, SIDE = 24, 8, 10
AROUND = [(p, sum(p)) for p in itertools.product((0, 1), repeat=8)]

def possible(seed, left, right):
    n = len(seed) + 2 * SIDE; cell = lambda r, c: r * n + c + 1; sat = Cadical153()                                # row 0 is A, row 1 is B
    for c in range(n):
        d = int(seed[c - SIDE]) if 0 <= c - SIDE < len(seed) else 0
        sat.add_clause([cell(0, c) if d & 1 else -cell(0, c)]); sat.add_clause([cell(1, c) if d & 2 else -cell(1, c)])
        if c < SIDE - left or c >= SIDE + len(seed) + right:
            for r in range(2, DEEP + 3): sat.add_clause([-cell(r, c)])
    for r in range(1, DEEP + 2):
        for c in range(1, n - 1):
            near = [cell(r + i, c + j) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j]
            for p, live in AROUND:
                if live != 2: sat.add_clause([-x if on else x for x, on in zip(near, p)] + [cell(r, c) if live == 3 else -cell(r, c)])
    return sat.solve()
def fewest(seed):
    if not possible(seed, MOST, MOST): return seed, None, None
    return seed, next(m for m in range(MOST + 1) if possible(seed, m, MOST)), next(m for m in range(MOST + 1) if possible(seed, MOST, m))

if __name__ == '__main__':
    if len(sys.argv) < 2: print(__doc__); sys.exit()
    if sys.argv[1] == '--all': seeds = [''.join(s) for s in itertools.product('0123', repeat=int(sys.argv[2])) if s[0] != '0' != s[-1]]
    elif sys.argv[1] == '--file': seeds = open(sys.argv[2]).read().split()
    else: seeds = sys.argv[1:]
    with Pool() as pool: found = pool.map(fewest, seeds, 1)
    if len(seeds) <= 40:
        for s, l, r in found: print(s, 'impossible' if l is None else f'left {l}, right {r}')
    for name, k in (('left', 1), ('right', 2)): print(name, dict(sorted(collections.Counter('impossible' if f[k] is None else str(f[k]) for f in found).items())))
    print('needing the most:', sorted((f for f in found if f[1] is not None), key=lambda f: -max(f[1:]))[:5])
