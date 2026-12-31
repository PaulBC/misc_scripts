"""Which cells must a clean cut keep together? Every dead window splits evenly, and every live cell keeps 2 of its 3 neighbours."""
from patterns import *
from itertools import combinations
from pysat.solvers import Cadical153
def grains(T,N,live=True):
    ix={x:i+1 for i,x in enumerate(sorted(T))};S=Cadical153()
    for r in range(1,N-1):
        for c in range(1,N-1):
            w=(r,c);n=[ix[y] for y in nb(*w) if y in ix and y!=w]
            if w not in ix:
                assert len(n)==4
                for b in range(16):
                    if bin(b).count('1')%2: S.add_clause([(-1 if b>>i&1 else 1)*n[i] for i in range(4)])
            elif live:
                s=ix[w]
                for a,b in combinations(n,2): S.add_clause([-s,a,b]);S.add_clause([s,-a,-b])
    S.add_clause([len(ix),-len(ix)])
    for u in ix.values(): S.add_clause([u,-u])
    cl=[list(ix.values())]
    def split(m):
        new=[]
        for D in cl:
            x=[u for u in D if u in m];y=[u for u in D if u not in m];new+=[q for q in(x,y) if q]
        return new
    i=0
    while i<len(cl):
        C=cl[i];j=1;hit=False
        for a in C[1:]:
            if S.solve(assumptions=[C[0],-a]): cl=split(set(S.get_model()));hit=True;break
        if not hit:i+=1
    inv={k:x for x,k in ix.items()};return [[inv[u] for u in C] for C in cl]
def draw(T,cl,lo,hi):
    s='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789';m={};k=0
    for C in cl:
        I=[x for x in C if lo<=x[0]<hi and lo<=x[1]<hi]
        if I:
            for x in I:m[x]=s[k%62]
            k+=1
    return k,'\n'.join(''.join(m.get((r,c),'.') for c in range(lo,hi)) for r in range(lo,hi))
if __name__=='__main__':
    N=54;lo,hi=16,38;rng=random.Random(4)
    def sy(p,back=False):
        q=[];j=0
        while len(q)<N//3:
            while rng.random()<p:q.append(('Y',j))
            q.append(('S',j));j=(j+(rng.choice((1,-1)) if back else 1))%3
        return oneway(q,N,N)
    for nm,T in(('skew',sy(0)),('S-Y',sy(.4)),('S up and down',sy(0,True))):
        g=grains(T,N);k,p=draw(T,g,lo,hi);kb,pb=draw(T,grains(T,N,False),lo,hi);print(nm,'pieces: births only',kb,'| with support',k);
        if nm!='skew': print(pb if kb>1 else '')
    for n in range(1,8):
        res=[];resb=[];ex=None
        for _ in range(10):
            T=recipe(n,N,N,rng);g=grains(T,N);k,p=draw(T,g,lo,hi);res.append(k)
            resb.append(draw(T,grains(T,N,False),lo,hi)[0])
            if ex is None or k>ex[0]:ex=(k,p)
        print('recipe',n,'pieces in the middle: births only',resb,'| births and support',res)
        if n!=7: print(ex[1])
