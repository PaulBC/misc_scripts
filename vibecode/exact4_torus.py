"""Make a toroidal exactly-4 still life row by row, and record every choice made.

An exactly-4 still life has 4 live cells in every 3x3 window. On a torus whose width W and height H
are multiples of 3:

 1. The first two rows are a strip drawn uniformly from all strips that can start such a torus.
    A strip can, exactly when its column sums (0, 1 or 2 live cells per column) fit a count pattern p
    repeating every 3 columns, entries 0-3 summing to 4, with each column holding p or p - 1 cells.
    (Twelve such patterns counting the three phases: 112, 121, 211, 022, 202, 220, 013, ...)
 2. Each further row C below rows A, B is C = p - (A + B), column by column, for a count pattern p
    that fits A, B. From the fourth row on, the column vectors (rows 0-2 of every column) are fixed,
    and a row is determined by its first three cells; the choices are its phase shifts, at most 3.
 3. Every choice is made uniformly among the options at that step. Nothing has to be fixed at the
    wrap: with H a multiple of 3, the last rows and the first rows always fit together.

The script checks that every wrapped 3x3 window holds 4 and that the pattern is a still life, then
writes an RLE (Golly torus rule) with the choices as #C comments, and prints the same record.

A uniformly drawn strip almost always fits a single count pattern, and then every row is forced and
the torus repeats every 3 rows. --min-fit 2 (or 3) draws the strip uniformly among those that fit
several patterns, which is where row phase shifts become possible.

--family K starts instead from the top two rows of a random pattern of recipe K (1-7: 1 = ab, de, ghi
rows with cf; 2 = ab, ghi with cf; 3 = ab, gi with cf, eh; 4 = ab, de with cfi; 5 = rows abc, def, ghi
only; 6 = ab, de, gh with cfi; 7 = rows abc, def only);
the families with both row and column groups give tori that repeat in neither direction.

usage: python3 exact4_torus.py [--width 18] [--height 18] [--seed N] [--min-fit 1] [--family K] [--out torus.rle]
Standard library only; runs under PyPy too."""
import argparse, itertools, random, re

PATS = [p for p in itertools.product(range(4), repeat=3) if sum(p) == 4]   # 12, phases included

# ---------- families (the recipes of exactly-4 still lifes), used by --family ----------
# A case is a core (3x3 window) plus the column vectors and row vectors allowed in each class, every
# pair compatible; a pattern picks one allowed vector per column and per row. Cases are grouped into
# 7 recipes up to the 72 symmetries, numbered by how many cases they have (as in recipes.py).
L = 'abcdefghi'
VEC = list(itertools.product((0, 1), repeat=3))

def cores():
    for bits in itertools.product((0, 1), repeat=9):
        if sum(bits) == 4:
            yield tuple(tuple(bits[3 * r:3 * r + 3]) for r in range(3))

def cases(K):
    """all maximal sets (X, Y) of column types (g, x) and row types (h, y) for the core K"""
    p = [sum(K[r][c] for r in range(3)) for c in range(3)]
    q = [sum(K[r]) for r in range(3)]
    cols = [(g, x) for g in range(3) for x in VEC if sum(x) == p[g]]
    rows = [(h, y) for h in range(3) for y in VEC if sum(y) == q[h]]
    ok = lambda cx, ry: 0 <= cx[1][ry[0]] + ry[1][cx[0]] - K[ry[0]][cx[0]] <= 1
    core_cols = {(g, tuple(K[r][g] for r in range(3))) for g in range(3)}
    core_rows = {(h, K[h]) for h in range(3)}
    found = set()
    for k in range(len(cols) + 1):
        for extra in itertools.combinations(cols, k):
            X = set(extra) | core_cols
            Y = frozenset(ry for ry in rows if all(ok(cx, ry) for cx in X))
            if not core_rows <= Y:
                continue
            found.add((frozenset(cx for cx in cols if all(ok(cx, ry) for ry in Y)), Y))
    return found

def recipe(K, X, Y):
    """(column groups, row groups, fixed live cells); a group is (cells, live count)"""
    kind = {}
    for h, g in itertools.product(range(3), repeat=2):
        xs = {x[h] for gg, x in X if gg == g}
        ys = {y[g] for hh, y in Y if hh == h}
        assert not (len(xs) > 1 and len(ys) > 1), 'a position varies both ways'
        kind[(h, g)] = 'col' if len(xs) > 1 else 'row' if len(ys) > 1 else K[h][g]
    colg, rowg = [], []
    for g in range(3):
        hs = [h for h in range(3) if kind[(h, g)] == 'col']
        if hs:
            live = {sum(x[h] for h in hs) for gg, x in X if gg == g}
            assert len(live) == 1
            colg.append((''.join(L[3 * h + g] for h in hs), live.pop()))
    for h in range(3):
        gs = [g for g in range(3) if kind[(h, g)] == 'row']
        if gs:
            live = {sum(y[g] for g in gs) for hh, y in Y if hh == h}
            assert len(live) == 1
            rowg.append((''.join(L[3 * h + g] for g in gs), live.pop()))
    fixed = ''.join(L[3 * h + g] for h, g in itertools.product(range(3), repeat=2) if kind[(h, g)] == 1)
    assert sum(n for _, n in colg + rowg) + len(fixed) == 4
    return (tuple(sorted(colg)), tuple(sorted(rowg)), fixed)

def filled(K, X, Y, n=9, rng=random.Random(1)):
    """a pattern on an n x n torus (n a multiple of 3) built from random choices in the case"""
    xc = [rng.choice([x for g, x in X if g == c % 3]) for c in range(n)]
    yr = [rng.choice([y for h, y in Y if h == r % 3]) for r in range(n)]
    for c in range(3): xc[c] = tuple(K[r][c] for r in range(3))
    for r in range(3): yr[r] = K[r]
    return [[xc[c][r % 3] + yr[r][c % 3] - K[r % 3][c % 3] for c in range(n)] for r in range(n)]

def symmetries():
    """the 72 maps: (letter -> letter, swaps rows and columns)"""
    out = []
    for swap, sr, sc, tr, tc in itertools.product((0, 1), (1, -1), (1, -1), range(3), range(3)):
        def m(h, g):
            if swap: h, g = g, h
            return ((sr * h + tr) % 3, (sc * g + tc) % 3)
        out.append(({L[3 * h + g]: L[3 * a + b] for h, g in itertools.product(range(3), repeat=2)
                     for a, b in [m(h, g)]}, swap))
    assert len({tuple(sorted(m.items())) for m, _ in out}) == 72
    return out

def act(sym, rec):
    m, swap = sym
    colg, rowg, fixed = rec
    move = lambda groups: [(''.join(sorted(m[c] for c in cells)), n) for cells, n in groups]
    newcol, newrow = (move(rowg), move(colg)) if swap else (move(colg), move(rowg))
    return (tuple(sorted(newcol)), tuple(sorted(newrow)), ''.join(sorted(m[c] for c in fixed)))

def show(rec):
    colg, rowg, fixed = rec
    dead = ''.join(c for c in L if not any(c in cells for cells, _ in colg + rowg) and c not in fixed)
    part = lambda gs: ', '.join(f'{cells} = {n}' for cells, n in gs) or '-'
    return part(rowg), part(colg), dead or '-', fixed or '-'

def families():
    """the 7 recipes, most cases first: list of (recipe, its cases)"""
    S = symmetries()
    mirror = str.maketrans('abcdefghi', 'cbafedihg')
    name = lambda r: (len(r[0]), -sum(len(c) for c, _ in r[1]), str(r).translate(mirror))
    classes = {}
    for K in cores():
        for X, Y in cases(K):
            rec = recipe(K, X, Y)
            classes.setdefault(min((act(s, rec) for s in S), key=name), []).append((K, X, Y))
    return sorted(classes.items(), key=lambda kv: -len(kv[1]))

def fits(sums, p):
    """count pattern p (p[c % 3] for column c) fits the column sums"""
    return all(s <= p[c % 3] <= s + 1 for c, s in enumerate(sums))

def strip_counts(W):
    """number of strips of width W (4 letters per column) for each set of fitting patterns, by DP;
    a state is the set of patterns still fitting after the columns read so far"""
    states = {frozenset(range(len(PATS))): 1}
    for c in range(W):
        new = {}
        for S, n in states.items():
            for x in range(4):
                s = bin(x).count('1')
                T = frozenset(i for i in S if s <= PATS[i][c % 3] <= s + 1)
                if T: new[T] = new.get(T, 0) + n
        states = new
    return states

def draw_strip(W, rng, min_fit=1):
    """a uniformly random strip (list of columns 0-3: bit 0 = top row, bit 1 = bottom row)
    among those that at least min_fit count patterns fit"""
    # count completions backwards: ways[c][S] = number of ways to finish from column c with set S
    from functools import lru_cache
    @lru_cache(maxsize=None)
    def ways(c, S):
        if c == W: return 1 if len(S) >= min_fit else 0
        tot = 0
        for x in range(4):
            s = bin(x).count('1')
            T = frozenset(i for i in S if s <= PATS[i][c % 3] <= s + 1)
            if T: tot += ways(c + 1, T)
        return tot
    S = frozenset(range(len(PATS))); out = []
    total = ways(0, S)
    if total == 0: raise SystemExit(f'no strip of width {W} fits {min_fit} count patterns')
    for c in range(W):
        r = rng.randrange(ways(c, S))
        for x in range(4):
            s = bin(x).count('1')
            T = frozenset(i for i in S if s <= PATS[i][c % 3] <= s + 1)
            if not T: continue
            k = ways(c + 1, T)
            if r < k: out.append(x); S = T; break
            r -= k
    return out, sorted(PATS[i] for i in S), total

def next_rows(A, B):
    """all rows C with A, B, C an exactly-4 band, with the count pattern that gives each"""
    s = [a + b for a, b in zip(A, B)]; out = {}
    for p in PATS:
        if fits(s, p):
            C = tuple(p[c % 3] - s[c] for c in range(len(s)))
            out.setdefault(C, p)
    return sorted(out.items())

def exactly4(rows):
    H, W = len(rows), len(rows[0])
    return all(sum(rows[(r + i) % H][(c + j) % W] for i in range(3) for j in range(3)) == 4
               for r in range(H) for c in range(W))

def still(rows):
    H, W = len(rows), len(rows[0])
    for r in range(H):
        for c in range(W):
            n = sum(rows[(r + i) % H][(c + j) % W] for i in (-1, 0, 1) for j in (-1, 0, 1)) - rows[r][c]
            if (n not in (2, 3)) if rows[r][c] else n == 3: return False
    return True

def rle(rows):
    H, W = len(rows), len(rows[0]); lines = []
    for row in rows:
        s = ''.join('o' if v else 'b' for v in row).rstrip('b')
        lines.append(''.join((str(len(m.group(0))) if len(m.group(0)) > 1 else '') + m.group(0)[0]
                             for m in re.finditer(r'o+|b+', s)))
    toks = re.findall(r'\d*[ob$!]', '$'.join(lines) + '!'); out = []; cur = ''
    for t in toks:
        if len(cur) + len(t) > 70: out.append(cur); cur = ''
        cur += t
    out.append(cur)
    return f'x = {W}, y = {H}, rule = B3/S23:T{W},{H}\n' + '\n'.join(out)

def cells(v): return ''.join('o' if x else '.' for x in v)

def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--width', type=int, default=18)
    ap.add_argument('--height', type=int, default=18)
    ap.add_argument('--seed', type=int, default=None)
    ap.add_argument('--out', default='exact4_torus.rle')
    ap.add_argument('--family', type=int, default=None,
                    help="take the first two rows from a random pattern of this recipe (1-7) instead of drawing them uniformly")
    ap.add_argument('--min-fit', type=int, default=1,
                    help="draw the first strip only among strips that at least this many count patterns fit "
                         "(default 1 = all strips; 2 or more leaves room for phase shifts)")
    a = ap.parse_args()
    if a.width % 3 or a.height % 3 or a.width < 3 or a.height < 3:
        ap.error('width and height must be positive multiples of 3')
    seed = a.seed if a.seed is not None else random.randrange(10**9)
    rng = random.Random(seed); W, H = a.width, a.height
    log = [f'Exactly-4 torus {W}x{H}, seed {seed}, made row by row (exact4_torus.py)']

    if a.family:
        fam = families()
        if not 1 <= a.family <= len(fam): ap.error(f'--family must be 1 to {len(fam)}')
        rep, members = fam[a.family - 1]; K, X, Y = rng.choice(members)
        P = filled(K, X, Y, n=max(W, H), rng=rng)
        A = tuple(P[0][:W]); B = tuple(P[1][:W])
        rws, cls, dead, _ = show(rep)
        log.append(f'rows 0-1: the top two rows of a random pattern of recipe {a.family} '
                   f'(row groups {rws}; column groups {cls}; dead {dead})')
        patterns = sorted(p for p in PATS if fits([x + y for x, y in zip(A, B)], p))
    else:
        strip, patterns, total = draw_strip(W, rng, a.min_fit)
        A = tuple(x & 1 for x in strip); B = tuple((x >> 1) & 1 for x in strip)
        log.append(f'rows 0-1: drawn uniformly from {total} possible starting strips' + (f' fitting at least {a.min_fit} count patterns' if a.min_fit > 1 else ''))
    log.append('  row 0 ' + cells(A)); log.append('  row 1 ' + cells(B))
    log.append('  column sums ' + ''.join(str(a_ + b_) for a_, b_ in zip(A, B)))
    log.append('  count patterns that fit (every 3 columns from column 0): ' + ', '.join(''.join(map(str, p)) for p in patterns))
    rows = [A, B]
    for r in range(2, H):
        opts = next_rows(rows[-2], rows[-1])
        C, p = opts[rng.randrange(len(opts))]
        rows.append(C)
        if r == 2:
            desc = ', '.join(f"{''.join(map(str, q))}" for _, q in opts)
            log.append(f'row 2: {len(opts)} option(s), by count pattern {desc}; chose {"".join(map(str, p))}')
        else:
            firsts = ', '.join(cells(o[:3]) for o, _ in opts)
            kind = 'forced' if len(opts) == 1 else f'{len(opts)} phases'
            log.append(f'row {r}: {kind}; first three cells {firsts} -> {cells(C[:3])}')
    assert exactly4(rows), 'a window does not hold 4'
    assert still(rows), 'not a still life'
    rep_cols = all(rows[r][c] == rows[r][(c + 3) % W] for r in range(H) for c in range(W))
    rep_rows = all(rows[r][c] == rows[(r + 3) % H][c] for r in range(H) for c in range(W))
    log.append(f'repeats every 3 columns: {rep_cols}; every 3 rows: {rep_rows}; '
               f'distinct rows {len(set(rows))}, distinct columns {len(set(zip(*rows)))}')
    with open(a.out, 'w') as f:
        f.write(''.join(f'#C {line}\n' for line in log) + rle(rows) + '\n')
    print('\n'.join(log)); print(f'checked: every wrapped window holds 4, still life; wrote {a.out}')

if __name__ == '__main__':
    main()
