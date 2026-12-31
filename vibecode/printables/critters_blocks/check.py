"""Check that the blocks fit together and follow the Critters rule. Needs numpy and manifold3d.

    python check.py
    python check.py --size-mm 10.6

Runs a spaceship for its whole period, stacks the blocks it calls for, pegs every block to all its neighbors,
and looks for anything that overlaps. Then it drops blocks straight down into place and tries each bump in each dent."""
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


def place(x, y, layer, cells, size, hole, cache={}):
    """Block whose lower left cell is (x, y), turned to match the cells."""
    if cells not in cache:
        turn = next(i for i in range(4) if "".join(map(str, cells[i:] + cells[:i])) in M.KINDS)
        cache[cells] = M.block(cells[turn:] + cells[:turn], size, hole=hole).rotate((0, 0, 45 + 90*turn))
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
    ap.add_argument("--hole-mm", type=float, help="default 0.22 of the block")
    a = ap.parse_args()
    size = a.size_mm
    hole = round(0.22*size, 1) if a.hole_mm is None else a.hole_mm
    tall = size/np.sqrt(2)  # from one layer to the next

    after = [M.critters(c) for c in itertools.product((0, 1), repeat=4)]
    assert len(set(after)) == 16, "the rule has to be reversible"
    phase, steps, move = spaceship()
    print("spaceship moves %s cells in %d steps" % (move, steps))

    _, layers = run(steps, 16, (5, 5), phase)
    solids = [[(x, y, place(x, y, t, c, size, hole)) for x, y, c in used if 2 <= x < 13 and 2 <= y < 13]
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

    if hole:  # a peg between every two neighbors
        peg = M.pin(size, hole)
        hit, pegs = 0.0, 0
        for t, layer in enumerate(solids):
            here = {(x, y): s for x, y, s in layer}
            for x, y in here:
                around = []
                for turn, (dx, dy) in enumerate(((2, 0), (0, 2), (-2, 0), (0, -2))):
                    if (x + dx, y + dy) in here:
                        around.append(peg.rotate((0, 0, 90*turn)).translate(
                            ((x + 1 + dx/2)*size/2, (y + 1 + dy/2)*size/2, t*tall)))
                hit = max([hit] + [(p ^ here[x, y]).volume() for p in around] +
                          [(p ^ q).volume() for p, q in itertools.combinations(around, 2)])
                pegs += len(around)
        print("%d pegs, largest overlap %.4f mm3" % (pegs//2, hit))
        assert hit < 1e-3

        # in and around one block: rods both ways, or a rod one way and pegs the other, with a key either way
        under = M.rod(3*size, hole)
        over = under.rotate((180, 0, 0))
        key = M.key(size).rotate((180, 0, 0)).translate((size/2, size/2, 0))
        pegs = [peg.rotate((0, 0, 90)).translate((0, side*size/2, 0)) for side in (-1, 1)]
        sets = [under, over.rotate((0, 0, 90)), key], [under, *pegs, key], [over, *pegs, key]
        hit = max((p ^ q).volume() for joiners in sets for p, q in itertools.combinations(joiners, 2))
        for kind in M.KINDS:
            keyed = M.block([int(k) for k in kind], size, hole=hole, keyed=True).rotate((0, 0, 45))
            hit = max([hit] + [(j ^ keyed.rotate((0, 0, 90*turn))).volume()
                               for joiners in sets for j in joiners for turn in range(4)])
            for up in np.arange(0, size/2, 0.5):  # the key going in, and the next block over it
                hit = max(hit, (key.translate((0, 0, up)) ^ keyed).volume())
            hit = max(hit, (key.translate((-size/2, -size/2, -tall)) ^ keyed).volume())
        shell = M.block((0, 0, 0, 0), size, hole=hole).rotate((0, 0, 45))
        rise = next(z for z in np.arange(0, size, 0.02) if (under.translate((0, 0, z)) ^ shell).volume() > 1e-3)
        print("a lower rod can rise %.2f mm" % rise)
        assert (under.translate((0, 0, rise)) ^ over.translate((0, 0, -rise)).rotate((0, 0, 90))).volume() < 1e-3
        print("rods both ways, pegs and key, largest overlap %.4f mm3" % hit)
        assert hit < 1e-3

    drop = 0.0
    for x, y, s in solids[1]:
        below = [o for u, v, o in solids[0] if abs(u - x) == 1 and abs(v - y) == 1]
        for up in np.arange(0, tall, 0.5):
            drop = max([drop] + [(s.translate((0, 0, up)) ^ o).volume() for o in below])
    print("largest overlap while a block drops into place %.4f mm3" % drop)
    assert drop < 1e-3

    for bump, dent in itertools.product((0, 1), repeat=2):
        low = place(0, 0, 0, (1 - bump,)*4, size, hole)  # turns into four of the bump
        overlap = (low ^ place(1, 1, 1, (dent,)*4, size, hole)).volume()
        print("%s in the dent for a %s: %.2f mm3" % (*(("step", "dome")[k] for k in (bump, dent)), overlap))
        assert (overlap < 1e-3) == (bump == dent)
    print("OK")


if __name__ == "__main__":
    main()
