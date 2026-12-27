# 8 × 8 tiles that reject turned or flipped neighbors

The [7 × 7 tiles](../README.md) must all face the same way, because some turned tiles fit upright ones by accident. This 8 × 8 set removes that rule for tiles placed on a grid: if a tile is turned or flipped relative to a neighbor, something along their shared edge is unstable, whatever the colors. So if every place on the grid is filled and the result is a still life, all the tiles face the same way, and it is a Jeandel-Rao tiling. (The whole plane can still be turned or flipped, since Life looks the same in every direction.)

![A 9 × 5 patch with its border](examples/patch_9x5.png)

Tile numbers and edge colors are the same as in the 7 × 7 set, and so are the two kinds of corner. The [background and credits](../README.md#background-and-credits) are the same too.

![The 11 tiles](examples/tiles.png)

## What is checked

`check.py` places every tile, in all 8 orientations, beside every other: 7,744 ordered pairs. The 272 stable ones are exactly those where both tiles face the same way and their colors match. It is plain Python, separate from the search.

To see it happen, run `examples/patch_9x5.rle` in Golly, which does nothing, and then `examples/patch_9x5_one_turned.rle`, the same patch with one tile given a quarter turn.

## Files

| File | What it is |
|---|---|
| `tiles_8x8.py` | The 11 tiles, 16 border tiles and 4 corner pieces, as text pictures. |
| `check.py` | The check above. Standard library only, a few seconds. |
| `make_patch_8x8.py` | Makes a random framed patch as LifeHistory RLE, optionally with one tile turned (`--turn`). Standard library only. |
| `find.py` | The search: a single SAT problem, solved in about half a minute. It finds the set in `tiles_8x8.py`. Needs python-sat. |
| `draw_8x8.py` | Draws the two pictures. Needs Pillow. |
| `common.py` | Lets these scripts use the helpers in the parent directory, so keep this directory inside `conway_wang/`. |
| `examples/tiles.rle` | All 31 tiles, spaced apart. A catalog, not a stable pattern. |
| `examples/patch_9x5.rle` | A finite still life. |
| `examples/patch_9x5_one_turned.rle` | The same patch with one tile turned. Not a still life. |

## What is not known

- **7 × 7.** No 7 × 7 set with these corners makes *every* contact between turned tiles unstable, even if flips are ignored: `python find.py --size 7 --turns-only` reports no solution. A set with a few accidental fits that never extend to a full tiling has not been ruled out.
- **Off the grid.** These tiles must be placed on the 8 × 8 grid with no gaps. A set that both aligns itself, like the 7 × 7 one, and rejects turned tiles has not been found. In a short search at 9 × 9, the best candidate forced an aligned neighbor on 40 of its 44 sides.
