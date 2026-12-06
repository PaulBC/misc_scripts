from runrel import R, compose, IF
from collections import deque
Ls = range(2, 16)
rel = {(t, L): R(t, L) for t in 'TB' for L in Ls}
# check periodicity in L
for t in 'TB':
    for L in range(5, 13):
        if rel[(t, L)] == rel[(t, L + 3)]: pass
print("B^L == B^(L+3) for L>=4:", all(rel[('B', L)] == rel[('B', L + 3)] for L in range(4, 13)))
print("T^L == T^(L+1) for L>=12:", all(rel[('T', L)] == rel[('T', L + 1)] for L in range(12, 15)))
def img(S, r):
    return frozenset(y for x, y in r if x in S)
# subset construction; state = (next letter expected, subset)
start = [('T', frozenset(IF)), ('B', frozenset(IF))]
seen = {s: i for i, s in enumerate(start)}; q = deque(start); edges = {}
while q:
    s = q.popleft(); t, S = s; o = 'B' if t == 'T' else 'T'
    for L in Ls:
        S2 = img(S, rel[(t, L)])
        if not S2: print("EMPTY!", t, L); continue
        s2 = (o, S2)
        if s2 not in seen: seen[s2] = len(seen); q.append(s2)
        edges[(seen[s], L)] = seen[s2]
print("subset states:", len(seen))
# minimize (all states accepting; distinguish by transitions only -> Moore partition with letter label)
states = list(seen.items()); idx = {i: s for s, i in seen.items()}
part = {i: idx[i][0] for i in idx}
while True:
    sig = {i: (part[i],) + tuple(part[edges[(i, L)]] for L in Ls) for i in idx}
    labels = {}; new = {i: labels.setdefault(sig[i], len(labels)) for i in idx}
    if len(set(new.values())) == len(set(part.values())): break
    part = new
print("minimal DFA states:", len(set(part.values())))
