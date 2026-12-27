"""Lets the scripts here use the helpers in the parent directory, with 8x8 tiles."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import tiles as parent  # noqa: E402
from tiles_8x8 import BORDER, TILES  # noqa: E402

N = 8
COLORS = parent.COLORS
tiles = {k: parent.cells(p) for k, p in TILES.items()}
border = {k: parent.cells(p) for k, p in BORDER.items()}


def turn(live, quarter_turns, flip=False):
    """A tile flipped left to right (if asked), then turned clockwise."""
    if flip:
        live = {(N-1-x, y) for x, y in live}
    for _ in range(quarter_turns % 4):
        live = {(N-1-y, x) for x, y in live}
    return set(live)
