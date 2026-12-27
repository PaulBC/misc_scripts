"""Draw the 8x8 tiles and a patch as gumballs, into examples/. Needs Pillow."""
import random
from pathlib import Path

import common
import draw_tiles as d
import make_patch as m

d.N = common.N
CELL, C, OUT = 22, common.COLORS, Path(__file__).resolve().parent/"examples"
life = {k: d.life_tile(common.tiles[k], C[k], CELL) for k in sorted(common.tiles)}
d.sheet(list(life.values()), 6, CELL, [str(k) for k in life]).save(OUT/"tiles.png")


def edge(name):
    colors = [None]*4
    if " " in name:
        side, c = name.split()
        colors[(d.SIDES.index(side)+2) % 4] = int(c)
    return d.life_tile(common.border[name], colors, CELL)


rng = random.Random(1)
rows = next(r for r in (m.fill(9, 5, rng) for _ in range(200)) if r)
grid = [[edge("TL")] + [edge("top %d" % C[k][0]) for k in rows[0]] + [edge("TR")]]
grid += [[edge("left %d" % C[r[0]][3])] + [life[k] for k in r] + [edge("right %d" % C[r[-1]][1])] for r in rows]
grid += [[edge("BL")] + [edge("bottom %d" % C[k][2]) for k in rows[-1]] + [edge("BR")]]
d.assemble(grid, CELL).save(OUT/"patch_9x5.png")
