"""Design border tiles for a set of 7x7 tiles. Needs python-sat (pip install python-sat).

    python find_border.py               for the self-aligning set (seconds)
    python find_border.py --grid-only   for the first set

Solves for 16 border tiles (one per side and color) and 4 corner pieces together, so that each border tile
fits every tile edge of its color, border tiles on the same side can go in any order, and nothing outside
the border changes. Then removes live cells one at a time where it can. Prints the result in the format of
tiles.py. The answer is not unique, so it can differ from the border tiles there."""
import argparse
from itertools import product

from pysat.solvers import Cadical153

from sat_life import Life
from tiles import COLORS as C, N, NEIGHBORS, load

SIDES = ("top", "right", "bottom", "left")
CORNERS = ("TL", "TR", "BL", "BR")
E = N-1
# where each piece meets the patch, and which of its cells are kept dead along the outside
INNER = {"top": [(0, E), (E, E)], "bottom": [(0, 0), (E, 0)],
         "left": [(E, 0), (E, E)], "right": [(0, 0), (0, E)],
         "TL": [(E, E)], "TR": [(0, E)], "BL": [(E, 0)], "BR": [(0, 0)]}
OUTER = {"top": "T", "bottom": "B", "left": "L", "right": "R", "TL": "TL", "TR": "TR", "BL": "BL", "BR": "BR"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--grid-only", action="store_true")
    tiles = load(ap.parse_args().grid_only)[0]
    life = Life()
    dead, cell, free = -life.T, {}, []

    def piece(name, kind):
        for cx, cy in INNER[kind]:  # a single live cell or a diagonal pair, as in the tiles
            diagonal = life.new()
            dx, dy = 1 if cx == 0 else -1, 1 if cy == 0 else -1
            cell[name, cx, cy] = -diagonal
            cell[name, cx+dx, cy] = cell[name, cx, cy+dy] = diagonal
            cell[name, cx+dx, cy+dy] = dead
        for x, y in product(range(N), repeat=2):
            if (name, x, y) not in cell:
                edge = dict(T=y == 0, B=y == E, L=x == 0, R=x == E)
                if any(edge[s] for s in OUTER[kind]):
                    cell[name, x, y] = dead
                else:
                    cell[name, x, y] = life.new()
                    free.append(cell[name, x, y])

    pieces = ["%s %d" % (s, c) for s in SIDES for c in range(4)] + list(CORNERS)
    for p in pieces:
        piece(p, p.split()[0])
    for k in tiles:
        for x, y in product(range(N), repeat=2):
            cell[k, x, y] = life.T if (x, y) in tiles[k] else dead

    def get(p, x, y):
        return cell.get((p, x, y), dead)

    def rule(f, where):
        for x, y in where:
            life.stable(f(x, y), [f(x+a, y+b) for a, b in NEIGHBORS])

    def side_by_side(a, b, rows):
        rule(lambda x, y: get(a, x, y) if x < N else get(b, x-N, y), product((E, N), rows))

    def stacked(a, b, columns):
        rule(lambda x, y: get(a, x, y) if y < N else get(b, x, y-N), product(columns, (E, N)))

    middle = range(1, E)
    low, high = range(-1, E), range(1, N+1)  # seams that run out through the top or left, bottom or right
    for p in pieces:  # insides, and edges that face the outside
        where = list(product(middle, repeat=2))
        for s in OUTER[p.split()[0]]:
            where += {"T": product(middle, (-1, 0)), "B": product(middle, (E, N)),
                      "L": product((-1, 0), middle), "R": product((E, N), middle)}[s]
        rule(lambda x, y: get(p, x, y), where)
    for a in range(4):
        top, right, bottom, left = ("%s %d" % (s, a) for s in SIDES)
        for b in range(4):
            side_by_side(top, "top %d" % b, low)
            side_by_side(bottom, "bottom %d" % b, high)
            stacked(left, "left %d" % b, low)
            stacked(right, "right %d" % b, high)
        side_by_side("TL", top, low), side_by_side(top, "TR", low)
        side_by_side("BL", bottom, high), side_by_side(bottom, "BR", high)
        stacked("TL", left, low), stacked(left, "BL", low)
        stacked("TR", right, high), stacked(right, "BR", high)
        for k in tiles:
            if C[k][0] == a:
                stacked(top, k, middle)
            if C[k][1] == a:
                side_by_side(k, right, middle)
            if C[k][2] == a:
                stacked(k, bottom, middle)
            if C[k][3] == a:
                side_by_side(left, k, middle)

    with Cadical153(bootstrap_with=life.take()) as s:
        if not s.solve():
            print("No solution.")
            return
        true, fixed = set(s.get_model()), []
        for v in free:  # turn cells off greedily
            if v in true and s.solve(assumptions=fixed + [-v]):
                true = set(s.get_model())
            fixed.append(v if v in true else -v)
    print("BORDER = {")
    for p in pieces:
        print('    "%s": "%s",' % (p, " ".join("".join("O" if cell[p, x, y] in true else "."
                                                      for x in range(N)) for y in range(N))))
    print("}")


if __name__ == "__main__":
    main()
