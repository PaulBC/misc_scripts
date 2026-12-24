"""Draw the tiles as gumballs, and the Jeandel-Rao Wang tiles they stand for. Needs Pillow.

    python draw_tiles.py                       write all five pictures to examples/
    python draw_tiles.py --out DIR --cell 32   somewhere else, larger (default: 24 pixels per cell)
    python draw_tiles.py --size 12 8 --seed 5  a different patch

Live cells near the middle of an edge take that edge's color: 0 yellow, 1 red, 2 blue, 3 green. Cells in the
corners and the center are white, because they don't say which tiles can go together. Every gumball has its
highlight in the same off-center place, so a tile that has been turned or flipped gives itself away."""
import argparse
import random
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

from make_patch import fill
from tiles import COLORS as C, N, load

EDGE = {0: "#FFC61A", 1: "#EA3338", 2: "#1F7AE8", 3: "#27B14B"}  # yellow, red, blue, green
SHADE = {0: "#E09A00", 1: "#B3142B", 2: "#0F4FB0", 3: "#128034", None: "#BCC6DA"}
WHITE = "#FFFFFF"
TILE, PAGE, INK = "#2B3148", "#F6F3EC", "#2B3148"  # tile face, page, lettering
SIDES = ("top", "right", "bottom", "left")
SS = 8  # each small picture is drawn this many times too large, then scaled down


def zone(x, y):
    """The side whose color the cell shows, as an index into SIDES, or None for corners and center."""
    if 2 <= x < N-2:
        return 0 if y < 2 else 2 if y >= N-2 else None
    if 2 <= y < N-2:
        return 3 if x < 2 else 1
    return None


@lru_cache(None)
def gumball(color, size):
    """A ball with a crescent of shade at lower right and a highlight at upper left."""
    s = size*SS
    img = Image.new("RGBA", (s, s))
    r = 0.45*s

    def disc(cx, cy, r):
        m = Image.new("L", (s, s))
        ImageDraw.Draw(m).ellipse([cx-r, cy-r, cx+r, cy+r], fill=255)
        return m
    ball = disc(s/2, s/2, r)
    img.paste(SHADE[color], (0, 0), ball)
    lit = ImageChops.multiply(ball, disc(s/2 - 0.07*s, s/2 - 0.09*s, r))
    img.paste(EDGE.get(color, WHITE), (0, 0), lit)
    # the highlight sits off the diagonal, so it also changes when a tile is flipped
    spot = Image.new("L", (s, s))
    ImageDraw.Draw(spot).ellipse([0.36*s, 0.42*s, 0.64*s, 0.58*s], fill=255)
    spot = spot.rotate(28, Image.BICUBIC, translate=(int(-0.13*s), int(-0.21*s)))
    img.paste(WHITE if color is not None else "#DDE4F0", (0, 0), spot)
    return img.resize((size, size), Image.LANCZOS)


@lru_cache(None)
def face(size, color, radius):
    """A blank tile with slightly rounded corners and a hairline gap around it."""
    s, gap = size*4, 4*max(1, size//168)
    img = Image.new("RGBA", (s, s))
    ImageDraw.Draw(img).rounded_rectangle([gap, gap, s-gap-1, s-gap-1], radius*4, fill=color)
    return img.resize((size, size), Image.LANCZOS)


def life_tile(live, colors, cell):
    """colors: edge colors as (top, right, bottom, left); None leaves that side white."""
    img = face(N*cell, TILE, cell//3).copy()
    for x, y in live:
        z = zone(x, y)
        img.alpha_composite(gumball(None if z is None else colors[z], cell), (x*cell, y*cell))
    return img


def font(size):
    return ImageFont.load_default(size)


@lru_cache(None)
def wang_tile(k, cell):
    """The usual picture of a Wang tile: a triangle for each edge, with its color number."""
    size = N*cell
    s = size*4
    img = Image.new("RGBA", (s, s))
    d = ImageDraw.Draw(img)
    mid, corners = (s/2, s/2), [(0, 0), (s, 0), (s, s), (0, s)]
    for i in range(4):
        d.polygon([corners[i], corners[(i+1) % 4], mid], fill=EDGE[C[k][i]])
    for p in corners:
        d.line([p, mid], fill=WHITE, width=s//50)
    r = 0.19*s
    d.ellipse([s/2-r, s/2-r, s/2+r, s/2+r], fill=WHITE)
    img.putalpha(face(s, "white", 4*(cell//3)).getchannel("A"))
    img = img.resize((size, size), Image.LANCZOS)
    d = ImageDraw.Draw(img)
    d.text((size/2, size/2), str(k), font=font(int(0.24*size)), fill=INK, anchor="mm")
    for i, (x, y) in enumerate(((0.5, 0.14), (0.86, 0.5), (0.5, 0.86), (0.14, 0.5))):
        d.text((x*size, y*size), str(C[k][i]), font=font(int(0.14*size)), anchor="mm",
               fill=INK if C[k][i] == 0 else WHITE)
    return img


def sheet(pictures, columns, cell, labels=None):
    """Tiles spaced apart on a page. `pictures` may contain None for an empty place."""
    size, gap, pad = N*cell, cell*3//2, 2*cell
    text = cell*3//2 if labels else 0
    rows = -(-len(pictures)//columns)
    img = Image.new("RGB", (2*pad + columns*size + (columns-1)*gap,
                            2*pad + rows*(size+text) + (rows-1)*gap), PAGE)
    d = ImageDraw.Draw(img)
    for i, p in enumerate(pictures):
        if p is not None:
            x, y = pad + i % columns*(size+gap), pad + i//columns*(size+text+gap)
            img.paste(p, (x, y), p)
            if labels:
                d.text((x+size/2, y+size+text*0.62), labels[i], font=font(int(cell*1.05)), fill=INK, anchor="mm")
    return img


def assemble(grid, cell):
    """Tiles edge to edge. `grid` is a list of rows of pictures."""
    size, pad = N*cell, cell
    img = Image.new("RGB", (2*pad + len(grid[0])*size, 2*pad + len(grid)*size), PAGE)
    for j, row in enumerate(grid):
        for i, p in enumerate(row):
            if p is not None:
                img.paste(p, (pad+i*size, pad+j*size), p)
    return img


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=Path(__file__).parent/"examples")
    ap.add_argument("--cell", type=int, default=24, help="pixels per Life cell")
    ap.add_argument("--size", type=int, nargs=2, default=(9, 5), metavar=("WIDTH", "HEIGHT"))
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    tiles, border = load()
    cell = a.cell
    a.out.mkdir(parents=True, exist_ok=True)

    def border_tile(name):
        colors = [None]*4
        if " " in name:  # a border tile shows its color on the side facing the patch
            side, c = name.split()
            colors[(SIDES.index(side)+2) % 4] = int(c)
        return life_tile(border[name], tuple(None if c is None else c for c in colors), cell)
    life = {k: life_tile(tiles[k], C[k], cell) for k in tiles}
    edge = {name: border_tile(name) for name in border}

    def save(name, img):
        img.save(a.out/name)
        print(a.out/name, "%d x %d" % img.size)
    ks = sorted(tiles)
    save("gumball_tiles.png", sheet([life[k] for k in ks], 6, cell, [str(k) for k in ks]))
    save("wang_tiles.png", sheet([wang_tile(k, cell) for k in ks], 6, cell))
    corners = ["TL", "TR", "BL", "BR"] + [None]*4  # last two columns, two rows of them
    names = []
    for i, side in enumerate(SIDES):
        names += ["%s %d" % (side, c) for c in range(4)] + corners[2*i:2*i+2]
    save("gumball_border.png", sheet([edge[n] if n else None for n in names], 6, cell, [n or "" for n in names]))

    rng = random.Random(a.seed)
    rows = next((r for r in (fill(*a.size, rng) for _ in range(200)) if r), None)
    if not rows:
        ap.error("no tiling found in time; try another seed or a smaller size")
    top = ["TL"] + ["top %d" % C[k][0] for k in rows[0]] + ["TR"]
    bottom = ["BL"] + ["bottom %d" % C[k][2] for k in rows[-1]] + ["BR"]
    middle = [[edge["left %d" % C[r[0]][3]]] + [life[k] for k in r] + [edge["right %d" % C[r[-1]][1]]] for r in rows]
    save("gumball_patch.png", assemble([[edge[n] for n in top]] + middle + [[edge[n] for n in bottom]], cell))
    save("wang_patch.png", assemble([[wang_tile(k, cell) for k in r] for r in rows], cell))


if __name__ == "__main__":
    main()
