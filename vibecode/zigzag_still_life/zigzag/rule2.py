# Run-based rule with neighbour context: stabilizer column = F(letter, own run class, position class,
# previous run class, next run class). Search by SAT, then validate on random long words.
import itertools, sys, random, re, pickle
from pysat.solvers import Cadical153
from zig import colcheck
SM = 6
def lc(L): return L if L <= SM else ('L', L % 3)
def pc(L, i):
    if L <= SM: return i
    if i < 3: return ('s', i)
    if L - 1 - i < 3: return ('e', L - 1 - i)
    return ('m', i % 3)
def keys_for(rl, first):
    w = ''; ks = []; t = first
    for idx, L in enumerate(rl):
        prev = lc(rl[idx-1]) if idx > 0 else None
        nxt = lc(rl[idx+1]) if idx + 1 < len(rl) else None
        w += t * L; ks += [(t, lc(L), pc(L, i), prev, nxt) for i in range(L)]
        t = 'B' if t == 'T' else 'T'
    return w, ks
var = {}
def v(k):
    if k not in var: var[k] = len(var) + 1
    return var[k]
s = Cadical153(); ncl = 0
lengths = range(2, 11)
for first in 'TB':
    for rl in itertools.product(lengths, repeat=4):
        w, ks = keys_for(rl, first)
        # only columns whose keys are fully informed: those in runs 1 and 2 (0-based), plus junction neighbours
        lo = rl[0] - 1; hi = rl[0] + rl[1] + rl[2]
        for j in range(max(1, lo), min(len(w) - 1, hi + 1)):
            k3 = ks[j-1:j+2]
            if any(k[3] is None or k[4] is None for k in k3): continue
            for bits in itertools.product((0, 1), repeat=6):
                vals = {}; bad = False
                for idx, kk in enumerate(k3):
                    pair = (bits[2*idx], bits[2*idx+1])
                    if kk in vals and vals[kk] != pair: bad = True
                    vals[kk] = pair
                if bad: continue
                c = {j-1: bits[0], j: bits[2], j+1: bits[4]}; d = {j-1: bits[1], j: bits[3], j+1: bits[5]}
                if not colcheck(w, c, d, j):
                    cl = []
                    for kk, (cb, db) in vals.items():
                        cl += [-v((kk, 'c')) if cb else v((kk, 'c')), -v((kk, 'd')) if db else v((kk, 'd'))]
                    s.add_clause(cl); ncl += 1
res = s.solve()
print("keys", len(var) // 2, "clauses", ncl, "SAT" if res else "UNSAT", flush=True)
if res:
    m = set(x for x in s.get_model() if x > 0)
    rule = {}
    for (kk, wh), x in var.items(): rule.setdefault(kk, [0, 0])[0 if wh == 'c' else 1] = int(x in m)
    pickle.dump(rule, open("rule2.pkl", "wb"))
