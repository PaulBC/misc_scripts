import pickle, itertools
from phasemodel import realizable_tuples
def bc(m): return m if m <= 5 else 'L'
M = {}; Bm = {}
for k in range(2, 15):
    for a in range(2, 9):
        for b in range(2, 9):
            w = 'T' * 12 + 'B' * a + 'T' * k + 'B' * b + 'T' * 12
            key = (bc(a), k, bc(b))
            M.setdefault(key, set())
            for (s1, e1), (s2, e2) in realizable_tuples(w): M[key].add((e1, s2))
for m in range(2, 12):
    Bm[m] = {t[0] for t in realizable_tuples('T' * 12 + 'B' * m + 'T' * 12)}
pickle.dump((M, Bm), open('phasemodel2.pkl', 'wb'))
print("learned", len(M), "T-relations")
