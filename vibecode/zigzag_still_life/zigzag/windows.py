# Enumerate the junction windows used by restricted stabilizations (blocks under T away from junctions).
import itertools, sys
from zig import colcheck
cols = list(itertools.product((0, 1), repeat=2))
R = 2
def restricted_ok(w, j, q):
    ctx = w[max(0, j - R): j + R + 1]
    return not (len(ctx) == 2 * R + 1 and set(ctx) == {'T'} and q[0] != q[1])
def blockrow_bad(s): return 'ooo' in s or '...' in s or '.o.' in s
def all_solutions(w):
    n = len(w)
    # backward feasibility of (s_{j-1}, s_j) at j
    feas = [None] * n
    S = {(p, q) for p in cols for q in cols}; feas[n - 1] = S
    for j in range(n - 2, 0, -1):
        S = {(p, q) for p in cols for q in cols for r in cols if (q, r) in feas[j + 1]
             and colcheck(w, {j-1: p[0], j: q[0], j+1: r[0]}, {j-1: p[1], j: q[1], j+1: r[1]}, j) and restricted_ok(w, j, q)}
        feas[j] = S
    out = []
    def rec(seq):
        j = len(seq) - 1
        if j == n - 1: out.append(list(seq)); return
        for r in cols:
            if j >= 1:
                p, q = seq[-2], seq[-1]
                if (q, r) not in feas[j + 1]: continue
            else:
                if not any((seq[-1], r) == x for x in feas[1]): continue
            # block-row rule inside T interior
            cand = seq + [r]
            c = ''.join('o' if x[0] else '.' for x in cand)
            bad = False
            for k in range(len(cand) - 4, len(cand) - 3):
                if k >= 0 and all(set(w[max(0, i - R): i + R + 1]) == {'T'} and len(w[max(0, i - R): i + R + 1]) == 2 * R + 1 for i in range(k, k + 4)):
                    if blockrow_bad(c[k:k + 4]): bad = True
            if not bad: rec(cand)
    for s0 in cols: rec([s0])
    return out
def pics(w, sols, lo, hi):
    wins = set()
    for s in sols:
        c = ''.join('o' if x[0] else '.' for x in s[lo:hi]); d = ''.join('o' if x[1] else '.' for x in s[lo:hi])
        wins.add((c, d))
    return sorted(wins)
for name, w, j in (("T->B", 'T' * 9 + 'B' * 9, 9), ("B->T", 'B' * 9 + 'T' * 9, 9)):
    sols = all_solutions(w)
    win = pics(w, sols, j - 3, j + 3)
    top = ''.join('o' if x == 'T' else '.' for x in w[j-3:j+3]); bot = ''.join('o' if x == 'B' else '.' for x in w[j-3:j+3])
    print(f"{name} junction: {len(sols)} solutions, {len(win)} distinct 6-column windows (junction between columns 3 and 4)")
    for c, d in win: print(f"   {top}\n   {bot}\n   {c}\n   {d}\n")
