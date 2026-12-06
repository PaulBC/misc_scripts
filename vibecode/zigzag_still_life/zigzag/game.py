# Left-to-right greedy with finite memory and lookahead LA: adversary reveals letters; runs >= 2.
import itertools, sys
from zig import colcheck
cols = list(itertools.product((0, 1), repeat=2))
LA = int(sys.argv[1]) if len(sys.argv) > 1 else 0
def allowed(word):  # all runs >= 2 except possibly the first and last (open ends)
    import re
    r = [len(m.group()) for m in re.finditer(r'T+|B+', word)]
    return all(x >= 2 for x in r[1:-1])
# state: letters window = (l0, l1, lookahead...) ; stab p, q
letters = [''.join(t) for t in itertools.product('TB', repeat=2 + LA) ]
states = {(L, p, q) for L in letters for p in cols for q in cols if allowed(L)}
def moves(s):
    L, p, q = s
    for x in 'TB':
        L2 = L + x
        if not allowed(L2): continue
        yield x, L2
win = set(states)
while True:
    new = set()
    for s in win:
        L, p, q = s; good = True
        for x, L2 in moves(s):
            # choose r for column at position 2 (the new column being fixed is index 2 of L2? we fix stab of L2[2])
            w = {0: L2[0], 1: L2[1], 2: L2[2]}
            ok_r = False
            for r in cols:
                c = {0: p[0], 1: q[0], 2: r[0]}; d = {0: p[1], 1: q[1], 2: r[1]}
                if colcheck(w, c, d, 1) and (L2[1:], q, r) in win: ok_r = True; break
            if not ok_r: good = False; break
        if good: new.add(s)
    if new == win: break
    win = new
starts = {L for (L, p, q) in win}
print(f"lookahead {LA}: winning states {len(win)}; every start window covered: {starts == set(L for L in letters if allowed(L))}")
import pickle; pickle.dump(win, open(f"win_LA{LA}.pkl", "wb"))
