import itertools, sys
from zigD import stab
n = int(sys.argv[1]); cnt = {}
ex = {}
for t in itertools.product('TB', repeat=n):
    w = ''.join(t)
    if w > w[::-1]: continue
    for D in range(2, 6):
        if stab(w, D): break
    else: D = '>5'
    cnt[D] = cnt.get(D, 0) + 1; ex.setdefault(D, w)
print(n, cnt, ex, flush=True)
