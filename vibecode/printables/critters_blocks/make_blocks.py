"""Rhombic dodecahedron blocks that run the Critters cellular automaton as they are stacked.

    python make_blocks.py                 six blocks, a base and rods, into stl/
    python make_blocks.py --size-mm 24    bigger blocks

Needs numpy and manifold3d. Each block is one 2x2 Margolus block. Seen from above it is a square, and each of its four
top faces covers one cell. The dents underneath are the four cells before the step and the bumps on top are the four
after it: a dome is live and a flat step is dead. A block only sits in the pit between four others, which gives the
half step sideways that the Margolus neighborhood needs. File names give the cells before the step, going round.

Rods hold each layer together. Drop the blocks in, then slide a square rod through each row from the side. Turn the rods
the other way on the next layer to tie the stack together both ways. The holes cross, so a block can face either way.
Both holes go through the middle, so two whole rods cannot cross in one layer, but two half rods can.

Blocks print upright, on the flat foot, with no supports. Everything is at 45 degrees or steeper
except the small roofs of the dents."""
import argparse
from pathlib import Path

import numpy as np
from manifold3d import Manifold, OpType

HERE = Path(__file__).resolve().parent
KINDS = ("0000", "0001", "0011", "0101", "0111", "1111")  # up to rotation


def critters(cells):
    """New cells of a block. Cells go round the block, so cell i + 2 is opposite cell i."""
    if sum(cells) == 2:
        return tuple(cells)
    new = [1 - c for c in cells]
    return tuple(new[2:] + new[:2]) if sum(cells) == 3 else tuple(new)


def dodecahedron(half, foot, gap):
    """Rhombic dodecahedron with a vertex up, 4*half tall before the top and bottom are cut flat."""
    r = np.sqrt(2)*half - gap
    points = [np.array(v)*r/np.sqrt(2) for v in
              [(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)] +
              [(2, 0, 0), (-2, 0, 0), (0, 2, 0), (0, -2, 0), (0, 0, 2), (0, 0, -2)]]
    cut = 2*half - foot
    return Manifold.hull_points(np.array(points)) ^ Manifold.cube((9*half, 9*half, 2*cut), True)


def peg(live, half, extra=0.0):
    """Column whose top is a cell's shape, on the top face toward +x: a dome if live, a level step if dead.

    Neither top is parallel to the face, so both can be seen from straight above."""
    low = -4*half
    if live:
        r, ball = 0.39*half + extra, 0.45*half + extra
        top = Manifold.sphere(ball, 64).translate((half, 0, half))
        top += Manifold.cylinder(half - low, ball, ball, 64).translate((half, 0, low))
        return top ^ Manifold.cylinder(6*half, r, r, 64).translate((half, 0, low))
    size = np.array([0.32*half, 1.3*half, 1.19*half - low]) + [2*extra, 2*extra, extra]
    return Manifold.cube(size).translate((half - size[0]/2, -size[1]/2, low))


def rod(length, width):
    """Square rod along x, lying on a side as it prints, with the ends narrowed so that it starts easily."""
    end = min(width/3, 1.5)
    tip = Manifold.cube((length, width - 2*end/2, width - 2*end/2), True)
    return (Manifold.cube((length - 2*end, width, width), True) + tip).hull()


def half_rod(length, width):
    """Rod cut in two from corner to corner, lying on the cut. One each way can cross inside a block, cut to cut."""
    return rod(length, width).rotate((45, 0, 0)).trim_by_plane((0, 0, 1), 0)


def block(cells, size=20.0, gap=0.1, clear=0.15, rod_width=3.0, loose=0.4):
    """One block, centered on the origin, with its top faces toward +x, +y, -x and -y. rod_width 0 means no holes."""
    half = size/np.sqrt(8)
    body = dodecahedron(half, 0.56*half, gap)
    above = Manifold.cube((9*half,)*3, True).translate((0, 0, 4.5*half))
    for i, new in enumerate(critters(cells)):
        body += (peg(new, half) ^ above).rotate((0, 0, 90*i))
    for i, old in enumerate(cells):  # the block below is two halves down and two across, and this is its peg
        body -= peg(old, half, clear).rotate((0, 0, 180)).translate((2*half, 0, -2*half)).rotate((0, 0, 90*i))
    if rod_width:  # two crossing holes through the blank sides, turned on edge so that the roofs are at 45 degrees
        hole = Manifold.cube((3*size, rod_width + loose, rod_width + loose), True).rotate((45, 0, 0))
        body -= hole.rotate((0, 0, 45)) + hole.rotate((0, 0, -45))
    return body


def base(n, size=20.0, gap=0.1):
    """Tray with n x n pits for the first layer."""
    half = size/np.sqrt(8)
    bottom, top = -2*half + 0.56*half - 1.2, -0.75*half
    tray = Manifold.cube((n*size, n*size, top - bottom)).translate((-size/2, -size/2, bottom))
    pit = dodecahedron(half, 0.56*half, -gap).rotate((0, 0, 45))
    return tray - Manifold.batch_boolean([pit.translate((i*size, j*size, 0)) for i in range(n) for j in range(n)],
                                         OpType.Add)


def save_stl(path, solid):
    mesh = solid.to_mesh()
    corners = np.asarray(mesh.vert_properties)[:, :3][np.asarray(mesh.tri_verts)]
    corners = corners - [0, 0, corners[:, :, 2].min()]
    data = np.zeros(len(corners), dtype=[("normal", "<f4", 3), ("corners", "<f4", (3, 3)), ("extra", "<u2")])
    normal = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
    data["normal"] = normal/np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-12)
    data["corners"] = corners
    path.write_bytes(b"Critters block, mm".ljust(80) + np.uint32(len(data)).tobytes() + data.tobytes())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--size-mm", type=float, default=20, help="width of a block, two cells (default 20)")
    ap.add_argument("--rod-mm", type=float, default=3, help="width of the square rods, 0 for no holes (default 3)")
    ap.add_argument("--base", type=int, default=4, help="pits along each side of the base (default 4)")
    ap.add_argument("--out", type=Path, default=HERE/"stl")
    a = ap.parse_args()
    if not (10 <= a.size_mm <= 60 and 1 <= a.base <= 10 and 0 <= a.rod_mm <= 0.25*a.size_mm):
        ap.error("--size-mm has to be 10 to 60, --base 1 to 10, and --rod-mm up to a quarter of the size")
    a.out.mkdir(parents=True, exist_ok=True)
    for k in KINDS:
        solid = block([int(c) for c in k], a.size_mm, rod_width=a.rod_mm)
        save_stl(a.out/("critters_block_%s.stl" % k), solid.rotate((0, 0, 45)))
    if a.rod_mm:
        save_stl(a.out/"critters_rod.stl", rod(a.base*a.size_mm - 1, a.rod_mm))
        save_stl(a.out/"critters_half_rod.stl", half_rod(a.base*a.size_mm - 1, a.rod_mm))
    save_stl(a.out/"critters_base.stl", base(a.base, a.size_mm))


if __name__ == "__main__":
    main()
