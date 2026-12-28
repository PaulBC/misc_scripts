# Physical tiles

The 11 [7 × 7 tiles](../README.md) for 3D printing. Each live cell is a round button on a square tile.

![The 11 tiles](tiles.png)

| | Default | Option |
|---|---|---|
| Tile | 28 mm square, so 4 mm per cell | `--tile-mm` |
| Thickness | 2.4 mm | `--base-mm` |
| Button height | 0.6 mm above that, 3 mm in all | `--relief-mm` |
| Button diameter | 3.8 mm, so 0.2 mm between neighbors | `--button 0.95` (fraction of a cell) |
| Edge of a button | 0.5 mm fillet | `--fillet-mm`, or `--profile round` for domes |

There are no connectors: the undersides are flat. The tiles are exactly 28 mm, with no clearance between neighbors.

## Files

| File | What it is |
|---|---|
| `stl/` | One STL per tile, in mm. Each is a closed solid with its underside at z = 0 and its lower left corner at the origin. |
| `heightmaps/` | The same tiles as 16-bit grayscale PNGs, 700 × 700 pixels. Black is the underside (0), the background is 80% gray (2.4 mm), and white is the top of a button (3 mm). |
| `height_tiles.py` | Makes both. It uses `tiles.py` and `make_patch.py` from the parent directory, so keep this directory inside `conway_wang/`. Needs numpy and Pillow. |

```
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
