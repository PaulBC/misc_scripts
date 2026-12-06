import pickle, random, itertools, time
from phasemodel import realizable_tuples, runs_of
M, Bm = pickle.load(open('phasemodel2.pkl', 'rb'))
def bc(m): return m if m <= 5 else 'L'
def Bmm(m): return Bm[m] if m in Bm else Bm[8 + (m - 8) % 3]
def model_tuples(w):
    rs = runs_of(w); Bruns = [(a, b) for t, a, b in rs if t == 'B']
    Tl = [b - a + 1 for t, a, b in rs if t == 'T']
    # interior T runs between consecutive B runs
    inter = []
    for i in range(len(rs) - 1):
        pass
    seq = [(t, b - a + 1) for t, a, b in rs]
    Bidx = [i for i, (t, L) in enumerate(seq) if t == 'B']
    out = []
    for choice in itertools.product(*[sorted(Bmm(seq[i][1]), key=str) for i in Bidx]):
        ok = True
        for x in range(len(Bidx) - 1):
            k = seq[Bidx[x] + 1][1]
            key = (bc(seq[Bidx[x]][1]), min(k, 14), bc(seq[Bidx[x + 1]][1]))
            if (choice[x][1], choice[x + 1][0]) not in M[key]: ok = False; break
        if ok: out.append(choice)
    return set(out)
rng = random.Random(5); t0 = time.time(); n = 0; bad = 0
while time.time() - t0 < 250:
    w = 'T' * 13; t = 'B'
    for _ in range(rng.randint(2, 4)):
        w += t * rng.choice([2, 2, 3, 3, 4, 5, 6, 7, 8]); t = 'T' if t == 'B' else 'B'
    if t == 'B': w += 'B' * rng.choice([2, 3, 5]); 
    w += 'T' * 13
    a, b = realizable_tuples(w), model_tuples(w); n += 1
    nd = lambda S: {t for t in S if all(x != ('-', '-') for x in t)}
    a, b = nd(a), nd(b)
    if not a: print('NO all-singles solution:', w); bad += 1; continue
    if a != b:
        bad += 1
        if bad <= 5: print("MISMATCH", w, "real-only:", sorted(a - b, key=str)[:3], "model-only:", sorted(b - a, key=str)[:3])
print(f"checked {n} words, mismatches {bad}")
