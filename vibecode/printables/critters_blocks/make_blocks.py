"""Rhombic dodecahedron blocks that run the Critters cellular automaton as they are stacked.

    python make_blocks.py                 six blocks, a base, a peg and a rod, into stl/
    python make_blocks.py --size-mm 24    bigger blocks

Needs numpy and manifold3d. Each block is one 2x2 Margolus block. Seen from above it is a square, and each of its four
top faces covers one cell. The dents underneath are the four cells before the step and the bumps on top are the four
after it: a cone is live and a level step is dead. A block only sits in the pit between four others, which gives the
half step sideways that the Margolus neighborhood needs. File names give the cells before the step, going round.

Single blocks tip over easily, so there are three ways to join them, which can be used together:

  rods    through a whole row, from the side. Each hole has room for two, one above the other, so they can cross
          inside a block, and a waist between them keeps each in its own half
  pegs    short, between two neighbors, to make clusters before they are lowered into place
  keys    dropped into the pocket where four blocks meet, and locked in by the next block (only with --keys)

Blocks print upright, on the flat foot, with no supports. Nothing is flatter than 45 degrees.
"""
import argparse
from pathlib import Path

import numpy as np
from manifold3d import CrossSection, Manifold, OpType

HERE = Path(__file__).resolve().parent
ROOM = 0.35  # space on each side of a rod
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


def peg(live, half, extra=0.0, dent=False):
    """Column whose top is a cell's shape, on the top face toward +x: a cone if live, a level step if dead.

    Neither can be mistaken for the slope of the face from straight above. A dent is the same column with room around it
    and a roof at 45 degrees, so that it prints without bridging."""
    low = -4*half
    if live:
        r, top = 0.38*half + extra, half + 0.42*half + extra*np.sqrt(2)
        tip = 0 if dent else 0.1*half  # blunt on the bump, which leaves room for a rough roof in the dent
        return (Manifold.cylinder(top - r - low, r, r, 64).translate((half, 0, low)) +
                Manifold.cylinder(r - tip, r, tip, 64).translate((half, 0, top - r)))
    x0, x1, y = 1.0*half - extra, 1.31*half + extra, 0.5*half + extra
    top = 1.02*half + extra
    points = [(x, z) for x, z in ((x0, low), (x1, low), (x1, top), (x0, top + (x1 - x0 if dent else 0)))]
    return Manifold.hull_points(np.array([(x, side*y, z) for x, z in points for side in (-1, 1)]))


def diamonds(hole):
    """Half width of the two overlapping diamonds that make a hole, and how far their middles are from its middle."""
    reach = hole/np.sqrt(2)
    return 0.85*reach, 0.4*reach


def bar(outline, length):
    """Bar along x from points (y, z) of its cross-section."""
    points = CrossSection([outline]) if CrossSection([outline]).area() > 0 else CrossSection([outline[::-1]])
    return Manifold.extrude(points, length).translate((0, 0, -length/2)).rotate((90, 0, 90))


def side_hole(length, hole):
    """Hole along x for two rods, one above the other. A blunt notch along each side makes a waist between them that is
    narrower than a rod, which keeps each in its own half. No wall is flatter than 45 degrees."""
    wide, up = diamonds(hole)
    waist, blunt = wide - 0.83*up, 0.17*up
    right = [(0, -up - wide), (wide, -up), (waist, -blunt), (waist, blunt), (wide, up), (0, up + wide)]
    return bar(right + [(-y, z) for y, z in right[-2:0:-1]], length)


def rod(length, hole, room=ROOM):
    """Rod along x in the lower half of a hole. Turned over it fits the upper half, and one can go each way.

    room is the space on each of its sloping sides. The long edges are blunt, since the corners of a printed hole are
    never sharp, and the flat sides of two rods stay clear of each other however far they move."""
    wide, up = diamonds(hole)
    wide -= room*np.sqrt(2)
    flat = up - room*np.sqrt(2) - 0.05  # height of the flat side over the widest part
    end, blunt = min(0.6*wide, 1.5), 0.12*wide

    def ring(x, k):
        half = [(blunt, blunt - wide), (wide - blunt/2, -blunt/2), (wide - blunt/2, min(blunt/2, flat)),
                (wide - max(flat, blunt/2), flat)]
        return [(x, side*y*k, z*k - up) for y, z in half for side in (-1, 1)]

    return Manifold.hull_points(np.array([p for sx in (-1, 1) for p in
                                          ring(sx*(length/2 - end), 1) + ring(sx*length/2, 0.5)]))


def pin(size, hole, room=0.25):
    """Short piece of rod that joins two blocks by its fit alone. It stops short of the middle of each block."""
    return rod(size - 2*diamonds(hole)[0] - 0.6, hole, room)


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


def block(cells, size=20.0, gap=0.1, clear=0.15, hole=5.6, keyed=False):
    """One block, centered on the origin, with its top faces toward +x, +y, -x and -y.

    hole 0 leaves out the holes in the sides, and keyed adds the ones in the corners."""
    half = size/np.sqrt(8)
    body = dodecahedron(half, 0.56*half, gap)
    above = Manifold.cube((9*half,)*3, True).translate((0, 0, 4.5*half))
    for i, new in enumerate(critters(cells)):
        body += (peg(new, half) ^ above).rotate((0, 0, 90*i))
    for i, old in enumerate(cells):  # the block below is two halves down and two across, and this is its peg
        body -= peg(old, half, clear, dent=True).rotate((0, 0, 180)).translate((2*half, 0, -2*half)).rotate((0, 0, 90*i))
    if hole:  # two crossing holes through the blank sides, the same both ways, so that the block can be turned
        across = side_hole(3*size, hole)
        body -= across.rotate((0, 0, 45)) + across.rotate((0, 0, -45))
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
                    help="size of the holes for rods and pegs, 0 for none (default 0.28 of the block)")
    ap.add_argument("--rod-room-mm", type=float, default=ROOM,
                    help="space on each side of a rod; less is tighter (default %g)" % ROOM)
    ap.add_argument("--peg-room-mm", type=float, default=0.25,
                    help="space on each side of a peg; less is tighter (default 0.25)")
    ap.add_argument("--keys", action="store_true", help="add small holes in the corners, and make a key for them")
    ap.add_argument("--base", type=int, default=4, help="pits along each side of the base (default 4)")
    ap.add_argument("--out", type=Path, default=HERE/"stl")
    a = ap.parse_args()
    if a.hole_mm is None:
        a.hole_mm = round(0.28*a.size_mm, 1)
    if not (10 <= a.size_mm <= 60 and 1 <= a.base <= 10):
        ap.error("--size-mm has to be 10 to 60 and --base 1 to 10")
    if a.hole_mm and not 2 <= a.hole_mm <= 0.3*a.size_mm:
        ap.error("--hole-mm has to be 0, or 2 to %.1f for this size" % (0.3*a.size_mm))
    if a.keys and a.size_mm < 16:
        ap.error("--keys needs --size-mm 16 or more; the pins on the key are too thin below that")
    if not (0 <= a.rod_room_mm <= 0.5 and 0 <= a.peg_room_mm <= 0.5):
        ap.error("--rod-room-mm and --peg-room-mm have to be 0 to 0.5")
    a.out.mkdir(parents=True, exist_ok=True)
    for k in KINDS:
        solid = block([int(c) for c in k], a.size_mm, hole=a.hole_mm, keyed=a.keys)
        save_stl(a.out/("critters_block_%s.stl" % k), solid.rotate((0, 0, 45)))
    if a.hole_mm:
        save_stl(a.out/"critters_peg.stl", pin(a.size_mm, a.hole_mm, a.peg_room_mm).rotate((180, 0, 0)))
        save_stl(a.out/"critters_rod.stl", rod(a.base*a.size_mm - 1, a.hole_mm, a.rod_room_mm).rotate((180, 0, 0)))
    if a.keys:
        save_stl(a.out/"critters_key.stl", key(a.size_mm))
    save_stl(a.out/"critters_base.stl", base(a.base, a.size_mm))


if __name__ == "__main__":
    main()
