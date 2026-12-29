"""What the graph written by wide.cpp says.  Standard library only.

   python wide.py graph.txt          what the endless parts are, and how wide a stretch can be without them

A "piece" is a number of neighbouring columns of the forced rows that belong to an S-Y pattern or its mirror image, or that repeat every 3 columns."""
import sys
from proof import sy, is_sy, loops

def load(name):
    H=None;G=[];E=[];F=[]
    for l in open(name):
        t=l.split()
        if H is None:H=int(t[0]);continue
        s=int(t[0]);G.append(s);F.append(int(t[1]));E.append([int(x) for x in t[2:]])
    return H,G,F,E
def col(x,H):return tuple(x>>r&1 for r in range(H))

def endless(H,G,F,E):
    """sort the parts of the graph that contain loops into kinds"""
    D=lambda i:(col(G[i],H),col(G[i]>>H,H),G[i]>>2*H);kinds={};three=set()
    for p in loops({i:E[i] for i in range(len(G))}):
        g={D(i):[D(j) for j in t] for i,t in p.items()}
        k='S-Y' if is_sy(g,sy(H,False)) else 'mirror' if is_sy(g,sy(H,True)) else None
        cyc=[]
        if all(len(t)==1 for t in p.values()):
            i=next(iter(p));c=[];
            while i not in c:c.append(i);i=p[i][0]
            cyc=[D(i)[1] for i in c]
            if len(cyc)==3:three.add(min(tuple(cyc[j:]+cyc[:j]) for j in range(3)));k='one strip that repeats every 3 columns'
            else:k=k or 'one strip that repeats every %d columns'%len(cyc)
        k={'S-Y':'all S-Y patterns','mirror':'all mirror images of S-Y patterns'}.get(k,k or 'SOMETHING ELSE');kinds[k]=kinds.get(k,0)+1
    mir=lambda c:min(tuple(c[::-1][j:]+c[::-1][:j]) for j in range(3))
    return kinds,three,{mir(c) for c in three}==three

def widest(H,G,F,E,P):
    gs=[sy(H-2,False),sy(H-2,True)];C=lambda x:col(x,H)[2:]
    cols=[C(s) for s in G];after=[C(s>>H) for s in G];pc={}
    def push(q,c):
        if (q,c) in pc:return pc[q,c]
        S,h,n=q;o={}
        for (w,u),k in S:
            for x,v in gs[w][u]:
                if x==c:o[w,v]=max(o.get((w,v),0),k+1)
        for w,g in enumerate(gs):
            for u in g:
                for x,v in g[u]:
                    if x==c:o.setdefault((w,v),1)
        n=(n+1 if h[0]==c else 3) if len(h)==3 else len(h)+1
        r=(frozenset(o.items()),(h+(c,))[-3:],n)
        if max([k for _,k in r[0]],default=0)>=P or n>=max(P,4):r=None
        pc[q,c]=r;return r
    memo={};on=set()
    def f(i,q):
        k=(i,q)
        if k in memo:return memo[k]
        if k in on:raise RuntimeError('endless')
        on.add(k);b=(1,None) if F[i]&2 else None
        for j in E[i]:
            z=push(q,after[j])
            if z is None:continue
            r=f(j,z)
            if r and (b is None or r[0]+1>b[0]):b=(r[0]+1,(j,z))
        on.discard(k);memo[k]=b;return b
    best=(0,None)
    for i in range(len(G)):
        if F[i]&1:
            q=push((frozenset(),(),0),cols[i]);q=q and push(q,after[i])
            if q is None:continue
            r=f(i,q)
            if r and r[0]+1>best[0]:best=(r[0]+1,(i,q))
    k=best[1];path=[G[k[0]]&((1<<H)-1)]
    while k:path.append(G[k[0]]>>H&((1<<H)-1));k=memo[k][1]
    return best[0],path

def outside(G,F,E):
    """the most columns a forced stretch can have outside the endless parts"""
    P=loops({i:E[i] for i in range(len(G))});name={i:('part',k) for k,p in enumerate(P) for i in p};name={i:name.get(i,('state',i)) for i in range(len(G))}
    inside=lambda k:P[k[1]] if k[0]=='part' else [k[1]];most={}
    for s in sorted(set(name.values())):                       # depth first, without recursion
        work=[s]
        while work:
            k=work[-1]
            if k in most:work.pop();continue
            after={name[j] for i in inside(k) for j in E[i]}-{k};wait=[q for q in after if q not in most]
            if wait:work+=wait;continue
            most[k]=max([most[q] for q in after]+[0 if any(F[i]&2 for i in inside(k)) else -10**9])+(k[0]=='state');work.pop()
    return 1+max(most[name[i]] for i in range(len(G)) if F[i]&1)     # a state shows two columns, so one more than the number of states

if __name__=='__main__':
    sys.setrecursionlimit(100000);H,G,F,E=load(sys.argv[1])
    kinds,three,ok=endless(H,G,F,E);print('Parts that can go on for ever:')
    for k,n in kinds.items():print(f'   {n:4} {k}')
    print('The mirror image of every 3-column strip is there too:',ok)
    print('Most columns outside those parts, in a stretch of any width:',outside(G,F,E))
    print(f'Widest stretch with {H-2} rows directly forced, if there is no piece of P columns:')
    for P in (4,6,9,12):
        w,p=widest(H,G,F,E,P);print(f'   P = {P}: {w} columns')
        if P==4:
            for r in range(H):print('       ',''.join('.o'[c>>r&1] for c in p),' given' if r<2 else ' forced')
