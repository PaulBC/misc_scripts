# Run-level relations. Interface = stabilizer columns (last column of one run, first column of the next).
# R[t,L]: interface before the run -> interface after it, checking every column of the run.
import itertools
from zig import colcheck
cols = list(itertools.product((0, 1), repeat=2))
IF = [(p, q) for p in cols for q in cols]
def R(t, L):
    o = 'B' if t == 'T' else 'T'
    w = o + t * L + o            # index 0 = previous run's last column, L+1 = next run's first column
    rel = set()
    for start in IF:
        S = {start}              # (s_{j-1}, s_j) with j = 1 initially -> (s0, s1)
        for j in range(1, L + 1):
            S = {(q, r) for (p, q) in S for r in cols
                 if colcheck(w, {j-1: p[0], j: q[0], j+1: r[0]}, {j-1: p[1], j: q[1], j+1: r[1]}, j)}
        for e in S: rel.add((start, e))   # e = (s_L, s_{L+1})
    return rel
def compose(A, B):
    Bd = {}
    for x, y in B: Bd.setdefault(x, set()).add(y)
    return {(x, z) for x, y in A for z in Bd.get(y, ())}
def rect(rel):
    dom = {x for x, _ in rel}; rng = {y for _, y in rel}
    return len(rel) == len(dom) * len(rng), len(dom), len(rng), len(rel)
# trim to interfaces that can occur in long words (live in both directions)
rels = {(t, L): R(t, L) for t in 'TB' for L in range(2, 16)}
# useful interfaces: after a T-run (T->B junction) and after a B-run (B->T junction)
for t in 'TB':
    for L in range(2, 16):
        r = rels[(t, L)]
        ok, d, g, n = rect(r)
        print(f"{t}^{L:<2d}: pairs {n:4d}, inputs {d:2d}, outputs {g:2d}, reset (rectangular): {ok}")
