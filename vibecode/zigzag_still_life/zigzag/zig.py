# Zigzag boundaries: word w over {T,B}; column j has exactly one live cell, in the top row (T)
# or the bottom row (B). Stabilize BELOW with rows c,d (then dead rows e,f).
# Rules checked: bottom boundary row b, rows c, d, e. Top row a belongs to the other side.
# Fact: every b cell sees exactly 2 (live) or 3 (dead) boundary neighbours, so
#   T column: c-row sum over j-1..j+1 >= 1 ; B column: that sum <= 1.
import itertools, sys
def ok(alive, n): return n in (2, 3) if alive else n != 3

def colcheck(w, c, d, j):
    """check rules for b,c,d,e at column j (needs j-1..j+1 present)."""
    cs = c[j-1] + c[j] + c[j+1]
    if w[j] == 'T':
        if cs < 1: return False
    else:
        if cs > 1: return False
    nb = sum(w[k] == 'B' for k in (j-1, j, j+1))
    if not ok(c[j], nb + c[j-1] + c[j+1] + d[j-1] + d[j] + d[j+1]): return False
    if not ok(d[j], cs + d[j-1] + d[j+1]): return False
    if d[j-1] + d[j] + d[j+1] == 3: return False
    return True

def stabilizable(w, periodic=False, D=2):
    """DP over columns. periodic: w wraps. Open ends: first/last column unchecked."""
    n = len(w)
    cols = list(itertools.product((0, 1), repeat=2)) if D == 2 else [(x, 0) for x in (0, 1)]
    if periodic:
        W = w + w[:2]
        for s0 in cols:
            for s1 in cols:
                states = {(s0, s1)}
                for j in range(1, n + 1):
                    nxt = set()
                    for (p, q) in states:
                        for r in cols:
                            c = {j-1: p[0], j: q[0], j+1: r[0]}; d = {j-1: p[1], j: q[1], j+1: r[1]}
                            if j + 1 == n + 1 and r != s1: continue
                            if j + 1 == n and False: pass
                            if colcheck(W, c, d, j): nxt.add((q, r))
                    states = nxt
                    if j == n - 1:  # next chosen column is index n == s0
                        states = {(q, r) for (q, r) in states if r == s0} if False else states
                # enforce wrap: column n == column 0, n+1 == column 1
                if any(True for (q, r) in states): 
                    pass
        # simpler periodic: brute force via cycle in state graph
        return periodic_ok(w, cols)
    states = {(p, q) for p in cols for q in cols}
    for j in range(1, n - 1):
        nxt = set()
        for (p, q) in states:
            for r in cols:
                c = {j-1: p[0], j: q[0], j+1: r[0]}; d = {j-1: p[1], j: q[1], j+1: r[1]}
                if colcheck(w, c, d, j): nxt.add((q, r))
        states = nxt
        if not states: return False
    return True

def periodic_ok(w, cols):
    n = len(w)
    W = w * 3
    for s0 in cols:
        for s1 in cols:
            states = {(s0, s1)}
            for j in range(1, n + 1):
                nxt = set()
                for (p, q) in states:
                    for r in cols:
                        c = {j-1: p[0], j: q[0], j+1: r[0]}; d = {j-1: p[1], j: q[1], j+1: r[1]}
                        if colcheck(W, c, d, j): nxt.add((q, r))
                states = nxt
            if (s0, s1) in states: return True
    return False
