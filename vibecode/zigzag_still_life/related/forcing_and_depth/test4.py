def allowed(alive,n8): return (n8 in (2,3)) if alive else (n8!=3)
def chk(g,k,rev=False):
    W=len(g[0]); 
    if rev: g=[r[::-1] for r in g]
    bad=[]
    for i in range(1,k+1):
        for j in range(1,W-1):
            kn=sum(g[i+di][j+dj] for di in(-1,0,1) for dj in(-1,0,1) if (di,dj)!=(0,0) and (di,dj)!=(1,1))
            ch=[v for v in(0,1) if allowed(g[i][j],kn+v)]
            if len(ch)!=1: bad.append((i,j)); 
    return bad
g=[[1 if (x-3*y)%9 in (0,1,4,5) else 0 for x in range(30)] for y in range(7)]
print("p9 L->R unforced:",len(chk(g,4)), " R->L:",len(chk(g,4,True)))
r=["oo..oo..o...","...oo..o..oo",".oo...oo.oo."]
g=[[1 if r[y%3][x%12]=='o' else 0 for x in range(36)] for y in range(7)]
print("N12 L->R unforced:",len(chk(g,4)), " R->L:",len(chk(g,4,True)))
