# Phase model: each B run has an entry offset s and exit offset e in {0,1,2,'-'}
# (s = first single's distance from the run start, e = last single's distance from the run end, '-' = no singles).
# T^k gives a relation M_k on (e of the B run before, s of the B run after).
# B^m gives a relation on (s, e).
import itertools, re, random
from zig import colcheck
cols = list(itertools.product((0, 1), repeat=2))
def runs_of(w):
    return [(m.group()[0], m.start(), m.end() - 1) for m in re.finditer(r'T+|B+', w)]
def realizable_tuples(w):
    """set of tuples ((s,e) per B run) over all stabilizations (open ends)."""
    n = len(w); R = [(a, b) for t, a, b in runs_of(w) if t == 'B']
    owner = {}
    for i, (a, b) in enumerate(R):
        for j in range(a, b + 1): owner[j] = i
    def upd(tag, j, v):
        if not v or j not in owner: return tag
        i = owner[j]; tag = list(tag)
        first, last = tag[i]
        tag[i] = (j if first is None else first, j)
        return tuple(tag)
    E = tuple((None, None) for _ in R)
    S = {}
    for p in cols:
        for q in cols:
            S.setdefault((p, q), set()).add(upd(upd(E, 0, p[0]), 1, q[0]))
    for j in range(1, n - 1):
        nx = {}
        for (p, q), tags in S.items():
            for r in cols:
                if colcheck(w, {j-1: p[0], j: q[0], j+1: r[0]}, {j-1: p[1], j: q[1], j+1: r[1]}, j):
                    for t in tags: nx.setdefault((q, r), set()).add(upd(t, j + 1, r[0]))
        S = nx
    out = set()
    for tags in S.values():
        for t in tags:
            out.add(tuple(('-', '-') if f is None else ((f - a) % 3, (b - l) % 3) for (f, l), (a, b) in zip(t, R)))
    return out
if __name__ == "__main__":
    import pickle
    # learn M_k and B^m relations from three-run contexts
    M = {}; Bm = {}
    for k in range(2, 15):
        M[k] = set()
        for a in (2, 3, 4, 5, 6, 7):
            for b in (2, 3, 4, 5, 6, 7):
                w = 'T' * 12 + 'B' * a + 'T' * k + 'B' * b + 'T' * 12
                for (s1, e1), (s2, e2) in realizable_tuples(w): M[k].add((e1, s2))
    for m in range(2, 12):
        Bm[m] = {t[0] for t in realizable_tuples('T' * 12 + 'B' * m + 'T' * 12)}
    pickle.dump((M, Bm), open('phasemodel.pkl', 'wb'))
    for m in range(2, 12): print(f"B^{m}: (s,e) allowed", sorted(Bm[m], key=str))
    for k in range(2, 15): print(f"T^{k}: (e,s) allowed {len(M[k])}:", sorted(M[k], key=str))
