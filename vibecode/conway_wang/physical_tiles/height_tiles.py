"""Heightmaps or STL files of the 7x7 tiles for 3D printing: each live cell is a round button. Needs numpy and Pillow.

    python height_tiles.py                         one PNG per tile, into heightmaps/
    python height_tiles.py --stl                   one STL per tile, into stl/
    python height_tiles.py --profile round         domes instead of flat buttons
    python height_tiles.py --tile-mm 35 --base-mm 3 --relief-mm 1
    python height_tiles.py --patch 9 5 --out .     a whole patch as one heightmap (no border)

STL files are in mm, built from true circles rather than pixels. Each is one closed solid with a flat underside at
z = 0, right way up as seen from above, with its lower left corner at the origin.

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
from tiles import N, load  # noqa: E402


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


def save_stl(path, triangles):
    data = np.zeros(len(triangles), dtype=[("normal", "<f4", 3), ("corners", "<f4", (3, 3)), ("extra", "<u2")])
    normal = np.cross(triangles[:, 1] - triangles[:, 0], triangles[:, 2] - triangles[:, 0])
    data["normal"] = normal/np.linalg.norm(normal, axis=1, keepdims=True)
    data["corners"] = np.round(triangles, 5) + 0.0  # so that shared corners are identical
    with open(path, "wb") as f:
        f.write(b"7x7 Conway Wang tile, mm".ljust(80) + np.uint32(len(data)).tobytes() + data.tobytes())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, help="folder to write into (default heightmaps/ or stl/)")
    ap.add_argument("--stl", action="store_true", help="write STL files instead of heightmaps")
    ap.add_argument("--tile-mm", type=float, default=28, help="side of a tile (default 28, so cells are 4 mm)")
    ap.add_argument("--button", type=float, default=0.95, help="button diameter as a fraction of a cell (default 0.95)")
    ap.add_argument("--base-mm", type=float, default=2.4, help="thickness of the tile under the buttons (default 2.4)")
    ap.add_argument("--relief-mm", type=float, default=0.6, help="height of a button above that (default 0.6)")
    ap.add_argument("--fillet-mm", type=float, default=0.5, help="edge rounding, flat profile only")
    ap.add_argument("--profile", choices=("flat", "round"), default="flat")
    ap.add_argument("--cell-px", type=int, default=100, help="pixels per cell (default 100)")
    ap.add_argument("--bits", type=int, choices=(8, 16), default=16, help="8 if your converter mishandles 16-bit")
    ap.add_argument("--patch", type=int, nargs=2, metavar=("WIDTH", "HEIGHT"), help="one patch, not separate tiles")
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    cell = a.tile_mm/N
    diameter = a.button*cell
    if not 0 < a.button <= 1 or a.relief_mm <= 0 or a.base_mm < 0 or a.fillet_mm < 0:
        ap.error("--button must be between 0 and 1, and the sizes must be positive")
    if a.profile == "round" and a.relief_mm > diameter/2:
        ap.error("a round button can't be taller than its radius, %.2f mm" % (diameter/2))
    if a.stl and (a.base_mm <= 0 or a.button > 0.98):
        ap.error("an STL needs --base-mm above 0 and --button at most 0.98")
    out = a.out or Path(__file__).resolve().parent/("stl" if a.stl else "heightmaps")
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
            if a.stl:
                save_stl(out/("tile_%02d.stl" % k), solid(tiles[k], N, N, cell, a.base_mm, side))
            else:
                save(out/("tile_%02d.png" % k), tile_height(tiles[k], stamp), dict(
                    info, Tile=k, Size_mm="%g x %g" % (a.tile_mm, a.tile_mm)), a.bits)
    print("Tile %g mm square, %d cells of %.4g mm. Buttons %.4g mm across, %.2g mm from the edge of the tile."
          % (a.tile_mm, N, cell, diameter, (cell-diameter)/2))
    if a.stl:
        print("Tile %g mm thick, %g mm to the top of a button." % (a.base_mm, total))
    else:
        print("Black = 0, background = %g mm (%.4g%% gray), white = %g mm." % (a.base_mm, 100*a.base_mm/total, total))


if __name__ == "__main__":
    main()
