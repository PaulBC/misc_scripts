# Braided flippable Penrose tiles

Half-kites and half-darts with braids sunk into both faces, for printing in two colors. Neighbors always have opposite
faces up, so every tile can be used either way. All sides snap together. The middle edge of a full kite or dart has its
snap off to one end and a small key at the other, so the pieces only go together the right way. That snap also has a
small lip, so a full kite or dart holds together by itself.

    python make_tiles.py                               kite and dart halves, 15 mm short side
    python make_tiles.py --side-mm 20 --depth-mm 0.6   bigger, with shallower braids
    python check.py --side-mm 20 --depth-mm 0.6        tries every pair of sides, right and wrong

| Option | Default | |
|---|---|---|
| `--side-mm` | 15 | short side of either triangle, before the kerf (13.5 to 60, or from 12 with `--slide`) |
| `--depth-mm` | 0.8 | depth of the braids on each face; a multiple of the layer height is best |
| `--kerf-mm` | 0.2 | space between the braided faces |
| `--snap-kerf-mm` | 0.15 | space between the snap layers; less is tighter |
| `--lip-mm` | 0.42 | lip on the middle snaps; less is easier to press in |
| `--slide` | | halves that slide together along the middle instead of snapping |
| `--slide-kerf-mm` | 0.15 | space in a sliding seam |

The braids scale with the tile. The kerf, the snap profile and the 3 mm snap layer do not. Below 15 mm the snaps also get
shorter to stay clear of the corners. The raised lines of the braid are about 0.45 mm wide at 15 mm, so smaller tiles
need a nozzle finer than 0.4 mm.

With `--slide`, a rail runs along the middle edge, with a break that drops onto a low bump in the channel to hold it.
Slide two halves together until they resist, stand them tip down in the assembly tool that comes with them, and push the
higher one down until they are level. Slide these halves apart. Pulling them can break the rail.

For two colors, change filament at the two heights the script prints.

- `middle/` - the snap layer, from the
  [checkered Penrose triangles](https://www.printables.com/model/1136508-checkered-penrose-tile-triangles)
- `braids.json` - outlines of the raised parts of each face, for a 15 mm side

Needs numpy and manifold3d.
