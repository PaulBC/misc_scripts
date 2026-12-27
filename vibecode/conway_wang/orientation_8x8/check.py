"""Check the 8x8 tiles on the grid, in all eight orientations. Standard library only.

A tile may be flipped and turned. Two tiles placed side by side should be stable along the shared edge exactly
when they face the same way and their colors match. (One above the other is the same thing seen from the
side, so side by side covers it.)"""
from itertools import product

from common import COLORS, N, parent, tiles, turn

stable, shift = parent.stable, parent.shift

placed = []  # (orientation, live cells, colors as (top, right, bottom, left))
for k in tiles:
    assert stable(tiles[k], product(range(1, N-1), repeat=2)), k
    for (cx, sx), (cy, sy) in product(((0, 1), (N-1, -1)), repeat=2):  # one live cell or a diagonal pair
        corner = [p in tiles[k] for p in ((cx, cy), (cx+sx, cy), (cx, cy+sy), (cx+sx, cy+sy))]
        assert corner in ([True, False, False, False], [False, True, True, False]), k
    for flip, turns in product((False, True), range(4)):
        top, right, bottom, left = COLORS[k]
        c = [top, left, bottom, right] if flip else [top, right, bottom, left]
        placed.append(((flip, turns), turn(tiles[k], turns, flip), c[-turns:] + c[:-turns] if turns else c))

fits = 0
for (oa, a, ca), (ob, b, cb) in product(placed, repeat=2):
    ok = stable(a | shift(b, N, 0), product((N-1, N), range(1, N-1)))
    assert ok == (oa == ob and ca[1] == cb[3])
    fits += ok
print("%d ordered pairs checked. The %d stable ones all face the same way and match in color."
      % (len(placed)**2, fits))
