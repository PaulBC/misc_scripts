"""Stabilize zigzag boundaries with 2 rows on each side.

A zigzag is a word over T/B: column j has one live cell, in the top row (T) or the bottom row (B).
The rows below are found by a column DP (16 states); the rows above are the same problem for
the word with T and B swapped, flipped vertically. The two sides don't interact.

Self-contained: needs nothing but Python 3.

usage: python zigstab.py WORD [WORD ...] [--torus] [--random N --len L --minrun R --seed S]
  WORD can also be given as two Life rows: '.ooo..' ',' 'o...oo' -> use --rows TOP BOTTOM
Output: RLE (torus bands of height 8 with --torus, each word treated as periodic).
"""
import argparse, random, re, sys
import itertools

# ---- column search (self-contained copy of zig.py / zigsolve.py) ----
def ok(alive, n): return n in (2, 3) if alive else n != 3

def colcheck(w, c, d, j):
    """check rules for b,c,d,e at column j (needs j-1..j+1 present)."""
    cs = c[j-1] + c[j] + c[j+1]
    if w[j] == 'T':
        if cs < 1: return False
    else:
        if cs > 1: return False
    nb = sum(w[k] == 'B' for k in (j-1, j, j+1))
    if not ok(c[j], nb + c[j-1] + c[j+1] + d[j-1] + d[j] + d[j+1]): return False
    if not ok(d[j], cs + d[j-1] + d[j+1]): return False
    if d[j-1] + d[j] + d[j+1] == 3: return False
    return True

cols = list(itertools.product((0, 1), repeat=2))

def solve(w, periodic=False):
    n = len(w)
    if periodic:
        W = w * 1
        for s0 in cols:
            for s1 in cols:
                layers = [{(s0, s1): None}]
                for j in range(1, n):
                    nxt = {}
                    for (p, q) in layers[-1]:
                        for r in cols:
                            jj = j + 1
                            if jj == n and r != s0: continue
                            idx = {j-1: (j-1) % n, j: j % n, j+1: (j+1) % n}
                            c = {j-1: p[0], j: q[0], j+1: r[0]}; d = {j-1: p[1], j: q[1], j+1: r[1]}
                            ww = {k: w[idx[k]] for k in idx}
                            if colcheck(ww, c, d, j) and (q, r) not in nxt: nxt[(q, r)] = (p, q)
                    layers.append(nxt)
                # final check at column 0 (wrap): columns n-1, 0, 1
                for (p, q) in layers[-1]:
                    if q != s0: continue
                    c = {-1: p[0], 0: s0[0], 1: s1[0]}; d = {-1: p[1], 0: s0[1], 1: s1[1]}
                    ww = {-1: w[-1], 0: w[0], 1: w[1]}
                    if colcheck(ww, c, d, 0):
                        st = (p, q); seq = []
                        for L in range(len(layers) - 1, 0, -1):
                            seq.append(st[1]); st = layers[L][st]
                        seq.append(st[1]); seq.append(st[0]); seq = seq[::-1][:n]
                        return seq
        return None
    layers = [{(p, q): None for p in cols for q in cols}]
    for j in range(1, n - 1):
        nxt = {}
        for (p, q) in layers[-1]:
            for r in cols:
                c = {j-1: p[0], j: q[0], j+1: r[0]}; d = {j-1: p[1], j: q[1], j+1: r[1]}
                if colcheck(w, c, d, j) and (q, r) not in nxt: nxt[(q, r)] = (p, q)
        layers.append(nxt)
        if not nxt: return None
    st = next(iter(layers[-1])); seq = [st[1], st[0]]
    for L in range(len(layers) - 1, 0, -1):
        st = layers[L][st]; seq.append(st[0])
    return seq[::-1]
# ---------------------------------------------------------------
SWAP = {'T': 'B', 'B': 'T'}

def band(w, periodic):
    below = solve(w, periodic)
    above = solve(''.join(SWAP[x] for x in w), periodic)
    if below is None or above is None: return None
    n = len(w)
    rows = [['.'] * n for _ in range(8)]
    for j in range(n):
        rows[0][j] = 'o' if above[j][1] else '.'   # d' (outer)
        rows[1][j] = 'o' if above[j][0] else '.'   # c'
        rows[2][j] = 'o' if w[j] == 'T' else '.'
        rows[3][j] = 'o' if w[j] == 'B' else '.'
        rows[4][j] = 'o' if below[j][0] else '.'
        rows[5][j] = 'o' if below[j][1] else '.'
    return [''.join(r) for r in rows]

def rle(rows, torus):
    W = max(len(r) for r in rows); H = len(rows)
    head = f"x = {W}, y = {H}, rule = B3/S23" + (f":T{W},{H}" if torus else "")
    body = []
    for r in rows:
        r = r.ljust(W, '.'); s = ''
        for m in re.finditer(r'(o+|\.+)', r):
            k = len(m.group()); ch = 'o' if m.group()[0] == 'o' else 'b'
            s += (str(k) if k > 1 else '') + ch
        body.append(re.sub(r'\d*b$', '', s))
    out = '$'.join(body) + '!'
    lines = []; cur = ''
    for tok in re.findall(r'\d*[bo$!]', out):   # never split a run count from its tag
        if len(cur) + len(tok) > 70: lines.append(cur); cur = ''
        cur += tok
    if cur: lines.append(cur)
    return head + "\n" + "\n".join(lines)

def randword(L, minrun, rng):
    w = ''; t = rng.choice('TB')
    while len(w) < L:
        k = rng.randint(minrun, minrun + 4); w += t * k; t = SWAP[t]
    return w[:L]

def verify(rows, torus):
    H, W = len(rows), len(rows[0])
    def live(r, c):
        if torus: return rows[r % H][c % W] == 'o'
        return 0 <= r < H and 0 <= c < W and rows[r][c] == 'o'
    bad = []
    for r in range(H):
        for c in range(W):
            n = sum(live(r + a, c + b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (a, b) != (0, 0))
            if (n in (2, 3)) != live(r, c) and not (not live(r, c) and n != 3): bad.append((r, c))
    return bad

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("words", nargs="*"); ap.add_argument("--torus", action="store_true")
    ap.add_argument("--rows", nargs=2); ap.add_argument("--random", type=int, default=0)
    ap.add_argument("--len", type=int, default=36); ap.add_argument("--minrun", type=int, default=2)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    words = list(a.words)
    if a.rows:
        t, b = a.rows
        words.append(''.join('T' if x == 'o' else 'B' for x, y in zip(t, b)))
    rng = random.Random(a.seed)
    words += [randword(a.len, a.minrun, rng) for _ in range(a.random)]
    allrows = []
    for w in words:
        bd = band(w, a.torus)
        if bd is None:
            print(f"# {w}: no 2-row stabilization" + (" on this cylinder" if a.torus else ""), file=sys.stderr); continue
        print(f"# {w}", file=sys.stderr)
        allrows += bd + (['.' * len(w)] * 2 if not a.torus else [])
    if not allrows: sys.exit(1)
    W = max(len(r) for r in allrows); allrows = [r.ljust(W, '.') for r in allrows]
    if a.torus:
        bad = verify(allrows, True)
        print(f"# checked on torus: {'OK' if not bad else bad}", file=sys.stderr)
    print(rle(allrows, a.torus))
