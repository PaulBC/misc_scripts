# Absolute-phase relations. Phase of a B run = column mod 3 of the first-row singles under it.
import itertools, sys
from zig import colcheck
cols = list(itertools.product((0, 1), repeat=2))
def phase_pairs(w, runA, runB):
    """set of (phaseA, phaseB) over all stabilizations; runA/runB = (start, end) inclusive of B runs."""
    n = len(w)
    # forward DP over states with tags (phaseA, phaseB) where phase tag is frozenset of residues seen
    def tag_update(tag, j, val):
        a, b = tag
        if val:
            if runA[0] <= j <= runA[1]: a = a | {j % 3}
            if runB[0] <= j <= runB[1]: b = b | {j % 3}
        return (a, b)
    E = frozenset()
    S = {}
    for p in cols:
        for q in cols:
            t = tag_update(tag_update((E, E), 0, p[0]), 1, q[0])
            S.setdefault((p, q), set()).add((frozenset(t[0]), frozenset(t[1])))
    for j in range(1, n - 1):
        nx = {}
        for (p, q), tags in S.items():
            for r in cols:
                if colcheck(w, {j-1: p[0], j: q[0], j+1: r[0]}, {j-1: p[1], j: q[1], j+1: r[1]}, j):
                    for t in tags:
                        a, b = tag_update(t, j + 1, r[0])
                        nx.setdefault((q, r), set()).add((frozenset(a), frozenset(b)))
        S = nx
    out = set()
    for tags in S.values(): out |= tags
    return out
def fmt(s): return ''.join(str(x) for x in sorted(s)) or '-'
def rel(a, k, b, pad=6):
    w = 'T' * pad + 'B' * a + 'T' * k + 'B' * b + 'T' * pad
    A = (pad, pad + a - 1); B = (pad + a + k, pad + a + k + b - 1)
    # report phases relative to the start of each B run
    pp = phase_pairs(w, A, B)
    return sorted({(fmt({(x - A[0]) % 3 for x in pa}), fmt({(x - B[0]) % 3 for x in pb})) for pa, pb in pp})
if __name__ == "__main__":
    for k in (2, 3, 4):
        for a, b in ((3, 3), (6, 6), (9, 9), (2, 6), (6, 2), (4, 7)):
            print(f"B^{a} T^{k} B^{b}:", rel(a, k, b))
        print()
