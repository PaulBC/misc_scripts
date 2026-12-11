"""
common.py -- the radius-4 Hex Connect board, as the learning scripts see it.

Everything here reuses the geometry of ../hextable.py (cell order, ports,
caps), so a board is the same 61 bits as in the game, the table and the
puzzle library.

The pieces:

  Board      tile bits -> loop labels, loop count, and the red walls.
  Table      the 1,848,868 single-loop tilings, and exact labels for a board:
             its distance to one loop, and which cells lie on some shortest
             path ("good" flips).  One numpy scan, about 3 ms.
  features   the network's input: a stack of 9x9 planes in axial coordinates.
  SYMS       the board symmetries that keep the caps, for data augmentation.

Ports and corners.  Port 6*i+k is the midpoint of edge k of cell i, and edge k
faces neighbour RING[k].  Corner k lies between edges k and k+1.  A tile with
bit b wraps the corners k with k % 2 == b (its arc there joins ports k and
k+1), and its three walls run from the centre to the other three corners.
The wall to corner k separates the arcs that carry ports k-1 and k+1, so it is
red -- a flip would join two different loops there -- exactly when those two
ports are on different loops.  A tile shows a red Y (a merge), two red walls
(a push) or none (a split); one red wall cannot happen.
"""

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from hextable import RING, make_figure, tile_partner, unpack_table  # noqa: E402

R = 4
SIDE = 2 * R + 1                       # the 9x9 array the board sits in
CELLS, INDEX, CROSS = make_figure(R, 0)
N = len(CELLS)                          # 61
PART = [[tile_partner(p, b) for p in range(6 * N)] for b in (0, 1)]

# cell i sits at row b+R, column a+R of the 9x9 array
ROW = np.array([c[1] + R for c in CELLS])
COL = np.array([c[0] + R for c in CELLS])
ONBOARD = np.zeros((SIDE, SIDE), np.float32)
ONBOARD[ROW, COL] = 1


# ------------------------------------------------------------------ boards

def labels(bits):
    """Loop label of every port, and the number of loops."""
    lab = [-1] * (6 * N)
    k = 0
    for s in range(6 * N):
        if lab[s] >= 0:
            continue
        p = s
        while lab[p] < 0:
            lab[p] = k
            q = PART[bits[p // 6]][p]
            lab[q] = k
            p = CROSS[q]
        k += 1
    return lab, k


def red_walls(bits, lab):
    """red[i][k] = 1 if cell i has a red wall to corner k."""
    red = np.zeros((N, 6), np.uint8)
    for i in range(N):
        b = bits[i]
        for k in range(6):
            if k % 2 == b:
                continue                 # corner k is wrapped by an arc, no wall
            if lab[6 * i + (k + 5) % 6] != lab[6 * i + (k + 1) % 6]:
                red[i, k] = 1
    return red


def loop_count(bits):
    return labels(bits)[1]


def word(bits):
    return sum(int(b) << i for i, b in enumerate(bits))


def from_word(w):
    return [(w >> i) & 1 for i in range(N)]


def from_line(s):
    s = s.split()[0]
    if len(s) != N or set(s) - {"0", "1"}:
        raise ValueError(f"not a {N}-character 0/1 board: {s[:20]}...")
    return [int(ch) for ch in s]


def to_line(bits):
    return "".join(str(int(b)) for b in bits)


def read_board_file(path):
    """Boards (as bit lists) from a file of 0/1 lines, like hex-connect-levels.txt."""
    out = []
    with open(path) as f:
        for line in f:
            parts = line.split()
            if parts and not parts[0].startswith("#"):
                out.append(from_line(parts[0]))
    return out


# ------------------------------------------------------------------ table

class Table:
    """Every single-loop tiling, and exact labels for any board."""

    def __init__(self, path=None):
        path = path or os.path.join(os.path.dirname(HERE), "hex-connect-r4.bin")
        with open(path, "rb") as f:
            raw = f.read()
        if raw[:2] == b"\x1f\x8b":                     # the packed web file
            self.tab = np.array(unpack_table(raw), dtype=np.uint64)
        else:                                          # raw little-endian uint64
            self.tab = np.frombuffer(raw, dtype="<u8").copy()

    def label(self, bits):
        """(distance to one loop, 61-element 0/1 array of good flips).

        A flip moves the distance by exactly one (every solution has 24 ones,
        so all distances from a board have the same parity).  It is a good
        flip -- one step closer -- exactly when some nearest solution differs
        from the board in that cell."""
        x = self.tab ^ np.uint64(word(bits))
        c = np.bitwise_count(x)
        d = int(c.min())
        m = int(np.bitwise_or.reduce(x[c == d]))
        good = np.array([(m >> i) & 1 for i in range(N)], np.uint8)
        return d, good


# ------------------------------------------------------------------ input

# Input planes, each 9x9:
#   0      on the board (1) or padding (0)
#   1      tile bit
#   2..7   red wall to corner k, for k = 0..5
N_PLANES = 8


def features(bits):
    """The network input for one board: float32 array (N_PLANES, 9, 9)."""
    lab, _ = labels(bits)
    red = red_walls(bits, lab)
    x = np.zeros((N_PLANES, SIDE, SIDE), np.float32)
    x[0] = ONBOARD
    x[1, ROW, COL] = np.asarray(bits, np.float32)
    for k in range(6):
        x[2 + k, ROW, COL] = red[:, k]
    return x


# ------------------------------------------------------------------ symmetry

def _sym_maps():
    """Symmetries of the hexagon that keep the cap pairing.

    A symmetry is a rotation by r*60 degrees, optionally after a mirror.  It
    sends cell (a,b) to another cell and edge direction k to another
    direction, so it sends ports to ports; it keeps the board exactly when it
    commutes with the crossing map (including the caps along the border).
    Odd rotations and the mirror swap the two tile pairings, so they also
    flip every tile bit.  Returns [(cell_perm, flip_bits)], where board bits
    map as new[cell_perm[i]] = old[i] ^ flip_bits."""
    rot = lambda a, b: (a - b, a)              # 60 degrees: direction k -> k+1
    out = []
    for mirror in (False, True):
        for r in range(6):
            def cell_map(c, r=r, mirror=mirror):
                a, b = (c[1], c[0]) if mirror else c
                for _ in range(r):
                    a, b = rot(a, b)
                return (a, b)

            def dir_map(k, r=r, mirror=mirror):
                k = (2 - k) % 6 if mirror else k
                return (k + r) % 6

            perm = [INDEX[cell_map(c)] for c in CELLS]
            port = lambda p: 6 * perm[p // 6] + dir_map(p % 6)
            if all(CROSS[port(p)] == port(CROSS[p]) for p in range(6 * N)):
                # tile 0 pairs edges (0,1): does the image pair stay a tile-0 pair?
                e0, e1 = dir_map(0), dir_map(1)
                flip = 0 if tile_partner(e0, 0) == e1 else 1
                out.append((np.array(perm), flip, (mirror, r)))
    return out


SYMS = _sym_maps()


def apply_sym(sym, bits, good=None):
    """A board (and its good-flip labels) under one symmetry."""
    perm, flip, _ = sym
    nb = np.empty(N, np.uint8)
    nb[perm] = np.asarray(bits, np.uint8) ^ flip
    if good is None:
        return nb
    ng = np.empty(N, np.uint8)
    ng[perm] = good
    return nb, ng


if __name__ == "__main__":
    print(f"{N} cells; symmetries keeping the caps:",
          [("mirror " if m else "") + f"rot {60 * r}" for _, _, (m, r) in SYMS])
