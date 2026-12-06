# Search for boundaries that are stabilizable but have no "cut":
# a stabilization whose rows are empty in two adjacent columns (which decouples left and right).
#
# Grid rows: 0..C-1 context (row 0 unchecked), C, C+1 boundary, then D stabilizer rows, then dead.
# Columns 0..W-1; columns 0 and W-1 unchecked (open sides). Cut positions j in [m, W-m-2].
import sys, itertools, argparse
from pysat.solvers import Cadical153

def nbrs(r, c):
    return [(r + dr, c + dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1) if (dr, dc) != (0, 0)]

def ok(alive, n):
    return n in (2, 3) if alive else n != 3

class Model:
    def __init__(s, W, D, C=2, m=3):
        s.W, s.D, s.C, s.m = W, D, C, m
        s.H = C + 2 + D          # rows that may be live
        s.B = (C, C + 1)         # boundary rows
        s.n = 0
        s.var = {}
    def v(s, key):
        if key not in s.var:
            s.n += 1; s.var[key] = s.n
        return s.var[key]

def rule_clauses(cellvar, r, c, H, W, extra_dead_rows=()):
    """clauses forbidding bad 3x3 configs at (r,c); cellvar(r,c) -> var or None (dead)."""
    cells = [(r, c)] + nbrs(r, c)
    vs = [cellvar(rr, cc) for rr, cc in cells]
    free = [i for i, x in enumerate(vs) if x is not None]
    out = []
    for bits in itertools.product((0, 1), repeat=len(free)):
        val = [0] * 9
        for i, b in zip(free, bits): val[i] = b
        if not ok(val[0], sum(val[1:])):
            out.append([-vs[i] if b else vs[i] for i, b in zip(free, bits)])
    return out

def build_base(M, sol, tag, patch_fixed=None, gap_sel=False):
    """Add rule constraints for patch rows (tag-shared) and stabilizer rows (tagged)."""
    W, H, C, D = M.W, M.H, M.C, M.D
    def cv(r, c):
        if c < 0 or c >= W or r < 0 or r >= H: return None
        if r < C + 2: return M.v(('p', r, c))
        return M.v((tag, r, c))
    for r in range(1, H + 1):          # row H is the dead row: no births
        for c in range(1, W - 1):
            if r < C + 1 and patch_fixed is not None: continue   # context rows fixed anyway
            if r == H:
                # dead cell: count of neighbours != 3
                for cl in rule_clauses(lambda rr, cc: None if rr == H else cv(rr, cc), r, c, H, W):
                    sol.add_clause(cl)
            else:
                for cl in rule_clauses(cv, r, c, H, W): sol.add_clause(cl)
    return cv

def patch_vals(M, model):
    s = set(x for x in model if x > 0)
    return {(r, c): int(M.var[('p', r, c)] in s) for r in range(M.C + 2) for c in range(M.W)}

def show(M, P, T=None, gap=None):
    lines = []
    for r in range(M.H):
        row = ""
        for c in range(M.W):
            if r < M.C + 2: row += "o" if P[(r, c)] else "."
            else: row += ("o" if T and T.get((r, c)) else ".")
        lines.append(row + ("   <- boundary" if r in M.B else ""))
    return "\n".join(lines)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("W", type=int); ap.add_argument("--D", type=int, default=3)
    ap.add_argument("--C", type=int, default=2); ap.add_argument("--m", type=int, default=3)
    ap.add_argument("--maxit", type=int, default=5000)
    ap.add_argument("--nonempty", action="store_true", help="require boundary row live somewhere in each cut window")
    a = ap.parse_args()
    M = Model(a.W, a.D, a.C, a.m)
    cand = Cadical153()
    build_base(M, cand, 's')                       # candidate: patch + some stabilization
    # checker: patch vars as assumptions, stabilizer 't' with gap selectors
    chk = Cadical153()
    build_base(M, chk, 't')
    W, H, C, D = M.W, M.H, M.C, M.D
    js = list(range(a.m, W - a.m - 1))
    gsel = {}
    for j in js:
        g = M.v(('g', j)); gsel[j] = g
        for r in range(C + 2, H):
            for c in (j, j + 1): chk.add_clause([-g, -M.v(('t', r, c))])
    # forbid trivial: boundary rows must not be empty across the cut range (else trivially cut)
    # A cut needs stabilizer empty; boundary content near j matters. Require some live boundary cell.
    cand.add_clause([M.v(('p', r, c)) for r in M.B for c in range(a.m, W - a.m)])
    pvars = [M.var[('p', r, c)] for r in range(C + 2) for c in range(W)]
    it = 0
    while it < a.maxit:
        it += 1
        if not cand.solve():
            print(f"W={W} D={D}: no cut-free boundary (after {it} iterations)"); return
        P = patch_vals(M, cand.get_model())
        assum = [M.var[('p', r, c)] if P[(r, c)] else -M.var[('p', r, c)] for r in range(C + 2) for c in range(W)]
        found = False
        for j in js:
            if chk.solve(assumptions=assum + [gsel[j]]):
                found = True
                mod = set(x for x in chk.get_model() if x > 0)
                T = {(r, c): int(M.var[('t', r, c)] in mod) for r in range(C + 2, H) for c in range(W)}
                cand.add_clause(refine(M, cand, T))
        if not found:
            print(f"W={W} D={D}: CUT-FREE boundary found after {it} iterations")
            print(show(M, P)); return P
    print("gave up")

REF=[0]
def refine(M, cand, T):
    REF[0]+=1
    """Add: fixed stabilizer T must fail for the candidate patch (only rows C, C+1 interact)."""
    W, H, C = M.W, M.H, M.C
    b0, b1 = C, C + 1
    fs = []
    for x in range(1, W - 1):
        # local config: rows b0,b1 cols x-1..x+1 (6 cells). T valid there iff rule at (b1,x) and (b1+1,x) ok.
        cells = [(b0, x - 1), (b0, x), (b0, x + 1), (b1, x - 1), (b1, x), (b1, x + 1)]
        cells = [(r, c) for r, c in cells if 0 <= c < W]
        good = []
        for bits in itertools.product((0, 1), repeat=len(cells)):
            val = dict(zip(cells, bits))
            def g(r, c):
                if c < 0 or c >= W: return 0
                if (r, c) in val: return val[(r, c)]
                return T.get((r, c), 0)
            # rule at (b1, x) also needs row b1 cols x-1,x+1 (in cells) and row b1+1 (T)
            ok1 = ok(g(b1, x), sum(g(r, c) for r, c in nbrs(b1, x)))
            ok2 = ok(g(b1 + 1, x), sum(g(r, c) for r, c in nbrs(b1 + 1, x)))
            if ok1 and ok2: good.append(bits)
        if len(good) == 2 ** len(cells): continue      # can never fail here
        f = M.v(('f', REF[0], x)); fs.append(f)
        vs = [M.v(('p', r, c)) for r, c in cells]
        for bits in good:
            cand.add_clause([-f] + [-v if b else v for v, b in zip(vs, bits)])
    return fs

if __name__ == "__main__":
    main()
