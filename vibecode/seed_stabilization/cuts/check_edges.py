"""Independent check of edge_rows: random edges, SAT for the rows needed, a separate search for the longest S-Y chain.
   python3 check_edges.py [seconds]"""
import sys
LIMIT=float(sys.argv[1]) if len(sys.argv)>1 else 60
from pysat.solvers import Cadical153
from itertools import combinations
def depth(A,B,open_sides=8,mx=30,want=False):
    w=len(A)
    for K in range(1,mx+1):
        v={};top=0
        for r in range(-1,K+1): pass
        def var(r,c):
            nonlocal top
            if (r,c) not in v: top+=1;v[(r,c)]=top
            return v[(r,c)]
        cl=[];pad=open_sides
        for c in range(w):
            for r,R in((0,A),(1,B)): cl.append([var(r,c) if R[c]=='o' else -var(r,c)])
        for c in range(-pad,w+pad):
            for r in(K+2,K+3): cl.append([-var(r,c)])
        for r in range(1,K+3):
            for c in range(-pad+1,w+pad-1):
                if r==1 and not(1<=c<w-1): continue     # row B is checked only where row A is known
                N=[var(r+i,c+j) for i in(-1,0,1) for j in(-1,0,1) if i or j];s=var(r,c)
                for t in combinations(N,4): cl.append([-s]+[-b for b in t])
                for t in combinations(N,7): cl.append([-s]+list(t))
                for t in combinations(N,3): cl.append([-b for b in t]+[b for b in N if b not in t]+[s])
        with Cadical153(bootstrap_with=cl) as S:
            if S.solve():
                if want:
                    m=set(S.get_model());print('\n'.join(''.join('o' if v.get((r,c)) in m else '.' for c in range(-pad,w+pad)) for r in range(K+3)))
                return K
    return None
import random,time
from collections import defaultdict,Counter
from patterns import S,Y
def two(p): return (p[0],p[1])
def maxchain(A,B):
    """longest S-Y chain (complete skews), either lean; separate from the C++ tracker"""
    best=0
    for a,b in((A,B),(A[::-1],B[::-1])):
        n=len(a);cnt={}
        for x in range(n-2):
            for t,P in(('S',S),('Y',Y)):
                for i in range(3):
                    if (a[x:x+3],b[x:x+3])!=two(P[i]):continue
                    v=cnt.get((x,i),0)+(t=='S');e=(i+1)%3 if t=='S' else i
                    cnt[(x+3,e)]=max(cnt.get((x+3,e),0),v);best=max(best,v)
    return best
rng=random.Random(8);P1=['..','.o','o.'];P2=['.o','o.','oo'];D=defaultdict(Counter);t=time.time();n=0
while time.time()-t<LIMIT:
    kind=[P1,P1,P2];w=rng.choice((24,36,48));g=rng.randrange(3);cols=[]
    if rng.random()<.5: cols=[rng.choice(kind[(g+i)%3]) for i in range(w)]
    else:  # seed with chain pieces so that chains are common
        while len(cols)<w:
            i=rng.randrange(3)
            for _ in range(rng.randint(1,3)):
                p=S[i];cols+=[p[0][j]+p[1][j] for j in range(3)];i=(i+1)%3
            while rng.random()<.35:
                p=Y[i];cols+=[p[0][j]+p[1][j] for j in range(3)]
            for _ in range(3*rng.randint(0,2)): cols.append(rng.choice(kind[(len(cols)+1)%3] if (len(cols)%3)!=1 else P2))
    A=''.join(c[0] for c in cols);B=''.join(c[1] for c in cols)
    s=maxchain(A,B);d=depth(A,B);n+=1;D[s][d]+=1
    assert d is not None and d<=s+5,(s,d,A,B)
print(n,'strips; longest chain -> rows needed');[print(k,dict(sorted(D[k].items()))) for k in sorted(D)]
