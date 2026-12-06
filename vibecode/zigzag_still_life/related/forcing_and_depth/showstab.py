import sys
from cutfree import Model, build_base
from pysat.solvers import Cadical153
rows=sys.argv[1].split(',')
W=len(rows[0]); C=2
for D in range(1,6):
    M=Model(W,D,C,3); s=Cadical153(); build_base(M,s,'t')
    assum=[(M.v(('p',r,c)) if rows[r][c]=='o' else -M.v(('p',r,c))) for r in range(4) for c in range(W)]
    if s.solve(assumptions=assum):
        mod=set(x for x in s.get_model() if x>0)
        print("depth",D)
        for r in range(M.H):
            print("".join(('o' if rows[r][c]=='o' else '.') if r<4 else ('o' if M.var[('t',r,c)] in mod else '.') for c in range(W)))
        break
