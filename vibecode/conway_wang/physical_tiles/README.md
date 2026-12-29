# Physical tiles

The 11 [7 × 7 tiles](../README.md) for 3D printing. Each live cell is a round button on a square tile. There are two kinds: tiles that [snap together](#tiles-that-snap-together), and plain ones with flat sides.

![The 11 tiles](tiles.png)

## Tiles that snap together

`stl_snaps/` has these. Print them buttons up; they need no supports.

- **Snap:** the group of three near the middle of each side holds the tiles together. Right and bottom sides have tab, socket, tab, and left and top sides have socket, tab, socket, so tiles only join facing the same way. It is the snap from Paul Callahan's [Penrose tiles](https://www.printables.com/model/1238240-small-penrose-kites-and-darts-with-improved-snap-f).
- **Key:** the wide tab or socket on each side is loose. Its position gives the color, so sides that don't match won't close.
- **Numbers underneath:** the tile number is in the middle, underlined, and the color of each side is next to it. Two sides join when their numbers match. The numbers are upright when you turn a tile over like a page, so left and right are swapped. The closed digits have gaps, like a stencil, so that no small loose piece has to stick to the bed.

![The undersides](undersides.png)

Tiles repeat every 28 mm. They are 27.8 mm square without the tabs, which leaves a 0.2 mm gap. The tile is 3 mm thick and the buttons add 1 mm. To print the buttons in a second color, change filament at 3 mm.

To put tiles together, build a row at a time and push the rows together. A tile can also be tilted and wiggled into an inside corner. If the snaps are too tight, use `--loosen-mm 0.05`, and if they are too loose, `--loosen-mm=-0.03`.

All 11 tiles fit in a 3 × 5 rectangle. It takes two each of 4, 5, 6 and 10, and one each of the others:

```
 6  2 10
 1  9  0
 8  7  6
 3  4  4
10  5  5
```

## Plain tiles

| | Default | Option |
|---|---|---|
| Tile | 28 mm square, so 4 mm per cell | `--tile-mm` |
| Thickness | 2.4 mm | `--base-mm` |
| Button height | 0.6 mm above that, 3 mm in all | `--relief-mm` |
| Button diameter | 3.8 mm, so 0.2 mm between neighbors | `--button 0.95` (fraction of a cell) |
| Edge of a button | 0.5 mm fillet | `--fillet-mm`, or `--profile round` for domes |

These have no connectors, and the undersides are flat. The tiles are exactly 28 mm, with no clearance between neighbors. The same options work with `--snaps`, but with a thickness of 3 mm and buttons of 1 mm unless you change them.

## Files

| File | What it is |
|---|---|
| `stl_snaps/` | One STL per tile that snaps, in mm. |
| `stl/` | One STL per plain tile, in mm. Each is a closed solid with its underside at z = 0 and its lower left corner at the origin. |
| `heightmaps/` | The plain tiles as 16-bit grayscale PNGs, 700 × 700 pixels. Black is the underside (0), the background is 80% gray (2.4 mm), and white is the top of a button (3 mm). |
| `height_tiles.py` | Makes all of these. It uses `tiles.py` and `make_patch.py` from the parent directory, so keep this directory inside `conway_wang/`. Needs numpy and Pillow, and `--snaps` needs manifold3d. |
| `check_snaps.py` | Checks that matching sides close, and that sides of different colors or turned tiles collide. Also checks that the first layer has no loose parts. |

```
python height_tiles.py --snaps                  # the files in stl_snaps/
python height_tiles.py --stl                    # the files in stl/
python height_tiles.py                          # the files in heightmaps/
python height_tiles.py --stl --profile round --out domes
python height_tiles.py --stl --patch 9 5 --out .   # a whole patch in one piece, no border
```

If you convert a heightmap yourself, keep black at 0. Stretching the contrast loses the thickness of the tile.

## Laying them out

All the tiles must face the same way. The numbers in the file names are the tile numbers in `tiles.py`, and the pictures there and here are the right way up.

Tiles 3 and 4 fill whole rows by themselves, and those rows are 4 or 5 apart. The rows between them use the other nine tiles. The tiles aren't used equally often. For about 50 tiles, print roughly:

| Tile | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Copies | 1 | 5 | 3 | 5 | 6 | 6 | 7 | 4 | 5 | 4 | 4 |

These counts are averages from large tilings, so a particular patch will need a few more of some.
