"""Heightmaps or STL files of the 7x7 tiles for 3D printing: each live cell is a round button. Needs numpy and Pillow.

    python height_tiles.py                         one PNG per tile, into heightmaps/
    python height_tiles.py --stl                   one STL per tile, into stl/
    python height_tiles.py --snaps                 STLs that snap together, into stl_snaps/ (needs manifold3d)
    python height_tiles.py --profile round         domes instead of flat buttons
    python height_tiles.py --tile-mm 35 --base-mm 3 --relief-mm 1
    python height_tiles.py --patch 9 5 --out .     a whole patch as one heightmap (no border)

STL files are in mm, built from true circles rather than pixels. Each is one closed solid with a flat underside at
z = 0, right way up as seen from above, with its lower left corner at the origin.

With --snaps the tiles are 3 mm thick with 1 mm buttons, and trimmed by half of --gap-mm on every side, but still
repeat every --tile-mm. Each side has a snap, which only lets tiles face the same way, and a loose key whose
position gives the color, so sides that don't match won't close. The underside has the tile number, underlined, in
the middle and the color of each side next to it, upright when you turn the tile over like a page. If the snaps
are too tight, try --loosen-mm 0.05. check_snaps.py checks the fit.

Heightmaps are grayscale, 16-bit unless you ask for --bits 8. Black is the underside of the tile and white is the
top of a button, so white is --base-mm plus --relief-mm high. By default that is 2.4 + 0.6 = 3 mm, and the
background is 80% gray. Import with black at 0 and don't let the converter stretch the contrast, or the base is
lost. Tiles are the right way up as seen from above, and every image covers exactly one tile, edge to edge. The
sizes are stored in each PNG."""
import argparse
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, PngImagePlugin

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # the tiles are in the parent directory

from make_patch import fill  # noqa: E402
from tiles import COLORS, N, load  # noqa: E402


def button(px, cell_mm, diameter, relief, fillet, profile):
    """Heights in [0, 1] for one live cell, px pixels square."""
    mm = (np.arange(px) + 0.5)*cell_mm/px - cell_mm/2
    r = np.hypot(*np.meshgrid(mm, mm))
    inside = diameter/2 - r  # distance in from the rim
    if profile == "round":  # spherical cap
        a = diameter/2
        ball = (a*a + relief*relief)/(2*relief)
        z = np.sqrt(np.clip(ball*ball - r*r, 0, None)) - (ball - relief)
    else:  # flat top, quarter-circle fillet, straight wall below it if the relief is deeper than the fillet
        u = np.clip(fillet - inside, 0, fillet)
        z = relief - fillet + np.sqrt(fillet*fillet - u*u)
    return np.where(inside > 0, np.clip(z/relief, 0, 1), 0)


def tile_height(live, stamp):
    px = len(stamp)
    h = np.full((N*px, N*px), stamp[0, 0])  # the corner of a cell is always background
    for x, y in live:
        h[y*px:(y+1)*px, x*px:(x+1)*px] = stamp
    return h


def save(path, h, info, bits):
    meta = PngImagePlugin.PngInfo()
    for k, v in info.items():
        meta.add_text(k, str(v))
    kind = np.uint8 if bits == 8 else np.uint16
    Image.fromarray((np.clip(h, 0, 1)*(2**bits - 1) + 0.5).astype(kind)).save(path, pnginfo=meta)


def outline(diameter, base, relief, fillet, profile, steps=8):
    """The side of a button as (radius, z) from its rim up to its center."""
    a = diameter/2
    if profile == "round":
        ball = (a*a + relief*relief)/(2*relief)
        t = np.linspace(np.arcsin(min(a/ball, 1)), 0, 2*steps + 1)
        pts = [(ball*np.sin(u), base + relief - ball + ball*np.cos(u)) for u in t]
        pts[0] = (a, base)
    else:
        t = np.linspace(0, np.pi/2, steps + 1) if fillet > 0 else [np.pi/2]
        pts = [(a - fillet + fillet*np.cos(u), base + relief - fillet + fillet*np.sin(u)) for u in t]
        if relief > fillet or fillet == 0:
            pts.insert(0, (a, base))
    return [p for p in pts if p[0] > 1e-9] + [(0.0, base + relief)]


def cell_top(cell, base, side=None, segments=64):
    """Triangles for the top of one cell, centered on the origin: a plain square, or a square with a button."""
    s = cell/2
    corner = [(s, -s, base), (s, s, base), (-s, s, base), (-s, -s, base)]
    if side is None:
        return [(corner[0], corner[1], corner[2]), (corner[0], corner[2], corner[3])]
    angle = [np.pi/4*(8*i/segments - 1) for i in range(segments)]
    ring = [[(r*np.cos(t), r*np.sin(t), z) for t in angle] for r, z in side[:-1]]
    peak = (0.0, 0.0, side[-1][1])
    out, quarter = [], segments//4
    for i in range(segments):  # the flat part, from the corners of the square to the rim
        q, j = divmod(i, quarter)
        c = corner[q] if j < quarter//2 else corner[(q+1) % 4]
        out.append((c, ring[0][(i+1) % segments], ring[0][i]))
        if j == quarter//2:
            out.append((corner[q], c, ring[0][i]))
    for i in range(segments):
        k = (i+1) % segments
        for lo, hi in zip(ring, ring[1:]):
            out += [(lo[i], lo[k], hi[k]), (lo[i], hi[k], hi[i])]
        out.append((ring[-1][i], ring[-1][k], peak))
    return out


def solid(live, w, h, cell, base, side):
    """Triangles, in mm, for a w x h block of cells."""
    dead, button_top = np.array(cell_top(cell, base)), np.array(cell_top(cell, base, side))
    under = np.array(cell_top(cell, 0))[:, ::-1]
    parts = []
    for y in range(h):
        for x in range(w):
            middle = np.array([(x + 0.5)*cell, (h - y - 0.5)*cell, 0])  # y runs up in an STL
            parts += [(button_top if (x, y) in live else dead) + middle, under + middle]
    rim = [(x, 0) for x in range(w)] + [(w, y) for y in range(h)]
    rim += [(x, h) for x in range(w, 0, -1)] + [(0, y) for y in range(h, 0, -1)]
    walls = []
    for (x0, y0), (x1, y1) in zip(rim, rim[1:] + rim[:1]):
        a, b, c, d = [(x*cell, y*cell, z) for x, y, z in ((x0, y0, 0), (x1, y1, 0), (x1, y1, base), (x0, y0, base))]
        walls += [(a, b, c), (a, c, d)]
    return np.concatenate(parts + [np.array(walls)])


# Snaps and keys. Sizes in mm, from hand-made tiles that work. Positions run left to right or top to bottom.
SNAP_AT = {"right": 14.0, "left": 14.0, "top": 16.0, "bottom": 16.0}  # center of the snap, on a 28 mm side
KEY_AT = {"right": (4.0, 8.7, 19.3, 24.0), "top": (4.0, 8.7, 21.3, 24.6)}  # center of the key for colors 0-3
KEY_AT["left"], KEY_AT["bottom"] = KEY_AT["right"], KEY_AT["top"]
TAB_DEEP, SOCKET_DEEP = 1.42, 1.39  # past the line where two tiles meet; the ridge is at half the thickness
OUTER_TABS, OUTER_SOCKET = ((-2.15, -0.75), (0.75, 2.15)), (-0.85, 0.85)  # right and bottom
INNER_TAB, INNER_SOCKETS = (-0.74, 0.74), ((-2.35, -0.64), (0.64, 2.35))  # left and top
KEY_TAB, KEY_SOCKET = (-1.4, 1.4), (-1.7, 1.7)


def side_parts(side, color):
    """Tabs and sockets of one side, as (start, end) along it."""
    at, key = SNAP_AT[side], KEY_AT[side][color]
    if side in ("right", "bottom"):
        tabs, sockets, keys = OUTER_TABS, (OUTER_SOCKET,), (KEY_TAB,)
    else:
        tabs, sockets, keys = (INNER_TAB,), INNER_SOCKETS, ()
    tabs = [(at + a, at + b) for a, b in tabs]
    sockets = [(at + a, at + b) for a, b in sockets]
    if keys:
        return tabs, [(key + a, key + b) for a, b in keys], sockets
    return tabs, [], sockets + [(key + a, key + b) for a, b in (KEY_SOCKET,)]


# Closed loops have a gap (capital letters), like a stencil. Otherwise the middle of a 6 or a 0 is a tiny island on the
# first layer, held only by the bed.
SEGMENTS = dict(zip("0123456789", "aBCdEF i abged abgcd fgbc afgcd afgeDc abc AbcDefg Abcdfg".split()))
STENCIL_GAP = 1.0
GROOVE = 0.6  # depth of the straight sides, in mm; above that the groove closes at 45 degrees, so nothing is bridged


def digit_bars(text, x, y, width, height, stroke):
    """Seven-segment digits centered on (x, y), as rectangles (x0, y0, x1, y1)."""
    w, h, t = width, height, stroke
    shape = {"a": (0, h-t, w, h), "g": (0, (h-t)/2, w, (h+t)/2), "d": (0, 0, w, t),
             "f": (0, h/2-t/2, t, h), "b": (w-t, h/2-t/2, w, h), "e": (0, 0, t, h/2+t/2), "c": (w-t, 0, w, h/2+t/2),
             "i": (w/2 - 0.75*t, 0, w/2 + 0.75*t, h)}  # a lone stroke prints narrow, so it is wider
    cut = STENCIL_GAP/2
    for k in "AD":  # a gap in the middle of the top or bottom
        x0, y0, x1, y1 = shape[k.lower()]
        shape[k] = [(x0, y0, w/2 - cut, y1), (w/2 + cut, y0, x1, y1)]
    for k in "BF":  # a gap halfway up the sides
        shape[k] = [(shape[k.lower()][0], h/2 + cut, shape[k.lower()][2], h)]
    for k in "CE":
        shape[k] = [(shape[k.lower()][0], 0, shape[k.lower()][2], h/2 - cut)]
    step = w + 1.3*t
    left = x - (step*len(text) - 1.3*t)/2
    return [(left + i*step + a, y - h/2 + b, left + i*step + c, y - h/2 + d)
            for i, ch in enumerate(text) for k in SEGMENTS[ch]
            for a, b, c, d in (shape[k] if k.isupper() else [shape[k]])]


def groove(a, b, c, d):
    """Corners of the solid to cut for a rectangle: straight sides, then a 45 degree roof."""
    half = min(c - a, d - b)/2
    top = [(x, y, GROOVE + half) for x in (a + half, c - half) for y in (b + half, d - half)]
    return [(x, y, z) for x in (a, c) for y in (b, d) for z in (-1, GROOVE)] + top


def underside(number, colors, size):
    """Rectangles to engrave, as seen from above, so mirrored left to right."""
    m, far = size/2, size - 5.2
    bars = digit_bars(str(number), m, m + 0.3, 5.2, 7, 1.1)
    half = 2.6 if number < 10 else 5.9
    bars.append((m - half, m - 5.1, m + half, m - 4.2))
    for color, (x, y) in zip(colors, ((m, far), (5.2, m), (m, 5.2), (far, m))):  # as seen from below
        bars += digit_bars(str(color), x, y, 3, 5, 0.9)
    return [(size - c, b, size - a, d) for a, b, c, d in bars]


def snap_solid(live, colors, size, base, gap, loosen, button_side, number=None):
    """One tile with snaps and keys, as a manifold3d solid."""
    from manifold3d import CrossSection, Manifold
    cell, mid, trim = size/N, base/2, gap/2
    place = {"right": lambda u, v: (size + v, size - u), "left": lambda u, v: (-v, size - u),
             "top": lambda u, v: (u, size + v), "bottom": lambda u, v: (u, -v)}

    def prism(side, span, profile):  # profile is a convex outline of (distance outward, z)
        return Manifold.hull_points([(*place[side](u, v), z) for u in span for v, z in profile])

    body = Manifold.cube((size - gap, size - gap, base)).translate((trim, trim, 0))
    column = Manifold.cube((size - gap, size - gap, base + button_side[-1][1])).translate((trim, trim, 0))
    ring = CrossSection([[(0, base - 0.5), (button_side[0][0], base - 0.5)] + list(button_side)])
    one = Manifold.revolve(ring, 64)
    buttons = [one.translate(((x + 0.5)*cell, (N - y - 0.5)*cell, 0)) for x, y in sorted(live)]
    out = body + (Manifold.batch_boolean(buttons, _add()) ^ column)
    deep, hollow = min(TAB_DEEP, mid - 0.08), min(SOCKET_DEEP, mid - 0.11)
    wedge = [(deep, mid), (0, mid - deep), (0, mid + deep), (-1, mid - deep), (-1, mid + deep)]
    notch = [(-hollow, mid), (0.11, mid - hollow - 0.11), (0.11, mid + hollow + 0.11)]
    cuts = []
    for side, color in zip(("top", "right", "bottom", "left"), colors):
        tabs, keys, sockets = side_parts(side, color)
        for a, b in tabs + keys:
            tab = prism(side, (a + loosen, b - loosen), wedge)
            for c, d in sockets:  # keep the foot of a tab clear of the socket beside it
                tab -= prism(side, (c, d), [(-2, -1), (-2, base + 1), (0.12, -1), (0.12, base + 1)])
            out += tab
        cuts += [prism(side, span, notch) for span in sockets]
    if number is not None:
        cuts += [Manifold.hull_points(groove(*bar)) for bar in underside(number, colors, size)]
    for cut in cuts:
        out -= cut
    return out


def _add():
    from manifold3d import OpType
    return OpType.Add


def triangles_of(solid_):
    mesh = solid_.to_mesh()
    return np.asarray(mesh.vert_properties)[:, :3][np.asarray(mesh.tri_verts)].astype(float)


def save_stl(path, triangles):
    data = np.zeros(len(triangles), dtype=[("normal", "<f4", 3), ("corners", "<f4", (3, 3)), ("extra", "<u2")])
    normal = np.cross(triangles[:, 1] - triangles[:, 0], triangles[:, 2] - triangles[:, 0])
    data["normal"] = normal/np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-12)
    data["corners"] = np.round(triangles, 5) + 0.0  # so that shared corners are identical
    with open(path, "wb") as f:
        f.write(b"7x7 Conway Wang tile, mm".ljust(80) + np.uint32(len(data)).tobytes() + data.tobytes())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, help="folder to write into (default heightmaps/ or stl/)")
    ap.add_argument("--stl", action="store_true", help="write STL files instead of heightmaps")
    ap.add_argument("--snaps", action="store_true", help="write STL files with snaps and color keys")
    ap.add_argument("--numbers", action=argparse.BooleanOptionalAction, default=True,
                    help="with --snaps, engrave the tile number and colors underneath")
    ap.add_argument("--gap-mm", type=float, default=0.2, help="space between snapped tiles (default 0.2)")
    ap.add_argument("--loosen-mm", type=float, default=0, help="take this much off each side of every tab")
    ap.add_argument("--tile-mm", type=float, default=28, help="side of a tile (default 28, so cells are 4 mm)")
    ap.add_argument("--button", type=float, default=0.95, help="button diameter as a fraction of a cell (default 0.95)")
    ap.add_argument("--base-mm", type=float, help="tile thickness under the buttons (default 2.4, or 3 with --snaps)")
    ap.add_argument("--relief-mm", type=float, help="height of a button above that (default 0.6, or 1 with --snaps)")
    ap.add_argument("--fillet-mm", type=float, default=0.5, help="edge rounding, flat profile only")
    ap.add_argument("--profile", choices=("flat", "round"), default="flat")
    ap.add_argument("--cell-px", type=int, default=100, help="pixels per cell (default 100)")
    ap.add_argument("--bits", type=int, choices=(8, 16), default=16, help="8 if your converter mishandles 16-bit")
    ap.add_argument("--patch", type=int, nargs=2, metavar=("WIDTH", "HEIGHT"), help="one patch, not separate tiles")
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    a.stl = a.stl or a.snaps
    if a.base_mm is None:
        a.base_mm = 3.0 if a.snaps else 2.4
    if a.relief_mm is None:
        a.relief_mm = 1.0 if a.snaps else 0.6
    if a.snaps and (a.patch or a.tile_mm < 28 or a.base_mm < 2.4 or not 0 <= a.gap_mm <= 0.5):
        ap.error("--snaps needs single tiles of 28 mm or more, --base-mm 2.4 or more and --gap-mm 0 to 0.5")
    cell = a.tile_mm/N
    diameter = a.button*cell
    if not 0 < a.button <= 1 or a.relief_mm <= 0 or a.base_mm < 0 or a.fillet_mm < 0:
        ap.error("--button must be between 0 and 1, and the sizes must be positive")
    if a.profile == "round" and a.relief_mm > diameter/2:
        ap.error("a round button can't be taller than its radius, %.2f mm" % (diameter/2))
    if a.stl and (a.base_mm <= 0 or a.button > 0.98):
        ap.error("an STL needs --base-mm above 0 and --button at most 0.98")
    out = a.out or Path(__file__).resolve().parent/("stl_snaps" if a.snaps else "stl" if a.stl else "heightmaps")
    fillet = min(a.fillet_mm, a.relief_mm, diameter/2)
    total = a.base_mm + a.relief_mm
    stamp = button(a.cell_px, cell, diameter, a.relief_mm, fillet, a.profile)
    stamp = (a.base_mm + a.relief_mm*stamp)/total
    tiles = load()[0]
    side = outline(diameter, a.base_mm, a.relief_mm, fillet, a.profile)
    out.mkdir(parents=True, exist_ok=True)
    info = {"Profile": a.profile, "Cell_mm": round(cell, 4), "Button_diameter_mm": round(diameter, 4),
            "White_equals_mm": round(total, 4), "Base_mm": a.base_mm, "Button_height_mm": a.relief_mm,
            "Fillet_mm": round(fillet, 4) if a.profile == "flat" else "none"}
    if a.patch:
        w, h = a.patch
        rng = random.Random(a.seed)
        rows = next((r for r in (fill(w, h, rng) for _ in range(200)) if r), None)
        if not rows:
            ap.error("no tiling found in time; try another seed or a smaller size")
        if a.stl:
            live = {(i*N + x, j*N + y) for j, row in enumerate(rows) for i, k in enumerate(row) for x, y in tiles[k]}
            save_stl(out/("patch_%dx%d.stl" % (w, h)), solid(live, w*N, h*N, cell, a.base_mm, side))
        else:
            height = np.block([[tile_height(tiles[k], stamp) for k in row] for row in rows])
            save(out/("patch_%dx%d.png" % (w, h)), height, dict(
                info, Size_mm="%g x %g" % (w*a.tile_mm, h*a.tile_mm),
                Tiles=" / ".join(" ".join(map(str, r)) for r in rows)), a.bits)
    else:
        for k in sorted(tiles):
            if a.snaps:
                made = snap_solid(tiles[k], COLORS[k], a.tile_mm, a.base_mm, a.gap_mm, a.loosen_mm, side,
                                  k if a.numbers else None)
                save_stl(out/("tile_%02d_snap.stl" % k), triangles_of(made))
            elif a.stl:
                save_stl(out/("tile_%02d.stl" % k), solid(tiles[k], N, N, cell, a.base_mm, side))
            else:
                save(out/("tile_%02d.png" % k), tile_height(tiles[k], stamp), dict(
                    info, Tile=k, Size_mm="%g x %g" % (a.tile_mm, a.tile_mm)), a.bits)
    print("Tile %g mm square, %d cells of %.4g mm. Buttons %.4g mm across, %.2g mm from the edge of the tile."
          % (a.tile_mm, N, cell, diameter, round((cell-diameter)/2 - (a.gap_mm/2 if a.snaps else 0), 4)))
    if a.snaps:
        print("Trimmed to %g mm square, for a %g mm gap between tiles." % (a.tile_mm - a.gap_mm, a.gap_mm))
    if a.stl:
        print("Tile %g mm thick, %g mm to the top of a button." % (a.base_mm, total))
    else:
        print("Black = 0, background = %g mm (%.4g%% gray), white = %g mm." % (a.base_mm, 100*a.base_mm/total, total))


if __name__ == "__main__":
    main()
