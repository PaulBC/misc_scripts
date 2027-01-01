"""Puts results from any number of machines together, checks every find with a separate SAT solver, and sorts out hidden crystals.

  python combine.py results/*.txt

Prints what was searched and what was found.  Writes finds.txt: one line per different piece, with the rows it needs, whether it has a crystal, the
lowest row where it forces a live cell, how many seeds it turned up in, and its spot: the cells it forces in rows 4 and 5, from the first live one to the last
(o live, . dead, ? not forced; the same name for mirror images).  Finds already in finds.txt are not checked again.  Needs python-sat.
"""
import collections, os, sys
from multiprocessing import Pool
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'hard_seeds'))
from forcing import Below, Forcing, crystal_run, rows_needed

SS = {t for w in ('022110', '231022', '110231') for u in (w, w.translate(str.maketrans('12', '21'))) for t in (u, u[::-1])}   # two S blocks side by side
UPSIDE_DOWN = str.maketrans('12', '21')

def spot(cells, width):
    """name of the biggest forced patch in rows 4 and 5 (patches are separated by a column that is not forced in either row)"""
    rows = [''.join('?' if (r, c) not in cells else '.o'[bool(cells[r, c])] for c in range(width)) for r in (4, 5)]
    patches, start = [], 0
    for c in range(width + 1):
        if c == width or rows[0][c] == rows[1][c] == '?':
            p = [r[start:c] for r in rows]; live = [i for r in p for i, x in enumerate(r) if x == 'o']; start = c + 1
            if live: p = [r[min(live):max(live) + 1] for r in p]; patches.append((len(live), min('/'.join(p), '/'.join(r[::-1] for r in p))))
    return max(patches)[1] if patches else 'nothing'

def check(piece):
    """rows needed whatever is beside it, crystal?, lowest forced live row, can anything be above it?"""
    k = rows_needed(piece, 16)
    f = Forcing(piece, (k or 14) + 2); cells = f.forced() or {}
    def cell(r, c): return bool(int(piece[c]) >> (r + 1) & 1) if r < 1 else cells.get((r, c))
    run, pair = 0, False
    for r in range(-1, 11):
        two = [(cell(r, c), cell(r + 1, c)) for c in range(len(piece))]
        s = ''.join('?' if None in t else str(t[0] + 2 * t[1]) for t in two)
        pair |= any(t in s for t in SS)
        run = max([run] + [crystal_run(p) for p in s.split('?') if len(p) >= 4])
    above = Below(piece.translate(UPSIDE_DOWN), 8, False).sat.solve()
    return piece, k, pair or run >= 8, max([r for (r, c), v in cells.items() if v], default=0), above, spot(cells, len(piece))

if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    size, total, seeds = {}, {}, {}
    for name in sys.argv[1:]:
        for line in open(name):
            t = line.split()
            if not t: continue
            if t[:2] == ['#', 'run']: size[t[3], t[5]] = float(t[9]) / float(t[7])     # how many seeds each refused one stands for; depends on the 6-row table
            elif t[:2] == ['#', 'total']: total[t[3], t[5]] = int(t[7]), float(t[13]) * int(t[15])     # the last total of a run counts
            elif t[0] != '#' and len(t) == 2: seeds[min(t[0], t[0][::-1])] = t[1]
    pieces = collections.Counter(); widths = collections.defaultdict(list)
    for s, p in seeds.items():
        p = '000000' + s + '000000' if p == '-' else p; p = min(p, p[::-1]); pieces[p] += 1; widths[len(s)].append(p)
    known = {}
    if os.path.exists('finds.txt'):
        for line in open('finds.txt'):
            t = line.split()
            if t and t[0] != '#' and (len(t) == 7 or t[2] == 'crystal'): known[t[0]] = (t[0], int(t[1]) if t[1] != '?' else None, t[2] == 'crystal', int(t[3]), t[4] == 'yes', t[6] if len(t) == 7 else '-')   # older files have no spots
    todo = [p for p in pieces if p not in known]
    if todo:
        print('checking', len(todo), 'new pieces ...', flush=True)
        with Pool() as pool:
            for r in pool.imap_unordered(check, todo): known[r[0]] = r
    with open('finds.txt', 'w') as f:
        print('# piece  rows_needed  crystal?  lowest_forced_live_row  possible_above?  times_found  spot', file=f)
        for p in sorted(pieces, key=lambda p: (known[p][2], not known[p][4], -(known[p][1] or 99), len(p), p)):
            _, k, x, low, above, where = known[p]; print(p, k if k is not None else '?', 'crystal' if x else 'none', low, 'yes' if above else 'no', pieces[p], where, file=f)
    for w in sorted({int(a) for a, _ in size}):
        runs = {k: v for k, v in total.items() if int(k[0]) == w}; drawn = sum(v[0] for v in runs.values()); stand_for = sum(v[0] * size[k] for k, v in runs.items())
        print(f'\n{w} columns: {drawn:,} seeds drawn in {sum(v[1] for v in runs.values()):.1f} core-hours')
        good = [known[p] for p in widths[w] if known[p][4]]; bad = len(widths[w]) - len(good)
        for name, x in (('hidden crystal', True), ('no crystal', False)):
            for k in sorted({r[1] for r in good if r[2] == x}, key=lambda k: k or 99):
                n = sum(r[1] == k and r[2] == x for r in good); print(f'   {name}, needs {k} rows: {n}   about 1 in {stand_for / n:.2g} seeds with no crystal in the seed itself' if drawn else f'   {name}, needs {k} rows: {n}')
        if not any(not r[2] for r in good): print('   no crystal: none yet')
        if bad: print(f'   left out, nothing can be above them: {bad}')
    best = [r for r in known.values() if r[0] in pieces and not r[2] and r[4]]
    if best:
        print('\nCrystal-free, deepest first:')
        for r in sorted(best, key=lambda r: (-(r[1] or 99), len(r[0]), r[0])): print('  ', r[1], 'rows', len(r[0]), 'columns', r[0], f'  found {pieces[r[0]]} times' if pieces[r[0]] > 1 else '')
        spots = collections.defaultdict(list); [spots[r[5]].append(r[0]) for r in best]
        print('\nTheir spots (rows 4 and 5):')
        for w, p in sorted(spots.items(), key=lambda x: (-len(x[1]), x[0])): print(f'   {len(p):3} ', w, '  only ' + p[0] if len(p) == 1 else '')
