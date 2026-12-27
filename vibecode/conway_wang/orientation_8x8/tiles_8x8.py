"""8x8 tiles that reject turned or flipped neighbors, as data. Same numbering and colors as ../tiles.py.
Rows are listed top to bottom; O is a live cell."""

TILES = {
    0: "O..OOO.O ..O..... OO.OOOO. ...O...O ...O.O.. .OO..OO. O..OO... .OO..O.O",
    1: ".O.OOO.O O.O..... ..O..OO. .OO.O..O O..O.O.. ..O..OO. O.OOO... .O...O.O",
    2: "O...OO.O ..OO.... OO..OOOO ..OO...O .O..O... ..O..O.. O.OOO... .O.....O",
    3: ".O..OOO. O.O.O..O ..O..O.O .O.O.O.. .O.O.O.O O.O..OO. O..OO... .OO..O.O",
    4: ".O.OOO.O O.O..... ..O.O.OO .O..OO.O .OOO...O O....OO. O.OO.O.. .O.O...O",
    5: ".O...O.O O.OOOO.. O.O...O. O..O.O.. OO.OO... .O...... O..OO... .OO..O.O",
    6: "O...OO.O ..OO.... OO...OOO .O.OO..O .O..O... ..O..... O.OO.... .O...O.O",
    7: ".O.OOO.O O.O..... O..O.OO. ..OO.O.. OO...O.. O..OO... O.OO.... .O...O.O",
    8: ".O.OOO.O O.O..... O.O..OO. ...OOO.O OOO..... O...OOO. O.OO.O.. .O.O...O",
    9: ".O.OO..O O.O.O... O....OOO .OOOO..O O...O... O.O..... O.OO.... .O...O.O",
    10: "O..O.O.O ..O..O.. O.O.O.O. ..O.OO.. .OO..... ..O..... O..OO... .OO..O.O",
}

# border tiles, by side and color, and corner pieces
BORDER = {
    "top 0": "........ ........ .....OO. .O..O..O .OOOO..O O....OO. O.OO.O.. .O.O...O",
    "top 1": "........ ........ ..O...O. .O.O.O.O .O.O.O.O O.O..OO. O..OO... .OO..O.O",
    "top 2": "........ ........ .....OO. .O..O..O .OOOO..O O....OO. O.OOO... .O...O.O",
    "top 3": "........ ......OO .......O .OO....O .O...OO. O..O..O. O.OOO... .O.....O",
    "right 0": ".O...... O..O.... O.OO.... O...OO.. OO.O..O. ....O.O. .....O.. O.......",
    "right 1": ".O...... O.O..... O.O..... ...OO... OO.O.O.. O..O.O.. O.O.O... .O.O....",
    "right 2": ".O...... O.O..... ..O..... .O.OO... .O.O.O.. O.....O. O.OOOO.. .O.O....",
    "right 3": ".O...... O.O..... ..O..... .O...... O....... ........ ........ O.......",
    "bottom 0": ".O.O.O.O O...OO.. ......OO ......O. .......O ......OO ........ ........",
    "bottom 1": "O..O.O.O ..O..O.. O.O.O.OO .O.OO.O. .O.....O ..O.OO.O .OO.O.O. ........",
    "bottom 2": ".O.OOO.O O.O..... ..O..OOO ..O.O... ...O..OO ....OO.O ........ ........",
    "bottom 3": ".O.OO..O O.O.O... ..O..OOO ..OOO... .....OOO ....O..O .....OO. ........",
    "left 0": ".....O.O ....OO.. ......O. ....OO.. ....O... .....O.. ....OO.. .....O.O",
    "left 1": ".....O.O ....OO.. ......O. ....OO.O ...O.O.. ...O..O. ....OO.. .....O.O",
    "left 2": ".....O.O ....OO.. ...O..OO ....O..O ...OO.O. ...O..O. ....OO.. .....O.O",
    "left 3": ".....O.O ...OO... ..O..OOO ...OO..O ....O... ...O.... ...OO... .....O.O",
    "TL": "........ ......OO .....O.O .....O.O ....OO.O ......O. ....OO.. .....O.O",
    "TR": "........ ........ ........ .O...... .OOO.... O...O... O.O.O... .O.O....",
    "BL": ".....O.O ....OO.. ......OO ......O. .......O ......OO ........ ........",
    "BR": ".O...... O.O..... ..O..... ..O.O... ...O.O.. .....O.. .....OO. ........",
}
