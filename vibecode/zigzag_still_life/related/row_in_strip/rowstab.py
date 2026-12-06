# Can a single row (a word of live/dead cells, width n) be a row of a finite still life
# confined to the same n columns? Up to k rows are added above and below; everything else is dead.
import itertools, sys
from pysat.solvers import Cadical153

def ok(a, n): return n in (2, 3) if a else n != 3
LIVE, DEAD = ('const', 1), ('const', 0)

def solve(word, k):
    n = len(word); H = 2 * k + 1; t = k
    var = {}
    def cv(r, c):
        if c < 0 or c >= n or r < 0 or r >= H: return DEAD
        if r == t: return LIVE if word[c] == 'o' else DEAD
        if (r, c) not in var: var[(r, c)] = len(var) + 1
        return var[(r, c)]
    s = Cadical153()
    for r in range(-1, H + 1):
        for c in range(-1, n + 1):
            cells = [cv(r, c)] + [cv(r + a, c + b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (a, b) != (0, 0)]
            free = [i for i, x in enumerate(cells) if isinstance(x, int)]
            for bits in itertools.product((0, 1), repeat=len(free)):
                val = [x[1] if not isinstance(x, int) else 0 for x in cells]
                for i, b in zip(free, bits): val[i] = b
                if not ok(val[0], sum(val[1:])):
                    s.add_clause([-cells[i] if b else cells[i] for i, b in zip(free, bits)])
    if not s.solve(): return None
    m = set(x for x in s.get_model() if x > 0)
    return ["".join(('o' if word[c] == 'o' else '.') if r == t else ('o' if var[(r, c)] in m else '.') for c in range(n)) for r in range(H)]

if __name__ == "__main__":
    nmax = int(sys.argv[1]); k = int(sys.argv[2])
    for n in range(1, nmax + 1):
        bad = []
        for tup in itertools.product('.o', repeat=n):
            w = ''.join(tup)
            if w > w[::-1]: continue
            if solve(w, k) is None: bad.append(w)
        print(f"width {n}: {len(bad)} rows impossible with {k} rows above and below (up to mirror):", " ".join(bad) if len(bad) < 40 else f"{bad[:40]} ...", flush=True)
