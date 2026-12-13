"""Make a LifeHistory RLE sheet from census hits: each window closed off as a finite still life.

Takes the distinct windows (up to mirror image) needing --min-depth or more rows, deepest first, then
narrowest. Each is closed off with the fewest rows below and then, by default, with the fewest added
live cells (MaxSAT). Window cells are marked (LifeHistory states 3 and 4); added cells are ordinary
live cells. Cells forced below the window are marked: live ones as state 5, and with --mark-dead the
forced dead ones as state 2. Windows that cannot be closed off within 12 rows above (and 5 columns each side) are skipped and counted.

Forcing (--forced):
  row     (default) row by row: each row deduced from the two rows above it only (row_forcing.py)
  global  every consistent continuation of 9 rows below agrees on the cell (slower; forced_rows.py)
  none    no marking
Needs pysat (pip install python-sat); run with normal Python, not PyPy.

examples
  python make_sheet.py
  python make_sheet.py --hits hunt_hits3.jsonl --min-depth 6 --out sheet6.rle --max 100 --per-row 5
  python make_sheet.py --min-depth 6 --max-depth 6 --out sheet6.rle
  python make_sheet.py --min-depth 6 --max-depth 6 --mark-dead --out sheet6_forced.rle
  python make_sheet.py --forced global
  python make_sheet.py --no-min-cells"""
import argparse, json, re, sys
from finite import min_below
from mincells import min_cells
from row_forcing import row_forced

def forced_by_rows(w, N=9):
    """row-by-row forcing: (set of forced live, set of forced dead) as (row below 1-based, window column)"""
    rows, _ = row_forced(w, N)
    live = {(i + 1, c) for i, r in enumerate(rows) for c, v in enumerate(r) if v == 1}
    dead = {(i + 1, c) for i, r in enumerate(rows) for c, v in enumerate(r) if v == 0}
    return live, dead
def forced_live(w, N=9):
    """cells below the window that are live in every consistent continuation of N rows:
    set of (k, c) = (row below, 1-based; window column)"""
    from forced_rows import encode           # imported here: only the global mode needs it
    s, var, H = encode(w, N, 'cons')
    if not s.solve(): return set()
    m = set(x for x in s.get_model() if x > 0); out = set()
    for (r, c), x in var.items():
        if x in m and not s.solve(assumptions=[-x]): out.add((r - 1, c))
    return out
def main():
    ap = argparse.ArgumentParser(description="LifeHistory sheet of census hits closed off as still lifes.",
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__.split("examples")[1])
    ap.add_argument('--hits', default='stab_census_hits.jsonl', help="hits file (default stab_census_hits.jsonl)")
    ap.add_argument('--min-depth', type=int, default=7, help="include windows needing at least this many rows (default 7)")
    ap.add_argument('--max-depth', type=int, default=None, help="include windows needing at most this many rows (default: no limit)")
    ap.add_argument('--out', default='sheet.rle', help="output RLE (default sheet.rle)")
    ap.add_argument('--max', type=int, default=200, help="at most this many windows (default 200)")
    ap.add_argument('--per-row', type=int, default=4, help="windows per row of the sheet (default 4)")
    ap.add_argument('--no-min-cells', action='store_true', help="skip the fewest-cells step (faster, bulkier)")
    ap.add_argument('--forced', choices=('row', 'global', 'none'), default='row',
                    help="how forced cells are found: row (default), global, or none")
    ap.add_argument('--mark-dead', action='store_true', help="also mark forced dead cells (state 2; row mode only)")
    ap.add_argument('--no-forced', action='store_true', help="same as --forced none")
    a = ap.parse_args()
    if a.no_forced: a.forced = 'none'
    mismatches = 0
    best = {}
    for line in open(a.hits):
        h = json.loads(line)
        if h['kind'] != 'stab' or h['depth'] < a.min_depth: continue
        if a.max_depth is not None and h['depth'] > a.max_depth: continue
        u = tuple(h['piece']); key = min(u, u[::-1])
        best[key] = max(best.get(key, 0), h['depth'])
    todo = sorted(best, key=lambda u: (-best[u], len(u), u))[:a.max]
    tiles = []; impossible = 0
    for u in todo:
        g = None; D = None
        for U, m in ((3, 3), (4, 3), (5, 4), (8, 4), (12, 5)):
            D, g = min_below(list(u), Dmax=best[u] + 3, U=U, m=m)
            if D is not None: break
        note = "not closed off within 12 rows above"
        if g:
            note = f"closed off with {D} rows below"
            if not a.no_min_cells:
                r = min_cells(list(u), D, U=U, m=m)
                if r: g = r[0]; note += f", {r[1]} added cells"
            if a.forced != 'none':
                if a.forced == 'row': F, X = forced_by_rows(list(u))
                else: F, X = forced_live(list(u)), set()
                if not a.mark_dead: X = set()
                g = [list(row) for row in g]
                for k, c in F:
                    rr, cc = U + 1 + k, m + c
                    if rr < len(g) and g[rr][cc] == 'o': g[rr][cc] = 'F'
                    else: mismatches += 1
                for k, c in X:
                    rr, cc = U + 1 + k, m + c
                    if rr < len(g):
                        if g[rr][cc] == '.': g[rr][cc] = 'x'
                        else: mismatches += 1
                g = ["".join(row) for row in g]
                note += f", {len(F)} forced live" + (f", {len(X)} forced dead" if a.mark_dead else "")
            tiles.append(g)
        else: impossible += 1
        print(f"  width {len(u)}, needs {best[u]}: {note}", flush=True)
    if not tiles: sys.exit("nothing to draw")
    # trim empty rows and columns around each tile
    def trim(g):
        rows = [i for i, r in enumerate(g) if any(ch in 'oO,Fx' for ch in r)]
        g = g[rows[0]:rows[-1] + 1]
        cols = [j for j in range(len(g[0])) if any(r[j] in 'oO,Fx' for r in g)]
        return [r[cols[0]:cols[-1] + 1] for r in g]
    tiles = [trim(g) for g in tiles]
    GAPX, GAPY = 5, 4
    tw = max(len(g[0]) for g in tiles) + GAPX; th = max(len(g) for g in tiles) + GAPY
    nrows = (len(tiles) + a.per_row - 1) // a.per_row; W, H = tw * min(a.per_row, len(tiles)), th * nrows
    grid = [['.'] * W for _ in range(H)]
    for i, g in enumerate(tiles):
        oy, ox = (i // a.per_row) * th, (i % a.per_row) * tw
        for r, row in enumerate(g):
            for c, ch in enumerate(row): grid[oy + r][ox + c] = {'o': 'A', 'O': 'C', ',': 'D', 'F': 'E', 'x': 'B', '.': '.'}[ch]
    live = lambda r, c: 0 <= r < H and 0 <= c < W and grid[r][c] in 'ACE'
    bad = sum(1 for r in range(H) for c in range(W)
              if (lambda n, l: (n in (2, 3)) if l else n != 3)(sum(live(r + dr, c + dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1) if (dr, dc) != (0, 0)), live(r, c)) is False)
    def rle_row(row):
        s = ''
        for m in re.finditer(r'(A+|B+|C+|D+|E+|\.+)', ''.join(row)):
            k = len(m.group()); ch = m.group()[0]; ch = 'b' if ch == '.' else ch
            s += (str(k) if k > 1 else '') + ch
        return re.sub(r'\d*b$', '', s)
    body = '$'.join(rle_row(r) for r in grid) + '!'
    lines, cur = [], ''
    for tok in re.findall(r'\d*[A-Eb$!]', body):
        if len(cur) + len(tok) > 70: lines.append(cur); cur = ''
        cur += tok
    lines.append(cur)
    rng = (f"exactly {a.min_depth}" if a.max_depth == a.min_depth else
           f"{a.min_depth} to {a.max_depth}" if a.max_depth is not None else f"{a.min_depth} or more")
    hdr = [f"#N Windows needing {rng} rows below, closed off as finite still lifes",
           f"#C {len(tiles)} windows from {a.hits}, deepest first, then narrowest"
           + ("." if a.no_min_cells else "; fewest added cells for the fewest rows below."),
           "#C LifeHistory states: 3/4 = the window (live/dead); 1 = added cells;",
           ("#C 5 = cells forced live below the window" + {'row': " (deduced row by row from the two rows above)",
            'global': " (live in every consistent 9-row continuation)", 'none': " (not marked)"}[a.forced]
            + ("; 2 = forced dead." if a.mark_dead and a.forced == 'row' else ".")),
           "#C Made with make_sheet.py.", f"x = {W}, y = {H}, rule = LifeHistory"]
    open(a.out, 'w').write("\n".join(hdr + lines) + "\n")
    print(f"wrote {a.out}: {len(tiles)} still lifes, {impossible} skipped (not closed off within 12 rows above); check: {bad} cells wrong"
          + (f"; WARNING: {mismatches} forced cells disagree with the still life" if mismatches else ""))
if __name__ == "__main__":
    main()
