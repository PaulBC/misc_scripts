"""SAT encoding of the rows below a window (used by make_sheet.py --forced global). Needs python-sat."""
import itertools
from pysat.solvers import Cadical153
def ok(a, n): return n in (2, 3) if a else n != 3
def encode(w, D, mode):
    n = len(w); H = 2 + D; var = {}
    def v(r, c):
        if c < 0 or c >= n or r < 0: return ('c', 0)
        if r == 0: return ('c', w[c] & 1)
        if r == 1: return ('c', (w[c] >> 1) & 1)
        if r >= H: return ('c', 0) if mode == 'stab' else None
        if (r, c) not in var: var[(r, c)] = len(var) + 1
        return var[(r, c)]
    s = Cadical153(); last = H if mode == 'stab' else H - 1
    for r in range(1, last + 1 if mode == 'stab' else last):
        for c in range(1, n - 1):
            cells = [v(r, c)] + [v(r + a, c + b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (a, b) != (0, 0)]
            free = [i for i, x in enumerate(cells) if isinstance(x, int)]
            for bits in itertools.product((0, 1), repeat=len(free)):
                val = [0 if isinstance(x, int) else x[1] for x in cells]
                for i, bb in zip(free, bits): val[i] = bb
                if not ok(val[0], sum(val[1:])):
                    s.add_clause([-cells[i] if bb else cells[i] for i, bb in zip(free, bits)])
    return s, var, H
