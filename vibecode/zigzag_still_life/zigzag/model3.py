# Exact-ish run model. State of a B run:
#   length >= 4 : ('L', s, e) or ('L','-') for no singles (only possible for length 4)
#   length 2, 3 : (m, pattern) = the stabilizer columns (c,d) under the run.
# T^k relation keyed by (class of left B run, k, class of right B run) on pairs of states.
import itertools, re, random, pickle, sys, time
from zig import colcheck
cols = list(itertools.product((0, 1), repeat=2))
def runs_of(w): return [(m.group()[0], m.start(), m.end() - 1) for m in re.finditer(r'T+|B+', w)]
def bclass(m): return m if m <= 4 else 'L'
def states(w):
    n = len(w); R = [(a, b) for t, a, b in runs_of(w) if t == 'B']
    owner = {}
    for i, (a, b) in enumerate(R):
        for j in range(a, b + 1): owner[j] = i
    def upd(tag, j, v):
        if j not in owner: return tag
        i = owner[j]; tag = list(tag); tag[i] = tag[i] + (v,); return tuple(tag)
    E = tuple(() for _ in R)
    S = {}
    for p in cols:
        for q in cols: S.setdefault((p, q), set()).add(upd(upd(E, 0, p), 1, q))
    for j in range(1, n - 1):
        nx = {}
        for (p, q), tags in S.items():
            for r in cols:
                if colcheck(w, {j-1: p[0], j: q[0], j+1: r[0]}, {j-1: p[1], j: q[1], j+1: r[1]}, j):
                    for t in tags: nx.setdefault((q, r), set()).add(upd(t, j + 1, r))
        S = nx
    out = set()
    for tags in S.values():
        for t in tags:
            st = []
            for (a, b), colsv in zip(R, t):
                m = b - a + 1
                if m <= 4: st.append((m, colsv))
                else:
                    sing = [j for j, v in zip(range(a, b + 1), colsv) if v[0]]
                    st.append(('L', '-') if not sing else ('L', (sing[0] - a) % 3, (b - sing[-1]) % 3))
            out.add(tuple(st))
    return out
def learn():
    T = {}; B = {}
    for k in range(2, 13):
        for a in (2, 3, 4, 5, 6, 7, 8):
            for b in (2, 3, 4, 5, 6, 7, 8):
                w = 'T' * 12 + 'B' * a + 'T' * k + 'B' * b + 'T' * 12
                key = (bclass(a), k, bclass(b))
                for x, y in states(w): T.setdefault(key, set()).add((x, y))
    for m in range(2, 12):
        B[m] = {t[0] for t in states('T' * 12 + 'B' * m + 'T' * 12)}
    return T, B
def model(w, T, B):
    seq = [(t, b - a + 1) for t, a, b in runs_of(w)]
    Bi = [i for i, (t, L) in enumerate(seq) if t == 'B']
    def Bst(m): return B[m] if m in B else B[8 + (m - 8) % 3]
    out = set()
    def rec(i, acc):
        if i == len(Bi): out.add(tuple(acc)); return
        for st in Bst(seq[Bi[i]][1]):
            if i > 0:
                k = min(seq[Bi[i] - 1][1], 12)
                key = (bclass(seq[Bi[i-1]][1]), k, bclass(seq[Bi[i]][1]))
                if (acc[-1], st) not in T[key]: continue
            rec(i + 1, acc + [st])
    rec(0, [])
    return out
if __name__ == "__main__":
    if sys.argv[1] == 'learn':
        T, B = learn(); pickle.dump((T, B), open('model3.pkl', 'wb'))
        print("learned; B states:", {m: len(B[m]) for m in B})
    else:
        T, B = pickle.load(open('model3.pkl', 'rb'))
        rng = random.Random(11); t0 = time.time(); n = bad = 0
        while time.time() - t0 < float(sys.argv[2]):
            w = 'T' * 13; t = 'B'
            for _ in range(rng.randint(2, 5)):
                w += t * rng.choice([2, 2, 3, 3, 4, 5, 6, 7, 8]); t = 'T' if t == 'B' else 'B'
            if t == 'B': w += 'B' * rng.choice([2, 3, 5])
            w += 'T' * 13
            a, b = states(w), model(w, T, B); n += 1
            if a != b:
                bad += 1
                if bad <= 3: print("MISMATCH", w, len(a), len(b))
        print(f"checked {n} words, mismatches {bad}")
