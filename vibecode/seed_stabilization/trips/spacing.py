"""How close together can the walls be?  For each seed: the rows it needs, the widest gap between 4-walls that can't be avoided with that many rows, and with 12 rows.

  python3 spacing.py SEEDS             one seed per line, digits A + 2 B; anything after the first word is ignored.  hard.txt works.
  python3 spacing.py SEED ROWS OUT     draws one seed with the closest walls possible in ROWS rows, as LifeHistory

A gap of n means that one wall starts at most n columns after the last.  Needs python-sat."""
import os
import itertools,re,sys,time
from pysat.solvers import Cadical153
from pysat.card import CardEnc,EncType
AR=[(p,sum(p)) for p in itertools.product((0,1),repeat=8)]
def life(v,rows,cols):
    cl=[]
    for r in rows:
        for c in cols:
            N=[v.get((r+i,c+j)) for i in(-1,0,1) for j in(-1,0,1) if i or j]
            if any(x is None for x in N): continue
            for p,l in AR:
                if l!=2: cl.append([-a if o else a for a,o in zip(N,p)]+[v[r,c] if l==3 else -v[r,c]])
    return cl
def solve(cl,top,cost,cap):
    cl=list(cl)
    if cap is not None: cl+=CardEnc.atmost(cost,cap,top_id=top,encoding=EncType.totalizer).clauses
    with Cadical153(bootstrap_with=cl) as s: return set(s.get_model()) if s.solve() else None
def shrink(cl,top,cost,secs):
    m=solve(cl,top,cost,None)
    if not m: return None
    t=time.time();lo=0;hi=sum(x in m for x in cost)
    while lo<hi and time.time()-t<secs:
        k=max(lo,min(hi-1,int(hi*.9) if hi-lo>12 else hi-1));n=solve(cl,top,cost,k)
        if n: m=n;hi=sum(x in m for x in cost)
        else: lo=k+1
    return m
def below(S,D,PAD=6):
    """variables for rows A,B and D rows below; w[c]: columns c,c+1 are a home (nothing below row 4)"""
    n=len(S);v={(r,c):i+1 for i,(r,c) in enumerate(itertools.product(range(0,D+4),range(-PAD-2,n+PAD+2)))};t=len(v);cl=[]
    for (r,c),k in v.items():
        d=int(S[c]) if 0<=c<n else 0
        if r<2: cl.append([k if d>>r&1 else -k])
        elif r>D+1 or c<-PAD or c>=n+PAD: cl.append([-k])
    cl+=life(v,range(1,D+4),range(-PAD-1,n+PAD+1));w={}
    for c in range(-PAD-1,n+PAD+1):
        t+=1;w[c]=t
        for r in range(6,D+2): cl+=[[-t,-v[r,c]],[-t,-v[r,c+1]]]
    return v,cl,w,t
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'hard_seeds'))
from forcing import crystal_run
from multiprocessing import Pool
D=12;PAD=6
def cr(S):
    S='0'*4+S+'0'*45
    return max(crystal_run(S[i:i+45]) for i in range(0,len(S)-44,8))
def job(S):
    n=len(S);v,cl,w,t=below(S,D);cs=sorted(w);sl={}
    for L in range(3,46):
        t+=1;sl[L]=t
        cl+=[[-t]+[w[c] for c in range(a,a+L)] for a in cs[:max(0,len(cs)-L+1)]]
    dp={}
    for R in range(4,D+1):
        t+=1;dp[R]=t;cl+=[[-t,-v[R+2,c]] for c in range(-PAD,n+PAD)]
        if R<D: cl.append([-dp[R],-v[R+2,-PAD]]) 
    for R in range(5,D+1): cl.append([-dp[R-1],dp[R]])
    with Cadical153(bootstrap_with=cl) as s:
        need=next((R for R in range(6,D+1) if s.solve(assumptions=[dp[k] for k in range(R,D+1)])),None)
        if need is None: return S,None,None,None,cr(S)
        def low(R):
            a,b=3,45;e=[dp[k] for k in range(R,D+1)]
            if not s.solve(assumptions=e+[sl[45]]): return 99
            while a<b:
                m=(a+b)//2
                if s.solve(assumptions=e+[sl[m]]): b=m
                else: a=m+1
            return a
        return S,need,low(need),low(D),cr(S)
def still(s):
    P={(r+i,c+j) for r,c in s for i in(-1,0,1) for j in(-1,0,1)}
    for r,c in P:
        k=sum((r+i,c+j) in s for i in(-1,0,1) for j in(-1,0,1) if i or j)
        if (k==3 or (k==2 and (r,c) in s))!=((r,c) in s): return False
    return True
def above(S,U=8,PAD=4,secs=60):
    n=len(S)
    for u in range(0,U):
        v={(r,c):i+1 for i,(r,c) in enumerate(itertools.product(range(-u-3,2),range(-PAD-2,n+PAD+2)))};cl=[]
        for (r,c),k in v.items():
            d=int(S[c]) if 0<=c<n else 0
            if r>=0: cl.append([k if d>>r&1 else -k])
            elif r<-u or c<-PAD or c>=n+PAD: cl.append([-k])
        cl+=life(v,range(-u-2,1),range(-PAD-1,n+PAD+1))
        m=shrink(cl,len(v),[k for (r,c),k in v.items() if r<0],secs)
        if m: return {x for x,k in v.items() if k in m and x[0]<0}
def run(S,D,L,name,note,secs=110):
    v,cl,w,t=below(S,D);cs=sorted(w);cl=cl+[[w[c] for c in range(a,a+L)] for a in cs[:max(0,len(cs)-L+1)]]
    deep=[k for (r,c),k in v.items() if r>=6 and r<D+2];alls=[k for (r,c),k in v.items() if 2<=r<D+2]
    m=shrink(cl,t,deep,secs);nd=sum(x in m for x in deep)
    c2=CardEnc.atmost(deep,nd,top_id=t,encoding=EncType.totalizer);t2=max(t,c2.nv)
    m=shrink(cl+c2.clauses,t2,alls,secs)
    a={x for x,k in v.items() if k in m}|above(S)
    assert still(a);n=len(S)
    home=[c for c in cs if all((r,c+j) not in a for r in range(6,D+4) for j in(0,1))]
    stretches=[];prev=home[0]
    for c in home[1:]:
        if c>prev+1: stretches.append((prev,c))
        prev=c
    print('stretches deeper than 4 rows:');mark=set()
    for p,q in stretches:
        dp=max(r for r,c in a if p<=c<=q+1 and r>1)-1;print('  from column',p+1,'to',q+1,'moves',q-p,'depth',dp,'crystal in it',crystal_run((S[max(0,p):q+2]+'0'*45)[:45]) if q+2>0 else 0);mark|={p,q}
    g={x:'A' for x in a}
    for c in range(n):
        for r in(0,1): g[r,c]='C' if int(S[c])>>r&1 else 'D'
    for h in mark:
        for c in(h,h+1):
            for r in range(2,D+2): g[r,c]='E' if (r,c) in a else 'B'
    r0=min(r for r,c in g);c0=min(c for r,c in g);r1=max(r for r,c in g);c1=max(c for r,c in g);o=[]
    for r in range(r0,r1+1):
        s=''.join(g.get((r,c),'.') for c in range(c0,c1+1)).rstrip('.');print(s)
        o.append(''.join((str(len(k.group(0))) if len(k.group(0))>1 else '')+k.group(1) for k in re.finditer(r'(.)\1*',s)))
    b='$'.join(o)+'!';ls=['']
    for q in re.findall(r'\d*[.A-F$!]',b):
        if len(ls[-1])+len(q)>70: ls.append('')
        ls[-1]+=q
    open(name,'w').write('\n'.join(['#C Made by Claude']+['#C '+x for x in note]+[f'x = {c1-c0+1}, y = {r1-r0+1}, rule = LifeHistory']+ls)+'\n')

if __name__=='__main__':
    if len(sys.argv)>3:
        q,R=sys.argv[1],int(sys.argv[2]);v,cl,w,t=below(q,R);cs=sorted(w)
        L=next(x for x in range(3,60) if solve(cl+[[w[c] for c in range(a,a+x)] for a in cs[:len(cs)-x+1]],t,[],None));print('widest gap',L)
        run(q,R,L,sys.argv[3],['A seed finished with its walls as close together as possible.','Red and white: the seed. Yellow and blue: walls on both sides of each deep stretch.'],60)
    else:
        A=[l.split()[0].strip('0') for l in open(sys.argv[1]) if l.strip()]
        print('seed, rows needed, widest gap with that many rows, with 12 rows, longest piece of crystal')
        with Pool() as p:
            for r in p.imap(job,A): print(*r,flush=True)
