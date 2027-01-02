"""Two kinds of contour around a 50 x 50 window in dense still lifes: one leaves only orphans, the other only births.

Makes finite still lifes of 200 x 200, about 45% live, by redoing small squares with SAT and asking for more live cells each
time. Then it finds both contours with loop.cpp, finishes each with new cells outside the contour only, and removes as many
of those as it can, a square at a time. Needs ./loop (see run.sh).

python both_kinds.py 5       5 still lifes, about 15 minutes on 2 cores
"""
import random
import sys
import time
from itertools import combinations
from multiprocessing import Pool
from pysat.card import CardEnc, EncType
from pysat.examples.rc2 import RC2
from pysat.formula import WCNF
from pysat.solvers import Glucose4
from patterns import nb, ring, still
from grow import attempt
from loops import cut

N = 200


def around(r, c):
    return [x for x in nb(r, c) if x != (r, c)]


def rules(square, live, add):
    """Clauses for the free cells of a square, with every other cell as it is in live. Returns the variables."""
    v = {x: i + 1 for i, x in enumerate(sorted(square))}
    for w in {y for x in square for y in nb(*x)}:
        free = [v[x] for x in around(*w) if x in v]
        fixed = sum(x in live for x in around(*w) if x not in v)
        me, n = v.get(w), len(free)
        if me or w in live:
            on = [-me] if me else []
            if fixed >= 4 or fixed + n < 2:
                add(on)
            else:
                for s in combinations(free, 4 - fixed) if 4 - fixed <= n else ():
                    add(on + [-x for x in s])
                for s in combinations(free, n - (2 - fixed) + 1) if fixed < 2 else ():
                    add(on + list(s))
        if (me or w not in live) and 0 <= 3 - fixed <= n:
            for s in combinations(free, 3 - fixed):
                add(([me] if me else []) + [-x for x in s] + [x for x in free if x not in s])
    return v


def dense(seed, target=.45, seconds=200):
    rng, live, t = random.Random(f'dense {seed}'), set(), time.time()
    first = True
    while len(live) < target * N * N and time.time() - t < seconds:
        corners = [(r, c) for r in range(-rng.randrange(8), N, 8) for c in range(-rng.randrange(8), N, 8)]
        rng.shuffle(corners)
        for r0, c0 in corners:
            square = {(r, c) for r in range(max(0, r0), min(N, r0 + 12)) for c in range(max(0, c0), min(N, c0 + 12))}
            sat = Glucose4()
            v = rules(square, live, sat.add_clause)
            least = 0 if first else min(len(square & live) + rng.choice((1, 2)), len(square) // 2)
            if least:
                for q in CardEnc.atleast(list(v.values()), bound=least, top_id=len(v), encoding=EncType.totalizer).clauses:
                    sat.add_clause(q)
            sat.set_phases([x if rng.random() < .6 else -x for x in v.values()])
            sat.conf_budget(3000)
            if sat.solve_limited():
                on = {x for x in sat.get_model() if x > 0}
                live = (live - square) | {x for x, i in v.items() if i in on}
            sat.delete()
        first = False
    assert still(live)
    return live


def fewer(done, free, seconds, rng):
    """Same still life with fewer live cells in free."""
    t, same = time.time(), 0
    rs, cs = [r for r, c in free], [c for r, c in free]
    while same < 3 and time.time() - t < seconds:
        before = len(done)
        for r in range(min(rs) - rng.randrange(7), max(rs) + 1, 7):
            for c in range(min(cs) - rng.randrange(7), max(cs) + 1, 7):
                square = {(r + i, c + j) for i in range(14) for j in range(14)} & free
                if square & done:
                    f = WCNF()
                    v = rules(square, done, f.append)
                    for x in v.values():
                        f.append([-x], weight=1)
                    with RC2(f) as solver:
                        on = set(solver.compute())
                    done = (done - square) | {x for x, i in v.items() if i in on}
        same = same + 1 if len(done) == before else 0
    return done


def job(seed):
    live, rng, out = dense(seed), random.Random(f'window {seed}'), []
    r0, c0 = rng.randrange(60, 91), rng.randrange(60, 91)
    window = {(r, c) for r in range(r0, r0 + 50) for c in range(c0, c0 + 50)}
    for kind, birth, orphan in (('orphans', 20, 2), ('births', 2, 20)):
        region, info = cut(live, window, 14, birth, orphan, 120)
        if region is None:
            out.append((kind, 'no contour found in time'))
            continue
        keep = region & live
        beside = {y for x in keep for y in nb(*x)} - keep
        births = sum(sum(x in keep for x in around(*w)) == 3 for w in beside)
        orphans = sum(sum(x in keep for x in around(*w)) < 2 for w in keep)
        for border in range(1, 6):
            done, _ = attempt(ring(region, border) - region, keep)
            if done:
                break
        else:
            out.append((kind, births, orphans, 'not finished'))
            continue
        done = fewer(done, ring(region, border) - region, 100, rng)
        assert still(done) and done & region == keep
        out.append((kind, births, orphans, border, len(done - keep)))
    return seed, len(live) / N / N, out


if __name__ == '__main__':
    with Pool() as P:
        for seed, d, out in P.imap_unordered(job, range(1, 1 + int((sys.argv + ['5'])[1]))):
            print(f'still life {seed}, {d:.1%} live')
            for q in out:
                print('   only', q[0] + ':', q[1] if len(q) < 4 else f'{q[1]} births, {q[2]} orphans, border {q[3]}' + (f', {q[4]} new cells' if len(q) > 4 else ''), flush=True)
