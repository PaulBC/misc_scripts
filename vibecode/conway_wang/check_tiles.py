"""Check the 7x7 tiles.

    python check_tiles.py               both parts, for the self-aligning set (a few minutes)
    python check_tiles.py --part 1      only the part that needs no libraries
    python check_tiles.py --grid-only   part 1, for the first set

Part 1 checks the tiles on the 7x7 grid: insides, corners and all 242 edges.
Part 2 checks that the tiles align themselves. It needs python-sat (pip install python-sat)."""
import argparse
from itertools import product

from tiles import COLORS as C, N, NEIGHBORS, load, shift, stable


def part1(tiles):
    for k in tiles:  # inside each tile; each corner is one live cell or a diagonal pair
        assert stable(tiles[k], product(range(1, N-1), repeat=2)), k
        for (cx, sx), (cy, sy) in product(((0, 1), (N-1, -1)), repeat=2):
            corner = [p in tiles[k] for p in ((cx, cy), (cx+sx, cy), (cx, cy+sy), (cx+sx, cy+sy))]
            assert corner in ([True, False, False, False], [False, True, True, False]), k
    for kinds in product((0, 1), repeat=4):  # all 16 ways for four corners to meet are still lifes
        junction = set()
        for (right, below), diagonal in zip(product((0, 1), repeat=2), kinds):
            def at(i, j):
                return (i if right else -1-i, j if below else -1-j)
            junction |= {at(1, 0), at(0, 1)} if diagonal else {at(0, 0)}
        assert stable(junction, product(range(-4, 4), repeat=2)), kinds
    matching = mismatched = 0
    for a, b in product(tiles, repeat=2):  # an edge is stable exactly when its colors match
        side = stable(tiles[a] | shift(tiles[b], N, 0), product((N-1, N), range(1, N-1)))
        down = stable(tiles[a] | shift(tiles[b], 0, N), product(range(1, N-1), (N-1, N)))
        assert side == (C[a][1] == C[b][3]) and down == (C[a][2] == C[b][0]), (a, b)
        matching += side + down
        mismatched += 2 - side - down
    print("Part 1: %d matching edges are stable, %d mismatched edges are not." % (matching, mismatched))


def part2(tiles, m):
    """Tiles may be placed anywhere without overlapping, with gaps allowed. Put any tile at the origin and
    require every cell within m cells of it to be stable. Can it lack an exactly aligned neighbor?"""
    from pysat.card import CardEnc, EncType
    from pysat.solvers import Solver
    top, cnf = 0, []

    def new():
        nonlocal top
        top += 1
        return top
    span = range(-m-N, N+m+1)
    place = {(k, x, y): new() for k in tiles for x in span for y in span}
    cover, live = {}, {}
    for (k, x, y), v in place.items():
        for u, w in product(range(N), repeat=2):
            cover.setdefault((x+u, y+w), []).append(v)
        for u, w in tiles[k]:
            live.setdefault((x+u, y+w), []).append(v)
    for vs in cover.values():  # no overlaps
        e = CardEnc.atmost(vs, 1, top_id=top, encoding=EncType.seqcounter)
        top = max(top, e.nv)
        cnf += e.clauses
    cell = {}
    for p in product(range(-m-1, N+m+1), repeat=2):  # a cell is live exactly when some tile makes it live
        c = cell[p] = new()
        cnf.append([-c] + live.get(p, []))
        cnf += [[-v, c] for v in live.get(p, [])]
    window = list(product(range(-m, N+m), repeat=2))
    for x, y in window:
        g = [None]*4  # g[j]: more than j of the neighbors counted so far are live
        for i, v in enumerate(cell[x+a, y+b] for a, b in NEIGHBORS):
            h = [None]*4
            for j in range(min(4, i+1)):
                z = h[j] = new()
                keep = [g[j]] if g[j] else []
                prev = [g[j-1]] if j else []
                cnf += [[-q, z] for q in keep] + [[-v, z] + [-q for q in prev], [-z, v] + keep]
                cnf += [[-z, q] + keep for q in prev]
            g = h
        c = cell[x, y]
        cnf += [[-c, g[1]], [-c, -g[3]], [c, -g[2], g[3]]]
    sides = dict(right=(N, 0), left=(-N, 0), above=(0, -N), below=(0, N))
    for name in ("cadical153", "glucose4", "minisat22"):
        with Solver(name=name, bootstrap_with=cnf) as s:
            escapes = []
            for k in tiles:
                assert s.solve(assumptions=[place[k, 0, 0]])  # the tile can be used at all
                true = set(s.get_model())
                assert stable({p for p, v in cell.items() if v in true}, window)  # and the encoding is right
                for side, (dx, dy) in sides.items():
                    if s.solve(assumptions=[place[k, 0, 0]] + [-place[q, dx, dy] for q in tiles]):
                        escapes.append((k, side))
            print("Part 2, margin %d, %s: ways to avoid an aligned neighbor: %s" % (m, name, escapes or "none"),
                  flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--part", type=int, choices=(1, 2))
    ap.add_argument("--margin", type=int, default=8, help="window size for part 2 (default 8)")
    ap.add_argument("--grid-only", action="store_true", help="check the first set (part 1 only)")
    a = ap.parse_args()
    if a.grid_only and a.part == 2:
        ap.error("part 2 is only for the self-aligning set")
    tiles = load(a.grid_only)[0]
    if a.part != 2:
        part1(tiles)
    if a.part != 1 and not a.grid_only:
        part2(tiles, a.margin)
