# Hard-but-consistent boundaries: (context rows + boundary) that admit N consistent rows below
# (bottom row unchecked) but no stabilization of depth <= D. Open sides, margin columns unchecked.
import argparse, time
from pysat.solvers import Cadical153
from cutfree import Model, build_base, patch_vals, refine, rule_clauses

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("W", type=int); ap.add_argument("--D", type=int, default=3)
    ap.add_argument("--N", type=int, default=8); ap.add_argument("--C", type=int, default=2)
    ap.add_argument("--maxit", type=int, default=20000)
    a = ap.parse_args()
    M = Model(a.W, a.D, a.C, 3); W, C = M.W, M.C
    cand = Cadical153()
    # consistency: N rows below the boundary, rules on rows 1..C+1+N-1, last row unchecked
    HN = C + 2 + a.N
    def cv(r, c):
        if c < 0 or c >= W or r < 0 or r >= HN: return None
        if r < C + 2: return M.v(('p', r, c))
        return M.v(('n', r, c))
    for r in range(1, HN - 1):
        for c in range(1, W - 1):
            for cl in rule_clauses(cv, r, c, HN, W): cand.add_clause(cl)
    chk = Cadical153(); build_base(M, chk, 't')
    H = M.H; t0 = time.time()
    for it in range(1, a.maxit + 1):
        if not cand.solve():
            print(f"W={W} D={a.D} N={a.N}: every consistent boundary is D-stabilizable ({it} its, {time.time()-t0:.0f}s)", flush=True); return
        P = patch_vals(M, cand.get_model())
        assum = [M.var[('p', r, c)] if P[(r, c)] else -M.var[('p', r, c)] for r in range(C + 2) for c in range(W)]
        if chk.solve(assumptions=assum):
            mod = set(v for v in chk.get_model() if v > 0)
            T = {(r, c): int(M.var[('t', r, c)] in mod) for r in range(C + 2, H) for c in range(W)}
            cand.add_clause(refine(M, cand, T))
        else:
            print(f"W={W} D={a.D} N={a.N}: HARD boundary ({it} its, {time.time()-t0:.0f}s)")
            for r in range(C + 2):
                print("".join("o" if P[(r, c)] else "." for c in range(W)) + ("  <- boundary" if r >= C else ""))
            print(flush=True); return
    print("gave up", flush=True)
main()
