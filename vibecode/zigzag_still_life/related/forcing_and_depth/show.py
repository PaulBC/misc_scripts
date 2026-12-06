import sys
from itertools import product
def allowed(alive,n8): return (n8 in (2,3)) if alive else (n8!=3)
def words(k,n):
    R=k+2; out=[]
    def rec(cols):
        if len(cols)==n: out.append(cols); return
        a,b=cols[-2],cols[-1]
        for a3,b3 in product((0,1),repeat=2):
            c=[a3,b3]; ok=True
            for i in range(1,k+1):
                kn=a[i-1]+b[i-1]+c[i-1]+a[i]+c[i]+a[i+1]+b[i+1]
                ch=[v for v in (0,1) if allowed(b[i],kn+v)]
                if len(ch)!=1: ok=False;break
                c.append(ch[0])
            if ok: rec(cols+[tuple(c)])
    for c0 in product((0,1),repeat=R):
        for c1 in product((0,1),repeat=R): rec([c0,c1])
    return out
k,n=int(sys.argv[1]),int(sys.argv[2])
for w in words(k,n):
    print("\n".join("".join('o' if c[r] else '.' for c in w) for r in range(k+2)));print()
