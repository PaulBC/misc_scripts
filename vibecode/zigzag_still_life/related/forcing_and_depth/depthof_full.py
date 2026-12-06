import sys
from pysat.solvers import Cadical153
from hard2 import G, build
rows = sys.argv[1].split(','); W = len(rows[0]); C = len(rows) - 2
for D in range(1, 12):
    g = G(W, C, 5); H = C + 2 + D; s = Cadical153(); build(g, s, 't', H, True, full=True)
    assum = [(g.v(('p', r, c + 5)) if rows[r][c] == 'o' else -g.v(('p', r, c + 5))) for r in range(C + 2) for c in range(W)]
    if s.solve(assumptions=assum):
        m = set(x for x in s.get_model() if x > 0)
        print("min depth", D)
        for r in range(H):
            print("".join(('O' if rows[r][c-5]=='o' else ',') if g.ispatch(r, c) else ('o' if g.var.get(('t', r, c)) in m else '.') for c in range(g.WW)))
        break
else: print("none up to 11")
