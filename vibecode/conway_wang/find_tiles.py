"""Search for 7x7 Life versions of the Jeandel-Rao tiles. Needs python-sat (pip install python-sat).

    python find_tiles.py --grid-only   tiles that work on the 7x7 grid (about a second)
    python find_tiles.py               self-aligning tiles (about 3 minutes with the default seed)

On the grid, the SAT problem says that each tile is stable inside and that an edge between two tiles is
stable exactly when its colors match. Corners need no such rule: each is a single live cell or a diagonal
pair, and any four of those form a still life.

For self-alignment the script repeats: solve for a set of tiles; look for stable arrangements in which some
tile lacks an exactly aligned neighbor; require those arrangements to be unstable; solve again."""
import argparse
import random
import time
from itertools import combinations, product

from pysat.solvers import Cadical153

from sat_life import Life
from tiles import COLORS as C, N, NEIGHBORS

SIDES = ((N, 0), (-N, 0), (0, -N), (0, N))


def around(f, x, y):
    return f(x, y), [f(x+a, y+b) for a, b in NEIGHBORS]


def tile_variables(life, grid_only):
    """A literal for each cell of each tile."""
    cell, shared = {}, {}
    for k in C:
        for right, below in product((0, 1), repeat=2):
            def at(i, j):
                return (k, N-1-i if right else i, N-1-j if below else j)
            diagonal = -life.T if grid_only else life.new()
            cell[at(0, 0)] = -diagonal
            cell[at(1, 0)] = cell[at(0, 1)] = diagonal
            cell[at(1, 1)] = -life.T
        top, right, bottom, left = C[k]
        for x, y in product(range(N), repeat=2):
            if (k, x, y) in cell:
                continue
            key = (k, x, y)
            if grid_only:  # sides of the same color look the same, two cells deep: a much smaller search
                key = (("left", left, x, y) if x < 2 else ("right", right, x, y) if x >= N-2 else
                       ("top", top, x, y) if y < 2 else ("bottom", bottom, x, y) if y >= N-2 else key)
            if key not in shared:
                shared[key] = life.new()
            cell[k, x, y] = shared[key]
    return cell


def grid_rules(life, cell):
    for k in C:
        for x, y in product(range(1, N-1), repeat=2):
            life.stable(*around(lambda i, j: cell[k, i, j], x, y))
    for a, b in product(C, repeat=2):
        def side(i, j):
            return cell[a, i, j] if i < N else cell[b, i-N, j]

        def down(i, j):
            return cell[a, i, j] if j < N else cell[b, i, j-N]
        for f, seam, match in ((side, list(product((N-1, N), range(1, N-1))), C[a][1] == C[b][3]),
                               (down, list(product(range(1, N-1), (N-1, N))), C[a][2] == C[b][0])):
            if match:
                for p in seam:
                    life.stable(*around(f, *p))
            else:
                life.add([life.unstable(*around(f, *p)) for p in seam])


def escapes(tiles, m, only=None):
    """Stable arrangements within m cells of a tile that lacks an aligned neighbor.
    Returns {(tile, side): [(tile, x, y), ...]}."""
    life = Life()
    place, used = {}, {}
    span = range(-m-N, N+m+1)
    for p in product(span, repeat=2):
        q = used[p] = life.new()
        here = [place.setdefault((k,)+p, life.new()) for k in tiles]
        life.add([-q] + here)
        for v in here:
            life.add([-v, q])
        for a, b in combinations(here, 2):
            life.add([-a, -b])
    for (x, y), q in used.items():  # no overlaps
        for dx, dy in product(range(N), range(1-N, N)):
            if (dx > 0 or dy > 0) and (x+dx, y+dy) in used:
                life.add([-q, -used[x+dx, y+dy]])
    live = {}
    for (k, x, y), v in place.items():
        for u, w in tiles[k]:
            live.setdefault((x+u, y+w), []).append(v)
    cell = {}
    for p in product(range(-m-1, N+m+1), repeat=2):
        c = cell[p] = life.new()
        life.add([-c] + live.get(p, []))
        for v in live.get(p, []):
            life.add([-v, c])
    for x, y in product(range(-m, N+m), repeat=2):
        life.stable(*around(lambda i, j: cell[i, j], x, y))
    found = {}
    with Cadical153(bootstrap_with=life.take()) as s:
        for k, side in only or product(tiles, SIDES):
            if s.solve(assumptions=[place[k, 0, 0], -used[side]]):
                true = set(s.get_model())
                found[k, side] = [p for p, v in place.items() if v in true]
    return found


def ban(life, cell, arrangement, m):
    """Require some cell within the window to be unstable in this arrangement, whatever the tiles look like."""
    own = {(x+u, y+w): cell[k, u, w] for k, x, y in arrangement for u, w in product(range(N), repeat=2)}
    inside = {(x+u, y+w) for _, x, y in arrangement for u, w in product(range(1, N-1), repeat=2)}
    life.add([life.unstable(*around(lambda i, j: own.get((i, j), -life.T), *p))
              for p in product(range(-m, N+m), repeat=2) if p not in inside])


def show(tiles):
    for k in tiles:
        print('    %d: "%s",' % (k, " ".join("".join("O" if (x, y) in tiles[k] else "." for x in range(N))
                                            for y in range(N))))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--grid-only", action="store_true")
    ap.add_argument("--seed", type=int, default=2)
    ap.add_argument("--minutes", type=float, default=60, help="give up after this long (default 60)")
    a = ap.parse_args()
    rng, start, small, large = random.Random(a.seed), time.time(), 4, 8
    life = Life()
    cell = tile_variables(life, a.grid_only)
    grid_rules(life, cell)
    solver = Cadical153(bootstrap_with=life.take())
    turn = banned = 0
    while time.time() - start < 60*a.minutes:
        if not solver.solve():
            print("No solution.")
            return
        true = set(solver.get_model())
        tiles = {k: {(x, y) for x, y in product(range(N), repeat=2) if cell[k, x, y] in true} for k in C}
        if a.grid_only:
            show(tiles)
            return
        turn += 1
        # a small window is quick but leaves room for false alarms, so recheck its finds in a larger one
        found = escapes(tiles, small)
        real = escapes(tiles, large, list(found)) if found else {}
        print("# round %d: %d escapes within %d cells, %d within %d; %d arrangements banned, %d s"
              % (turn, len(found), small, len(real), large, banned, time.time()-start), flush=True)
        if not real:
            print("# self-aligning: no escapes within %d cells" % large)
            show(tiles)
            return
        for key in rng.sample(list(real), min(8, len(real))):
            ban(life, cell, found[key], small)
            banned += 1
        for clause in life.take():
            solver.add_clause(clause)
    print("Out of time.")


if __name__ == "__main__":
    main()
