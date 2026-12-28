"""Draws finds as finite still lifes, in RLE for Golly or LifeViewer.

  python draw.py 330203101032113020210201            one or more pieces (the part in brackets on a "found" line)
  python draw.py --crystal-free                      every crystal-free piece in finds.txt (run combine.py first)
  python draw.py 330203101032113020210201 > a.rle    into a file

LifeHistory colors: red and white are the seed (dead and live), yellow are live cells it forces whatever is beside it, green are the other live cells.
The green ones are one choice, with as few cells as could be found in --seconds (default 20) for each piece.  If nothing can be above a piece, only the
rows below it are drawn, and its top row isn't stable.  Needs python-sat.
"""
import argparse, itertools, os, re, sys, time
from pysat.card import ITotalizer
from pysat.solvers import Cadical153, Glucose4
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'hard_seeds'))
from forcing import Forcing, rows_needed

def grid(seed, up, down, side, check_top=True):
    """clauses for a still life of `up` rows above the seed, `down` below and `side` columns beside it, with nothing outside"""
    w, h = len(seed) + 2 * side, up + 2 + down; v = lambda r, c: r * w + c + 1; out = []
    for r in range(-1 if check_top else 1, h + 1):
        for c in range(-1, w + 1):
            near = [v(r + i, c + j) for i in (-1, 0, 1) for j in (-1, 0, 1) if (i or j) and 0 <= r + i < h and 0 <= c + j < w]
            cell = 0 <= r < h and 0 <= c < w
            if cell:
                out += [[-v(r, c)] + [-x for x in four] for four in itertools.combinations(near, 4)]
                out += [[-v(r, c)] + [y for y in near if y != x] for x in near]
            out += [([v(r, c)] if cell else []) + [-x for x in three] + [y for y in near if y not in three] for three in itertools.combinations(near, 3)]
    for c, d in enumerate(seed):
        for r in (0, 1): out.append([v(up + r, side + c) * (1 if int(d) >> r & 1 else -1)])
    return w, h, out

def draw(seed, seconds):
    k = rows_needed(seed, 16)
    if k is None: return None
    forced = Forcing(seed, k + 2).forced(); side = 8; found = None
    for up in range(0, 9):
        w, h, clauses = grid(seed, up, k, side); s = Cadical153(bootstrap_with=clauses)
        if s.solve(): found = s.get_model(); break
    above = found is not None
    if not above:
        up = 0; w, h, clauses = grid(seed, 0, k, side, False); s = Cadical153(bootstrap_with=clauses)
        if not s.solve(): return None
        found = s.get_model()
    count = lambda m: sum(x > 0 for x in m[:w * h]); n = count(found); end = time.time() + seconds
    t = ITotalizer(list(range(1, w * h + 1)), ubound=n); s = Glucose4(bootstrap_with=clauses + t.cnf.clauses)
    for x in range(1, w * h + 1): s.set_phases([-x])
    from threading import Timer
    while time.time() < end:                       # ask for fewer and fewer live cells
        timer = Timer(end - time.time(), s.interrupt); timer.start()
        ok = s.solve_limited(assumptions=[-t.rhs[n - 1]], expect_interrupt=True); timer.cancel(); s.clear_interrupt()
        if not ok: break
        found = s.get_model(); n = count(found)
    live = lambda r, c: found[r * w + c] > 0
    rows = []
    for r in range(h):
        row = ''
        for c in range(w):
            q, i = r - up - 1, c - side
            if r in (up, up + 1) and 0 <= i < len(seed): row += 'C' if live(r, c) else 'D'
            else: row += '.' if not live(r, c) else 'E' if q >= 1 and forced.get((q, i)) else 'A'
        rows.append(row)
    return rows, k, above

def rle(blocks):
    """blocks of (rows, comment), one under the other"""
    w = max(len(r) for b, _ in blocks for r in b); rows = []
    for b, _ in blocks:
        if rows: rows += [''] * 6
        pad = (w - len(b[0])) // 2; rows += ['.' * pad + r for r in b]
    left = min(len(r) - len(r.lstrip('.')) for r in rows if r.strip('.')); rows = [r[left:].rstrip('.') for r in rows]
    while not rows[-1]: rows.pop()
    while not rows[0]: rows.pop(0)
    text, gap = [], 0
    for r in rows:
        if r and gap: text.append((str(gap) if gap > 1 else '') + '$'); gap = 0
        text += [(str(len(m.group())) if len(m.group()) > 1 else '') + m.group()[0] for m in re.finditer(r'(.)\1*', r)]; gap += 1
    lines = ['']
    for t in text + ['!']:
        if len(lines[-1]) + len(t) > 70: lines.append('')
        lines[-1] += t
    return '\n'.join(['#C Found by hunt.cpp, drawn by draw.py.  Red and white: the seed.  Yellow: cells it forces.'] + ['#C ' + c for _, c in blocks] + [f'x = {max(map(len, rows))}, y = {len(rows)}, rule = LifeHistory'] + lines)

if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('pieces', nargs='*'); a.add_argument('--crystal-free', action='store_true'); a.add_argument('--seconds', type=float, default=20)
    o = a.parse_args(); pieces = [p.strip('()') for p in o.pieces]
    if o.crystal_free: pieces += [t[0] for t in map(str.split, open('finds.txt')) if t and t[0] != '#' and t[2] == 'none' and t[4] == 'yes']
    if not pieces: sys.exit(__doc__ if not o.crystal_free else 'no crystal-free pieces in finds.txt yet')
    if any(set(p) - set('0123') or len(p) < 3 for p in pieces): sys.exit('a piece is a string of digits 0 to 3')
    blocks = []
    for p in pieces:
        d = draw(p, o.seconds)
        if d is None: print('cannot be finished in 16 rows:', p, file=sys.stderr); continue
        blocks.append((d[0], f'{p}  {len(p)} columns, needs {d[1]} rows' + ('' if d[2] else ', nothing can be above it')))
    if blocks: print(rle(blocks))
