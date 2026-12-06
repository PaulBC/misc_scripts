# Show a greedy dead end: fix the phase of the singles under a long B run and see where it dies.
import itertools
from zig import colcheck
from zigsolve import picture
cols = list(itertools.product((0, 1), repeat=2))
def solve_fixed(w, fixed):
    """column DP with some c-row cells fixed: fixed = {col: value}. Returns a solution or the column where all states die."""
    n = len(w)
    layers = [{(p, q): None for p in cols for q in cols if all(fixed.get(i, v[0]) == v[0] for i, v in ((0, p), (1, q)))}]
    for j in range(1, n - 1):
        nxt = {}
        for (p, q) in layers[-1]:
            for r in cols:
                if j + 1 in fixed and r[0] != fixed[j + 1]: continue
                if colcheck(w, {j-1: p[0], j: q[0], j+1: r[0]}, {j-1: p[1], j: q[1], j+1: r[1]}, j):
                    nxt.setdefault((q, r), (p, q))
        layers.append(nxt)
        if not nxt: return ('dies at column', j)
    st = next(iter(layers[-1])); seq = [st[1], st[0]]
    for L in range(len(layers) - 1, 0, -1):
        st = layers[L][st]; seq.append(st[0])
    return seq[::-1]
w = 'T' * 8 + 'B' * 13 + 'TTT' + 'B' * 8
for ph in range(3):
    fixed = {j: (1 if (j - 9) % 3 == ph else 0) for j in range(9, 12)}
    r = solve_fixed(w, fixed)
    print(f"phase {ph} at the start of the B run:", r if isinstance(r, tuple) else "OK")
    if not isinstance(r, tuple): print(picture(w, r)); print()
