# Phase relation across a T-run between long B-runs (and across a B-run between long T-runs).
# Phase of a B-run = column mod 3 of its first-row singles (measured in the run's middle).
import itertools
from zig import colcheck
cols = list(itertools.product((0, 1), repeat=2))
def all_solutions_phases(w, probes):
    """set of tuples (c-row pattern mod 3 at each probe column window) over all stabilizations."""
    n = len(w)
    # forward DP keeping, per state, the set of partial phase-tuples
    S = {(p, q): {()} for p in cols for q in cols}
    for j in range(1, n - 1):
        nxt = {}
        for (p, q), tags in S.items():
            for r in cols:
                if colcheck(w, {j-1: p[0], j: q[0], j+1: r[0]}, {j-1: p[1], j: q[1], j+1: r[1]}, j):
                    t2 = tags
                    if j + 1 in probes and r[0]:
                        t2 = {t + ((j + 1) % 3,) if len(t) == probes.index(j + 1) else t for t in tags}
                    nxt.setdefault((q, r), set()).update(t2)
        S = nxt
    out = set()
    for tags in S.values(): out |= {t for t in tags if len(t) == len(probes)}
    return out
def rel(a, k, b, mid='T', side='B'):
    w = side * a + mid * k + side * b
    # probe: first single found in a 3-column window near the middle of each side run
    pa = [a // 2 + i for i in range(3)]; pb = [a + k + b // 2 + i for i in range(3)]
    res = set()
    for x in pa:
        for y in pb:
            for t in all_solutions_phases(w, [x, y]): res.add(((t[0] - 0) % 3, (t[1] - (a + k)) % 3))
    return sorted(res)
print("B^15 T^k B^15: allowed (phase of left B-run, phase of right B-run measured from its start)")
for k in range(2, 9): print(" k =", k, rel(15, k, 15))
