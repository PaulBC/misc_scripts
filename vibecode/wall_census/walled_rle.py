"""walled_rle.py -- draw the deepest walled pieces from a walled dump file as a LifeHistory RLE.

Input: a file written by  walled WIDTH --dump D FILE  (one piece per line: rows to the empty pair, the seed's two
rows, then its canonical closing).  For each piece kept (one of each left-right mirror pair) it draws:
  * the piece completed between walls: above the seed, the closing with the fewest rows, then fewest live cells,
    using up to 6 free columns on each side; below it, the canonical closing from the file, inside the walls;
  * the same seed in its smallest finite still life with no walls: the fewest rows, then the narrowest, then
    the fewest live cells (skip with --no-box).
The seed window is marked: live cells state C, dead cells state D; all other live cells are state A.
Seeds whose top row cannot be made stable by any row above (possible, since the top row of a walled seed is not
checked) are listed in the comments and left out of the picture, since they are not still lifes; --unstable draws
them anyway, in a separate row at the bottom, as the seed and the rows below only.
The whole picture is checked cell by cell before writing (apart from the --unstable row).

usage: python walled_rle.py DUMPFILE OUTFILE [--min D] [--per K] [--no-box] [--unstable]
  --min D   draw pieces needing at least D rows to the empty pair (default: the most in the file)
  --per K   pieces per row of the picture (default 8)
  --unstable  also draw the seeds that no row above can complete, in a separate row (they are not still lifes)
requires: python-sat (pip install python-sat)"""
import sys, itertools
from pysat.solvers import Cadical153
from pysat.card import ITotalizer

# ---- the still-life rule as clauses: forbid every unstable 3x3 neighbourhood, merged into prime implicants ----
def _primes():
    bad = set()
    for bits in itertools.product('01', repeat=9):
        c = bits[4] == '1'; nb = sum(b == '1' for i, b in enumerate(bits) if i != 4)
        if (c and nb not in (2, 3)) or (not c and nb == 3): bad.add(''.join(bits))
    cur, primes = bad, set()
    while cur:
        nxt, used = set(), set()
        for a in cur:
            for i, ch in enumerate(a):
                if ch == '-': continue
                b = a[:i] + ('1' if ch == '0' else '0') + a[i + 1:]
                if b in cur: nxt.add(a[:i] + '-' + a[i + 1:]); used.add(a); used.add(b)
        primes |= cur - used; cur = nxt
    return sorted(primes)
PRIMES = _primes()

def stable(s, cells):
    """cells: 9 entries in reading order, each True/False (known) or a positive variable number"""
    for p in PRIMES:
        clause = []; ok = False
        for x, ch in zip(cells, p):
            if ch == '-': continue
            if isinstance(x, bool):
                if x != (ch == '1'): ok = True; break
            else: clause.append(-x if ch == '1' else x)
        if ok: continue
        if not clause: return False
        s.add_clause(clause)
    return True

def fewest_cells(s, lits, assume=()):
    m = s.get_model(); k = sum(m[x - 1] > 0 for x in lits)
    if k and lits:
        tot = ITotalizer(lits=lits, ubound=len(lits), top_id=max(abs(v) for v in m)); s.append_formula(tot.cnf.clauses)
        while k and s.solve(assumptions=list(assume) + [-tot.rhs[k - 1]]): m = s.get_model(); k = sum(m[x - 1] > 0 for x in lits)
    return m

# ---- closing above the seed: fewest rows, then fewest cells ----
def close_up(A, B, M=6, DMAX=24):
    n = len(A); W = n + 2 * M
    for D in range(1, DMAX + 1):
        var = {}
        def cell(r, c):                      # r = 0: B, 1: A, 2.. rows above
            if c < 0 or c >= W or r > D + 1: return False
            if r == 0: return bool(B[c - M]) if M <= c < M + n else False
            if r == 1: return bool(A[c - M]) if M <= c < M + n else False
            if (r, c) not in var: var[(r, c)] = len(var) + 1
            return var[(r, c)]
        s = Cadical153(); ok = True
        for r in range(1, D + 3):
            for c in range(-1, W + 1):
                if not stable(s, [cell(r + a, c + b) for a in (1, 0, -1) for b in (-1, 0, 1)]): ok = False
        if not ok or not s.solve(): continue
        m = fewest_cells(s, list(var.values()))
        return [[int((r, c) in var and m[var[(r, c)] - 1] > 0) for c in range(W)] for r in range(D + 1, 1, -1)]
    return None

# ---- smallest finite still life containing the seed, no walls: height, then width, then cells ----
def smallest_box(A, B, M=8, HMAX=24):
    n = len(A); W = n + 2 * M
    def build(H, s0):
        var = {}
        def cell(r, c):
            if r < 0 or r >= H or c < 0 or c >= W: return False
            if r == s0 and M <= c < M + n: return bool(A[c - M])
            if r == s0 + 1 and M <= c < M + n: return bool(B[c - M])
            if (r, c) not in var: var[(r, c)] = len(var) + 1
            return var[(r, c)]
        s = Cadical153(); ok = True
        for r in range(-1, H + 1):
            for c in range(-1, W + 1):
                if not stable(s, [cell(r + a, c + b) for a in (-1, 0, 1) for b in (-1, 0, 1)]): ok = False
        return s, var, ok
    for H in range(2, HMAX + 1):
        best = None
        for s0 in range(H - 1):
            s, var, ok = build(H, s0)
            if not ok or not s.solve(): continue
            for w in range(n, W + 1):
                if best and w > best[0]: break
                for l in range(M + n - w, M + 1):
                    assume = [-v for (r, c), v in var.items() if c < l or c >= l + w]
                    if s.solve(assumptions=assume):
                        m = fewest_cells(s, list(var.values()), assume); k = sum(m[v - 1] > 0 for v in var.values())
                        if best is None or (w, k) < (best[0], best[1]):
                            grid = [[(A[c - M] if r == s0 and M <= c < M + n else B[c - M] if r == s0 + 1 and M <= c < M + n
                                      else int((r, c) in var and m[var[(r, c)] - 1] > 0)) for c in range(l, l + w)] for r in range(H)]
                            best = (w, k, s0, M - l, grid)
                        break
                else: continue
                break
        if best: return best[4], best[2], best[3]
    return None

def unstable_cells(grid):
    H, W = len(grid), len(grid[0]); bad = 0
    for i in range(-1, H + 1):
        for c in range(-1, W + 1):
            v = grid[i][c] if 0 <= i < H and 0 <= c < W else 0
            k = sum(grid[i + a][c + b] for a in (-1, 0, 1) for b in (-1, 0, 1) if (a or b) and 0 <= i + a < H and 0 <= c + b < W)
            if (v and k not in (2, 3)) or (not v and k == 3): bad += 1
    return bad

def main():
    args = sys.argv[1:]
    if len(args) < 2: print(__doc__); sys.exit(1)
    path, out = args[0], args[1]; dmin = None; per = 8; box = True; unstable = False
    i = 2
    while i < len(args):
        if args[i] == '--min': dmin = int(args[i + 1]); i += 2
        elif args[i] == '--per': per = int(args[i + 1]); i += 2
        elif args[i] == '--no-box': box = False; i += 1
        elif args[i] == '--unstable': unstable = True; i += 1
        else: sys.exit(f'unknown option {args[i]}')
    lines = [l.split() for l in open(path) if l.strip() and not l.startswith('#')]
    if dmin is None: dmin = max(int(l[0]) for l in lines)
    deep = [l for l in lines if int(l[0]) >= dmin]
    n = len(deep[0][1]); M = 6
    key = lambda a, b: (a + b).replace('.', '0').replace('o', '1')
    seeds = {(l[1], l[2]) for l in deep}; pick = []
    for l in deep:            # one of each mirror pair: the one whose rows read first with '.' before 'o'
        a, b = l[1], l[2]
        if (a[::-1], b[::-1]) in seeds and key(a[::-1], b[::-1]) < key(a, b): continue
        pick.append(l)
    pick.sort(key=lambda l: (-int(l[0]), key(l[1], l[2])))
    print(f'{len(deep)} pieces needing {dmin}+ rows, {len(pick)} up to reflection', flush=True)
    walled, boxes, notop, bad, extra = [], [], [], 0, []
    for l in pick:
        A = [int(x == 'o') for x in l[1]]; B = [int(x == 'o') for x in l[2]]
        top = close_up(A, B, M)
        below = [[0] * M + [int(x == 'o') for x in r] + [0] * M for r in l[3:]]
        while below and not any(below[-1]): below.pop()
        if top is None: notop.append(f'{l[1]} / {l[2]}'); top = []
        while top and not any(top[0]): top.pop(0)
        g = top + [[0] * M + A + [0] * M, [0] * M + B + [0] * M] + below
        if f'{l[1]} / {l[2]}' in notop: extra.append((g, 0, M))
        else:
            walled.append((g, len(top), M))
            if box: gb, s0, x0 = smallest_box(A, B); boxes.append((gb, s0, x0))
        print(f'  {l[0]} rows: {l[1]} / {l[2]}' + ('  (no row above is possible)' if f'{l[1]} / {l[2]}' in notop else ''), flush=True)
    cellw = n + 2 * max(M, 8) + 6; canvas = []
    groups = [list(range(i, min(i + per, len(walled)))) for i in range(0, len(walled), per)]
    for gi, grp in enumerate(groups):
        for kind in ([walled, boxes] if box else [walled]):
            row = [kind[j] for j in grp]
            above = max(s0 for _, s0, _ in row); h = max(above - s0 + len(g) for g, s0, _ in row)
            block = [['.'] * (cellw * per) for _ in range(h)]
            for j, (g, s0, x0) in enumerate(row):
                for r, cells in enumerate(g):
                    for c, v in enumerate(cells):
                        ch = 'A' if v else '.'
                        if r in (s0, s0 + 1) and x0 <= c < x0 + n: ch = 'C' if v else 'D'
                        block[r + above - s0][j * cellw + c] = ch
            canvas += [''.join(x) for x in block] + ['.' * (cellw * per)] * 6
        canvas += ['.' * (cellw * per)] * 6
    stable_rows = len(canvas)
    if unstable and extra:
        canvas += ['.' * (cellw * per)] * 24
        for gi in range(0, len(extra), per):
            row = extra[gi:gi + per]; h = max(len(g) for g, _, _ in row)
            block = [['.'] * (cellw * per) for _ in range(h)]
            for j, (g, s0, x0) in enumerate(row):
                for r, cells in enumerate(g):
                    for c, v in enumerate(cells):
                        ch = 'A' if v else '.'
                        if r in (0, 1) and x0 <= c < x0 + n: ch = 'C' if v else 'D'
                        block[r][j * cellw + c] = ch
            canvas += [''.join(x) for x in block] + ['.' * (cellw * per)] * 6
    while canvas and not canvas[-1].strip('.'): canvas.pop()
    check = [[1 if ch in 'AC' else 0 for ch in r] for r in canvas[:stable_rows]]
    while check and not any(check[-1]): check.pop()
    bad = unstable_cells(check) if check else 0
    if bad: sys.exit(f'{bad} unstable cells in the picture: not writing {out}')
    items = []; pend = 0
    for row in canvas:
        row = row.rstrip('.')
        if not row: pend += 1; continue
        if items: items.append(('' if pend == 0 else str(pend + 1)) + '$')
        pend = 0; i = 0
        while i < len(row):
            j = i
            while j < len(row) and row[j] == row[i]: j += 1
            items.append(('' if j - i == 1 else str(j - i)) + row[i]); i = j
    items.append('!'); text = []; cur = ''
    for t in items:
        if len(cur) + len(t) > 70: text.append(cur); cur = ''
        cur += t
    text.append(cur)
    head = [f'#C Walled {n}-column pieces needing {dmin} or more rows to the empty pair ({dmin - 2}+ stabilizing rows),',
            f'#C one of each mirror pair: {len(pick)} pieces, {len(walled)} drawn, deepest first, {per} to a row.',
            '#C ' + ('Each group: a row of pieces completed between walls (rows below: the canonical closing inside the walls;'
                     if box else 'Pieces completed between walls (rows below: the canonical closing inside the walls;'),
            '#C rows above: fewest rows, then fewest cells, with up to 6 free columns each side)' +
            (', then a row of the same seeds in their smallest finite still life with no walls.' if box else '.'),
            '#C Seed window: live cells state C, dead cells state D. Every completed pattern checked cell by cell.']
    if notop:
        head += [f'#C {len(notop)} seeds have a top row that no row above can make stable, so they are not part of any still life',
                 '#C with dead cells beside the piece. ' + ('They are drawn in the last row, seed and rows below only; that row is NOT stable:'
                 if unstable else 'They are left out of the picture:')] + [f'#C    {x}' for x in notop]
    open(out, 'w').write('\n'.join(head) + f'\nx = {max(len(r) for r in canvas)}, y = {len(canvas)}, rule = LifeHistory\n' + '\n'.join(text) + '\n')
    print(f'wrote {out}')

if __name__ == '__main__': main()
