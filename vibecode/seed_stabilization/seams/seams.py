"""Every seam between two plain skew crystals that can go on for ever.

Two half-infinite crystals lean towards each other, W columns apart. a and b say where each crystal is cut (0 to 2),
p how the two line up in rows. A position is (row number mod 3, last row but one, last row), each row a W-bit number.
Positions that can't go on for ever, or that aren't on or between loops, are removed until nothing changes.

python seams.py 1 2 3 4      counts the positions for these widths
"""
import sys
import numpy as np

TETROMINO = ((0, 1), (0, 2), (1, 0), (1, 1))


def crystals(W, a, b, p, rows, side):
    """Live cells for rows 0 to rows-1 and columns -side to W+side-1. The seam columns are left empty."""
    g = np.zeros((rows, W + 2 * side), np.int8)
    for k in range(-side // 3 - 2, 3):
        for m in range(-side // 3 - 3, (rows + side) // 3 + 3):
            for r, c in TETROMINO:                        # each block is 1 row lower and 3 columns further in
                y, x = r + 1 + k + 3 * m, c + 3 * k + a   # left crystal
                if 0 <= y < rows and -side <= x < 0:
                    g[y, x + side] = 1
                y, x = y + p, W + 2 - b - c - 3 * k       # right crystal, a mirror image
                if 0 <= y < rows and W <= x < W + side:
                    g[y, x + side] = 1
    return g


def endless(W, a, b, p):
    """ok[t][x, y, z]: row y is stable between x and z. alive[t][x, y]: the position is on or between loops."""
    M = 1 << W
    g = crystals(W, a, b, p, 12, 12)
    x, y, z = np.meshgrid(*[np.arange(M)] * 3, indexing='ij', sparse=True)
    ok = []
    for t in range(3):
        rows = ((x, t + 5), (y, t + 6), (z, t + 7))
        cell = lambda v, r, c: (v >> c & 1) if 0 <= c < W else int(g[r, c + 12])
        good = np.ones((M, M, M), bool)
        for c in range(-1, W + 1):
            s = cell(y, t + 6, c)
            n = sum(cell(v, r, c + d) for v, r in rows for d in (-1, 0, 1)) - s
            good &= np.broadcast_to(np.where(np.asarray(s) == 1, (n == 2) | (n == 3), n != 3), good.shape)
        ok.append(good)
    alive = [np.ones((M, M), bool) for _ in range(3)]

    def trim(keep):
        while True:
            new = [alive[t] & keep(t) for t in range(3)]
            same = all((new[t] == alive[t]).all() for t in range(3))
            alive[:] = new
            if same:
                return
    trim(lambda t: (ok[t] & alive[(t + 1) % 3][None, :, :]).any(2))
    trim(lambda t: (ok[(t - 1) % 3] & alive[(t - 1) % 3][:, :, None]).any(0))
    return ok, alive


LAYOUTS = [(a, b, p) for a in range(3) for b in range(3) for p in range(3)]

if __name__ == '__main__':
    for W in map(int, sys.argv[1:]):
        print(f'width {W}: {sum(int(x.sum()) for l in LAYOUTS for x in endless(W, *l)[1])} endless positions', flush=True)
