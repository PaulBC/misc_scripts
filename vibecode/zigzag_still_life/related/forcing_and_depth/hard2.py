# Hard-but-consistent boundaries, with honest sides.
# Patch = C context rows + 2 boundary rows, W columns. Everything outside the patch is free
# (the stabilizer may extend sideways and below). Rules are checked at every cell except the
# top row and the outermost column on each side, which sit M columns away from the patch.
# Consistent: there are N valid rows below (bottom row unchecked).
# Hard: no stabilization with all live cells in rows < C+2+D (cells outside the patch in the
# patch rows are allowed too), dead below.
import argparse, itertools, time
from pysat.solvers import Cadical153

def ok(alive, n): return n in (2, 3) if alive else n != 3
NB = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (a, b) != (0, 0)]

class G:
    def __init__(s, W, C, M):
        s.W, s.C, s.M = W, C, M; s.WW = W + 2 * M; s.n = 0; s.var = {}
    def v(s, k):
        if k not in s.var: s.n += 1; s.var[k] = s.n
        return s.var[k]
    def ispatch(s, r, c): return 0 <= r < s.C + 2 and s.M <= c < s.M + s.W

def rule(cv, r, c):
    cells = [(r, c)] + [(r + a, c + b) for a, b in NB]
    vs = [cv(*x) for x in cells]
    free = [i for i, x in enumerate(vs) if x is not None and x is not True]
    out = []
    for bits in itertools.product((0, 1), repeat=len(free)):
        val = [1 if x is True else 0 for x in vs]
        for i, b in zip(free, bits): val[i] = b
        if not ok(val[0], sum(val[1:])):
            out.append([-vs[i] if b else vs[i] for i, b in zip(free, bits)])
    return out

def build(g, sol, tag, H, dead_check, full=False):
    """rows 0..H-1 may be live; if dead_check, row H dead and checked for births."""
    WW = g.WW
    def cv(r, c):
        if r < 0 or c < 0 or c >= WW or r >= H: return None
        if g.ispatch(r, c): return g.v(('p', r, c))
        return g.v((tag, r, c))
    last = H if dead_check else H - 1
    cols = range(0, WW) if full else range(1, WW - 1)
    if full:
        for c in range(WW):
            if not g.ispatch(0, c): sol.add_clause([-cv(0, c)])
    for r in range(1, last):
        for c in cols:
            for cl in rule(cv, r, c): sol.add_clause(cl)
    if dead_check:
        for c in cols:
            for cl in rule(lambda rr, cc: None if rr == H else cv(rr, cc), H, c): sol.add_clause(cl)
    return cv

REF = [0]
def refine(g, H, T):
    """clauses: fixed non-patch assignment T must fail for the candidate patch."""
    WW = g.WW; clauses = []; fs = []
    for r in range(1, H + 1):
        for c in range(1, WW - 1):
            cells = [(r, c)] + [(r + a, c + b) for a, b in NB]
            pc = [x for x in cells if g.ispatch(*x)]
            if not pc: continue
            good = []
            for bits in itertools.product((0, 1), repeat=len(pc)):
                pv = dict(zip(pc, bits))
                def val(x):
                    if x in pv: return pv[x]
                    rr, cc = x
                    if rr < 0 or cc < 0 or cc >= WW or rr >= H: return 0
                    return T.get(x, 0)
                if ok(val((r, c)), sum(val(x) for x in cells[1:])): good.append(bits)
            if len(good) == 2 ** len(pc): continue
            REF[0] += 1; f = g.v(('f', REF[0])); fs.append(f)
            vs = [g.v(('p',) + x) for x in pc]
            for bits in good:
                clauses.append([-f] + [-v if b else v for v, b in zip(vs, bits)])
    clauses.append(fs)
    return clauses

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("W", type=int); ap.add_argument("--D", type=int, default=3)
    ap.add_argument("--N", type=int, default=8); ap.add_argument("--C", type=int, default=2)
    ap.add_argument("--M", type=int, default=3); ap.add_argument("--maxit", type=int, default=50000)
    a = ap.parse_args()
    g = G(a.W, a.C, a.M); C = a.C
    H = C + 2 + a.D
    cand = Cadical153(); build(g, cand, 'n', C + 2 + a.N, False)
    chk = Cadical153(); build(g, chk, 't', H, True)
    pk = [(r, c) for r in range(C + 2) for c in range(g.M, g.M + a.W)]
    t0 = time.time()
    for it in range(1, a.maxit + 1):
        if not cand.solve():
            print(f"W={a.W} D={a.D}: every consistent boundary is D-stabilizable ({it} its, {time.time()-t0:.0f}s)", flush=True); return
        m = set(x for x in cand.get_model() if x > 0)
        P = {x: int(g.var[('p',) + x] in m) for x in pk}
        assum = [g.var[('p',) + x] if P[x] else -g.var[('p',) + x] for x in pk]
        if chk.solve(assumptions=assum):
            mm = set(x for x in chk.get_model() if x > 0)
            T = {k[1:]: 1 for k, v in g.var.items() if k[0] == 't' and v in mm}
            for cl in refine(g, H, T): cand.add_clause(cl)
        else:
            print(f"W={a.W} D={a.D}: HARD boundary ({it} its, {time.time()-t0:.0f}s)")
            for r in range(C + 2):
                print("".join("o" if P[(r, c)] else "." for c in range(g.M, g.M + a.W)) + ("  <- boundary" if r >= C else ""))
            print(flush=True); return
    print("gave up", flush=True)

if __name__ == "__main__":
    main()
