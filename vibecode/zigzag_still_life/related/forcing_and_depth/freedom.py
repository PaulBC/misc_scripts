# Forced stretches: boundaries where no interior column j admits a local choice:
# two valid stabilizations differing in the first stabilizer row at column j and
# agreeing everywhere outside columns [j-r, j+r].
import argparse, time
from pysat.solvers import Cadical153
from cutfree import Model, build_base, patch_vals, refine

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("W", type=int); ap.add_argument("--D", type=int, default=3)
    ap.add_argument("--r", type=int, default=3); ap.add_argument("--m", type=int, default=4)
    ap.add_argument("--maxit", type=int, default=3000)
    ap.add_argument("--maxrun", type=int, default=0)
    a = ap.parse_args()
    M = Model(a.W, a.D, 2, a.m); W, H, C = M.W, M.H, M.C
    cand = Cadical153(); build_base(M, cand, 's')
    chk = Cadical153(); build_base(M, chk, 'x'); build_base(M, chk, 'y')
    S0 = C + 2
    js = list(range(a.m, W - a.m))
    sel = {}
    for j in js:
        g = M.v(('g', j)); sel[j] = g
        for r in range(S0, H):
            for c in range(W):
                if abs(c - j) > a.r:
                    x, y = M.v(('x', r, c)), M.v(('y', r, c))
                    chk.add_clause([-g, -x, y]); chk.add_clause([-g, x, -y])
        x, y = M.v(('x', S0, j)), M.v(('y', S0, j))
        chk.add_clause([-g, x, y]); chk.add_clause([-g, -x, -y])
    # boundary must be live somewhere in each window (avoid empty stretches = trivial)
    for j in js:
        cand.add_clause([M.v(('p', r, c)) for r in M.B for c in range(j - 2, j + 3)])
    if a.maxrun:
        for r in M.B:
            for c in range(W - a.maxrun):
                cand.add_clause([-M.v(('p', r, c + k)) for k in range(a.maxrun + 1)])
    t0 = time.time()
    for it in range(1, a.maxit + 1):
        if not cand.solve():
            print(f"W={W} D={a.D} r={a.r}: none ({it} its, {time.time()-t0:.0f}s)", flush=True); return
        P = patch_vals(M, cand.get_model())
        assum = [M.var[('p', r, c)] if P[(r, c)] else -M.var[('p', r, c)] for r in range(C + 2) for c in range(W)]
        found = False
        for j in js:
            if chk.solve(assumptions=assum + [sel[j]]):
                found = True
                mod = set(v for v in chk.get_model() if v > 0)
                T1 = {(r, c): int(M.var[('x', r, c)] in mod) for r in range(S0, H) for c in range(W)}
                T2 = {(r, c): int(M.var[('y', r, c)] in mod) for r in range(S0, H) for c in range(W)}
                cand.add_clause(refine(M, cand, T1) + refine(M, cand, T2))
        if not found:
            print(f"W={W} D={a.D} r={a.r}: FORCED boundary ({it} its, {time.time()-t0:.0f}s)")
            for r in range(C + 2):
                print("".join("o" if P[(r, c)] else "." for c in range(W)) + ("  <- boundary" if r in M.B else ""))
            print(flush=True); return
    print("gave up", flush=True)
main()
