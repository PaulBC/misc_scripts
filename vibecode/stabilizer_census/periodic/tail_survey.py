"""Survey: which two-row strips fail to sit on a periodic tail?

A strip (two rows, open ends) "fits" if the rows below it can be filled so that after T transient rows the
rows repeat with period P (row T+P = row T, ...), with every cell under the strip obeying the still-life rule.
Strips are drawn uniformly from a strip DFA (default wd2.txt: strips that extend 2 rows above and below;
build it with  python deep_window_dfa.py 2 wd2.txt). Optionally a stab_census hits file is tested too
(its 'piece' and 'window' strips). A failing strip is checked for extending EXT rows above and below
(otherwise it cannot come from an infinite still life: "junk"); for genuine failures the transient
actually needed is reported.

Speed: for each width one SAT problem is built once, with the strip's cells as free variables; each strip
is then tested by solving under assumptions that fix those cells. The still-life rule uses a minimized
clause set (prime implicants of the forbidden neighbourhoods, 134 clauses instead of 228).

usage: python tail_survey.py [--period 6] [--transient 3] [--hours 0.4 | --count N] [--seed N]
                             [--widths 30,60,100] [--progress 60] [--hits FILE] [--ext 8]
                             [--dfa wd2.txt] [--procs 2]
needs: pip install python-sat
"""
import argparse, itertools, json, random, sys, time
from multiprocessing import Pool
from pysat.solvers import Cadical153

# ---------------------------------------------------------------- still-life rule as clauses
def life_clauses():
    """Cubes over the 9 cells (row-major, centre index 4) covering every forbidden neighbourhood:
    each cube is a tuple of 0/1/2 (2 = don't care) and becomes one clause."""
    bad = set()
    for b in itertools.product((0, 1), repeat=9):
        n = sum(b) - b[4]
        if not ((n in (2, 3)) if b[4] else n != 3): bad.add(b)
    cur, primes = set(bad), set()
    while cur:                                         # Quine-McCluskey: all prime implicants
        nxt, used, by = set(), set(), {}
        for c in cur: by.setdefault(c.count(1), []).append(c)
        for k in by:
            for a in by[k]:
                for b in by.get(k + 1, []):
                    d = [i for i in range(9) if a[i] != b[i]]
                    if len(d) == 1 and a[d[0]] != 2 and b[d[0]] != 2:
                        nxt.add(a[:d[0]] + (2,) + a[d[0] + 1:]); used.update((a, b))
        primes |= cur - used; cur = nxt
    cov = {p: {m for m in bad if all(x == 2 or x == y for x, y in zip(p, m))} for p in primes}
    left, out = set(bad), []
    while left:                                        # greedy cover
        p = max(sorted(primes), key=lambda p: len(cov[p] & left)); out.append(p); left -= cov[p]
    return out
CUBES = life_clauses()
FORB = [b for b in itertools.product((0, 1), repeat=9)
        if not (((sum(b) - b[4]) in (2, 3)) if b[4] else (sum(b) - b[4]) != 3)]

# ---------------------------------------------------------------- fast test: one solver per width
class Fitter:
    """Strip of width W on a tail with T transient rows and period P. Column c has B = 2 + T + P variables:
    top, bottom, then tail rows 0..T+P-1. Strip cells are fixed by assumptions."""
    def __init__(self, W, T, P):
        self.W, self.T, self.P = W, T, P; self.B = B = 2 + T + P; self.uses = 0
        ridx = lambda r: 2 + (r if r < T else T + (r - T) % P)     # r = -2 top, -1 bottom, >= 0 tail
        checks = [(-2, -1, 0)] + [(r - 1, r, r + 1) for r in range(0, T + P + 1)]
        template = []                                   # clauses as (column offset 0..2, row index, sign)
        for (u, m, d) in checks:
            rows = [ridx(u) if u >= 0 else u + 2, ridx(m) if m >= 0 else m + 2, ridx(d)]
            for cube in CUBES:
                cl = []
                for k, x in enumerate(cube):
                    if x == 2: continue
                    dr, dc = divmod(k, 3)
                    cl.append((dc, rows[dr], -1 if x else 1))
                template.append(cl)
        self.solver = Cadical153()
        for c in range(1, W - 1):
            base = (c - 1) * B + 1
            for cl in template:
                self.solver.add_clause([s * (base + dc * B + r) for dc, r, s in cl])
    def fits(self, w):
        B = self.B; self.uses += 1
        a = []
        for c, x in enumerate(w):
            a.append(c * B + 1 if x & 1 else -(c * B + 1)); a.append(c * B + 2 if x & 2 else -(c * B + 2))
        return self.solver.solve(assumptions=a)

# ---------------------------------------------------------------- plain builders (used only for failures)
def add(s, cells):
    for bits in FORB:
        if any(not isinstance(x, tuple) and x != b for x, b in zip(cells, bits)): continue
        s.add_clause([-x[1] if b else x[1] for x, b in zip(cells, bits) if isinstance(x, tuple)])

def fits_plain(w, T, P):
    var = {}
    def v(r, c):
        if (r, c) not in var: var[(r, c)] = len(var) + 1
        return ('v', var[(r, c)])
    row = lambda r, cols: [v(r if r < T else T + (r - T) % P, x) for x in cols]
    s = Cadical153()
    for c in range(1, len(w) - 1):
        cols = (c - 1, c, c + 1)
        top = [w[x] & 1 for x in cols]; bot = [(w[x] >> 1) & 1 for x in cols]
        add(s, top + bot + row(0, cols)); add(s, bot + row(0, cols) + row(1, cols))
        for r in range(1, T + P + 1): add(s, row(r - 1, cols) + row(r, cols) + row(r + 1, cols))
    return s.solve()

def extends(w, U, M=4):
    """Can the strip be extended U rows above and below (M free columns each side, outermost cells unchecked)?"""
    H = 2 * U + 2; Wd = len(w) + 2 * M
    var = lambda r, c: ('v', r * Wd + c + 1)
    s = Cadical153()
    for c in range(len(w)):
        for r in (0, 1):
            x = var(U + r, c + M)[1]; s.add_clause([x] if (w[c] >> r) & 1 else [-x])
    for r in range(1, H - 1):
        for c in range(1, Wd - 1): add(s, [var(r + a, c + b) for a in (-1, 0, 1) for b in (-1, 0, 1)])
    return s.solve()

# ---------------------------------------------------------------- sampling
def load_dfa(path):
    rows = [list(map(int, l.split())) for l in open(path) if l.strip() and not l.startswith('#')]
    T = {r[0]: r[1:] for r in rows}
    return T, next(i for i, t in T.items() if all(x == i for x in t))

def sampler(T, dead, L):
    """Uniform random strips of length L accepted by the DFA."""
    C = [{q: (0.0 if q == dead else 1.0) for q in T}]
    for _ in range(L):
        prev = C[-1]; cur = {q: sum(prev[t] for t in T[q]) for q in T}
        m = max(cur.values()); C.append({q: x / m for q, x in cur.items()})
    def draw(rng):
        q, w = 0, []
        for k in range(L, 0, -1):
            wt = [C[k - 1][T[q][x]] for x in range(4)]
            r = rng.random() * sum(wt); x = 0
            while x < 3 and (r >= wt[x] or wt[x] == 0): r -= wt[x]; x += 1
            while wt[x] == 0: x -= 1
            w.append(x); q = T[q][x]
        return w
    return draw

# ---------------------------------------------------------------- workers
A = None; DFA = None; DRAW = {}; FIT = {}
REBUILD = 5000                                   # fresh solver after this many strips (learned clauses pile up)
def init(args):
    global A, DFA; A = args; DFA = load_dfa(args.dfa)
def fitter(W):
    f = FIT.get(W)
    if f is None or f.uses >= REBUILD:
        while len(FIT) >= 8: FIT.pop(next(iter(FIT)))       # keep a few widths' solvers
        f = FIT[W] = Fitter(W, A.transient, A.period)
    return f
def check_failure(kind, w):
    real = extends(w, A.ext)
    need = next((t for t in range(A.transient + 1, A.transient + 6) if fits_plain(w, t, A.period)), None) if real else None
    return {'kind': kind, 'strip': w, 'genuine': real, 'needs': need}
def batch(job):
    """job = (kind, W, seed, n) for random strips, or (kind, None, None, list of strips)."""
    kind, W, seed, n = job; fails = []
    if W is None:
        strips = n
    else:
        if W not in DRAW: DRAW[W] = sampler(*DFA, W)
        rng = random.Random(f'{seed}-{W}-{kind}'); strips = [DRAW[W](rng) for _ in range(n)]
    for w in strips:
        if len(w) < 3: continue
        if not fitter(len(w)).fits(w): fails.append(check_failure(kind, w))
    return kind, len(strips), sum(map(len, strips)), fails

def show(w): return ''.join('o' if s & 1 else '.' for s in w) + ' / ' + ''.join('o' if s & 2 else '.' for s in w)

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--period', type=int, default=6); ap.add_argument('--transient', type=int, default=3)
    ap.add_argument('--hours', type=float, default=0.4); ap.add_argument('--count', type=int,
                    help='stop after this many random strips per width (overrides --hours)')
    ap.add_argument('--seed', type=int); ap.add_argument('--widths', default='30,60,100')
    ap.add_argument('--progress', type=float, default=60, help='seconds between progress lines (0 = none)')
    ap.add_argument('--hits'); ap.add_argument('--ext', type=int, default=8)
    ap.add_argument('--dfa', default='wd2.txt'); ap.add_argument('--procs', type=int, default=2)
    ap.add_argument('--batch', type=int, default=200, help='strips per work unit')
    a = ap.parse_args()
    import os
    if not os.path.exists(a.dfa):
        sys.exit(f'strip automaton {a.dfa} not found: build it with  python deep_window_dfa.py 2 {a.dfa}  (or pass --dfa)')
    seed = a.seed if a.seed is not None else random.randrange(1 << 30)
    widths = [int(x) for x in a.widths.split(',')]
    print(f'seed {seed}: period {a.period}, {a.transient} transient rows, widths {widths}', flush=True)
    out = open(f'tail_survey_{seed}.jsonl', 'w')
    n, cols, bad = {}, {}, {}; t0 = time.time(); last = [t0]
    def report(final=False):
        el = time.time() - t0
        tested = ', '.join(f'{k} {n[k]:,}' for k in n)
        rate = sum(cols.values()) / max(el, 1e-9)
        fl = ', '.join(f'{k} {v}' for k, v in bad.items()) or 'none'
        print(f'{"done" if final else "  "} {el/60:6.1f} min: tested {tested}; {sum(cols.values()):,} columns '
              f'({rate:,.0f}/s); failures {fl}', flush=True)
    def take(res):
        kind, k, c, fails = res
        n[kind] = n.get(kind, 0) + k; cols[kind] = cols.get(kind, 0) + c
        for f in fails:
            key = f'{f["kind"]} {"genuine" if f["genuine"] else "junk"}'; bad[key] = bad.get(key, 0) + 1
            out.write(json.dumps(f) + '\n'); out.flush()
            if f['genuine']: print(f'  {f["kind"]}: width {len(f["strip"])} needs {f["needs"]} transient rows: {show(f["strip"])}', flush=True)
        if a.progress and time.time() - last[0] >= a.progress: last[0] = time.time(); report()
    def drain(pool, it, inflight=None):
        inflight = inflight or 3 * a.procs; pending = []
        for job in it:
            pending.append(pool.apply_async(batch, (job,)))
            while len(pending) >= inflight:
                for i, p in enumerate(pending):
                    if p.ready(): take(pending.pop(i).get()); break
                else: pending[0].wait(0.05)
        for p in pending: take(p.get())
    with Pool(a.procs, initializer=init, initargs=(a,)) as pool:
        if a.hits:
            hits = [json.loads(l) for l in open(a.hits)]
            for kind, key in (('piece', 'piece'), ('window', 'window')):
                strips = [list(x) for x in {tuple(h[key]) for h in hits}]
                strips.sort(key=len)                     # group by width so solvers are reused
                jobs = [(kind, None, None, strips[i:i + 50]) for i in range(0, len(strips), 50)]
                drain(pool, iter(jobs))
            print(f'hits file done ({time.time()-t0:.0f}s)', flush=True)
        def jobs():
            k = 0
            while True:
                for W in widths:
                    if a.count is not None and k * a.batch >= a.count: return
                    yield (f'random{W}', W, f'{seed}:{k}', a.batch if a.count is None else min(a.batch, a.count - k * a.batch))
                k += 1
                if a.count is None and time.time() - t0 >= a.hours * 3600: return
        drain(pool, jobs())
    report(final=True)
