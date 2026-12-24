"""The 7x7 tiles, as data, and a few helpers shared by the other scripts.

Tiles are numbered 0-10 as in NotLiving's 2016 table. Rows are listed top to bottom; O is a live cell.
Border tiles are named by the side of the patch they sit on and the color of the tile edge they touch.
TL, TR, BL and BR are the corner pieces."""

# The Jeandel-Rao tiles: colors of the (top, right, bottom, left) edges
COLORS = {
    0: (1, 1, 1, 3),
    1: (2, 1, 2, 3),
    2: (1, 3, 3, 3),
    3: (0, 2, 1, 2),
    4: (2, 2, 0, 2),
    5: (0, 0, 1, 0),
    6: (1, 3, 2, 0),
    7: (2, 0, 2, 1),
    8: (2, 1, 0, 1),
    9: (3, 3, 2, 1),
    10: (1, 0, 1, 3),
}

# The self-aligning set
TILES = {
    0: "O.....O ...O... OOOOOOO O.....O O.OOOO. O..O..O .O...O.",
    1: "O..O..O ....O.. OOOO.OO O..O..O O..O.O. O.OO..O .O..OO.",
    2: ".OOOOO. O.....O O.O.O.. .OO.OO. ....O.. ....O.O O.OO.O.",
    3: "O.....O ..OOO.. O.O..OO O..O... .OO.OO. O..O..O .O...O.",
    4: ".O.O..O O.O.O.. ..O.OOO OO..... ..OOOO. O.....O .OOOOO.",
    5: "O.....O ..OOO.. OO..O.O ...O..O .OO.OO. O..O..O .O...O.",
    6: "O.OOOO. ..O...O O.O.O.. ..O.OO. .O..O.. O.OO..O .O..OO.",
    7: ".O.O..O O.O.O.. ..O.O.O .O.O..O .O..OO. O.OO..O .O..OO.",
    8: ".O.O..O O.O.O.. ..O..OO .OO...O .O...O. O..O..O .OOOOO.",
    9: "O.O..O. ..O.O.O .OO.O.. .O..OO. .O..O.. O.OO..O .O..OO.",
    10: "O.....O ...O... OOOO..O O.....O O.OOOO. O..O..O .O...O.",
}

BORDER = {
    "top 0": "....... ....... ....... ...O.OO .OOO.O. O.....O .OOOOO.",
    "top 1": "....... ....O.. ...O.O. ...O..O .OO.OO. O..O..O .O...O.",
    "top 2": "....... ....... ....OO. ...O..O .O..OO. O.OO..O .O..OO.",
    "top 3": "....... ....O.. ...O.O. ...O..O .OO.OO. O..O..O .O.O.O.",
    "right 0": "O...... ....... O...... ....... .O..... O.O.... .O.....",
    "right 1": ".O.O... O.O.O.. ..O.O.. .O.O... .O..... O.O.... .O.....",
    "right 2": ".O.O... O.O.O.. ..O..O. OO.OO.. ..O.... O.O.... .O.....",
    "right 3": "O...... ....... ....OO. .....O. O.OOO.. O.O.... .O.....",
    "bottom 0": "O.....O ..OOO.. OO..O.O ...O..O ....OO. ....... .......",
    "bottom 1": "O.....O ....... OOO...O ...O..O ..OO... ....... .......",
    "bottom 2": "O..O..O ....O.. OOOO.OO ...O... ..O..OO ...OO.O .......",
    "bottom 3": "O.O..O. ....O.O OOOOO.. .....OO ..OO..O ..O.OO. .......",
    "left 0": "......O ....... .OO...O ..O...O ..O.OO. ...O..O .....O.",
    "left 1": "......O ....... ....OOO ...O..O ...O.O. ....O.O .....O.",
    "left 2": "......O ....... ....OOO ...O... ...O.O. ....O.O .....O.",
    "left 3": "...O.O. ..O.O.O ..O.O.. .OO.OO. ....O.. ....O.O .....O.",
    "TL": "....... .....OO .....O. ......O ...OOO. ...O..O .....O.",
    "TR": "....... ....... ....... ....... .O..... O.O.... .O.....",
    "BL": "......O ....... ......O ......O ....... ....... .......",
    "BR": "O...... ....... OOO.... ...O... ..O.O.. ...O... .......",
}

# The first set found: every corner is a single live cell, and tiles must be placed on the 7x7 grid
GRID_TILES = {
    0: "O.O.O.O ..O.O.. .O..OOO OO.O... ..O.O.. ..O.O.. O.O.O.O",
    1: "O.....O ....... .O..OOO OO..O.. ....... ....... O.....O",
    2: "O.O.O.O ..O.O.. .O.O.OO OO...O. ..OOO.. ..O.... O.O...O",
    3: "O..OO.O ....... ....... ...O... ..O.O.. ..O.O.. O.O.O.O",
    4: "O.....O ....... ....... ....... ...OO.. ....O.. O...O.O",
    5: "O..OO.O ....... OOOOOOO ....... OOO.OOO ..O.O.. O.O.O.O",
    6: "O.O.O.O ..O.O.. OO.O.OO ...O.O. OOO.... ....... O.....O",
    7: "O.....O ....... O...OOO O..O... ....OOO ....... O.....O",
    8: "O.....O ....... O...OOO O..O... ...OO.. ....O.. O...O.O",
    9: "O.OO..O ....... O.OOOOO O.O..O. ....... ....... O.....O",
    10: "O.O.O.O ..O.O.. .O.O.OO OO.O... ..O.OOO ..O.O.. O.O.O.O",
}

GRID_BORDER = {
    "top 0": "....... ....... ....... ....... ....... ....... O..OO.O",
    "top 1": "....... ....... ....... ....... ....... ...O... O.O.O.O",
    "top 2": "....... ....... ....... ....... ....... ....... O.....O",
    "top 3": "....... ....... ....... ....... ....... ....... O.OO..O",
    "right 0": "O...... ....... O...... .O..... O...... ....... O......",
    "right 1": "O...... ....... O...... O...... ....... ....... O......",
    "right 2": "O...... ....... ....... ....... ....... ....... O......",
    "right 3": "O...... ....... .O..... OO..... ....... ....... O......",
    "bottom 0": "O..OO.O ....... ....... ....... ....... ....... .......",
    "bottom 1": "O.O.O.O ...O... ....... ....... ....... ....... .......",
    "bottom 2": "O.....O ....... ....... ....... ....... ....... .......",
    "bottom 3": "O.OO..O ....... ....... ....... ....... ....... .......",
    "left 0": "......O ....... ......O .....O. ......O ....... ......O",
    "left 1": "......O ....... ......O ......O ....... ....... ......O",
    "left 2": "......O ....... ....... ....... ....... ....... ......O",
    "left 3": "......O ....... ....OOO ..O..O. ..OO... ....... ......O",
    "TL": "....... ....... ....... ....... ....... ....... ......O",
    "TR": "....... ....... ....... ....... ....... ....... O......",
    "BL": "......O ....... ....... ....... ....... ....... .......",
    "BR": "O...... ....... ....... ....... ....... ....... .......",
}

N = 7
NEIGHBORS = [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]


def cells(picture):
    """The live cells of a tile, as a set of (x, y)."""
    return {(x, y) for y, row in enumerate(picture.split()) for x, c in enumerate(row) if c == "O"}


def load(grid_only=False):
    """The chosen set as two dicts of live-cell sets: tiles by number, border tiles by name."""
    t, b = (GRID_TILES, GRID_BORDER) if grid_only else (TILES, BORDER)
    return {k: cells(p) for k, p in t.items()}, {k: cells(p) for k, p in b.items()}


def shift(live, dx, dy):
    return {(x+dx, y+dy) for x, y in live}


def stable(live, where):
    """Is every cell in `where` unchanged after one generation?"""
    for x, y in where:
        n = sum((x+a, y+b) in live for a, b in NEIGHBORS)
        if (n not in (2, 3)) if (x, y) in live else (n == 3):
            return False
    return True


def still_life(live):
    return stable(live, {(x+a, y+b) for x, y in live for a, b in NEIGHBORS} | live)
