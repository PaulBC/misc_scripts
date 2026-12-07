"""Close a window off as a finite still life (used by make_sheet.py): window fixed, everything else free
inside a box, every cell checked including the dead ring outside. Needs python-sat."""
import itertools
from pysat.solvers import Cadical153
def ok(a, n): return n in (2, 3) if a else n != 3
LIVE, DEAD = ('c', 1), ('c', 0)
def embed(w, D, U=4, m=3):
    """w: list of columns (bit0 = top row, bit1 = bottom row). U rows above, D rows below, m columns each side."""
    W = len(w) + 2 * m; H = U + 2 + D
    var = {}
    def cv(r, c):
        if r < 0 or r >= H or c < 0 or c >= W: return DEAD
        if r in (U, U + 1) and m <= c < m + len(w):
            return LIVE if (w[c - m] >> (r - U)) & 1 else DEAD
        if (r, c) not in var: var[(r, c)] = len(var) + 1
        return var[(r, c)]
    s = Cadical153()
    for r in range(-1, H + 1):
        for c in range(-1, W + 1):
            cells = [cv(r, c)] + [cv(r + a, c + b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (a, b) != (0, 0)]
            free = [i for i, x in enumerate(cells) if isinstance(x, int)]
            if not free:
                continue
            for bits in itertools.product((0, 1), repeat=len(free)):
                val = [0 if isinstance(x, int) else x[1] for x in cells]
                for i, b in zip(free, bits): val[i] = b
                if not ok(val[0], sum(val[1:])):
                    s.add_clause([-cells[i] if b else cells[i] for i, b in zip(free, bits)])
    # the window itself must be consistent too (cells with no free neighbours were skipped above)
    for r in (U, U + 1):
        for c in range(m, m + len(w)):
            cells = [cv(r, c)] + [cv(r + a, c + b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (a, b) != (0, 0)]
            if all(not isinstance(x, int) for x in cells) and not ok(cells[0][1], sum(x[1] for x in cells[1:])):
                return None
    if not s.solve(): return None
    mod = set(x for x in s.get_model() if x > 0)
    def live(r, c):
        x = cv(r, c); return (x[1] == 1) if not isinstance(x, int) else (x in mod)
    return ["".join(('O' if live(r, c) else ',') if (r in (U, U + 1) and m <= c < m + len(w)) else ('o' if live(r, c) else '.') for c in range(W)) for r in range(H)]
def min_below(w, Dmax=8, U=4, m=3):
    for D in range(0, Dmax + 1):
        g = embed(w, D, U, m)
        if g: return D, g
    return None, None
