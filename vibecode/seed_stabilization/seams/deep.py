"""Tools for the seeds that life.cpp finds.   Needs python-sat and numpy, and ./life and ./above (see run.sh).

python deep.py check            random seeds of 1 to 5 free columns: does a SAT solver find the same failing row on real finite seeds?
python deep.py above 64 5       put rows back on top of the seeds that fail at row 64 or later, with 5 spare columns on each side
python deep.py same 62          which of the seeds that fail at row 62 or later turn into the same seam?
"""
import collections
import os
import random
import subprocess
import sys
from itertools import combinations
from multiprocessing import Pool
import numpy as np
from pysat.solvers import Glucose4
from seams import crystals, endless

HERE = os.path.dirname(os.path.abspath(__file__))
# A seam position: W columns, layout (a, b, p), row number t of the lower row, and the two rows x and y as W-bit numbers.


def digits(W, l, t, x, y, side):
    """The two rows as digits A + 2 x B, with `side` columns of crystal on each side."""
    g, r = crystals(W, *l, 12, side), 6 + t % 3
    row = lambda r, bits: [int(g[r, c + side]) if not 0 <= c < W else bits >> c & 1 for c in range(-side, W + side)]
    return [q + 2 * w for q, w in zip(row(r - 1, x), row(r, y))]


def crystal_run(d):
    k = 9
    while k < len(d) and d[k] == d[k - 9]:
        k += 1
    return k


def name(W, l, t, x, y):
    """The middle with 9 columns of crystal on each side, the same for mirror images, and its true width."""
    d = digits(W, l, t, x, y, 45)
    a, b = crystal_run(d), crystal_run(d[::-1])
    m = ''.join(map(str, d[a - 9:len(d) - b + 9]))
    return min(m, m[::-1]), len(d) - a - b


def widen(W, l, t, x, y, e):
    """The same position with e more crystal columns on each side counted in."""
    a, b, p = l
    d = digits(W, l, t, x, y, 12)[12 - e:12 + W + e]
    (q1, a2), (q2, b2) = divmod(a + e, 3), divmod(b + e, 3)
    return W + 2 * e, (a2, b2, (p - q2 + q1) % 3), (t + q1) % 3, sum((v & 1) << i for i, v in enumerate(d)), sum((v >> 1) << i for i, v in enumerate(d))


def tight(W, l, t, x, y):
    """The same position without the crystal columns at its two ends."""
    d = digits(W, l, t, x, y, 60)
    a, b = crystal_run(d), len(d) - crystal_run(d[::-1])
    m = d[a:b]
    u, v = sum((q & 1) << i for i, q in enumerate(m)), sum((q >> 1) << i for i, q in enumerate(m))
    for n in range(81):
        l2, t2 = (n // 27, n // 9 % 3, n // 3 % 3), n % 3
        if digits(b - a, l2, t2, u, v, 40) == d[a - 40:b + 40]:
            return b - a, l2, t2, u, v


def failing_row(d, most, side=10):
    """First row that can't be filled, by SAT, or None. Nothing is assumed about what is beside the seed."""
    W = len(d) + 2 * side
    v = lambda r, c: (r + 1) * W + c + 1
    sat = Glucose4()
    for i, x in enumerate(d):
        for r, b in ((-1, x & 1), (0, x >> 1)):
            sat.add_clause([v(r, side + i) if b else -v(r, side + i)])
    for r in range(most):
        for c in range(1, W - 1):
            near, me = [v(r + i, c + j) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j], v(r, c)
            for s in combinations(near, 4):
                sat.add_clause([-me] + [-x for x in s])
            for x in near:
                sat.add_clause([-me] + [y for y in near if y != x])
            for s in combinations(near, 3):
                sat.add_clause([me] + [-x for x in s] + [x for x in near if x not in s])
        if not sat.solve():
            return r + 1
    return None


def deepest(least):
    """Seeds of 8 to 10 free columns that fail at this row or later. Each strip has one crystal column on each side."""
    out = []
    for w in (8, 9, 10):
        for line in subprocess.run([HERE + '/life', str(w), str(least)], capture_output=True, text=True).stdout.split('\n'):
            if line.startswith('seed'):
                k, a, b, p, t, x, y = map(int, line.split()[1:])
                out.append((k, (w + 2, (a, b, p), t, x, y)))
    return out


# --- check

def check_job(a):
    W, l, t, x, y, want = a
    return want, failing_row(digits(W, l, t, x, y, 3 * (want or 12) + 18), (want or 11) + 1)


def check():
    rng, jobs = random.Random(7), []
    for W in (1, 2, 3, 4, 5):
        for _ in range(6):
            l = tuple(rng.randrange(3) for _ in range(3))
            W2, l2, *_ = widen(W, l, 0, 0, 0, 1)
            ok, _ = endless(W2, *l2)
            alive, life, n = [np.ones(q.shape[:2], bool) for q in ok], [np.zeros(q.shape[:2], int) for q in ok], 0
            while True:
                n += 1
                new = [alive[t] & (ok[t] & alive[(t + 1) % 3][None]).any(2) for t in range(3)]
                if all((new[t] == alive[t]).all() for t in range(3)):
                    break
                for t in range(3):
                    life[t][alive[t] & ~new[t]] = n
                alive = new
            by = collections.defaultdict(list)
            for t in range(3):
                for x in range(1 << W):
                    for y in range(1 << W):
                        _, _, t2, x2, y2 = widen(W, l, t, x, y, 1)
                        by[int(life[t2][x2, y2])].append((t, x, y))
            jobs += [(W, l, *rng.choice(q), n or None) for n, q in by.items() if n <= 16]
    with Pool() as pool:
        r = pool.map(check_job, jobs, chunksize=1)
    print(len(r), 'seeds,', sum(a != b for a, b in r), 'different from the SAT solver')


# --- above

def above(least, spare):
    todo, seen, top = deepest(least), set(), {}
    while todo:
        lines = []
        for k, q in todo:
            n, w = name(*q)
            if k >= 66:
                top[n] = w
            if n not in seen:
                seen.add(n)
                W, l, t, x, y = widen(*tight(*q), spare)
                lines.append(' '.join(map(str, (W, *l, t, x, y, k))))
        if not lines:
            break
        out = subprocess.run([HERE + '/above', '80', '100000'], input='\n'.join(lines), capture_output=True, text=True, env=dict(os.environ, OMP_NUM_THREADS='1')).stdout.split('\n')
        todo = []
        for s in out:
            if s.startswith('up'):
                W, a, b, p, t, x, y, k = map(int, s.split()[1:])
                todo.append((k, (W, (a, b, p), t, x, y)))
        print(len(lines), 'seeds:', out[-2], '| deepest now', max((k for k, _ in todo), default='-'), flush=True)
    print(len(top), 'seeds that fail at row 66 or later:')
    for n, w in sorted(top.items(), key=lambda q: q[1]):
        print('  ', w, n[:9], n[9:-9], n[-9:])


# --- same

def track(q):
    """For each row, the names of the positions on a longest way down."""
    W, l, t, x, y = q
    g = crystals(W, *l, 12, 12)
    side = [sum(int(g[6 + r, c + 12]) << c + 2 for c in (-2, -1, W, W + 1)) for r in range(3)]

    def below(x, y, t):
        A, B, S, out = side[(t - 1) % 3] | x << 2, side[t % 3] | y << 2, side[(t + 1) % 3], []

        def go(i, C):
            if i > W + 2:
                out.append(C >> 2 & (1 << W) - 1)
                return
            for b in (0, 1) if 2 <= i + 1 < W + 2 else (S >> i + 1 & 1,):
                E = C | b << i + 1
                k = (A >> i - 1 & 7).bit_count() + (B >> i - 1 & 5).bit_count() + (E >> i - 1 & 7).bit_count()
                if (k in (2, 3)) if B >> i & 1 else k != 3:
                    go(i + 1, E)
        go(1, S & 3)
        return out
    rows = [{(x, y)}]
    while rows[-1]:
        rows.append({(y, z) for x, y in rows[-1] for z in below(x, y, t + len(rows) - 1)})
    rows.pop()
    for i in range(len(rows) - 2, -1, -1):
        rows[i] = {(x, y) for x, y in rows[i] if any((y, z) in rows[i + 1] for z in below(x, y, t + i))}
    return [{name(W, l, t + i, *s)[0] for s in r} for i, r in enumerate(rows)]


def same(least):
    seeds = {}
    for k, q in deepest(least):
        seeds.setdefault(name(*q)[0], (k, q))
    with Pool() as pool:
        tracks = pool.map(track, [q for _, q in seeds.values()], chunksize=1)
    group, owner = list(range(len(tracks))), {}

    def find(i):
        while group[i] != i:
            i = group[i]
        return i
    for i, tr in enumerate(tracks):
        for s in tr[:len(tr) - 39]:
            for n in s:
                group[find(i)] = find(owner.setdefault(n, i))
    c = collections.defaultdict(list)
    for i, (k, _) in enumerate(seeds.values()):
        c[find(i)].append(k)
    print(len(seeds), 'seeds without mirror images. Those that meet with 40 or more rows to go are the same seam:')
    for q in sorted(c.values(), reverse=True, key=max):
        print('  ', len(q), 'seeds, the longest fails at row', max(q))


if __name__ == '__main__':
    what, *n = sys.argv[1:]
    {'check': check, 'above': above, 'same': same}[what](*map(int, n))
