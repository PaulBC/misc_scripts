"""Plain stripes: every straight cut along a stripe causes births, so the walk cuts the next stripe into dashes.  Build loop.cpp first."""
from loops import *
L={(r,c) for r in range(0,240,2) for c in range(240)}
def draw(s):
    r0,c0=min(r for r,c in s),min(c for r,c in s);b=box(s)
    return '\n'.join(''.join('O' if (r,c) in s else '.' for c in range(c0,c0+b[1])) for r in range(r0,r0+b[0]))
for h,w in((9,10),(9,20)):
    p={(r,c) for r in range(100,100+h) for c in range(100,100+w)}
    reg,info=cut(L,p,14)
    if reg: print('walk',(h,w),info,'births %d weak %d'%judge(L,p,reg));print(draw(reg&L))
    else: print('walk none',info)
    for T in range(1,6):
        s,_=attempt({(r,c) for r in range(100-T,100+h+T) for c in range(100-T,100+w+T)}-p,p&L)
        if s: print('finished directly, border',T,still(s));print(draw(s));break
