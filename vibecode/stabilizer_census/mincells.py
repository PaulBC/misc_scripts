# Minimum-population closing-off: same constraints as finite.embed, but minimize the number of live
# cells outside the window (MaxSAT with RC2 from python-sat).
import itertools, time
from pysat.formula import WCNF
from pysat.examples.rc2 import RC2
def ok(a, n): return n in (2, 3) if a else n != 3
LIVE, DEAD = ('c', 1), ('c', 0)
def min_cells(w, D, U=4, m=3, budget=None):
    """w: window columns (bit0 = top, bit1 = bottom). Returns (grid rows, added live cells) or None."""
    W = len(w) + 2 * m; H = U + 2 + D
    var = {}
    def cv(r, c):
        if r < 0 or r >= H or c < 0 or c >= W: return DEAD
        if r in (U, U + 1) and m <= c < m + len(w):
            return LIVE if (w[c - m] >> (r - U)) & 1 else DEAD
        if (r, c) not in var: var[(r, c)] = len(var) + 1
        return var[(r, c)]
    f = WCNF()
    for r in range(-1, H + 1):
        for c in range(-1, W + 1):
            cells = [cv(r, c)] + [cv(r + a, c + b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (a, b) != (0, 0)]
            free = [i for i, x in enumerate(cells) if isinstance(x, int)]
            if not free:
                if not ok(cells[0][1], sum(x[1] for x in cells[1:])): return None
                continue
            for bits in itertools.product((0, 1), repeat=len(free)):
                val = [0 if isinstance(x, int) else x[1] for x in cells]
                for i, bb in zip(free, bits): val[i] = bb
                if not ok(val[0], sum(val[1:])):
                    f.append([-cells[i] if bb else cells[i] for i, bb in zip(free, bits)])
    for x in var.values(): f.append([-x], weight=1)
    with RC2(f) as rc2:
        model = rc2.compute()
        if model is None: return None
        live = set(x for x in model if x > 0)
    def L(r, c):
        x = cv(r, c); return (x[1] == 1) if not isinstance(x, int) else (x in live)
    g = ["".join(('O' if L(r, c) else ',') if (r in (U, U + 1) and m <= c < m + len(w)) else ('o' if L(r, c) else '.')
                 for c in range(W)) for r in range(H)]
    return g, len(live)
