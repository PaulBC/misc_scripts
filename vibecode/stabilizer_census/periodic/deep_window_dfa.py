"""Two-row windows that extend k rows above and k rows below (window_filter.py is k = 1).

Column: k helper rows, the two window rows, k helper rows. Every row is checked except the
outermost helper on each side. NFA state = two adjacent columns; trimmed so each state lies on a
bi-infinite path; determinized over window letters (bit 0 = top, bit 1 = bottom) and minimized.
Output has the same format as window_dfa.txt.   usage: python3 deep_window_dfa.py k out.txt
"""
import sys
def ok(alive, n): return n in (2, 3) if alive else n != 3

def build(k):
    h = 2 * k + 2; NC = 1 << h
    cell = lambda c, r: (c >> r) & 1
    letter = lambda c: cell(c, k) | (cell(c, k + 1) << 1)
    # middle_ok[c0][c1] = set of c2 allowed
    rows = range(1, h - 1)
    def mid(c0, c1, c2):
        for r in rows:
            n = sum(cell(c, rr) for c in (c0, c1, c2) for rr in (r - 1, r, r + 1)) - cell(c1, r)
            if not ok(cell(c1, r), n): return False
        return True
    # speed: precompute per-row validity via 3-bit column slices
    good = {}
    for a in range(8):
        for b in range(8):
            for c in range(8):
                n = bin(a).count('1') + bin(b).count('1') + bin(c).count('1') - ((b >> 1) & 1)
                good[(a, b, c)] = ok((b >> 1) & 1, n)
    def mid_fast(c0, c1, c2):
        for r in rows:
            s = r - 1
            if not good[((c0 >> s) & 7, (c1 >> s) & 7, (c2 >> s) & 7)]: return False
        return True
    succ = {}
    for c0 in range(NC):
        for c1 in range(NC):
            succ[(c0, c1)] = [c2 for c2 in range(NC) if mid_fast(c0, c1, c2)]
        print(f'  edges {c0+1}/{NC}', end='\r', file=sys.stderr)
    alive = set(succ)
    while True:
        keep = {s for s in alive if any((s[1], c2) in alive for c2 in succ[s])}
        inc = {(s[1], c2) for s in keep for c2 in succ[s]}
        keep &= inc
        if keep == alive: break
        alive = keep
    idx = {s: i for i, s in enumerate(sorted(alive))}; st = sorted(alive)
    print(f'\n  {len(st)} trimmed NFA states', file=sys.stderr)
    nxt = [[0] * 4 for _ in st]
    for i, s in enumerate(st):
        for c2 in succ[s]:
            t = (s[1], c2)
            if t in idx: nxt[i][letter(c2)] |= 1 << idx[t]
    first = {}                                     # after two letters: states with those letters
    for i, s in enumerate(st): first[(letter(s[0]), letter(s[1]))] = first.get((letter(s[0]), letter(s[1])), 0) | (1 << i)
    # subset construction
    order = ['start']; index = {'start': 0}; delta = []; i = 0
    def step(q, x):
        if q == 'start': return ('one', x)
        if isinstance(q, tuple): return first.get((q[1], x), 0)
        out = 0; y = q
        while y:
            lo = y & -y; out |= nxt[lo.bit_length() - 1][x]; y ^= lo
        return out
    while i < len(order):
        q = order[i]; row = []
        for x in range(4):
            t = step(q, x)
            if t not in index: index[t] = len(order); order.append(t)
            row.append(index[t])
        delta.append(row); i += 1
        if i % 2000 == 0: print(f'  dfa {i}/{len(order)}', end='\r', file=sys.stderr)
    n = len(order); dead = index.get(0, None)
    block = [0 if order[j] == 0 else 1 for j in range(n)]
    while True:
        sig = {}; new = [sig.setdefault((block[j],) + tuple(block[delta[j][x]] for x in range(4)), len(sig)) for j in range(n)]
        if len(sig) == len(set(block)): break
        block = new
    # renumber breadth-first from the start
    ren = {block[0]: 0}; q = [block[0]]; rep = {}
    for j in range(n): rep.setdefault(block[j], j)
    out = []
    while q:
        b = q.pop(0); row = []
        for x in range(4):
            c = block[delta[rep[b]][x]]
            if c not in ren: ren[c] = len(ren); q.append(c)
            row.append(ren[c])
        out.append(row)
    return out, ren[block[dead]]

if __name__ == '__main__':
    k = int(sys.argv[1]); out, dead = build(k)
    with open(sys.argv[2], 'w') as f:
        f.write(f'# Minimal DFA for two-row windows that extend {k} rows above and {k} below (outermost unchecked).\n'
                f'# Letters: one column of the window. 0 = ./. , 1 = o/. (top live), 2 = ./o (bottom live), 3 = o/o.\n'
                f'# {len(out)} states, numbered breadth-first from the start state 0. Every state accepts except the dead state {dead}.\n'
                f'# Each line: state  next-on-0  next-on-1  next-on-2  next-on-3\n')
        for i, r in enumerate(out): f.write(f'{i} ' + ' '.join(map(str, r)) + '\n')
    print(f'k={k}: {len(out)} states, dead {dead}')
