"""Check that the blocks fit together and follow the Critters rule. Needs numpy and manifold3d.

    python check.py
    python check.py --size-mm 24 --rod-mm 4

Runs a spaceship for its whole period, stacks the blocks it calls for, puts a rod through every row, and looks for
anything that overlaps. Then it drops blocks straight down into place and tries each bump in each dent."""
import argparse
import itertools

import numpy as np

import make_blocks as M

SHIP = ((1, 1), (2, 2), (2, 3), (1, 4))  # live cells (x, y), from the forum thread: $bo$2bo$2bo$bo!
AROUND = ((1, 1), (0, 1), (0, 0), (1, 0))  # cells of a block, counterclockwise


def step(grid, phase):
    """One step on a torus. Returns the new grid and the blocks used, as (x, y, cells before)."""
    new, used = grid.copy(), []
    n = len(grid)
    for x in range(phase, n + phase, 2):
        for y in range(phase, n + phase, 2):
            where = [((x + i) % n, (y + j) % n) for i, j in AROUND]
            old = tuple(int(grid[w]) for w in where)
            for w, c in zip(where, M.critters(old)):
                new[w] = c
            used.append((x, y, old))
    return new, used


def run(steps=4, n=16, at=(5, 5), phase=0):
    grid = np.zeros((n, n), int)
    for x, y in SHIP:
        grid[at[0] + x, at[1] + y] = 1
    grids, layers = [grid], []
    for t in range(steps):
        grid, used = step(grid, (phase + t) % 2)
        grids.append(grid)
        layers.append(used)
    return grids, layers


def place(x, y, layer, cells, size, width, cache={}):
    """Block whose lower left cell is (x, y), turned to match the cells."""
    if cells not in cache:
        turn = next(i for i in range(4) if "".join(map(str, cells[i:] + cells[:i])) in M.KINDS)
        cache[cells] = M.block(cells[turn:] + cells[:turn], size, rod_width=width).rotate((0, 0, 45 + 90*turn))
    return cache[cells].translate(((x + 1)*size/2, (y + 1)*size/2, layer*size/np.sqrt(2)))


def spaceship():
    """Offset of the first blocks, steps in the period and distance moved."""
    for phase, steps in itertools.product((0, 1), range(2, 13, 2)):
        grids, _ = run(steps, 32, (12, 12), phase)
        for move in itertools.product(range(-6, 7), repeat=2):
            if any(move) and (np.roll(grids[0], move, (0, 1)) == grids[-1]).all():
                return phase, steps, move
    raise SystemExit("the spaceship does not come back")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--size-mm", type=float, default=20)
    ap.add_argument("--rod-mm", type=float, default=3)
    a = ap.parse_args()
    size, width = a.size_mm, a.rod_mm
    tall = size/np.sqrt(2)  # from one layer to the next

    after = [M.critters(c) for c in itertools.product((0, 1), repeat=4)]
    assert len(set(after)) == 16, "the rule has to be reversible"
    phase, steps, move = spaceship()
    print("spaceship moves %s cells in %d steps" % (move, steps))

    _, layers = run(steps, 16, (5, 5), phase)
    solids = [[(x, y, place(x, y, t, c, size, width)) for x, y, c in used if 2 <= x < 13 and 2 <= y < 13]
              for t, used in enumerate(layers)]
    pairs, worst = 0, 0.0
    for t, layer in enumerate(solids):
        for i, (x, y, s) in enumerate(layer):
            for u, v, o in layer[:i] + [b for above in solids[t + 1:t + 3] for b in above]:
                if abs(u - x) <= 2 and abs(v - y) <= 2:
                    worst = max(worst, (s ^ o).volume())
                    pairs += 1
    print("%d blocks, %d neighboring pairs, largest overlap %.4f mm3" % (sum(map(len, solids)), pairs, worst))
    assert worst < 1e-3

    if width:  # rods along x and y in turn, one through every row of blocks
        hit, rods = 0.0, 0
        for t, layer in enumerate(solids):
            for row in sorted({b[1 - t % 2] for b in layer}):
                rod = M.rod(9*size, width).rotate((45, 0, 0)).rotate((0, 0, 90*(t % 2)))
                middle, across = 4*size, (row + 1)*size/2
                rod = rod.translate((*((across, middle) if t % 2 else (middle, across)), t*tall))
                hit = max([hit] + [(rod ^ s).volume() for near in solids[max(t - 1, 0):t + 2] for _, _, s in near])
                rods += 1
        print("%d rods, largest overlap with a block %.4f mm3" % (rods, hit))
        assert hit < 1e-3
        over = M.half_rod(9*size, width)
        under = over.rotate((180, 0, 0)).rotate((0, 0, 90))
        cross = over + under
        hit = max((cross.translate(((x + 1)*size/2, (y + 1)*size/2, 0)) ^ s).volume() for x, y, s in solids[0])
        hit = max(hit, (over ^ under).volume())
        print("half rods crossing in a layer, largest overlap %.4f mm3" % hit)
        assert hit < 1e-3

    drop = 0.0
    for x, y, s in solids[1]:
        below = [o for u, v, o in solids[0] if abs(u - x) == 1 and abs(v - y) == 1]
        for up in np.arange(0, tall, 0.5):
            drop = max([drop] + [(s.translate((0, 0, up)) ^ o).volume() for o in below])
    print("largest overlap while a block drops into place %.4f mm3" % drop)
    assert drop < 1e-3

    for bump, dent in itertools.product((0, 1), repeat=2):
        low = place(0, 0, 0, (1 - bump,)*4, size, width)  # turns into four of the bump
        overlap = (low ^ place(1, 1, 1, (dent,)*4, size, width)).volume()
        print("%s in the dent for a %s: %.2f mm3" % (*(("step", "dome")[k] for k in (bump, dent)), overlap))
        assert (overlap < 1e-3) == (bump == dent)
    print("OK")


if __name__ == "__main__":
    main()
