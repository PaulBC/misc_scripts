"""Make a finite still life from the 7x7 Life versions of the Jeandel-Rao Wang tiles.

    python make_patch.py 12 8 > patch.rle            12 x 8 tiles, plus a border
    python make_patch.py 12 8 --seed 5 > patch.rle   a different random patch
    python make_patch.py --catalog > tiles.rle       all 31 tiles, spaced apart

Writes LifeHistory RLE for Golly. Standard library only. Every patch is checked against Life's rules
before it is written. Tilings are found by simple backtracking: instant up to about 12 x 8, slow well
beyond that."""
import argparse
import random
import re
import sys

from tiles import COLORS as C, N, load, still_life

STYLES = ("A.", "CB", "ED")  # (live, dead) LifeHistory states: checkerboard, checkerboard, border


def fill(w, h, rng, limit=200000):
    """A random valid tiling, as rows of tile numbers, or None if it takes too many steps."""
    grid, todo, steps = [], [], 0
    while len(grid) < w*h:
        if len(todo) == len(grid):
            i = len(grid)
            ok = [k for k in C if (i % w == 0 or C[grid[i-1]][1] == C[k][3])
                  and (i < w or C[grid[i-w]][2] == C[k][0])]
            rng.shuffle(ok)
            todo.append(ok)
        if todo[-1]:
            grid.append(todo[-1].pop())
        else:
            todo.pop()
            if not grid:
                return None
            grid.pop()
        steps += 1
        if steps > limit:
            return None
    return [grid[r*w:r*w+w] for r in range(h)]


def frame(rows, tiles, border):
    """Pieces (column, row, live cells, style) for a tiling with its border."""
    h, w = len(rows), len(rows[0])
    p = [(i+1, j+1, tiles[rows[j][i]], (i+j) % 2) for j in range(h) for i in range(w)]
    for i in range(w):
        p.append((i+1, 0, border["top %d" % C[rows[0][i]][0]], 2))
        p.append((i+1, h+1, border["bottom %d" % C[rows[-1][i]][2]], 2))
    for j in range(h):
        p.append((0, j+1, border["left %d" % C[rows[j][0]][3]], 2))
        p.append((w+1, j+1, border["right %d" % C[rows[j][-1]][1]], 2))
    return p + [(0, 0, border["TL"], 2), (w+1, 0, border["TR"], 2),
                (0, h+1, border["BL"], 2), (w+1, h+1, border["BR"], 2)]


def rle(pieces, w, h, comments, pitch=N):
    grid = [["."]*w for _ in range(h)]
    for px, py, live, style in pieces:
        for y in range(N):
            for x in range(N):
                grid[pitch*py+y][pitch*px+x] = STYLES[style][(x, y) not in live]
    run = lambda m: (str(len(m.group())) if len(m.group()) > 1 else "") + m.group()[0]
    text = "$".join(re.sub(r"\d*\.$", "", re.sub(r"(.)\1*", run, "".join(r))) for r in grid) + "!"
    text = re.sub(r"\$\$+", lambda m: "%d$" % len(m.group()), text)
    lines = [""]
    for item in re.findall(r"\d*[.A-F$!]", text):  # break lines only between items
        if len(lines[-1]) + len(item) > 70:
            lines.append("")
        lines[-1] += item
    return "\n".join(comments + ["x = %d, y = %d, rule = LifeHistory" % (w, h)] + lines)


def catalog(tiles, border):
    p = [(k % 6, k // 6, tiles[k], k % 2) for k in tiles]
    for r, side in enumerate(("top", "right", "bottom", "left")):
        p += [(c, 3+r, border["%s %d" % (side, c)], 2) for c in range(4)]
    return p + [(4+i % 2, 3+i//2, border[q], 2) for i, q in enumerate(("TL", "TR", "BL", "BR"))]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("width", type=int, nargs="?", help="in tiles, not counting the border")
    ap.add_argument("height", type=int, nargs="?")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--catalog", action="store_true", help="write all the tiles instead of a patch")
    ap.add_argument("--grid-only", action="store_true", help="use the first set (single-cell corners)")
    a = ap.parse_args()
    tiles, border = load(a.grid_only)
    name = "grid-only" if a.grid_only else "self-aligning"
    if a.catalog:
        print(rle(catalog(tiles, border), 52, 61, [
            "#N 7x7 Life versions of the Jeandel-Rao Wang tiles (%s set), with border tiles" % name,
            "#C Rows 1-2: tiles 0-5, then 6-10.",
            "#C Rows 4-7: border tiles for the top, right, bottom and left, colors 0-3.",
            "#C Last two columns of rows 4-5: corner pieces TL, TR, then BL, BR.",
            "#C A catalog, not stable as shown."], pitch=9))
        return
    if not a.width or not a.height or min(a.width, a.height) < 1:
        ap.error("give a width and a height, or --catalog")
    rng = random.Random(a.seed)
    rows = next((r for r in (fill(a.width, a.height, rng) for _ in range(200)) if r), None)
    if not rows:
        sys.exit("No tiling found in time. Try another seed or a smaller size.")
    pieces = frame(rows, tiles, border)
    live = {(N*px+x, N*py+y) for px, py, t, _ in pieces for x, y in t}
    assert still_life(live)
    print(rle(pieces, N*(a.width+2), N*(a.height+2), [
        "#N %d x %d patch of 7x7 Jeandel-Rao Life tiles (%s set), with border" % (a.width, a.height, name)]))
    print("Still life, %d cells" % len(live), file=sys.stderr)


if __name__ == "__main__":
    main()
