"""Search for tiles that reject turned or flipped neighbors on the grid. Needs python-sat.

    python find.py                  8x8 tiles, turns and flips (under a minute)
    python find.py --turns-only     allow flipped neighbors to fit by accident
    python find.py --size 7 --turns-only    no solution (a minute or two)

One SAT problem: every tile is stable inside; two tiles side by side are stable along the shared edge when they
face the same way and their colors match; every other contact, in any orientation, has an unstable cell."""
import argparse
from itertools import product

from pysat.solvers import Cadical153

from common import COLORS as C, parent
from sat_life import Life


def search(n, flips):
    last, life, cell = n-1, Life(), {}
    for k in C:
        for right, below in product((0, 1), repeat=2):  # each corner: one live cell or a diagonal pair
            def at(i, j):
                return (k, last-i if right else i, last-j if below else j)
            pair = life.new()
            cell[at(0, 0)] = -pair
            cell[at(1, 0)] = cell[at(0, 1)] = pair
            cell[at(1, 1)] = -life.T
        for x, y in product(range(n), repeat=2):
            if (k, x, y) not in cell:
                cell[k, x, y] = life.new()

    def upright(way, x, y):
        """Where a cell of a flipped and turned tile was before."""
        flip, turns = way
        for _ in range(turns):
            x, y = y, last-x
        return (last-x if flip else x), y

    def side(way, x):
        """Which original side (0 top, 1 right, 2 bottom, 3 left) now holds column x."""
        x, y = upright(way, x, n//2)
        return 0 if y == 0 else 2 if y == last else 1 if x == last else 3

    def around(f, x, y):
        return f(x, y), [f(x+a, y+b) for a, b in parent.NEIGHBORS]

    for k in C:
        for x, y in product(range(1, last), repeat=2):
            life.stable(*around(lambda i, j: cell[k, i, j], x, y))
    ways = list(product((0, 1) if flips else (0,), range(4)))
    seen = set()
    for (a, wa), (b, wb) in product(product(C, ways), repeat=2):
        def f(i, j):
            return cell[(a,) + upright(wa, i, j)] if i < n else cell[(b,) + upright(wb, i-n, j)]
        # contacts that are mirror images or half turns of each other need checking only once
        strip = tuple(tuple(f(i, j) for j in range(n)) for i in range(n-2, n+2))
        back = tuple(c[::-1] for c in strip)
        key = min(strip, back, strip[::-1], back[::-1])
        if key in seen:
            continue
        seen.add(key)
        seam = product((last, n), range(1, last))
        if wa == wb and C[a][side(wa, last)] == C[b][side(wb, 0)]:
            for p in seam:
                life.stable(*around(f, *p))
        else:
            life.add([life.unstable(*around(f, *p)) for p in seam])
    print("# %d different contacts" % len(seen), flush=True)
    with Cadical153(bootstrap_with=life.take()) as s:
        if not s.solve():
            return None
        true = set(s.get_model())
    return {k: " ".join("".join("O" if cell[k, x, y] in true else "." for x in range(n)) for y in range(n)) for k in C}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--size", type=int, default=8)
    ap.add_argument("--turns-only", action="store_true")
    a = ap.parse_args()
    found = search(a.size, not a.turns_only)
    if not found:
        print("No solution.")
    else:
        print("TILES = {\n%s}" % "".join('    %d: "%s",\n' % kv for kv in found.items()))
