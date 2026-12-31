"""The grow.py test on a crystal facing its mirror image, with up to 4 random parts between them."""
from grow import *
from multiprocessing import Pool
W=H=300
M=[[r[::-1] for r in s] for s in S]
def strip(rng,order,gap):
    n=W//3;q=[]
    a=rng.randrange(3);b=rng.randrange(3);half=n//2
    for i in range(half-gap//2): q.append(((S if order=='S|M' else M),(a+(i if order=='S|M' else -i))%3))
    for _ in range(gap): q.append((rng.choice((S,M,Y,[[r[::-1] for r in s] for s in Y])),rng.randrange(3)))
    i=0
    while len(q)<n: q.append(((M if order=='S|M' else S),(b+(-i if order=='S|M' else i))%3));i+=1
    return {(r,c) for r in range(H) for c in range(W) if q[c//3][0][q[c//3][1]][r%3][c%3]=='o'}
def job(a):
    order,w,gap,i=a;rng=random.Random(str(a));L=strip(rng,order,gap)
    bad=sum(sum(x in L for x in nb(r,c))!=4 for r in range(130,140) for c in range(60,240))
    h=8;c0=(W-w)//2;p={(r,c) for r in range(140,148) for c in range(c0,c0+w)}
    s,room,steps,t=finish(L,p,limit=600)
    if s is None:return a,None,bad
    assert still(s) and all((x in s)==(x in L) for x in p)
    b=box(s);return a,(b[0]-h,b[1]-w,len(room-p),steps,t),bad
if __name__=='__main__':
    J=[(o,w,g,i) for w in(30,60,90) for o in('S|M','M|S') for g in(0,1,2,4) for i in range(5)]
    D={}
    with Pool(2) as P:
        for a,r,b in P.imap_unordered(job,J): D.setdefault((a[0],a[1]),[]).append((r,b))
    for k in sorted(D):
        ok=[r for r,b in D[k] if r];print(k,'finished %d/%d'%(len(ok),len(D[k])),'not exactly-4:',sum(b>0 for r,b in D[k]),'max extra rows',max(x[0] for x in ok),'extra cols',max(x[1] for x in ok),'followed',max(x[2] for x in ok),'rounds',max(x[3] for x in ok),'thickness',max(x[4] for x in ok))
