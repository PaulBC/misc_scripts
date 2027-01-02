"""When does an exactly-4 pattern have a cut with no births around a patch?

Every dead cell has 4 live neighbours. If 3 are kept, the 4th must be kept too, or there is a birth. So start from the
patch and add what that forces. If it stops, there is a cut with no births. If it never stops, there is none.

python birth_free.py         the 5-cell example that never stops, then the fewest births for 216 random patches
"""
import random
from collections import defaultdict, deque
from multiprocessing import Pool
from pysat.examples.rc2 import RC2
from pysat.formula import WCNF
from patterns import nb, oneway, recipe, ring, seq, still
from grow import attempt

# 5 live cells, in columns 3 and 4 of the 2nd to 5th of these rows. The pattern repeats every 3 columns and every 6 rows.
ROWS = ['oo.', '.o.', 'o..', 'o.o', '..o', '..o']
FIVE = {(0, 3), (0, 4), (1, 4), (2, 3), (3, 3)}


def follow(live, patch, inside, skip=()):
    """Cells that have to be kept, and whether the forcing left the field."""
    keep = set(patch & live)
    todo = deque(keep)
    while todo:
        for w in nb(*todo.popleft()):
            if w in live or w in skip:
                continue
            four = [y for y in nb(*w) if y in live]
            missing = [y for y in four if y not in keep]
            if len(four) == 4 and len(missing) == 1:
                if not inside(*missing[0]):
                    return keep, True
                keep.add(missing[0])
                todo.append(missing[0])
    return keep, False


def five_cells(columns=300):
    live = {(r, c) for r in range(-60, 60) for c in range(-6, columns + 6) if ROWS[r % 6][c % 3] == 'o'}
    assert FIVE <= live
    for r in range(-58, 58):
        for c in range(-4, columns + 4):
            assert sum(y in live for y in nb(r, c)) + ((r, c) in live and (r, c) not in nb(r, c)) == 4
    field = lambda r, c: -55 < r < 55 and -3 < c < columns
    keep, left = follow(live, FIVE, field)
    assert left
    # never stops: the forced cells in 6 columns force the same cells 3 columns further on, and the pattern repeats
    front = {(r, c) for r, c in keep if 30 <= c < 36}
    again, _ = follow(live, front, field)
    assert {(r, c + 3) for r, c in front} <= again
    print('5-cell example: exactly-4, and the forcing repeats every 3 columns, so it never stops')
    rs = range(-3, 7)
    for r in rs:
        print('  ', ''.join(('#' if (r, c) in FIVE else 'O') if (r, c) in keep else 'o' if (r, c) in live else '.' for c in range(0, 30)))


def fewest_births(live, patch, m):
    """Fewest births when only cells within m of the patch can be kept, and where they are."""
    near = ring(patch, m) & live
    v = {x: i + 1 for i, x in enumerate(sorted(near))}
    f, n, birth = WCNF(), len(v), {}
    for x in patch & live:
        f.append([v[x]])
    for w in {y for x in near for y in nb(*x)} - live:
        four = [x for x in nb(*w) if x in live]
        if len(four) != 4:
            continue
        n += 1
        birth[w] = n
        f.append([-n], weight=1)
        for y in four:
            others = [-v[x] for x in four if x != y and x in v]
            if len(others) == 3:
                f.append(others + ([v[y]] if y in v else []) + [n])
    with RC2(f) as solver:
        on = set(solver.compute())
        return solver.cost, {w for w, i in birth.items() if i in on}


def job(a):
    kind, size, i = a
    rng, N = random.Random(str(a) + 'x'), 420
    live = recipe(kind, N, N, rng, rng.random() < .5) if isinstance(kind, int) else oneway(seq(rng, kind, N), N, N)
    at = (N - size) // 2 + rng.randrange(3)
    patch = {(r, c) for r in range(at, at + size) for c in range(at, at + size)}
    births, where = fewest_births(live, patch, 16)
    keep, _ = follow(live, patch, lambda r, c: True, where)
    for border in range(1, 7):
        done, _ = attempt(ring(keep, border) - patch, patch & live)
        if done:
            assert still(done) and done & patch == live & patch
            return kind, size, births, border
    return kind, size, births, None


if __name__ == '__main__':
    five_cells()
    jobs = [(k, s, i) for s in (10, 20, 40) for k in (1, 2, 3, 4, 5, 6, 7, 'skew', 'S-Y') for i in range(8)]
    found = defaultdict(list)
    with Pool() as P:
        for kind, size, births, border in P.imap_unordered(job, jobs):
            found[size].append((births, border, kind))
    print('patch      patches  need a birth  most births  widest border')
    for s in sorted(found):
        q = found[s]
        print(f'{s} x {s}    {len(q):4}  {sum(x[0] > 0 for x in q):10}  {max(x[0] for x in q):11}  {max(x[1] or 99 for x in q):10}')
    print('recipes that needed one:', sorted({str(x[2]) for q in found.values() for x in q if x[0]}))
