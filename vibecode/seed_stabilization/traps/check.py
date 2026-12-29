"""python check.py                  works out the traps for up to 5 columns again from the rules of Life, sharing no code with traps.cpp
python check.py FILE [FILE ...]    adds up results from traps.cpp and says what each trap is

Standard library only."""
import itertools, re, sys

K = 6                                                    # rows below the seed; walls are two columns dead in rows 5 and 6
def smallest(s):
    return min(t[i:] + t[:i] for t in (s, s[::-1]) for i in range(len(t)))

# ---- names
S = [('...', '.oo', 'oo.'), ('oo.', '...', '.oo'), ('.oo', 'oo.', '...')]
Y = [('..o', '.o.', 'oo.'), ('oo.', '..o', '.o.'), ('.o.', 'oo.', '..o')]
def crystals(n):
    """every seed of n columns that is two neighbouring rows of a repeating S-Y crystal"""
    out = set()
    def grow(blocks, phase):
        if 3 * len(blocks) == n:
            if phase == 0 and any(b in S for b in blocks):
                for r in range(3):
                    a, b = (''.join(x[(r + i) % 3] for x in blocks) for i in (0, 1)); out.add(smallest(''.join(str((p == 'o') + 2 * (q == 'o')) for p, q in zip(a, b))))
            return
        grow(blocks + [S[phase]], (phase + 1) % 3); grow(blocks + [Y[phase]], phase)
    if n % 3 == 0: grow([], 0)
    return out
def name(s):
    if smallest(s) in crystals(len(s)): return 'S-Y crystal'
    return 'stripe, 3 columns' if len(s) == 3 else 'slanted line, 4 columns' if smallest(s) == smallest('2100') else 'SOMETHING NEW'

# ---- the same answer from scratch
steps = {}
def table(p, q, r):
    """for seed digits p, q, r: the third columns that fit each pair of columns"""
    if (p, q, r) not in steps:
        low = list(itertools.product((0, 1), repeat=K)); col = lambda d: [(d & 1, d >> 1) + x for x in low]; o = {}
        # built from the top down, so that hopeless cases are dropped early
        for a in col(p):
            for b in col(q):
                part = [(r & 1, r >> 1)]
                for i in range(1, K + 1):
                    new = []
                    for c in part:
                        for z in (0, 1):
                            n = sum(a[i - 1:i + 2]) + b[i - 1] + b[i + 1] + c[i - 1] + c[i] + z
                            if n in (2, 3) if b[i] else n != 3: new.append(c + (z,))
                    part = new
                    if not part: break
                if part: o[a, b] = part
        steps[p, q, r] = o
    return steps[p, q, r]
def has_trap(s):
    """None if there is no filling, else whether some endless filling can't get to a wall and back"""
    n = len(s); d = [int(x) for x in s]; T = [table(d[i], d[(i + 1) % n], d[(i + 2) % n]) for i in range(n)]
    G = {(i, a, b): [((i + 1) % n, b, c) for c in cs] for i in range(n) for (a, b), cs in T[i].items()}
    B = {}
    for v, o in G.items():
        for w in o: B.setdefault(w, []).append(v)
    def far(src, E):
        seen = set(); todo = list(src)
        while todo:
            for w in E.get(todo.pop(), ()):
                if w not in seen: seen.add(w); todo.append(w)
        return seen
    # cut off everything that can't go on for ever in both directions
    out = {v: len(o) for v, o in G.items()}; into = {v: len(B.get(v, ())) for v in G}
    for w in B:
        if w not in G: out[w] = 0; into[w] = len(B[w])
    dead = {v for v in out if not out[v] or not into[v]}; todo = list(dead)
    while todo:
        v = todo.pop()
        for w in B.get(v, ()):
            out[w] -= 1
            if not out[w] and w not in dead: dead.add(w); todo.append(w)
        for w in G.get(v, ()):
            into[w] -= 1
            if not into[w] and w not in dead: dead.add(w); todo.append(w)
    live = set(out) - dead
    if not live: return None
    F = {v: [w for w in G[v] if w in live] for v in live}; R = {v: [w for w in B[v] if w in live] for v in live}
    left = set(live)
    while left:
        v = next(iter(left)); part = far([v], F) & far([v], R)      # everything on a round trip through v
        if part and not any(all(c[K + 1] == c[K] == 0 for c in (a, b)) for _, a, b in part): return True
        left -= part; left.discard(v)
    return False

if __name__ == '__main__':
    if len(sys.argv) > 1:
        found, total, parts = set(), {}, {}
        for f in sys.argv[1:]:
            for l in open(f):
                if l.startswith('trap '): found.add(l.split()[1])
                m = re.match(r'done (\d+) columns, part (\d+) of (\d+): (\d+) seeds, (\d+) with no filling, (\d+) with a trap, (\d+) without', l)
                if m: n, p, q, *c = map(int, m.groups()); parts.setdefault((n, q), {})[p] = c
        for (n, q), P in sorted(parts.items()):
            print(f'{n:2} columns:', *(f'{sum(c[i] for c in P.values()):,} {w}' for i, w in enumerate(('seeds,', 'with no filling,', 'with a trap,', 'without'))), '' if len(P) == q else f'  ONLY {len(P)} OF {q} PARTS')
        for s in sorted(found, key=lambda s: (len(s), s)): print('  ', s, ' ', name(s))
        for n in sorted({n for (n, q), P in parts.items() if len(P) == q}):
            if crystals(n): print(f'S-Y crystals of {n} columns all found:', crystals(n) <= {smallest(s) for s in found})
    else:
        for n in range(1, 6):
            seen = {smallest(''.join(x)) for x in itertools.product('0123', repeat=n)}; seen = sorted(s for s in seen if not any(n % k == 0 and s == s[:k] * (n // k) for k in range(1, n)))
            r = {s: has_trap(s) for s in seen}
            print(f'{n} columns: {len(r)} seeds, {sum(x is None for x in r.values())} with no filling, {sum(x is True for x in r.values())} with a trap, {sum(x is False for x in r.values())} without', *(s for s in r if r[s]), flush=True)
