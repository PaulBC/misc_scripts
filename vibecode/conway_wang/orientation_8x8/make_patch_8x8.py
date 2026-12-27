"""Make a framed patch of the 8x8 tiles, as LifeHistory RLE. Standard library only.

    python make_patch_8x8.py 9 5 > patch.rle
    python make_patch_8x8.py 9 5 --turn 5 3 1 > turned.rle    turn the tile in column 5, row 3 clockwise once
    python make_patch_8x8.py --catalog > tiles.rle"""
import argparse
import random
import sys

import common
import make_patch as m

m.N = common.N  # the parent script's helpers read the tile size from here


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("width", type=int, nargs="?")
    ap.add_argument("height", type=int, nargs="?")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--turn", type=int, nargs=3, metavar=("COLUMN", "ROW", "TURNS"), help="counted from 1")
    ap.add_argument("--catalog", action="store_true")
    a = ap.parse_args()
    n = common.N
    if a.catalog:
        print(m.rle(m.catalog(common.tiles, common.border), 6*(n+2)-2, 7*(n+2)-2, [
            "#N 8x8 Jeandel-Rao Life tiles that reject turned or flipped neighbors, with border tiles",
            "#C Rows 1-2: tiles 0-5, then 6-10. Rows 4-7: border tiles for the top, right, bottom and left, colors 0-3.",
            "#C Last two columns of rows 4-5: corner pieces TL, TR, then BL, BR.",
            "#C A catalog, not stable as shown."], pitch=n+2))
        return
    if not a.width or not a.height or min(a.width, a.height) < 1:
        ap.error("give a width and a height, or --catalog")
    rng = random.Random(a.seed)
    rows = next((r for r in (m.fill(a.width, a.height, rng) for _ in range(200)) if r), None)
    if not rows:
        sys.exit("No tiling found in time. Try another seed or a smaller size.")
    pieces, title = m.frame(rows, common.tiles, common.border), "%d x %d patch of 8x8 tiles" % (a.width, a.height)
    if a.turn:
        col, row, turns = a.turn
        if not (1 <= col <= a.width and 1 <= row <= a.height):
            ap.error("--turn is outside the patch")
        pieces = [(x, y, common.turn(t, turns), s) if (x, y) == (col, row) else (x, y, t, s) for x, y, t, s in pieces]
        title += ", with the tile in column %d, row %d turned" % (col, row)
    live = {(n*px+x, n*py+y) for px, py, t, _ in pieces for x, y in t}
    still = common.parent.still_life(live)
    assert still or a.turn
    print(m.rle(pieces, n*(a.width+2), n*(a.height+2), ["#N " + title]))
    print("%s, %d cells" % ("Still life" if still else "Not a still life", len(live)), file=sys.stderr)


if __name__ == "__main__":
    main()
