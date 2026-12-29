"""Check that the snap tiles fit where they should and nowhere else. Needs numpy, Pillow and manifold3d.

    python check_snaps.py
    python check_snaps.py --loosen-mm 0.05

Every tile is placed to the right of and below every other one, facing the same way and turned. Matching sides must
not overlap by more than a light squeeze, and must slide straight together. All the others must collide. The first
layer of each tile must also be all in one piece, since small loose parts don't stick to the bed."""
import argparse
from itertools import product

from height_tiles import COLORS, outline, snap_solid
from tiles import load

SIZE, BASE, BUTTON, RELIEF, FILLET = 28.0, 3.0, 3.8, 1.0, 0.5
SQUEEZE, COLLIDE = 1.0, 3.0  # cubic mm


def turned(tile, quarters):
    return tile.translate((-SIZE/2, -SIZE/2, 0)).rotate((0, 0, -90*quarters)).translate((SIZE/2, SIZE/2, 0))


def overlap(a, b, way, apart=0.0):
    x, y = (SIZE + apart, 0) if way == "right" else (0, -SIZE - apart)
    return (a ^ b.translate((x, y, 0))).volume()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--gap-mm", type=float, default=0.2)
    ap.add_argument("--loosen-mm", type=float, default=0)
    a = ap.parse_args()
    side = outline(BUTTON, BASE, RELIEF, FILLET, "flat")
    live = load()[0]
    tiles = {k: snap_solid(live[k], COLORS[k], SIZE, BASE, a.gap_mm, a.loosen_mm, side, k) for k in live}
    loose = [k for k in tiles if len(tiles[k].slice(0.1).decompose()) > 1]
    assert not loose, "loose parts on the first layer of tiles %s" % loose
    fit, wrong, spun = [], [], []
    for p, q, way in product(tiles, tiles, ("right", "below")):
        match = COLORS[p][1] == COLORS[q][3] if way == "right" else COLORS[p][2] == COLORS[q][0]
        (fit if match else wrong).append(overlap(tiles[p], tiles[q], way))
        if match and a.loosen_mm >= 0:
            assert all(overlap(tiles[p], tiles[q], way, d) < 1e-6 for d in (0.05, 0.3, 0.8, 1.3)), (p, q, way)
        spun += [overlap(tiles[p], turned(tiles[q], n), way) for n in (1, 2, 3)]
    assert max(fit) < SQUEEZE and min(wrong) > COLLIDE and min(spun) > COLLIDE, (max(fit), min(wrong), min(spun))
    print("%d matching pairs of sides close. %d with different colors and %d with a turned tile collide."
          % (len(fit), len(wrong), len(spun)))


if __name__ == "__main__":
    main()
