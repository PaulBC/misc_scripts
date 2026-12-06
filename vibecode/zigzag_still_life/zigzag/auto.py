# Subset automaton over letters for open-ended 2-row stabilizability; proves results for all lengths.
import itertools
from zig import colcheck
cols = list(itertools.product((0, 1), repeat=2))
def step(state, letters, x):
    """state: (last two letters, frozenset of (p,q) stab column pairs). letters incl. new x."""
    (l0, l1), S = state
    w = {0: l0, 1: l1, 2: x}
    nxt = set()
    for (p, q) in S:
        for r in cols:
            c = {0: p[0], 1: q[0], 2: r[0]}; d = {0: p[1], 1: q[1], 2: r[1]}
            if colcheck(w, c, d, 1): nxt.add((q, r))
    return ((l1, x), frozenset(nxt))
full = frozenset((p, q) for p in cols for q in cols)
def explore(forbid=None):
    starts = [((a, b), full) for a in 'TB' for b in 'TB']
    seen = set(starts); todo = list(starts); dead = []
    while todo:
        s = todo.pop()
        for x in 'TB':
            if forbid and forbid(s[0][0] + s[0][1] + x): continue
            t = step(s, None, x)
            if not t[1]: dead.append(s[0][0] + s[0][1] + x); continue
            if t not in seen: seen.add(t); todo.append(t)
    return seen, dead
seen, dead = explore(forbid=lambda tri: tri == 'BTB')
print("words with no isolated T: reachable states", len(seen), "; ever unstabilizable:", bool(dead))
seen, dead = explore()
print("all words: reachable states", len(seen), "; some unstabilizable:", bool(dead))
from zig import stabilizable
print("two isolated T's separated by m B's (BB T B^m T BB):")
print(" ".join(f"m={m}:{'ok' if stabilizable('BBBT' + 'B'*m + 'TBBB') else 'NO'}" for m in range(1, 22)))
print("isolated T after a long B run, then T-run of length k: ")
print(" ".join(f"k={k}:{'ok' if stabilizable('BBBBBT' + 'B'*5 + 'T'*k + 'BBB') else 'NO'}" for k in range(1,6)))
