# Restrict the fill under T runs to blocks (c = d, runs of exactly 2 live, gaps of 1 or 2)
# away from junctions, and check whether every word with runs >= 2 is still stabilizable.
import itertools, sys
from collections import deque
from zig import colcheck
cols = list(itertools.product((0, 1), repeat=2))
R = int(sys.argv[1]) if len(sys.argv) > 1 else 2   # columns within R of a junction are unrestricted
def extra_ok(ctx, p, q, r):
    """ctx: letters window of width 2R+1 centred on column of q. Apply block rule if all T."""
    if set(ctx) != {'T'}: return True
    if not (p[0] == p[1] and q[0] == q[1] and r[0] == r[1]): return False
    return True
def blockrow_ok(seq):  # seq of last few c values: runs of live exactly 2, gaps 1..2
    s = ''.join('o' if x else '.' for x in seq)
    return 'ooo' not in s and '...' not in s and '.o.' not in s
# subset automaton with letter window memory
W = 2 * R + 1
def step(state, x):
    letters, S = state     # letters: last W+1 letters (string), S: set of (p,q,hist) hist=last 4 c values
    L2 = letters + x
    j = len(L2) - 2        # column being checked = second to last
    ctx = L2[max(0, j - R): j + R + 1]
    w = {0: L2[j-1], 1: L2[j], 2: L2[j+1]}
    nxt = set()
    for (p, q, hist) in S:
        for r in cols:
            if not colcheck(w, {0: p[0], 1: q[0], 2: r[0]}, {0: p[1], 1: q[1], 2: r[1]}, 1): continue
            if len(ctx) == W and set(ctx) == {'T'}:
                if not (q[0] == q[1]): continue
                h2 = (hist + (q[0],))[-4:]
                if len(h2) == 4 and not blockrow_ok(h2): continue
            else:
                h2 = ()
            nxt.add((q, r, h2))
    return (L2[-(W + 1):], frozenset(nxt))
def allowed(s):
    import re
    r = [len(m.group()) for m in re.finditer(r'T+|B+', s)]
    return all(v >= 2 for v in r[1:-1])
starts = []
for t in itertools.product('TB', repeat=W + 1):
    s = ''.join(t)
    if allowed(s): starts.append(s)
# initial: feed first letters freely then run
init = frozenset((p, q, ()) for p in cols for q in cols)
seen = set(); q = deque()
for s in ['TT', 'TB', 'BT', 'BB']:
    st = (s, init); seen.add(st); q.append((st, s))
dead = None
while q:
    st, word = q.popleft()
    for x in 'TB':
        if not allowed(word[-(W + 2):] + x): continue
        n = step(st, x)
        if not n[1]: dead = word + x; break
        if n not in seen: seen.add(n); q.append((n, word + x))
    if dead: break
print(f"blocks forced under T unless within {R} of a junction:", "FAILS e.g. " + dead if dead else f"always works ({len(seen)} subset states)")
