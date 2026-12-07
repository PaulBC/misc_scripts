"""The depth-D stabilization automaton (used by stab_census.py).
A state is (last two window columns, last two columns of the D rows below); build() returns the
number of values a column of the rows below can take, and the transition masks."""
import itertools
def ok(a, n): return n in (2, 3) if a else n != 3
def build(D, overcrowd=False, open_sides=True, consistent=False):
    H = 2 + D                 # rows 0..H-1 live, row H dead (checked for births)
    def colbits(x, n): return [(x >> i) & 1 for i in range(n)]
    S = 1 << D                # stabilizer column values
    # valid(b0,b1,b2, s0,s1,s2): rules at middle column for rows 1..H (row 0 unchecked)
    valid = {}
    for bt in itertools.product(range(4), repeat=3):
        bc = [colbits(x, 2) for x in bt]
        for st in itertools.product(range(S), repeat=3):
            sc = [colbits(x, D) for x in st]
            col = [bc[i] + sc[i] + [0] for i in range(3)]   # rows 0..H
            good = True
            # consistent: the last stabilizer row (index H-1) is unchecked; stabilize: rows up to the dead row H are checked
            rows = range(0 if overcrowd else 1, H - 1 if consistent else H + 1)
            for r in rows:
                n = sum(col[i][r + dr] for i in range(3) for dr in (-1, 0, 1)
                        if 0 <= r + dr < len(col[0]) and not (i == 1 and dr == 0))
                if r == 0:
                    if col[1][0] and n > 3: good = False; break   # overcrowding only
                    continue
                if not ok(col[1][r], n): good = False; break
            if good: valid[(bt, st)] = True
    # transition masks: for boundary triple, stab pair index p*S+q -> mask over pairs q*S+r
    T = {}
    for bt in itertools.product(range(4), repeat=3):
        m = {}
        for p in range(S):
            for q in range(S):
                mask = 0
                for r in range(S):
                    if (bt, (p, q, r)) in valid: mask |= 1 << (q * S + r)
                if mask: m[p * S + q] = mask
        T[bt] = m
    return S, T
