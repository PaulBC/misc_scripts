"""Can every endless seam be ended, at every row?

python end.py 1 2 3 4 5 6 7

For each endless position, a SAT solver looks for an ending: the seam and the crystals beside it stay as they are
up to the last row, and both crystals stop along their free slant. New cells may use up to 9 more rows and 18 columns
on each side. Every ending is then checked with the Life rule alone, in check().
"""
import sys
import time
from collections import Counter, defaultdict
from itertools import combinations
from multiprocessing import Pool
import numpy as np
from pysat.solvers import Cadical153
from seams import LAYOUTS, crystals, endless

SIDE, DEEP = 18, 9      # columns and rows that an ending may use
VIEW = SIDE + 24        # columns looked at on each side
R0 = 36                 # the last row of the seam, plus the row number mod 3
# how many blocks along each slant starts, counted from the seam. The first that works is used.
STARTS = [(4, 4), (3, 3), (5, 5), (4, 5), (5, 4), (3, 4), (4, 3), (2, 2), (2, 3), (3, 2), (6, 6), (5, 6), (6, 5), (1, 1)]


class Ending:
    def __init__(self, W, a, b, p, t, start):
        self.W, self.r0 = W, R0 + t
        r0, rows = self.r0, self.r0 + DEEP + 4
        g = crystals(W, a, b, p, rows, VIEW)
        known = np.full(g.shape, -1)                       # -1 is free
        for c in range(-VIEW, W + VIEW):
            if 0 <= c < W:
                known[:r0 - 1, c + VIEW] = -2              # the seam further up: not looked at
                known[r0 + DEEP + 1:, c + VIEW] = 0
                continue
            d, s = (-1 - (c - a) // 3, start[0]) if c < 0 else ((c - W + b) // 3, start[1])   # blocks from the seam
            if -SIDE <= c < W + SIDE:
                top = min(r0, r0 + s - d)
                known[:top + 1, c + VIEW] = g[:top + 1, c + VIEW]
                known[r0 + DEEP + 1:, c + VIEW] = 0
            else:                                          # whole tetrominoes above the slant
                k = -1 - d if c < 0 else -d
                first = (1 + k + (p if c >= 0 else 0)) % 3
                for r in range(rows):
                    top = r - (r - first) % 3
                    known[r, c + VIEW] = g[r, c + VIEW] if top <= r0 + s - d - 1 else 0
        self.known, self.v = known, {}
        for r, c in zip(*np.where(known == -1)):
            self.v[r, c] = len(self.v) + 1
        self.seam = [[self.v[r, c + VIEW] for c in range(W)] for r in (r0 - 1, r0)]
        self.sat, self.bad = Cadical153(), False
        for r in range(r0 - (SIDE // 3) - 6, rows - 1):
            for c in range(VIEW - SIDE - 7, VIEW + W + SIDE + 7):
                if not (r < r0 and VIEW - 1 <= c <= VIEW + W):
                    self.rule(r, c)

    def rule(self, r, c):
        live, free = 0, []
        for y in (r - 1, r, r + 1):
            for x in (c - 1, c, c + 1):
                if (y, x) != (r, c):
                    if (y, x) in self.v:
                        free.append(self.v[y, x])
                    else:
                        live += self.known[y, x]
        me, out = self.v.get((r, c)), []
        on = [-me] if me else ([] if self.known[r, c] == 1 else None)      # clauses that hold if the cell is live
        off = [me] if me else ([] if self.known[r, c] == 0 else None)
        n = len(free)
        if on is not None:
            if live >= 4 or live + n < 2:
                out.append(on)
            else:
                out += [on + [-x for x in s] for s in combinations(free, 4 - live)] if 4 - live <= n else []
                out += [on + list(s) for s in combinations(free, n - (2 - live) + 1)] if live < 2 else []
        if off is not None and 0 <= 3 - live <= n:
            out += [off + [-x for x in s] + [x for x in free if x not in s] for s in combinations(free, 3 - live)]
        for q in out:
            if q:
                self.sat.add_clause(q)
            else:
                self.bad = True

    def solve(self, x, y):
        want = [(v if row >> c & 1 else -v) for row, vs in zip((x, y), self.seam) for c, v in enumerate(vs)]
        if self.bad or not self.sat.solve(assumptions=want):
            return None
        live = {q for q in self.sat.get_model() if q > 0}
        g = self.known.copy()
        for q, i in self.v.items():
            g[q] = i in live
        return g


def check(g, W, a, b, p, r0, x, y):
    """Uses nothing from the solver: only the finished cells, the crystals and the Life rule."""
    C = crystals(W, a, b, p, g.shape[0], VIEW)
    for row, r in ((x, r0 - 1), (y, r0)):                                         # the seam is the one asked for
        assert all(g[r, VIEW + c] == (row >> c & 1) for c in range(W))
    beside = list(range(VIEW - 9, VIEW)) + list(range(VIEW + W, VIEW + W + 9))
    assert (g[:r0 + 1, beside] == C[:r0 + 1, beside]).all()                       # crystals beside it are whole
    sides = list(range(VIEW)) + list(range(VIEW + W, g.shape[1]))
    top = r0 - VIEW // 3 - 2
    assert (g[:top, sides] == C[:top, sides]).all()                               # and everywhere further up
    assert not g[r0 + DEEP + 1:].any()
    for c in range(9, VIEW - SIDE):                                               # the slants repeat, so they can go on
        assert (g[:-3, c - 9] == g[3:, c]).all() and (g[:-3, -1 - c + 9] == g[3:, -1 - c]).all()
    h = np.where(g == -2, 0, g).astype(int)
    n = sum(np.roll(np.roll(h, i, 0), j, 1) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j)
    fine = np.where(h == 1, (n == 2) | (n == 3), n != 3)
    fine[0] = fine[-1] = True
    fine[:, 0] = fine[:, -1] = True
    fine[:r0, VIEW - 1:VIEW + W + 1] = True                                       # the seam itself, settled in seams.py
    assert fine.all()


def work(job):
    (W, a, b, p, t), todo = job
    used, deepest = Counter(), 0
    for start in STARTS:
        if not todo:
            break
        e, rest = Ending(W, a, b, p, t, start), []
        for x, y in todo:
            g = e.solve(x, y)
            if g is None:
                rest.append((x, y))
                continue
            check(g, W, a, b, p, e.r0, x, y)
            used[start] += 1
            deepest = max(deepest, int(np.where(g.any(1))[0].max()) - e.r0)
        todo = rest
        e.sat.delete()
    return used, deepest, [(a, b, p, t, x, y) for x, y in todo]


if __name__ == '__main__':
    for W in map(int, sys.argv[1:]):
        t0, jobs = time.time(), []
        for l in LAYOUTS:
            for t, alive in enumerate(endless(W, *l)[1]):
                s = [(int(x), int(y)) for x, y in zip(*np.where(alive))]
                jobs += [((W, *l, t), s[i:i + 1500]) for i in range(0, len(s), 1500)]
        used, left, deepest = Counter(), [], 0
        with Pool() as P:
            for u, d, r in P.imap_unordered(work, jobs):
                used += u
                left += r
                deepest = max(deepest, d)
        print(f'width {W}: {sum(used.values())} positions ended and checked, {len(left)} not ended, '
              f'at most {deepest} new rows, {time.time() - t0:.0f} s', flush=True)
        for q in left[:20]:
            print('   not ended:', q)
