"""Second check of wide.cpp and wide.py, sharing no code with them.  A SAT solver looks for a strip in which 5 whole rows are directly forced over W columns,
with no piece of P columns in the forced rows that is S-Y (or its mirror image) or repeats every 3 columns.  LEFT and RIGHT free columns of surroundings
are allowed on the two sides, and anything beyond those.

   python check_wide.py W P [LEFT RIGHT]        needs python-sat
   python check_wide.py 26 4                    finds one, about 4 minutes
   python check_wide.py 27 4                    none exists, about 4 minutes

It guesses a strip, looks for a row that could be changed, forbids that change, and guesses again, until a strip survives or none is left."""
import itertools, sys, time
from pysat.solvers import Cadical153

ROWS = 7                                                        # 2 given, 5 forced
BLOCKS = {('S', 0): ('...', '.oo', 'oo.'), ('S', 1): ('oo.', '...', '.oo'), ('S', 2): ('.oo', 'oo.', '...'),
          ('Y', 0): ('..o', '.o.', 'oo.'), ('Y', 1): ('oo.', '..o', '.o.'), ('Y', 2): ('.o.', 'oo.', '..o')}

def pieces(width, rows):
    """every S-Y piece of this width and its mirror image, as a tuple of rows"""
    out, need = set(), width // 3 + 2
    def grow(text, n, left):
        if left == 0:
            for shift in range(3): out.add(tuple(text[r % 3][shift:shift + width] for r in range(rows)))
            return
        for kind, after in (('S', (n + 1) % 3), ('Y', n)):
            grow([a + b for a, b in zip(text, BLOCKS[kind, n])], after, left - 1)
    for n in range(3): grow(['', '', ''], n, need)
    return out | {tuple(r[::-1] for r in p) for p in out}

def settles(up, mid, low):
    n = sum(up) + mid[0] + mid[2] + sum(low)
    return n in (2, 3) if mid[1] else n != 3

def search(W, P, left, right, say=True):
    N = left + W + right; var = lambda r, c: r * N + c + 1; top = ROWS * N; sat = Cadical153(); window = range(left, left + W)
    near = lambda r, c: [var(r + i, c + j) for i in (-1, 0, 1) for j in (-1, 0, 1)]
    triples = list(itertools.product((0, 1), repeat=9))
    fits = {f: [t for t in triples if settles(t[:3], t[3:6], tuple(x ^ y for x, y in zip(t[6:], f)))] for f in itertools.product((0, 1), repeat=3)}
    for r in range(1, ROWS - 1):                                # the strip itself is stable
        for c in range(1, N - 1):
            good = set(fits[0, 0, 0])
            for t in triples:
                if t not in good: sat.add_clause([-v if x else v for v, x in zip(near(r, c), t)])
    for p in pieces(P, ROWS - 2):                               # no crystal
        for c in range(left, left + W - P + 1):
            sat.add_clause([(-var(r + 2, c + j) if p[r][j] == 'o' else var(r + 2, c + j)) for r in range(ROWS - 2) for j in range(P)])
    same = {}                                                    # nor a piece of P columns that repeats every 3
    for c in range(left, left + W - 3):
        top += 1; same[c] = top                                 # true if columns c and c + 3 agree in the forced rows
        for bits in itertools.product((0, 1), repeat=ROWS - 2):
            sat.add_clause([top] + [-var(r + 2, c + j) if b else var(r + 2, c + j) for r, b in enumerate(bits) for j in (0, 3)])
    for c in range(left, left + W - P + 1): sat.add_clause([-same[c + i] for i in range(P - 3)])
    broken = {}
    def breaks(r, c, f):                                        # true only if changing the cells below (r,c) by f makes (r,c) unstable
        nonlocal top
        if (r, c, f) not in broken:
            top += 1; broken[r, c, f] = top
            for t in fits[f]: sat.add_clause([-top] + [-v if x else v for v, x in zip(near(r, c), t)])
        return broken[r, c, f]
    def forbid(change, start):
        """this change of neighbouring cells, wherever it fits and touches the window, must break the row above"""
        for r in range(2, ROWS):
            for s in ([start] if start == 0 or start + len(change) == N else range(1, N - len(change))):
                if s >= window.stop or s + len(change) <= window.start: continue
                d = [0] * N; d[s:s + len(change)] = change
                sat.add_clause([breaks(r - 1, c, tuple(d[c - 1:c + 2])) for c in range(max(1, s - 1), min(N - 1, s + len(change) + 1))])
    def replacement(cells):
        """the shortest change of one row that keeps the row above stable and touches the window"""
        best = None
        for r in range(2, ROWS):
            ok = lambda c, f: not 1 <= c <= N - 2 or settles(cells[r - 2][c - 1:c + 2], cells[r - 1][c - 1:c + 2], tuple(x ^ y for x, y in zip(cells[r][c - 1:c + 2], f)))
            for s in range(window.stop):
                now = {(0, 1): (1,)} if ok(s - 1, (0, 0, 1)) else {}
                for c in range(s, N):
                    nxt = {}
                    for (x, y), path in now.items():
                        for z in ((0, 1) if c + 1 < N else (0,)):
                            if ok(c, (x, y, z)) and (y, z) not in nxt: nxt[y, z] = path + (z,)
                    if (0, 0) in nxt or (c == N - 1 and nxt):
                        path = nxt.get((0, 0)) or next(iter(nxt.values())); path = path[:N - s]
                        while path and path[-1] == 0: path = path[:-1]
                        if s + len(path) > window.start and (best is None or len(path) < len(best[0])): best = path, s
                        nxt.pop((0, 0), None)
                    now = nxt
                    if not now or (best and c - s > len(best[0])): break
        return best
    turns, t0 = 0, time.time()
    while sat.solve():
        m = sat.get_model(); cells = [tuple(int(m[var(r, c) - 1] > 0) for c in range(N)) for r in range(ROWS)]
        b = replacement(cells)
        if b is None: return cells, turns, time.time() - t0
        forbid(*b); turns += 1
        if say and turns % 500 == 0: print('  ', turns, 'changes forbidden,', round(time.time() - t0), 's', flush=True)
    return None, turns, time.time() - t0

if __name__ == '__main__':
    W, P = int(sys.argv[1]), int(sys.argv[2]); left, right = (int(x) for x in sys.argv[3:5]) if len(sys.argv) > 4 else (13, 13)
    cells, turns, sec = search(W, P, left, right)
    print(f'{W} columns forced, no piece of {P} columns, surroundings {left} and {right}:', 'none exists' if cells is None else 'found', f'({turns} changes tried, {sec:.0f} s)')
    if cells:
        for row in cells: t = ''.join('.o'[x] for x in row); print('    ', t[:left], t[left:left + W], t[left + W:])
