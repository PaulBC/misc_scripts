"""Check that the half tiles join only the right way. Needs numpy and manifold3d.

    python check.py
    python check.py --side-mm 20 --depth-mm 0.8

Every side is put against every side of the same length, with the neighbor turned over and not. Only two sides of the
same kind, with one tile turned over, may close; everything else has to collide."""
import argparse

import numpy as np

from make_tiles import MIDDLE, SIDES, UNIT, corners, half_tile


def pose(name, kind, over, thick, side):
    """Rotation and shift that put a side of a tile on the x axis from the origin, tile above the axis (y > 0)."""
    _, start, end = next(s for s in SIDES[name] if s[0] == kind)
    flat = np.diag([-1.0, 1, -1]) if over else np.eye(3)
    points = {k: flat @ np.array([*v, 0.0]) for k, v in corners(name, side).items()}
    p, q, third = points[start], points[end], next(points[k] for k in points if k not in (start, end))
    return flat, p, q, third, thick if over else 0


def place(solid, name, kind, over, thick, side, above, apart=0.0):
    flat, p, q, third, lift = pose(name, kind, over, thick, side)
    best = None
    for a, b in ((p, q), (q, p)):  # run the side left to right with the tile on the wanted side of it
        d = (b - a)/np.linalg.norm(b - a)
        turn = np.array([[d[0], d[1], 0], [-d[1], d[0], 0], [0, 0, 1]])
        if ((turn @ (third - a))[1] > 0) == above:
            best, forward = np.column_stack([turn @ flat, turn @ -a]), a is p
    best[1, 3] += apart if above else -apart
    best[2, 3] += lift
    return solid.transform(best), forward


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--side-mm", type=float, default=UNIT)
    ap.add_argument("--depth-mm", type=float, default=0.6)
    a = ap.parse_args()
    thick = MIDDLE + 2*a.depth_mm
    tiles = {n: half_tile(n, a.side_mm, a.depth_mm) for n in SIDES}
    loose = {n: len(t.decompose()) for n, t in tiles.items()}
    assert set(loose.values()) == {1}, loose
    side = a.side_mm
    lengths = {(n, k): round(float(np.linalg.norm(np.subtract(corners(n, side)[p], corners(n, side)[q]))), 3)
               for n in SIDES for k, p, q in SIDES[n]}
    good, bad = [], []
    for (n, k), length in lengths.items():
        for (m, j), other in lengths.items():
            if other != length:
                continue
            for over in (True, False):
                t, _ = place(tiles[n], n, k, False, thick, side, True)
                b, _ = place(tiles[m], m, j, over, thick, side, False)
                hit = (t ^ b).volume()
                if k == j and over:
                    good.append((hit, n, m, k))
                    c, _ = place(tiles[m], m, j, over, thick, side, False, 0.2)  # tight at first, clear 0.2 mm apart
                    assert (t ^ c).volume() < 0.01, (n, m, k)
                else:
                    bad.append((hit, n, k, m, j, "over" if over else "same face"))
    print("closest to colliding when right: %.2f mm3 %s" % max(good)[:2])
    print("least collision when wrong: %.2f mm3, %s" % (min(bad)[0], min(bad)[1:]))
    # the seam touches all along its length, so a little overlap there is intended
    assert max(good)[0] < 0.04*side and min(bad)[0] > 2
    print("%d right ways to join close, %d wrong ones collide." % (len(good), len(bad)))


if __name__ == "__main__":
    main()
