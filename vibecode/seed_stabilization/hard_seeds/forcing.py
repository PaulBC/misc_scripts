"""How deep a seed goes, and what it forces.

    python forcing.py 322022110003202211032122          one seed: rows needed, forced cells, choices
    python forcing.py "o.o.o.oo" "....o.oo"             the same, as two rows
    python forcing.py --table pieces_6.txt              one line per seed in a file (first word of each line)

A seed is a string of digits, one per column: (A live) + 2 x (B live).  Its sides are open: ten free columns are allowed on each side,
and nothing is assumed about them.  Rows are counted below the seed, so row 1 is the first new row.

A cell is forced if it has the same state in every stable continuation.  Looking further down can only force more, so the program
looks 2 rows past the depth the seed needs.  "Choices" is how many undecided cells have to be settled before every way of settling
them forces a live cell in the target row or lower.

Needs python-sat (pip install python-sat).
"""
import argparse, itertools, sys, time
from multiprocessing import Pool
from pysat.solvers import Cadical153

SIDE = 10
CRYSTAL_S = (("...", ".oo", "oo."), ("oo.", "...", ".oo"), (".oo", "oo.", "..."))    # the two crystal blocks, in each of their three phases
CRYSTAL_Y = (("..o", ".o.", "oo."), ("oo.", "..o", ".o."), (".o.", "oo.", "..o"))


class Below:
    """The rows below a seed as a SAT problem.  Row 0 is A, row 1 is B, row r + 1 is the r-th new row."""

    def __init__(self, seed, rows, closed):
        self.n = n = len(seed) + 2 * SIDE
        self.rows = rows
        height = rows + 2 + closed
        self.sat = Cadical153()
        v = self.var
        for r in range(1, height if closed else height - 1):        # row A is never checked; without `closed`, nor is the last row
            for c in range(1, n - 1):
                near = [v(r + i, c + j) for i in (-1, 0, 1) for j in (-1, 0, 1) if (i or j) and r + i < height]
                me = v(r, c)
                for t in itertools.combinations(near, 4):
                    self.sat.add_clause([-me] + [-x for x in t])
                for x in near:
                    self.sat.add_clause([-me] + [y for y in near if y != x])
                for t in itertools.combinations(near, 3):
                    self.sat.add_clause([me] + [-x for x in t] + [y for y in near if y not in t])
        if closed:
            for c in range(n):
                self.sat.add_clause([-v(height - 1, c)])
        for i, d in enumerate(seed):
            for r in (0, 1):
                self.sat.add_clause([v(r, SIDE + i) if int(d) >> r & 1 else -v(r, SIDE + i)])

    def var(self, r, c):
        return r * self.n + c + 1


def rows_needed(seed, most=16):
    for k in range(most + 1):
        p = Below(seed, k, True)
        ok = p.sat.solve()
        p.sat.delete()
        if ok:
            return k
    return None


class Forcing:
    def __init__(self, seed, look):
        self.p = Below(seed, look, False)
        self.seed, self.look, self.models = seed, look, []
        self.possible = self._solve([]) is not None

    def _solve(self, given):
        if not self.p.sat.solve(assumptions=given):
            return None
        m = frozenset(x for x in self.p.sat.get_model() if x > 0)
        self.models.append(m)
        return m

    def _fits(self, given):
        return [m for m in self.models if all((x in m) if x > 0 else (-x not in m) for x in given)]

    def forced(self, given=()):
        """{(row, column): live} for the forced cells; row 1 is the first new row, column 0 the seed's first."""
        given = list(given)
        cells = [(r, c) for r in range(2, self.look + 2) for c in range(self.p.n)]
        if not self._fits(given) and self._solve(given) is None:
            return None
        out = {}
        for r, c in cells:
            x = self.p.var(r, c)
            seen = {x in m for m in self._fits(given)}
            if len(seen) == 2:
                continue
            live = seen.pop()
            if self._solve(given + [-x if live else x]) is None:
                out[r - 1, c - SIDE] = live
        return out

    def lowest(self, given=()):
        """Lowest row with a forced live cell, 0 if there is none."""
        given = list(given)
        for r in range(self.look + 1, 1, -1):
            if self.live_from(given, r - 1):
                return r - 1
        return 0

    def live_from(self, given, row):
        """Is a live cell forced in this row or lower?  True as well if `given` is impossible."""
        fits = self._fits(given)
        if not fits:
            m = self._solve(given)
            if m is None:
                return True
            fits = [m]
        todo = [x for r in range(row + 1, self.look + 2) for c in range(self.p.n) for x in [self.p.var(r, c)] if all(x in m for m in fits)]
        while todo:
            x = todo.pop()
            m = self._solve(given + [-x])
            if m is None:
                return True
            todo = [y for y in todo if y in m]
        return False

    def choices(self, target, depth, given=(), end=None):
        """A tree of at most `depth` choices, each a cell above the target row, after which every branch forces a live cell in the target row or lower."""
        given = list(given)
        if self.live_from(given, target):
            return ()
        if depth == 0:
            return None
        fits = self._fits(given)
        order = []
        for r in range(2, target + 1):
            for c in range(SIDE - 1, SIDE + len(self.seed) + 1):
                x = self.p.var(r, c)
                order.append((abs(sum(x in m for m in fits) / len(fits) - .5), -r, x, (r - 1, c - SIDE + 1)))
        for _, _, x, cell in sorted(order):
            if end and time.time() > end:
                raise TimeoutError
            a = self.choices(target, depth - 1, given + [x], end)
            if a is None:
                continue
            b = self.choices(target, depth - 1, given + [-x], end)
            if b is not None:
                return cell, a, b
        return None


def fewest_choices(f, target, most=2, seconds=60):
    end = time.time() + seconds
    try:
        for d in range(most + 1):
            t = f.choices(target, d, end=end)
            if t is not None:
                return d, t
    except TimeoutError:
        return "?", None
    return f">{most}", None


def crystal_run(seed, _known={}):
    """Longest stretch of the seed that is a piece of an S-Y crystal, in any orientation."""
    def pieces(n):
        if n not in _known:
            out, words = set(), {((), p) for p in range(3)}
            for _ in range(n // 3 + 2):
                words = {(w + (b[p],), q) for w, p in words for b, q in ((CRYSTAL_S, (p + 1) % 3), (CRYSTAL_Y, p))}
            for w, _ in words:
                rows = ["".join(b[r] for b in w) for r in range(3)]
                for r in range(3):
                    d = "".join(str((a == "o") + 2 * (b == "o")) for a, b in zip(rows[r], rows[(r + 1) % 3]))
                    for i in range(3):
                        e = d[i:i + n]
                        u = e.translate(str.maketrans("12", "21"))        # upside down
                        out |= {e, e[::-1], u, u[::-1]}
            _known[n] = out
        return _known[n]
    best = 0
    for n in range(4, min(len(seed), 24) + 1):
        if any(seed[i:i + n] in pieces(n) for i in range(len(seed) - n + 1)):
            best = n
        else:
            break
    return best


def report(seed):
    print("seed  ", "".join(".o"[int(d) & 1] for d in seed), "  ", seed)
    print("      ", "".join(".o"[int(d) >> 1] for d in seed))
    k = rows_needed(seed)
    f = Forcing(seed, (k or 8) + 2)
    if not f.possible:
        print("contradicted: this is part of no still life")
        return
    cells = f.forced()
    for r in range(1, f.look + 1):
        print("row %-3d" % r, "".join({True: "#", False: ".", None: "?"}[cells.get((r, c))] for c in range(len(seed))))
    print("(# forced live, . forced dead, ? undecided)")
    low = max((r for (r, c), live in cells.items() if live), default=0)
    print("rows needed:", k if k is not None else "more than 16", "  lowest forced live row:", low or "none", "  longest crystal run:", crystal_run(seed))
    if k and k >= 4:
        for t in (k - 3, k - 4):
            if t < 1:
                continue
            d, tree = fewest_choices(f, t)
            print(f"choices to force a live cell in row {t} or lower:", d, "" if not tree else f" first one: row {tree[0][0]}, column {tree[0][1]}")
            if tree is not None:
                break


def line(seed):
    k = rows_needed(seed)
    if k is None:
        return seed, len(seed), None, None, crystal_run(seed)
    f = Forcing(seed, k + 2)
    return seed, len(seed), k, f.lowest(), crystal_run(seed)


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("seed", nargs="*")
    a.add_argument("--table", metavar="FILE")
    o = a.parse_args()
    if o.table:
        seeds = [x.split()[0] for x in open(o.table) if x.strip() and x[0] in "0123"]
        print("seed columns rows_needed lowest_forced_live_row crystal_run")
        with Pool() as pool:
            for r in pool.imap(line, seeds):
                print(*r, flush=True)
    elif len(o.seed) == 2 and set(o.seed[0] + o.seed[1]) <= set("o."):
        report("".join(str((x == "o") + 2 * (y == "o")) for x, y in zip(*o.seed)))
    elif o.seed:
        for s in o.seed:
            report(s)
            print()
    else:
        a.print_help()
