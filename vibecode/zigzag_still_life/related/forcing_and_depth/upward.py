# Can a two-row boundary (a,b) be extended upward by k rows into a still-life patch?
# Rules checked at row a and the rows above it (top row unchecked), sides open (outer columns unchecked).
import sys, itertools
from pysat.solvers import Cadical153
from cutfree import rule_clauses
def up(a, b, k, margin=3):
    W = len(a) + 2 * margin; H = k + 2
    rows = ['.' * W] * k + ['.' * margin + a + '.' * margin, '.' * margin + b + '.' * margin]
    var = {}
    def cv(r, c):
        if c < 0 or c >= W or r < 0: return None
        if r >= H: return None
        if r >= k:  # fixed boundary
            return 'T' if rows[r][c] == 'o' else None
        if (r, c) not in var: var[(r, c)] = len(var) + 2
        return var[(r, c)]
    s = Cadical153(); s.add_clause([1])
    def cv2(r, c):
        x = cv(r, c); return 1 if x == 'T' else x
    for r in range(1, k + 1):
        for c in range(1, W - 1):
            for cl in rule_clauses(cv2, r, c, H, W): s.add_clause(cl)
    if not s.solve(): return None
    m = set(x for x in s.get_model() if x > 0)
    return ["".join('o' if (cv2(r, c) == 1 or (cv2(r, c) in m)) else '.' for c in range(W)) for r in range(H)]
cases = [l.split() for l in open(sys.argv[1]) if l.strip()]
for name, a, b in cases:
    res = []
    for k in range(1, 9):
        g = up(a.replace(',', ''), b.replace(',', ''), k)
        res.append('y' if g else 'n')
        if not g: break
    print(f"{name:10s} {a:24s} {b:24s} upward rows ok: {''.join(res)}")
