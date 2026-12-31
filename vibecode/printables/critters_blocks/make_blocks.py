"""Rhombic dodecahedron blocks that run the Critters cellular automaton as they are stacked.

    python make_blocks.py                 six blocks, a base, a peg and a rod, into stl/
    python make_blocks.py --size-mm 24    bigger blocks

Needs numpy and manifold3d. Each block is one 2x2 Margolus block. Seen from above it is a square, and each of its four
top faces covers one cell. The dents underneath are the four cells before the step and the bumps on top are the four
after it: a dome is live and a flat step is dead. A block only sits in the pit between four others, which gives the
half step sideways that the Margolus neighborhood needs. File names give the cells before the step, going round.

Single blocks tip over easily, so there are three ways to join them, which can be used together:

  rods    through a whole row, from the side. They are three-sided, so that they can cross inside a block
  pegs    short, between two neighbors, to make clusters before they are lowered into place
  keys    dropped into the pocket where four blocks meet, and locked in by the next block (only with --keys)

Blocks print upright, on the flat foot, with no supports. Everything is at 45 degrees or steeper
except the small roofs of the dents."""
import argparse
from pathlib import Path

import numpy as np
from manifold3d import Manifold, OpType

HERE = Path(__file__).resolve().parent
LOOSE = 0.4  # room around a rod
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
    """Three-sided rod along x, lying on its wide side as it prints, with the ends narrowed so that it starts easily.

    It is a square rod cut in two from corner to corner, so it fills half of a hole. One can go each way through a
    block, wide side to wide side."""
    end = min(width/3, 1.5)
    square = Manifold.cube((length - 2*end, width, width), True)
    square += Manifold.cube((length, width - end, width - end), True)
    return square.hull().rotate((45, 0, 0)).trim_by_plane((0, 0, 1), 0)


def pin(size=20.0, width=3.0, loose=LOOSE, play=0.1):
    """Solid peg that joins two blocks, lying on a side as it prints.

    It stops short of the middle of each block, so pegs can go into all four sides. It is held only by its fit: play is
    the space left in the hole. The long edges are cut off so that the corners of the hole do not matter."""
    half = size/2 - (width + loose)/np.sqrt(2) - 0.3
    full = width + loose - play
    point = full/3

    def bar(x, w):
        cut = 0.2*w
        end = [(w/2, w/2 - cut), (w/2 - cut, w/2)]
        end = [(sy*y, sz*z) for y, z in end for sy in (-1, 1) for sz in (-1, 1)]
        return [(sx*x, y, z) for y, z in end for sx in (-1, 1)]

    return Manifold.hull_points(np.array(bar(half - point, full) + bar(half, 0.6*full)))


def corner_pins(size, radius, low, high):
    """Four upright pins around the origin, where four blocks meet, one into the corner of each."""
    pins = Manifold()
    for i in range(4):
        pins += Manifold.cylinder(high - low, radius, radius, 32).translate((0.148*size, 0, low)).rotate((0, 0, 90*i))
    return pins


def key(size=20.0, gap=0.15, fit=0.35):
    """Key that ties four blocks together, upside down as it prints. It fills the pocket at the bottom of a pit."""
    half = size/np.sqrt(8)
    top = 0.56*half - gap
    wide, low = top - gap*np.sqrt(2), 0.11*half
    square = [(x, y) for x in (-1, 1) for y in (-1, 1)]
    plug = Manifold.hull_points(np.array([(x*wide, y*wide, top) for x, y in square] +
                                         [(x*low, y*low, low + gap*np.sqrt(2)) for x, y in square]))
    return (plug + corner_pins(size, 0.0575*size - fit/2, -0.1*size, top)).rotate((180, 0, 45))


def block(cells, size=20.0, gap=0.1, clear=0.15, pin_width=3.0, loose=LOOSE, keyed=False):
    """One block, centered on the origin, with its top faces toward +x, +y, -x and -y.

    pin_width 0 leaves out the holes in the sides, and keyed adds the ones in the corners."""
    half = size/np.sqrt(8)
    body = dodecahedron(half, 0.56*half, gap)
    above = Manifold.cube((9*half,)*3, True).translate((0, 0, 4.5*half))
    for i, new in enumerate(critters(cells)):
        body += (peg(new, half) ^ above).rotate((0, 0, 90*i))
    for i, old in enumerate(cells):  # the block below is two halves down and two across, and this is its peg
        body -= peg(old, half, clear).rotate((0, 0, 180)).translate((2*half, 0, -2*half)).rotate((0, 0, 90*i))
    if pin_width:  # two crossing holes through the blank sides, turned on edge so that the roofs are at 45 degrees
        hole = Manifold.cube((3*size, pin_width + loose, pin_width + loose), True).rotate((45, 0, 0))
        body -= hole.rotate((0, 0, 45)) + hole.rotate((0, 0, -45))
    if keyed:
        holes = corner_pins(size, 0.0575*size, -3*half, 3*half).translate((2*half, 0, 0))
        for i in range(4):
            body -= holes.rotate((0, 0, 90*i))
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
    ap.add_argument("--hole-mm", type=float,
                    help="size of the square holes for rods and pegs, 0 for none (default 0.22 of the block)")
    ap.add_argument("--peg-play-mm", type=float, default=0.1, help="space around a peg; less is tighter (default 0.1)")
    ap.add_argument("--keys", action="store_true", help="add small holes in the corners, and make a key for them")
    ap.add_argument("--base", type=int, default=4, help="pits along each side of the base (default 4)")
    ap.add_argument("--out", type=Path, default=HERE/"stl")
    a = ap.parse_args()
    if a.hole_mm is None:
        a.hole_mm = round(0.22*a.size_mm, 1)
    width = a.hole_mm - LOOSE if a.hole_mm else 0  # of a square bar that slides in the hole
    if not (10 <= a.size_mm <= 60 and 1 <= a.base <= 10):
        ap.error("--size-mm has to be 10 to 60 and --base 1 to 10")
    if a.hole_mm and not 1.2 <= a.hole_mm <= 0.27*a.size_mm:
        ap.error("--hole-mm has to be 0, or 1.2 to %.1f for this size" % (0.27*a.size_mm))
    if a.keys and a.size_mm < 16:
        ap.error("--keys needs --size-mm 16 or more; the pins on the key are too thin below that")
    if not -0.2 <= a.peg_play_mm <= 0.6:
        ap.error("--peg-play-mm has to be -0.2 to 0.6")
    a.out.mkdir(parents=True, exist_ok=True)
    for k in KINDS:
        solid = block([int(c) for c in k], a.size_mm, pin_width=width, keyed=a.keys)
        save_stl(a.out/("critters_block_%s.stl" % k), solid.rotate((0, 0, 45)))
    if width:
        save_stl(a.out/"critters_peg.stl", pin(a.size_mm, width, play=a.peg_play_mm))
        save_stl(a.out/"critters_rod.stl", rod(a.base*a.size_mm - 1, width))
    if a.keys:
        save_stl(a.out/"critters_key.stl", key(a.size_mm))
    save_stl(a.out/"critters_base.stl", base(a.base, a.size_mm))


if __name__ == "__main__":
    main()
