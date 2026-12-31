"""Flippable half-kites and half-darts for Penrose tilings, with braids sunk into both faces.

    python make_tiles.py                      kite_half.stl and dart_half.stl, into stl/
    python make_tiles.py --side-mm 20         bigger tiles
    python make_tiles.py --depth-mm 0.6       shallower braids

Needs numpy and manifold3d. The side is the short side of either triangle, before the kerf comes off. The long side is
the golden ratio times that. The parts do not all scale the same way:

  braids  scale with the tile. Their depth is set separately.
  kerf    is the space between neighbors, half from each. It stays the same in mm. It shortens the dart's sides
          more than the kite's, so it cannot be had by scaling a finished tile.
  snaps   keep their profile, so they catch and flex the same at every size. Only their length changes, on small
          tiles, to stay clear of the corners.
  seam    has one snap off to one end, with a lip on it so that a pair holds by itself, and a small key at the other,
          so that it does not fit an outer side. With --slide it has a sliding rail instead, with a click-stop: the
          rail has a break in the middle that drops onto a low bump in the channel.

The snaps and the sliding seam are from Paul Callahan's checkered Penrose triangles
(https://www.printables.com/model/1136508-checkered-penrose-tile-triangles), in middle/. The braids are from his
braided flippable triangles. braids.json has the raised parts of each face, for a side of 15 mm. All of them have the
middle seam of the full kite or dart along the y axis, with the tip at the origin."""
import argparse
import json
from pathlib import Path

import numpy as np
from manifold3d import CrossSection, JoinType, Manifold, Mesh

HERE = Path(__file__).resolve().parent
PHI = (1 + 5**0.5)/2
UNIT = 15.0    # side of the tiles in middle/ and braids.json
MIDDLE = 3.0   # their thickness
REACH = 1.75   # a little more than the snaps reach in or out
END = 0.35     # room past each end of a snap, included in the part that is moved
CORNER = 3.0   # ends of the seam, cut to the angle of the corner, which are moved but not stretched
# Sides as (kind, from, to). Outer sides run between the two kinds of corner in Penrose's matching rule.
SIDES = {
    "kite": (("short", "top", "side"), ("long", "tip", "side"), ("kite seam", "tip", "top")),
    "dart": (("short", "wing", "notch"), ("long", "wing", "tip"), ("dart seam", "tip", "notch")),
}
SNAPS = {"short": (4.0, 12.0), "long": (6.0, 18.0)}  # where the snaps start and end on the 15 mm tiles
STOPS = {"kite seam": (11.2, 14.5), "dart seam": (7.0, 10.0)}  # the click-stop, moved but not stretched
BUMP = (6.5, 9.7)  # the bump in the middle of the short snap
LIP = 0.42  # how far the lip on it reaches, across and up
STL = [("normal", "<f4", 3), ("corners", "<f4", (3, 3)), ("extra", "<u2")]


def corners(name, side=UNIT):
    c, s = np.cos(np.pi/5), np.sin(np.pi/5)
    if name == "kite":
        return {"tip": np.zeros(2), "top": np.array([0, PHI*side]), "side": PHI*side*np.array([s, c])}
    return {"tip": np.zeros(2), "notch": np.array([0, side]), "wing": PHI*side*np.array([-s, c])}


def read_stl(path):
    points, index = np.unique(np.fromfile(path, dtype=STL, offset=84)["corners"].reshape(-1, 3), axis=0,
                              return_inverse=True)
    solid = Manifold(Mesh(points.astype(np.float32), index.reshape(-1, 3).astype(np.uint32)))
    if solid.is_empty():
        raise SystemExit("%s is not a closed solid" % path)
    return solid


def save_stl(path, solid):
    mesh = solid.to_mesh()
    points = np.asarray(mesh.vert_properties)[:, :3][np.asarray(mesh.tri_verts)]
    data = np.zeros(len(points), dtype=STL)
    normal = np.cross(points[:, 1] - points[:, 0], points[:, 2] - points[:, 0])
    data["normal"] = normal/np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-12)
    data["corners"] = points
    path.write_bytes(b"Braided Penrose half tile, mm".ljust(80) + np.uint32(len(data)).tobytes() + data.tobytes())


def shape(loops):
    """Cross-section from loops of points, whichever way round they run."""
    out = []
    for loop in loops:
        p = np.array(loop, float)
        q = np.roll(p, -1, 0)
        out.append(p if (p[:, 0]*q[:, 1] - q[:, 0]*p[:, 1]).sum() > 0 else p[::-1])
    return CrossSection(out)


def frame(name, start, end, side):
    """Corner a side starts from, the direction along it, the direction into the tile, and its length."""
    c = corners(name, side)
    length = np.linalg.norm(c[end] - c[start])
    along = (c[end] - c[start])/length
    into = np.array([-along[1], along[0]])
    return c[start], along, into*np.sign(into @ (sum(c.values())/3 - c[start])), length


def outline(name, side, trims):
    """Triangle with an amount trimmed off each side, in the order of SIDES."""
    lines = []
    for (_, start, end), trim in zip(SIDES[name], trims):
        a, _, into, _ = frame(name, start, end, side)
        lines.append((into, into @ a + trim))
    return shape([[np.linalg.solve([lines[i][0], lines[j][0]], [lines[i][1], lines[j][1]])
                   for i, j in ((0, 1), (1, 2), (2, 0))]])


def snap_span(kind, side):
    """Where a snap starts and ends. It keeps its distance from the corners and is never longer than at 15 mm."""
    start, end = SNAPS[kind]
    full = UNIT*(PHI if kind == "long" else 1)
    room = full*side/UNIT - start - (full - end)
    length = min(end - start, room)
    return start + (room - length)/2, start + (room + length)/2


def seam_spans(kind, side):
    """Where the key and the snap on a middle seam start and end.

    The snap sits up by the wide corner. The key is by the tip. It does not hold, but it keeps the tips level, and
    since the outer sides have no groove for it, it keeps the middle from fitting them."""
    name = kind.split()[0]
    end = frame(name, *SIDES[name][2][1:], side)[3] - (3.0 if name == "kite" else 1.7)
    tip = 4.0 if name == "kite" else 2.5
    return (tip, tip + 1.8), (max(tip + 2.5, end - (14.3 if name == "kite" else 7.0)), end)


def lip(start, end, trim, size=LIP):
    """Lip along x on the bump in the middle of a snap. Without it two halves can slide apart at 45 degrees with nothing
    in the way. With it the two lips have to click past each other, and then each sits close behind the other."""
    top, wall = 2.01, 1.13  # height of the bump, and y + z on the slope behind it
    y = wall + size - top
    points = [(y, top), (y, top - size), (y - 0.03, top - size - 0.02), (wall - top - 0.04, top - 0.01),
              (wall - top - 0.04, top)]
    return Manifold.hull_points(np.array([(x, p + trim, z) for x in (start, end) for p, z in points]))


def key(start, end, trim, size=0.75):
    """Key along x with an S-shaped section: a ridge on the lower half of the side and the same shape cut into the upper
    half. Turned over it fits itself, and its slopes are at 45 degrees. Returns the ridge and the groove."""
    def bar(x0, x1, points):
        return Manifold.hull_points(np.array([(x, y, z) for x in (x0, x1) for y, z in points]))
    low, high = MIDDLE/4, 3*MIDDLE/4
    return (bar(start, end, [(trim + 0.02, low - size), (trim - size, low), (trim + 0.02, low + size)]),
            bar(start - 0.2, end + 0.2, [(trim - 0.02, high - size), (trim + size, high), (trim - 0.02, high + size)]))


def smallest_side():
    """Side at which the short snap is down to 5 mm, with 2.2 mm of that left for its hook."""
    return UNIT - (SNAPS["short"][1] - SNAPS["short"][0] - 5)


def middle(name, side=UNIT, kerf=0.15, seam=None, lip_size=LIP):
    """The layer with the snaps. seam is the space in a sliding seam, or None for a seam with a snap and a key."""
    old = {n: read_stl(HERE/"middle"/(n + "_half.stl")) for n in SIDES}
    trims = [(kerf if seam is None or "seam" not in kind else seam)/2 for kind, _, _ in SIDES[name]]
    body = Manifold.extrude(outline(name, side, trims), MIDDLE)
    tabs = []
    # What goes on each side: the side of the old tile to take it from, places along that side, and where they go.
    # Whatever lies between two places is stretched to fit.
    parts = []
    for target, trim in zip(SIDES[name], trims):
        kind = target[0]
        if "seam" not in kind:
            sources = [(target, SNAPS[kind], snap_span(kind, side))]
        elif seam is None:
            sources = [(SIDES["kite"][0], SNAPS["short"], seam_spans(kind, side)[1])]  # it is the closer fit of the two
        else:
            length, new_length = [frame(name, *target[1:], s)[3] for s in (UNIT, side)]
            u, v = STOPS[kind]
            shift = (u + v)/2*(new_length/length - 1)
            past = 2  # at the notch of the dart the channel runs out past the end of the seam
            parts.append((target, target, trim, (0, CORNER, u, v, length - CORNER, length + past),
                          (0, CORNER, u + shift, v + shift, new_length - CORNER, new_length + past)))
            continue
        for source, (u, v), (p, q) in sources:
            parts.append((source, target, trim, (u - END, u, v, v + END), (p - END, p, q, q + END)))
    for (_, *source), (kind, *target), trim, old_x, new_x in parts:
        origin = "kite" if "seam" in kind and seam is None else name
        a, along, into, _ = frame(origin, *source, UNIT)
        b, along2, into2, _ = frame(name, *target, side)

        def local(solid):  # x along the side, y into the tile
            return solid.transform(np.array([[*along, 0, -along @ a], [*into, 0, -into @ a], [0, 0, 1, 0]]))

        def place(solid):
            def move(p):
                p = np.array(p)
                p[:, 0] = np.interp(p[:, 0], old_x, new_x)
                p[:, 1] += trim
                return p
            solid = solid.warp_batch(move)
            return solid.transform(np.array([[along2[0], into2[0], 0, b[0]], [along2[1], into2[1], 0, b[1]],
                                             [0, 0, 1, 0]]))

        def box(y0, y1, x0, x1):
            return Manifold.cube((x1 - x0, y1 - y0, MIDDLE)).translate((x0, y0, 0))

        flat = Manifold.extrude(outline(origin, UNIT, (0, 0, 0)), MIDDLE)
        solid, flat = local(old[origin]), local(flat)
        for x0, x1 in zip(old_x, old_x[1:]):  # one stretch at a time, so that no triangle runs across two
            slot = (box(0, REACH, x0, x1) ^ flat) - solid
            tab = solid ^ box(-REACH, 0.02, x0, x1)
            if not slot.is_empty():
                body -= place(slot)
                body -= place(slot).translate((*(-0.02*into2), 0))  # so that no skin is left on the side
            if not tab.is_empty():
                tabs.append(place(tab))
    if seam is None:
        kind, start, end = SIDES[name][2]
        a, along, into, _ = frame(name, start, end, side)
        turn = np.array([[along[0], into[0], 0, a[0]], [along[1], into[1], 0, a[1]], [0, 0, 1, 0]])
        ridge, groove = [part.transform(turn) for part in key(*seam_spans(kind, side)[0], kerf/2)]
        body -= groove
        ends = np.interp(BUMP, SNAPS["short"], seam_spans(kind, side)[1])
        tabs += [ridge, lip(*ends, kerf/2, lip_size).transform(turn)]
    for tab in tabs:
        body += tab
    body.num_tri()  # work it out now; left for later, the whole tile at once takes too much memory
    return max(body.decompose(), key=lambda s: s.volume())


def half_tile(name, side=UNIT, depth=0.8, kerf=0.2, snap_kerf=0.15, seam=None, lip_size=LIP):
    """One tile as a manifold3d solid, face down on z = 0."""
    braids = json.loads((HERE/"braids.json").read_text())
    face = outline(name, side, (kerf/2,)*3)
    out = middle(name, side, snap_kerf, seam, lip_size).translate((0, 0, depth))
    for which, z in (("top", depth + MIDDLE), ("bottom", 0)):  # sunk 0.01 into the middle, so that they join
        ribs = shape([np.array(p)*side/UNIT for p in braids[name + " " + which]]) ^ face
        out += Manifold.extrude(ribs, depth + 0.01).translate((0, 0, z - (0.01 if z else 0)))
    return out


def assembly_tool(side=UNIT, thick=4.6, notch=4.2):
    """Frame for pushing two halves past the click-stop, after Paul Callahan's. It fits kites and darts.

    The tip stands in a 72 degree notch, which keeps it from breaking, and the posts hold the two side corners. The
    notch is shallow enough to stay below the first snaps."""
    slot = thick + 0.5
    half = PHI*side*np.sin(np.pi/5) + 0.23             # from the middle to the back of the slot in a post
    high = 4 + PHI*side*np.cos(np.pi/5) + side/2       # room for the half that is still up
    x, y = half + 1.5, slot/2 + 1.25
    floor = 4 + notch

    def box(x0, x1, y1, z0, z1):
        return Manifold.cube((x1 - x0, 2*y1, z1 - z0)).translate((x0, -y1, z0))

    tool = box(-x - 1, x + 1, y + 1, 0, 4) + box(-x, x, y, 0, high)
    tool -= box(-half + 4.5, half - 4.5, 2*y, floor, high + 1) + box(-half, half, slot/2, floor, high + 1)
    wide = notch*np.tan(np.pi/5)
    tip = shape([[(0, 4), (wide*1.2, 4 + notch*1.2), (-wide*1.2, 4 + notch*1.2)]])
    return tool - Manifold.extrude(tip, slot).translate((0, 0, -slot/2)).rotate((90, 0, 0))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--side-mm", type=float, default=UNIT, help="short side of the triangles (default 15)")
    ap.add_argument("--depth-mm", type=float, default=0.8, help="depth of the braids on each face (default 0.8)")
    ap.add_argument("--kerf-mm", type=float, default=0.2, help="space between the braided faces (default 0.2)")
    ap.add_argument("--snap-kerf-mm", type=float, default=0.15,
                    help="space between the snap layers; less is tighter (default 0.15)")
    ap.add_argument("--lip-mm", type=float, default=LIP,
                    help="lip on the middle snaps; less is easier to press in (default %g)" % LIP)
    ap.add_argument("--slide", action="store_true", help="sliding middle seams, and a tool for pushing them together")
    ap.add_argument("--slide-kerf-mm", type=float, default=0.15, help="space in a sliding seam (default 0.15)")
    ap.add_argument("--out", type=Path, default=HERE/"stl")
    a = ap.parse_args()
    if not smallest_side() <= a.side_mm <= 60:
        ap.error("--side-mm has to be %g to 60; below that there is no room for the snaps" % smallest_side())
    for option, value, low, high in (("--depth-mm", a.depth_mm, 0.1, 2), ("--kerf-mm", a.kerf_mm, 0, 0.6), (
            "--snap-kerf-mm", a.snap_kerf_mm, 0, 0.4), ("--slide-kerf-mm", a.slide_kerf_mm, 0, 0.3), (
            "--lip-mm", a.lip_mm, 0.3, 0.5)):
        if not low <= value <= high:
            ap.error("%s has to be %g to %g" % (option, low, high))
    if not a.slide and a.side_mm < 13.5:
        ap.error("--side-mm has to be 13.5 or more, or 12 with --slide, so that the snaps fit on the dart")
    a.out.mkdir(parents=True, exist_ok=True)
    seam = a.slide_kerf_mm if a.slide else None
    for name in SIDES:
        save_stl(a.out/(name + "_half.stl"),
                 half_tile(name, a.side_mm, a.depth_mm, a.kerf_mm, a.snap_kerf_mm, seam, a.lip_mm))
    if a.slide:
        save_stl(a.out/"assembly_tool.stl", assembly_tool(a.side_mm, MIDDLE + 2*a.depth_mm))
    print("%g mm thick. Change color at %g mm and again at %g mm." % (
        MIDDLE + 2*a.depth_mm, a.depth_mm, a.depth_mm + MIDDLE))


if __name__ == "__main__":
    main()
