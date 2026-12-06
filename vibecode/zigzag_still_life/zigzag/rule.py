# Find an explicit run-based rule: stabilizer column (c,d) depends only on
# (run letter, run length class, position class) of the column's own run.
import itertools, sys
from pysat.solvers import Cadical153
from zig import colcheck
K = int(sys.argv[1]) if len(sys.argv) > 1 else 3
SMALL = 2 * K + 3
def key(t, L, i):
    if L <= SMALL: return (t, L, i)
    if i < K: return (t, 'L', L % 3, 's', i)
    if L - 1 - i < K: return (t, 'L', L % 3, 'e', L - 1 - i)
    return (t, 'L', L % 3, 'm', i % 3)
var = {}
def v(k):
    if k not in var: var[k] = len(var) + 1
    return var[k]
s = Cadical153()
lengths = range(2, SMALL + 10)
def word_keys(rl, first):
    w = ''; ks = []; t = first
    for L in rl:
        w += t * L; ks += [key(t, L, i) for i in range(L)]; t = 'B' if t == 'T' else 'T'
    return w, ks
ncl = 0
for first in 'TB':
    for rl in itertools.product(lengths, repeat=3):
        w, ks = word_keys(rl, first)
        for j in range(1, len(w) - 1):
            # forbid every local assignment of the 3 keys' (c,d) that fails colcheck
            k3 = ks[j-1:j+2]
            for bits in itertools.product((0, 1), repeat=6):
                c = {j-1: bits[0], j: bits[2], j+1: bits[4]}; d = {j-1: bits[1], j: bits[3], j+1: bits[5]}
                # consistency when keys repeat
                vals = {}
                bad = False
                for idx, kk in enumerate(k3):
                    pair = (bits[2*idx], bits[2*idx+1])
                    if kk in vals and vals[kk] != pair: bad = True
                    vals[kk] = pair
                if bad: continue
                if not colcheck(w, c, d, j):
                    cl = []
                    for kk, (cb, db) in vals.items():
                        cl += [-v((kk, 'c')) if cb else v((kk, 'c')), -v((kk, 'd')) if db else v((kk, 'd'))]
                    s.add_clause(cl); ncl += 1
print("K", K, "keys", len(var) // 2, "clauses", ncl, "SAT" if s.solve() else "UNSAT")
if s.solve():
    m = set(x for x in s.get_model() if x > 0)
    import pickle
    table = {k[0]: None for k in var}
    rule = {}
    for (kk, which), x in var.items():
        rule.setdefault(kk, [0, 0])[0 if which == 'c' else 1] = int(x in m)
    pickle.dump((K, rule), open(f"rule_K{K}.pkl", "wb"))
