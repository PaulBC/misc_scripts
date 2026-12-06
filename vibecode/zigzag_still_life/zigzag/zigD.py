# Depth-D stabilization below a zigzag word (rows s1..sD, then dead), open ends.
import itertools, sys
def ok(alive, n): return n in (2, 3) if alive else n != 3
def check(w, cols3, j, D):
    """cols3: three stabilizer columns (tuples of D bits) at j-1, j, j+1."""
    L, M, R = cols3
    cs = L[0] + M[0] + R[0]
    if w[j] == 'T' and cs < 1: return False
    if w[j] == 'B' and cs > 1: return False
    for i in range(D):
        n = L[i] + R[i]
        n += (sum(x == 'B' for x in w[j-1:j+2]) if i == 0 else L[i-1] + M[i-1] + R[i-1])
        if i + 1 < D: n += L[i+1] + M[i+1] + R[i+1]
        if not ok(M[i], n): return False
    return L[D-1] + M[D-1] + R[D-1] != 3
def cols(D): return list(itertools.product((0, 1), repeat=D))
def stab(w, D):
    C = cols(D)
    S = {(p, q) for p in C for q in C}
    for j in range(1, len(w) - 1):
        S = {(q, r) for (p, q) in S for r in C if check(w, (p, q, r), j, D)}
        if not S: return False
    return True
def consistent(w, N):
    """N rows below exist with last row unchecked (no requirement to die)."""
    C = cols(N)
    def chk(w, c3, j):
        L, M, R = c3
        cs = L[0] + M[0] + R[0]
        if w[j] == 'T' and cs < 1: return False
        if w[j] == 'B' and cs > 1: return False
        for i in range(N - 1):
            n = L[i] + R[i] + (sum(x == 'B' for x in w[j-1:j+2]) if i == 0 else L[i-1] + M[i-1] + R[i-1]) + L[i+1] + M[i+1] + R[i+1]
            if not ok(M[i], n): return False
        return True
    S = {(p, q) for p in C for q in C}
    for j in range(1, len(w) - 1):
        S = {(q, r) for (p, q) in S for r in C if chk(w, (p, q, r), j)}
        if not S: return False
    return True
if __name__ == "__main__":
    for w in sys.argv[1:]:
        print(w, "depth:", next((D for D in range(1, 6) if stab(w, D)), ">5"))
