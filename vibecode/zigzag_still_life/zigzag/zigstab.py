"""Stabilize zigzag boundaries with 2 rows on each side.

A zigzag is a word over T/B: column j has one live cell, in the top row (T) or the bottom row (B).
The rows below are found by a column DP (16 states); the rows above are the same problem for
the word with T and B swapped, flipped vertically. The two sides don't interact.

usage: python zigstab.py WORD [WORD ...] [--torus] [--random N --len L --minrun R --seed S]
  WORD can also be given as two Life rows: '.ooo..' ',' 'o...oo' -> use --rows TOP BOTTOM
Output: RLE (torus bands of height 8 with --torus, each word treated as periodic).
"""
import argparse, random, re, sys
from solve import solve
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
