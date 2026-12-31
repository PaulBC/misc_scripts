"""Exactly-4 still lifes: the seven recipes, S-Y strips, and small helpers. Cells are (row, column)."""
import random
S=[["...",".oo","oo."],["oo.","...",".oo"],[".oo","oo.","..."]]
Y=[["..o",".o.","oo."],["oo.","..o",".o."],[".o.","oo.","..o"]]
def oneway(parts,W,H):
    def f(r,c):
        k,i=parts[(c//3)%len(parts)]
        return (S if k=='S' else Y)[i][r%3][c%3]=='o'
    return {(r,c) for r in range(H) for c in range(W) if f(r,c)}
G=[ # row groups, col groups
 ({'ab':1,'de':1,'ghi':1},{'cf':1}),({'ab':1,'ghi':2},{'cf':1}),({'ab':1,'gi':1},{'cf':1,'eh':1}),
 ({'ab':1,'de':1},{'cfi':2}),({'abc':1,'def':1,'ghi':2},{}),({'ab':1,'de':1,'gh':1},{'cfi':1}),({'abc':2,'def':2},{})]
def recipe(n,W,H,rng,turn=False):
    rg,cg=G[n-1];L=set();P=lambda x:divmod('abcdefghi'.index(x),3)
    a,b=(W,H) if not turn else (H,W)
    for r in range(b):
        for g,k in rg.items():
            if P(g[0])[0]==r%3:
                for x in rng.sample(g,k): L|={(r,c) for c in range(P(x)[1],a,3)}
    for c in range(a):
        for g,k in cg.items():
            if P(g[0])[1]==c%3:
                for x in rng.sample(g,k): L|={(r,c) for r in range(P(x)[0],b,3)}
    return {(c,r) for r,c in L} if turn else L
def nb(r,c): return [(r+i,c+j) for i in(-1,0,1) for j in(-1,0,1)]
def close(L,W,H,patch):
    K=set(patch)&L; order=list(K); q=list(K); 
    while q:
        r,c=q.pop(0)
        for w in nb(r,c):
            m=[x for x in nb(*w) if x in L]
            miss=[x for x in m if x not in K]
            if len(m)==4 and len(miss)==1:
                x=miss[0]
                if w in K: continue
                K.add(x);q.append(x)
                if not(2<=x[0]<H-2 and 2<=x[1]<W-2): return K,True
    return K,False
def box(K): 
    R=[r for r,c in K];C=[c for r,c in K];return max(R)-min(R)+1,max(C)-min(C)+1
def weak(L,K): return [(r,c) for r,c in K if sum(x in K for x in nb(r,c))<3]
def ring(K,k): return {(r+i,c+j) for r,c in K for i in range(-k,k+1) for j in range(-k,k+1)}
def still(S):
    P={x for k in S for x in nb(*k)}
    return all(((sum(y in S for y in nb(*x))-(x in S))in((2,3) if x in S else (3,)))==(x in S) for x in P)
def seq(rng,style,W):
    q=[];j=0;d=1;n=W//3+1
    while len(q)<n:
        if style=='skew': q.append(('S',j));j=(j+1)%3
        elif style=='S-Y':
            while rng.random()<.4:q.append(('Y',j))
            q.append(('S',j));j=(j+1)%3
        elif style=='two crystals':   # S0 S1 S2 .. then turned at column middle
            q.append(('S',j));j=(j+(1 if len(q)<n//2 else -1))%3
        elif style=='crystal pieces':  # runs of random length and direction, broken by random parts
            for _ in range(rng.randint(2,8)): q.append(('S',j));j=(j+d)%3
            d=rng.choice((1,-1))
            for _ in range(rng.randint(0,2)): q.append((rng.choice('SY'),rng.randrange(3)))
            j=rng.randrange(3)
        else: q.append((rng.choice('SY'),rng.randrange(3)))
    return q[:n]
