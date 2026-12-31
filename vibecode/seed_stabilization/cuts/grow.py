"""Finish a finite patch of an exactly-4 still life.
 room = patch. Repeat: try to finish the patch with free cells within T of the room.
 If impossible, find a small set of centres that proves it; for births in that set (3 of 4 suppressors
 in the room) let the room take in the fourth suppressor. Only the patch itself is ever fixed."""
from patterns import *
from itertools import combinations
from pysat.solvers import Glucose4
def attempt(free,on):
    v={x:i+1 for i,x in enumerate(sorted(free|on))};top=len(v)
    S=Glucose4()
    for x in on: S.add_clause([v[x]])
    sel={}
    for w in {y for x in v for y in nb(*x)}:
        N=[v[x] for x in nb(*w) if x!=w and x in v];s=v.get(w);top+=1;a=-top;sel[top]=w;n=len(N)
        if s:
            for t in combinations(N,4): S.add_clause([a,-s]+[-b for b in t])
            if n: 
                for t in combinations(N,n-1): S.add_clause([a,-s]+list(t))
            else: S.add_clause([a,-s])
        for t in combinations(N,3): S.add_clause([a]+[-b for b in t]+[b for b in N if b not in t]+([s] if s else []))
    A=list(sel)
    if S.solve(assumptions=A):
        m=set(S.get_model());return {x for x,i in v.items() if i in m},None
    core=S.get_core()
    while True:
        S.solve(assumptions=core);c2=S.get_core()
        if len(c2)>=len(core):break
        core=c2
    for q in list(core):          # shrink
        t=[z for z in core if z!=q]
        if q in core and not S.solve(assumptions=t): core=S.get_core()
    return None,{sel[q] for q in core}
def finish(L,p,T=3,limit=400):
    room=p&L;on=p&L;steps=0;t=T
    while steps<limit:
        s,core=attempt(ring(room,t)-p,on)
        if s is not None: return s,room,steps,t
        def fourth(ws):
            o=set()
            for w in ws:
                m=[x for x in nb(*w) if x in L];miss=[x for x in m if x not in room]
                if len(m)==4 and len(miss)==1: o.add(miss[0])
            return o
        add=fourth(core)
        if not add:
            add=fourth(ring(core,2))
        if not add: t+=1
        room=room|add;steps+=1
    return None,room,steps,t
from multiprocessing import Pool
from collections import defaultdict
W=H=240
def job(a):
    st,w,h,i=a;rng=random.Random(f'{a}')
    if isinstance(st,int): L=recipe(st,W,H,rng,rng.random()<.5)
    else: L=oneway(seq(rng,st,W),W,H)
    c0=(W-w)//2+rng.randrange(-3,4);r0=(H-h)//2
    p={(r,c) for r in range(r0,r0+h) for c in range(c0,c0+w)}
    s,room,steps,t=finish(L,p)
    if s is None: return a,None
    assert still(s) and all((x in s)==(x in L) for x in p)
    b=box(s);return a,(b[0]-h,b[1]-w,len(room)-len(p&L),steps,t)
if __name__=='__main__':
    J=[]
    for st in('skew','S-Y','two crystals','crystal pieces','any S and Y'):
        for w,h in((12,8),(30,8),(60,8)): J+=[(st,w,h,i) for i in range(4 if st in('skew','two crystals') else 10)]
    for n in range(1,8):
        for w,h in((12,12),(30,12),(50,50)): J+=[(n,w,h,i) for i in range(8 if w<50 else 4)]
    D=defaultdict(list)
    with Pool(2) as P:
        for a,r in P.imap_unordered(job,J,chunksize=1): D[a[:3]].append(r)
    for k in dict.fromkeys(j[:3] for j in J):
        v=D[k];ok=[x for x in v if x]
        print(k,'finished %d/%d'%(len(ok),len(v)),'extra rows max',max(x[0] for x in ok) if ok else'-','extra cols max',max(x[1] for x in ok) if ok else '-','suppressors followed max',max(x[2] for x in ok) if ok else '-','rounds max',max(x[3] for x in ok) if ok else '-','thickness',max(x[4] for x in ok) if ok else '-')
