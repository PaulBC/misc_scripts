# How far away can letters determine the stabilizer near the left end?
# For each word (runs >= 2), F(w) = feasible stabilizer states at columns (2,3).
# Find two words sharing the longest prefix with disjoint F.
import itertools, re
from zig import colcheck
cols = list(itertools.product((0, 1), repeat=2))
def feasible_at(w, j0):
    n = len(w)
    fw = [None] * n
    S = {(p, q) for p in cols for q in cols}; fw[1] = S
    for j in range(1, n - 1):
        S = {(q, r) for (p, q) in S for r in cols if colcheck(w, {j-1: p[0], j: q[0], j+1: r[0]}, {j-1: p[1], j: q[1], j+1: r[1]}, j)}
        fw[j + 1] = S
    # backward
    B = {(p, q) for p in cols for q in cols}
    for j in range(n - 2, j0 - 1, -1):
        B = {(p, q) for p in cols for q in cols for r in cols if (q, r) in B and colcheck(w, {j-1: p[0], j: q[0], j+1: r[0]}, {j-1: p[1], j: q[1], j+1: r[1]}, j)}
    return frozenset(fw[j0] & B)   # states (col j0-1, col j0)
def words(n):
    for t in itertools.product('TB', repeat=n):
        w = ''.join(t); r = [len(m.group()) for m in re.finditer(r'T+|B+', w)]
        if all(x >= 2 for x in r[:-1]): yield w
n = 20; j0 = 3
F = {w: feasible_at(w, j0) for w in words(n)}
best = None
for k in range(n - 1, 0, -1):
    groups = {}
    for w, f in F.items(): groups.setdefault(w[:k], []).append((w, f))
    for pre, lst in groups.items():
        for (w1, f1), (w2, f2) in itertools.combinations(lst, 2):
            if not (f1 & f2): best = (k, w1, w2); break
        if best: break
    if best: break
print("longest shared prefix with incompatible stabilizer at columns 2-3:", best)
