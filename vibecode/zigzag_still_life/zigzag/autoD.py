import itertools, sys
from collections import deque
from zigD import check, cols
D = int(sys.argv[1]); forbid = sys.argv[2:]  # forbidden trigrams
C = cols(D); idx = {c: i for i, c in enumerate(C)}
# transitions: for letter triple, map pair (p,q) -> set of (q,r)
T = {}
for tri in (''.join(t) for t in itertools.product('TB', repeat=3)):
    T[tri] = {(p, q): frozenset((q, r) for r in C if check(tri, (p, q, r), 1, D)) for p in C for q in C}
full = frozenset((p, q) for p in C for q in C)
starts = [((a + b), full) for a in 'TB' for b in 'TB']
par = {s: None for s in starts}; word = {s: s[0] for s in starts}
q = deque(starts); n = 0
while q:
    s = q.popleft(); n += 1
    for x in 'TB':
        tri = s[0] + x
        if tri in forbid: continue
        S = frozenset().union(*(T[tri][pq] for pq in s[1])) if s[1] else frozenset()
        w = word[s] + x
        if not S: print(f"depth {D}: FAILS, shortest word {w}"); sys.exit()
        t = (tri[1:], S)
        if t not in par: par[t] = s; word[t] = w; q.append(t)
print(f"depth {D}: every zigzag (forbidden trigrams {forbid}) stabilizable; {n} subset states")
