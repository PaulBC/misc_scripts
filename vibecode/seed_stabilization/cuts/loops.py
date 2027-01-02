"""Find a cut around a patch by walking through the surrounding still life, then finish it with a thin border.
   Build loop.cpp first. Prints cost, births, weak cells, region size, border needed."""
import subprocess,time
from grow import *
def cut(L,p,m,wb=20,ww=2,seconds=40):
    R=[r for r,c in p];C=[c for r,c in p];r0,c0=min(R)-m,min(C)-m;H=max(R)+m+1-r0;W=max(C)+m+1-c0
    s=f"{H} {W} {m} {m} {max(R)-min(R)+1} {max(C)-min(C)+1} {wb} {ww}\n"+'\n'.join(''.join('1' if (r+r0,c+c0) in L else '0' for c in range(W)) for r in range(H))
    o=subprocess.run(['./loop',str(seconds)],input=s,capture_output=True,text=True);l=o.stdout.split('\n')
    if not l[-3:][0].startswith('cost') and 'cost' not in o.stdout: return None,o.stdout+o.stderr
    i=[k for k,x in enumerate(l) if x.startswith('cost')][0];v=list(map(int,l[i+1].split()));P=list(zip(v[::2],v[1::2]))
    # inside by crossing parity
    ve={(x,min(y,b)) for (x,y),(a,b) in zip(P,P[1:]) if x==a}
    reg=set()
    for r in range(H):
        ins=False
        for c in range(W):
            if (c,r) in ve: ins=not ins
            if ins: reg.add((r+r0,c+c0))
    return reg,(float(l[i][5:]),l[0] if 'timeout' in l[0] else '',o.stderr.strip())
def judge(L,p,reg):
    assert p<=reg;K=reg&L;P={y for x in K for y in nb(*x)}
    b=sum(1 for w in P if w not in K and sum(x in K for x in nb(*w))==3);wk=sum(1 for w in K if sum(x in K for x in nb(*w))<3)
    return b,wk
def ordinary(seed,n=64):
    """a random patch of ordinary still life: SAT with random starting guesses"""
    rng=random.Random(seed);v=lambda r,c:r*n+c+1
    S=Glucose4()
    for r in range(1,n-1):
        for c in range(1,n-1):
            N=[v(a,b) for a,b in nb(r,c) if (a,b)!=(r,c)];s=v(r,c)
            for t in combinations(N,4):S.add_clause([-s]+[-b for b in t])
            for t in combinations(N,7):S.add_clause([-s]+list(t))
            for t in combinations(N,3):S.add_clause([-b for b in t]+[b for b in N if b not in t]+[s])
    S.set_phases([x if rng.random()<.6 else -x for x in range(1,n*n+1)])
    S.solve();return {((x-1)//n,(x-1)%n) for x in S.get_model() if 0<x<=n*n}
def job(a):
    st,w,h,i=a;rng=random.Random(str(a));t=time.time()
    if st=='ordinary': L=ordinary(i);r0=c0=(64-w)//2;m=20
    else:
        L=recipe(st,W,H,rng,rng.random()<.5) if isinstance(st,int) else oneway(seq(rng,st,W),W,H);r0=c0=100+rng.randrange(9);m=16
    p={(r,c) for r in range(r0,r0+h) for c in range(c0,c0+w)}
    reg,info=cut(L,p,m)
    if reg is None:return a,None
    b,k=judge(L,p,reg);T=None
    for T_ in(1,2,3,4):
        s,_=attempt(ring(reg&L,T_)-p,p&L)
        if s: T=T_;assert still(s) and all((x in s)==(x in L) for x in p);break
    return a,(info[0],b,k,box(reg),T,info[2],info[1],round(time.time()-t),round(len(L&p)/len(p),2))
if __name__=='__main__':
    import sys;N=int(sys.argv[1]) if len(sys.argv)>1 else 1
    J=[(s,10,10,i) for i in range(N) for s in('ordinary','skew','S-Y',1,2,3,4,5,6,7)]+[('ordinary',10,10,i) for i in range(N,2*N)]
    with Pool(2) as P:
        for r in P.imap_unordered(job,J): print(r,flush=True)
