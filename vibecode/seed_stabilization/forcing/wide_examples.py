"""A real seed for each of the 180 strips that repeat every 3 columns: surroundings, way in, the repeating part 3, 8, 16 and 30 times, way out, surroundings.
Every one is checked cell by cell from the definition, and rows_needed says how many rows it takes to finish.

   python wide_examples.py graph.txt > wide_strips.txt        about 5 minutes, needs python-sat"""
import collections, os, sys
from wide import load, col, loops
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'hard_seeds'))
from forcing import rows_needed
def stable(u,m,l):
    n=sum(u)+m[0]+m[2]+sum(l);return n in(2,3) if m[1] else n!=3
CH=[(1,0),(0,1),(1,1)]
def walk(cols,ks,H,inside):
    """open changes after reading cols from open sets ks at the first two; None if one stops inside"""
    for a,b,c in zip(cols,cols[1:],cols[2:]):
        nk=[]
        for r in range(2,H):
            u,m,l=[(a[j],b[j],c[j]) for j in(r-2,r-1,r)];n=0
            for i,(x,y) in enumerate([(0,0)]+CH):
                if i and not ks[r-2]>>(i-1)&1:continue
                for w in(0,1):
                    if (x,y,w)==(0,0,0) or not stable(u,m,(l[0]^x,l[1]^y,l[2]^w)):continue
                    if (y,w)==(0,0):
                        if inside:return None
                    else:n|=1<<CH.index((y,w))
            nk.append(n)
        ks=tuple(nk)
    return ks
def kill(a,b,ks,H,most=300000):
    s0=(a,b,ks);seen={s0:None};q=collections.deque([s0])
    while q:
        s=q.popleft();a,b,ks=s
        if not any(ks):
            o=[]
            while seen[s] is not None:o.append(s[1]);s=seen[s]
            return o[::-1]
        part=[((x,y),()) for x in(0,1) for y in(0,1)]
        for r in range(2,H):
            np=[]
            for c,k in part:
                for z in(0,1):
                    c2=c+(z,);u,m,l=[(a[i],b[i],c2[i]) for i in(r-2,r-1,r)]
                    if not stable(u,m,l):continue
                    n=0;bad=False
                    for i in range(3):
                        if ks[r-2]>>i&1:
                            x,y=CH[i]
                            for w in(0,1):
                                if stable(u,m,(l[0]^x,l[1]^y,l[2]^w)):
                                    if (y,w)==(0,0):bad=True
                                    else:n|=1<<CH.index((y,w))
                    if not bad:np.append((c2,k+(n,)))
            part=np
        for c,k in part:
            t=(b,c,k)
            if t not in seen:seen[t]=s;q.append(t)
        if len(seen)>most:return None
def forced(rows,a,b):
    """by definition: in every row from the third, no change touching columns a..b-1 keeps the row above stable (anything beyond the edges)"""
    L=len(rows[0])
    for r in range(2,len(rows)):
        ok=lambda c,f:not 1<=c<=L-2 or stable(rows[r-2][c-1:c+2],rows[r-1][c-1:c+2],tuple(x^y for x,y in zip(rows[r][c-1:c+2],f)))
        # states: last two change bits, touched the stretch?   read left to right; edges free
        now={(x,y,((a<=0<b) and x) or ((a<=1<b) and y)) for x in(0,1) for y in(0,1)};now={(x,y,bool(t)) for x,y,t in now}
        for c in range(2,L):now={(y,z,t or bool(a<=c<b and z)) for x,y,t in now for z in(0,1) if ok(c-1,(x,y,z))}
        if any(t for _,_,t in now):return False
    return True
def build(H,G,F,E):
    P=[p for p in loops({i:E[i] for i in range(len(G))}) if len(p)==3];D=lambda i:(col(G[i],H),col(G[i]>>H,H),tuple(G[i]>>(2*H+3*r)&7 for r in range(H-2)))
    B=[[] for _ in G]
    for i,t in enumerate(E):
        for j in t:B[j].append(i)
    def bfs(src,N):
        pr={i:None for i in src};q=collections.deque(src)
        while q:
            i=q.popleft()
            for j in N[i]:
                if j not in pr:pr[j]=i;q.append(j)
        return pr
    fr=bfs([i for i in range(len(G)) if F[i]&1],E);ba=bfs([i for i in range(len(G)) if F[i]&2],B);out=[]
    for p in P:
        v=min(p,key=lambda i:i);cyc=[v]
        while p[cyc[-1]][0]!=v:cyc.append(p[cyc[-1]][0])
        way=[v]
        while fr[way[-1]] is not None:way.append(fr[way[-1]])
        way=way[::-1];end=[v]
        while ba[end[-1]] is not None:end.append(ba[end[-1]])
        out.append((D(way[0]),[D(i)[1] for i in way[1:]],[D(i)[1] for i in cyc[1:]+cyc[:1]],[D(i)[1] for i in end[1:]]))
    return out
def strip(x,n,H):
    (a,b,k0),way,cyc,end=x;W=[a,b]+way+cyc*n+end
    ks=walk(W,k0,H,True);assert ks is not None;R=kill(W[-2],W[-1],ks,H)
    if R is None:return None
    M=(W+R)[::-1];full=(7,)*(H-2);k=walk(M[:len(R)+2],full,H,False);k=walk(M[len(R):],k,H,True)
    if k is None:return None
    L=kill(M[-2],M[-1],k,H)
    if L is None:return None
    C=L[::-1]+W+R;rows=[tuple(c[r] for c in C) for r in range(H)];return rows,len(L),len(L)+len(W)
if __name__=='__main__':
    H,G,F,E=load(sys.argv[1]);X=build(H,G,F,E);bad=0
    print('# One seed for each of the',len(X),'strips that repeat every 3 columns and can have 5 rows directly forced at any width.  Made by Claude.')
    print('# seed with 8 repeats | columns forced, counting from 0 | rows needed with 3, 8, 16, 30 repeats | 3 columns of each row, 2 given and 5 forced')
    for x in X:
        need=[]
        for n in (3,8,16,30):
            rows,a,b=strip(x,n,H);bad+=not forced(rows,a,b);seed=''.join(str(p+2*q) for p,q in zip(rows[0],rows[1]));need.append(rows_needed(seed,24))
            if n==8:show=f'{seed} | {a}-{b-1}'
        print(show,'|',*need,'|',*[''.join('.o'[c[r]] for c in x[2]) for r in range(H)],flush=True)
    print('# not forced as claimed:',bad)
