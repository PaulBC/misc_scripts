# Does a short B run with no singles behave like part of a T run?
import pickle, itertools
from phasemodel import realizable_tuples
M, Bm = pickle.load(open('phasemodel2.pkl', 'rb'))
def tab(K): return frozenset(M[('L', min(K, 14), 'L')])
tabs = {K: tab(K) for K in range(2, 15)}
def name(S):
    for K, t in tabs.items():
        if S == t: return f"T^{K}" if K < 8 else "T^8+ (all)"
    return "new:" + ' '.join(f"{e}{s}" for e, s in sorted(S))
res = {}
for m in (2, 3, 4):
    for k1 in range(2, 9):
        for k2 in range(2, 9):
            w = 'T' * 10 + 'B' * 7 + 'T' * k1 + 'B' * m + 'T' * k2 + 'B' * 7 + 'T' * 10
            S = frozenset((t[0][1], t[2][0]) for t in realizable_tuples(w) if t[1] == ('-', '-'))
            res[(k1, m, k2)] = S
            print(f"T^{k1} B^{m}(no singles) T^{k2}: {name(S) if S else 'impossible'}", flush=True)
pickle.dump(res, open('shortB.pkl', 'wb'))
