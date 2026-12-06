# Growth rate of boundaries (a,b) whose rows below are forced left-to-right for k rows.
# Rows 0..k+1; row 0 = a (no rule), rule of row i (1..k) forces row i+1 cell by cell.
import sys, numpy as np
from collections import defaultdict
def allowed(alive, n8):  # still-life rule
    return (n8 in (2,3)) if alive else (n8 != 3)
def run(k, widths=(12,20,30,40)):
    R=k+2
    # state: tuple of (x1,x2) per row -> encode
    from itertools import product
    start=list(product(range(4),repeat=R))
    trans=defaultdict(list)
    seen=set(start); frontier=list(start)
    while frontier:
        s=frontier.pop(); 
        for a3,b3 in product((0,1),repeat=2):
            col3=[a3,b3]; ok=True
            for i in range(1,k+1):  # rule of row i determines row i+1 col3
                up=s[i-1]; me=s[i]; dn=s[i+1]
                known=(up>>1&1)+(up&1)+col3[i-1]+(me>>1&1)+col3[i]+(dn>>1&1)+(dn&1)
                ch=[v for v in (0,1) if allowed(me&1, known+v)]
                if len(ch)!=1: ok=False;break
                col3.append(ch[0])
            if not ok: continue
            t=tuple(((s[i]&1)<<1)|col3[i] for i in range(R))
            trans[s].append(t)
            if t not in seen: seen.add(t); frontier.append(t)
    idx={s:j for j,s in enumerate(seen)}; N=len(idx)
    src=[];dst=[]
    for s,ts in trans.items():
        for t in ts: src.append(idx[s]); dst.append(idx[t])
    src=np.array(src);dst=np.array(dst)
    v=np.zeros(N); 
    for s in start: v[idx[s]]=1
    counts={}; lam=None
    for n in range(2,max(widths)+1):
        w=np.zeros(N); np.add.at(w,dst,v[src]); 
        if n in widths: counts[n]=int(round(w.sum()))
        lam=w.sum()/v.sum(); v=w
    return N,lam,counts
for k in range(1,int(sys.argv[1])+1):
    N,lam,c=run(k); print(k,N,round(lam,4),c,flush=True)
