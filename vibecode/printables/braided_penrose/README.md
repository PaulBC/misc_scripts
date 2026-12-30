# Braided flippable Penrose tiles

Half-kites and half-darts with braids sunk into both faces, for printing in two colors. Neighbors always have opposite
faces up, so every tile can be used either way. Halves slide together along the middle seam and snap on the outer sides.

    python make_tiles.py                               kite, dart and assembly tool, 15 mm short side
    python make_tiles.py --side-mm 20 --depth-mm 0.8   bigger, with deeper braids
    python check.py --side-mm 20 --depth-mm 0.8        tries every pair of sides, right and wrong

| Option | Default | |
|---|---|---|
| `--side-mm` | 15 | short side of either triangle, before the kerf (12 to 60) |
| `--depth-mm` | 0.6 | depth of the braids on each face |
| `--kerf-mm` | 0.2 | space between the braided faces |
| `--snap-kerf-mm` | 0.15 | space between the snap layers; less is tighter |
| `--seam-kerf-mm` | 0 | extra space in the sliding seam |

The braids scale with the tile. The kerf, the snap profile and the 3 mm snap layer do not. Below 15 mm the snaps also get
shorter to stay clear of the corners. The raised lines of the braid are about 0.45 mm wide at 15 mm, so smaller tiles
need a nozzle finer than 0.4 mm.

The seam has a click-stop: the rail has a break in the middle that drops onto a low bump in the channel. Slide two
halves together until they resist, stand them tip down in the assembly tool, and push the higher one down until they are
level. The tool is made to match the size and thickness of the tiles, and fits both kites and darts.

For two colors, change filament at the two heights the script prints.

- `middle/` - the snap layer, from the
  [checkered Penrose triangles](https://www.printables.com/model/1136508-checkered-penrose-tile-triangles)
- `braids.json` - outlines of the raised parts of each face, for a 15 mm side

Needs numpy and manifold3d.
