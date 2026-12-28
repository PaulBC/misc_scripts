# Self-aligning Wang tiles in Conway's Game of Life

Eleven 7 × 7 Life patterns that tile the plane as a still life, but never periodically. They act like the 11 aperiodic Wang tiles of Jeandel and Rao: an edge between two tiles is stable exactly when its colors match. They also line themselves up. If copies are placed anywhere, without rotating, reflecting or overlapping them and with nothing else on the plane, the only still lifes are complete, exactly aligned tilings.

Sixteen border tiles and four corner pieces turn any rectangle of tiles into a finite still life:

![A 9 × 5 patch with its border, drawn as gumballs](examples/gumball_patch.png)

Cells near the middle of an edge show that edge's color: 0 yellow, 1 red, 2 blue, 3 green. Cells in the corners and centers are white, because they don't say which tiles can go together. Here are the 11 tiles, and the Wang tiles they stand for:

![The 11 Life tiles](examples/gumball_tiles.png)

![The 11 Jeandel-Rao Wang tiles, with the same numbers and colors](examples/wang_tiles.png)

## Background and credits

- **The tiles:** Emmanuel Jeandel and Michaël Rao, [An aperiodic set of 11 Wang tiles](https://arxiv.org/abs/1506.06492). They proved that this set tiles the plane but never periodically, and that no smaller set of Wang tiles does.
- **The idea of turning them into Life:** NotLiving, who found the first such still-life tiles, at 8 × 8, with a SAT solver in 2016. See the ConwayLife.com thread [SAT solvers as searchers and Wang tiles](https://conwaylife.com/forums/viewtopic.php?t=2189) and LifeWiki's [Aperiodic tiling](https://conwaylife.com/wiki/Aperiodic_tiling) page. The tile numbers (0–10) and edge colors here follow NotLiving's table.
- **This version:** the corner designs were suggested by Paul Callahan. Claude (Anthropic's AI model, Opus 5.6) wrote the code, ran the searches and drafted this README.

## Try it

Open `examples/patch_9x5.rle` in [Golly](https://golly.sourceforge.io/) and run it: nothing moves. To make your own patch, 12 tiles wide and 8 high:

```
python make_patch.py 12 8 > patch.rle
```

To build one by hand, copy tiles from `examples/tiles.rle`. Lay out a rectangle with matching edges, put the border tile for the right side and color against each outside edge, and add the four corner pieces. Border tiles on the same side can go in any order. A border tile of the wrong color isn't guaranteed to be unstable, so it won't necessarily reveal a mistake.

## How it works

**Corners.** Each corner of a tile is either one live corner cell, or a dead corner cell with live cells on the two sides next to it. Any four corners can meet: the 16 combinations give a block, boat, beehive, barge, loaf or pond, all still lifes. So corners never restrict which tiles go together, and only pairs of tiles that share an edge matter.

**On the grid.** Every tile is stable inside. Of the 242 ways to put two tiles side by side or one above the other, the 68 with matching colors are stable along the shared edge and the 174 others are not. So still lifes on the 7 × 7 grid are exactly the Jeandel-Rao tilings.

**Off the grid.** Put any tile down and let the others go anywhere, with gaps allowed. If every cell within 8 cells of it is stable, it must have an exactly aligned neighbor on all four sides. That is a finite question, which a SAT solver settles for each tile. Applying it to each neighbor in turn fills the plane. (Within 4 cells there are three exceptions, but none of them extends to 8.)

The off-grid step relies on SAT solvers being correct. Three of them agree, but there is no machine-checked proof.

## Files

| File | What it is |
|---|---|
| `tiles.py` | The tiles, border tiles and edge colors, as text pictures, plus small helpers. |
| `make_patch.py` | Makes a random patch with its border, or a catalog of all 31 tiles (`--catalog`), as LifeHistory RLE. Checks each patch before writing it. Instant up to about 12 × 8, slow well beyond that. Standard library only. |
| `draw_tiles.py` | Draws the gumball and Wang tile pictures. The highlight on each gumball is off-center, so a turned or flipped tile gives itself away. Needs Pillow. |
| `check_tiles.py` | Checks the claims above. `--part 1` (on the grid) needs only the standard library. Part 2 (off the grid) takes a few minutes and needs python-sat. |
| `find_tiles.py` | The search. It solves for tiles, looks for misaligned arrangements that stay stable, bans those, and repeats. With the default seed it finds a self-aligning set in about 3 minutes, different from the one in `tiles.py`. Needs python-sat. |
| `find_border.py` | Designs border tiles for a set of tiles, in seconds. Needs python-sat. |
| `sat_life.py` | Life's still-life rule as SAT clauses, used by the two search scripts. |

`pip install python-sat` provides the solver, and `pip install pillow` the drawing library. The scripts take `--help`.

The set in `tiles.py` came from an earlier, rougher version of `find_tiles.py`.

## Examples

| File | What it is |
|---|---|
| `examples/tiles.rle` | All 31 tiles, spaced apart ([picture](examples/tiles.png)). A catalog, not a stable pattern. |
| `examples/patch_9x5.rle`, `examples/patch_12x8.rle` | Finite still lifes, with the tiles checkered and the border in a third color ([picture](examples/patch_9x5.png) of the first, as Golly shows it). |
| `examples/gumball_patch.png`, `examples/wang_patch.png` | The 9 × 5 patch as gumballs, and the same arrangement as [Wang tiles](examples/wang_patch.png). |
| `examples/gumball_tiles.png`, `examples/wang_tiles.png` | The 11 tiles, both ways. |
| `examples/gumball_border.png` | The [border tiles and corner pieces](examples/gumball_border.png). |
| `examples/grid_only_tiles.rle`, `examples/grid_only_patch_9x5.rle` | The same for the first 7 × 7 set (below). |
| `examples/grid_only_tile4_tubs.rle` | Tile 4 of the first set, repeated off the grid. |

## The first 7 × 7 set

An earlier set has a single live cell at every corner, so four tiles always meet at a block. It works when the tiles are placed on the 7 × 7 grid, and it takes about a second to find: `python find_tiles.py --grid-only`. The other scripts take `--grid-only` too.

Off the grid, its corners can also meet as tubs around a one-cell hole, and then tile 4 alone gives a periodic still life. That is what led to mixing two kinds of corner and searching for tiles that align themselves.

## Tiles that reject turning and flipping

The tiles above must all face the same way. [`orientation_8x8/`](orientation_8x8/README.md) has an 8 × 8 set for the grid in which any tile turned or flipped relative to a neighbor is unstable, so that rule isn't needed. It has its own border tiles, checker and examples.

## Physical tiles

[`physical_tiles/`](physical_tiles/README.md) has the 11 tiles as STL files and heightmaps for 3D printing, with a round button for each live cell, and the script that makes them. One version snaps together, and only when the colors match.

## Open questions

- Is there a set that does both: aligns itself off the grid, and rejects turned and flipped tiles?
- Is there a self-aligning set smaller than 7 × 7? With single-cell corners, and sides of the same color identical two cells deep, there are no 6 × 6 or 5 × 5 tiles even on the grid. Looser rules haven't been tried.
- Can the off-grid step be turned into a machine-checked proof?
