"""How far out is a cut with no births, in ordinary still lifes?

Makes still lifes that repeat every 128 cells both ways (SAT with random guesses, then small squares redone at random),
takes square patches, and finds the smallest distance m such that some choice of cells within m of the patch leaves no
birth. That distance is exact. The cells that are kept may have holes, which a single loop can't.

python ordinary.py           6 still lifes, 780 patches, about 5 minutes on 2 cores
"""
import random
from collections import Counter, defaultdict
from itertools import combinations
from multiprocessing import Pool
from pysat.solvers import Cadical153, Glucose4

N = 128


def near(r, c):
    return [((r + i) % N, (c + j) % N) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j]


def grown(cells, k):
    cells = set(cells)
    for _ in range(k):
        cells |= {y for x in cells for y in near(*x)}
    return cells


def still(live):
    return all((sum(y in live for y in near(r, c)) in ((2, 3) if (r, c) in live else (3,))) == ((r, c) in live)
               for r in range(N) for c in range(N))


def rules(sat, v, cells):
    """Life rule for these cells. v gives a variable, or None for a dead cell."""
    for x in cells:
        n, me = [v(y) for y in near(*x) if v(y)], v(x)
        if me:
            for s in combinations(n, 4):
                sat.add_clause([-me] + [-q for q in s])
            for q in n or [0]:
                sat.add_clause([-me] + [o for o in n if o != q])
        for s in combinations(n, 3):
            sat.add_clause([-q for q in s] + [q for q in n if q not in s] + ([me] if me else []))


def make(a):
    density, _ = a
    rng, v = random.Random(str(a)), lambda x: x[0] * N + x[1] + 1
    sat = Glucose4()
    rules(sat, v, [(r, c) for r in range(N) for c in range(N)])
    sat.set_phases([x if rng.random() < density else -x for x in range(1, N * N + 1)])
    sat.solve()
    live = {((x - 1) // N, (x - 1) % N) for x in sat.get_model() if 0 < x <= N * N}
    sat.delete()
    for _ in range(600):                                  # redo 14 x 14 squares
        r0, c0 = rng.randrange(N), rng.randrange(N)
        square = {((r0 + i) % N, (c0 + j) % N) for i in range(14) for j in range(14)}
        sat, edge = Glucose4(), grown(square, 1)
        rules(sat, v, edge)
        for x in grown(square, 2) - square:
            sat.add_clause([v(x) if x in live else -v(x)])
        sat.set_phases([v(x) if rng.random() < density else -v(x) for x in sorted(square)])
        sat.solve()
        on = {x for x in sat.get_model() if x > 0}
        sat.delete()
        live = (live - square) | {x for x in square if v(x) in on}
    assert still(live)
    return a, live


def no_births(live, patch, m):
    cells = grown(patch, m) & live
    v = {x: i + 1 for i, x in enumerate(sorted(cells))}
    sat = Glucose4()
    sat.set_phases(list(v.values()))
    for x in patch & live:
        sat.add_clause([v[x]])
    for w in grown(cells, 1) - live:
        around = [x for x in near(*w) if x in live]
        kept = [v[x] for x in around if x in v]
        if len(around) > 3:
            for s in combinations(kept, 3):
                sat.add_clause([-q for q in s] + [q for q in kept if q not in s])
    if not sat.solve():
        return None
    on = {x for x in sat.get_model() if x > 0}
    return {x for x, i in v.items() if i in on}


def finish(keep, border, patch, live):
    free = grown(keep | patch, border) - patch
    on = patch & live
    v = {x: i + 1 for i, x in enumerate(sorted(free | on))}
    sat = Cadical153()
    for x in on:
        sat.add_clause([v[x]])
    rules(sat, v.get, grown(v, 1))
    if not sat.solve():
        return None
    m = {x for x in sat.get_model() if x > 0}
    return {x for x, i in v.items() if i in m}


def job(a):
    live, size, i, also_finish, name = a
    rng = random.Random(f'{name} {size} {i}')
    r0, c0 = rng.randrange(N), rng.randrange(N)
    patch = {((r0 + y) % N, (c0 + x) % N) for y in range(size) for x in range(size)}
    for m in range(19):
        keep = no_births(live, patch, m)
        if keep is not None:
            break
    else:
        return size, None, None
    border = None
    if also_finish:
        for border in range(6):
            done = finish(keep, border, patch, live)
            if done is not None:
                assert still(done) and done & patch == live & patch
                break
    return size, m, border


if __name__ == '__main__':
    found = defaultdict(list)
    with Pool() as P:
        made = P.map(make, [(d, i) for i in range(2) for d in (.3, .5, .7)])
        for a, live in made:
            dead = Counter(sum(y in live for y in near(r, c)) for r in range(N) for c in range(N) if (r, c) not in live)
            print(a, f'{len(live) / N / N:.0%} live, {dead[4] / N / N:.0%} dead with exactly 4 live neighbours', flush=True)
        jobs = [(live, s, i, i < 4, a) for s, n in ((10, 60), (20, 40), (40, 20), (80, 10)) for a, live in made for i in range(n)]
        for size, m, border in P.imap_unordered(job, jobs, chunksize=2):
            found[size].append((m, border))
    for s in sorted(found):
        q = found[s]
        print(f'{s} x {s}: {len(q)} patches, distance needed', sorted(Counter(-1 if m is None else m for m, _ in q).items()),
              'border after that', sorted(Counter(b for _, b in q if b is not None).items()))
