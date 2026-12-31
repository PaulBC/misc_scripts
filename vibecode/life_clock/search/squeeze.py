"""Make a clock smaller by sliding its moving parts closer and working out new still lifes to hold them up.

    pip install python-sat
    python squeeze.py examples/legible-106x46.json --seconds 1800 --seed 1 --out smaller

It starts from the json of a finished 24-hour clock. Each time it finds a smaller one it writes smaller.rle and
smaller.json (for label.py). It is random, so try several seeds, and start again from its own output.

How it works: every part of the clock is split into the cells that change and the still cells they lean on, and the
rest of its still lifes are thrown away. A step slides one to three parts along the gliders' paths, or now and then
turns one. The moving cells are then run by themselves, with everything around them held in place. If that keeps
time, a SAT solver looks for still lifes that hold all of it up, in the smallest box it can manage. The result is run
for a whole day as an ordinary pattern before it is written.
"""
import argparse, ctypes, itertools, json, math, random, subprocess, time
from functools import lru_cache
from pysat.card import ITotalizer
from pysat.solvers import Cadical153, Glucose4
from parts import *
from layout import COUNT, area, bits, merge, moved

def _clamp():
    so, src = os.path.join(HERE, 'clamp.so'), os.path.join(HERE, 'clamp.c')
    if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(src):
        subprocess.check_call(['gcc', '-O3', '-march=native', '-shared', '-fPIC', src, '-o', so])
    return ctypes.CDLL(so)
K = _clamp(); ptr = lambda a: a.ctypes.data_as(ctypes.c_void_p)
AROUND = [(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j]
def near(c): return {(x+i, y+j) for x, y in c for i, j in AROUND}

# ---------------------------------------------------------------- parts, as moving cells and what they lean on

def split(start, d, count, gap, out=None):
    """Run a part once round. Returns the cells that change, the live and the dead cells beside them that never do,
    its resting states, and which glider it passes on. The outgoing glider is left out once it is on its way."""
    c = frozenset(start); al = None; ever = set(); rests = []; fires = 0; first = True
    for i in range(count):
        c = c | glider(d)
        for _ in range(gap):
            live = c
            if out:
                s = VEC[out[0]]
                for k in pieces(c):
                    if not is_glider(k): continue
                    dd, p, _t = phase0(k, 0); a, b = (p[0]-out[1][0])*s[0], (p[1]-out[1][1])*s[1]
                    if dd == out[0] and a == b and a > 0:
                        live = live-k
                        if first: fires, first = i, False
                        if a > 14: c = c-k
            ever |= live; al = set(live) if al is None else al & live; c = step(c)
        rests.append(c)
    ch = ever-al; edge = near(ch)-ch
    return ch, edge & al, edge-al, rests, fires

def smallest(ch, held, states, per=1):
    best = None
    for r in states:
        for _ in range(per):
            e = bbox((r & ch) | held); best = e if best is None or area(e) < area(best) else best; r = step(r)
    return best

def masks(ch, held, dead, **more): return dict(ch=ch, held=held, dead=dead, cb=bits(ch), hb=bits(held), db=bits(dead), **more)

class Parts:
    def __init__(self, kinds):
        self.V = {}
        for k in kinds:
            self.V[k] = []
            for v in variants(k, COUNT[k]):
                gap = 480 if v['per'] == 8 else 450 if v['per'] == 25 else 420
                ch, held, dead, rests, fires = split(v['phases'][v['ph']], v['d'], v['count'], gap, v['out'][:2])
                self.V[k].append(dict(v, **masks(ch, held, dead, fires=fires, bb=smallest(ch, held, rests, v['per']))))
        self.guns = []
        for g in gun_variants():
            x = g['base']; al = set(x); ever = set(); states = []; s = VEC[g['d']]
            for _ in range(120):
                live = x
                for k in pieces(x):
                    if is_glider(k):
                        dd, p, _t = phase0(k, 0); a, b = (p[0]-g['p'][0])*s[0], (p[1]-g['p'][1])*s[1]
                        if dd == g['d'] and a == b and a > 0:
                            live = live-k
                            if a > 14: x = x-k
                states.append(live); ever |= live; al &= live; x = step(x)
            ch = ever-al; edge = near(ch)-ch; self.guns.append(dict(g, **masks(ch, edge & al, edge-al, bb=smallest(ch, edge & al, states))))
        self.bits = {}
        for d, es in boat_bits().items():
            self.bits[d] = []
            for snake, boat in es:
                ch, held, dead, rests, _ = split(snake, d, 2, 160); self.bits[d].append(masks(ch, held, dead, snake=snake, boat=boat, bb=smallest(ch, held, [rests[-1]])))
        self.cells = {d: [frozenset((x+i*s[0]+a, y+i*s[1]+b) for i in range(n+1) for x, y in glider(d) for a, b in ((0, 0), (s[0], 0), (0, s[1]))) for n in range(60)] for d, s in VEC.items()}
        self.path = {d: [bits(c) for c in q] for d, q in self.cells.items()}

# ---------------------------------------------------------------- running only the moving cells

def rows(c, o, h):
    r = [0]*h
    for x, y in c:
        if 0 <= y-o[1] < h and 0 <= x-o[0] < 128: r[y-o[1]] |= 1 << (x-o[0])
    a = blank(2*h); a[:] = np.frombuffer(b''.join(v.to_bytes(16, 'little') for v in r), np.uint64); return a
def blank(n):
    a = np.zeros(n+2, np.uint64); s = (16-a.ctypes.data % 16) % 16//8; return a[s:s+n]
def cells_of(a, o):
    s = set()
    for y in range(len(a)//2):
        v = int(a[2*y]) | int(a[2*y+1]) << 64
        while v: l = v & -v; s.add((l.bit_length()-1+o[0], y+o[1])); v ^= l
    return s
def run(a, ch, held, h, n): K.go(ptr(a), ptr(ch), ptr(held), h, ctypes.c_long(int(n)))

def film(start, ch, held, day):
    """Run the moving cells for a day with their supports held in place. None if they don't repeat after exactly a
    day. Otherwise the cells that change, those that stay on, the neighbor counts next to them and the boxes."""
    b = bbox(ch | held); o = (b[0]-4, b[1]-4); h = b[3]-b[1]+9
    if b[2]-b[0]+9 > 128 or h > 250: return None
    g, C_, S = rows(start | held, o, h), rows(ch, o, h), rows(held, o, h); run(g, C_, S, h, day); z = g.copy(); run(g, C_, S, h, day)
    if (z != g).any():
        if len(cells_of(g, o)) > 600: return None
        z = g.copy(); run(g, C_, S, h, day)
        if (z != g).any(): return None
    for q in (2, 3, 5):
        y = rows(cells_of(z, o), o, h); run(y, C_, S, h, day//q)
        if (y == z).all(): return None                                  # some counter is stuck
    on, off, cn, bx, none = blank(2*h), blank(2*h), blank(18*h), np.zeros((day, 4), np.int32), blank(2*h); g = rows(cells_of(z, o), o, h)
    K.mv(ptr(g), ptr(C_), ptr(S), h, ctypes.c_long(day), ptr(on), ptr(off), ptr(cn), ptr(bx), ptr(none))
    real = cells_of(on & off, o); stay = cells_of(on, o)-real; cn[:] = 0; g = rows(cells_of(z, o), o, h); R = rows(real, o, h)
    K.mv(ptr(g), ptr(C_), ptr(S), h, ctypes.c_long(day), ptr(blank(2*h)), ptr(blank(2*h)), ptr(cn), ptr(bx), ptr(R)); cnt = {}
    for y in range(h):
        pl = [int(cn[18*y+2*k]) | int(cn[18*y+2*k+1]) << 64 for k in range(9)]; u = 0
        for k in range(1, 9): u |= pl[k]
        while u: l = u & -u; u ^= l; x = l.bit_length()-1; cnt[x+o[0], y+o[1]] = tuple(k for k in range(9) if pl[k] >> x & 1)
    return dict(start=cells_of(z, o), ch=real, stay=stay, cnt=cnt, bx=bx+np.array([o[0], o[1], o[0], o[1]], np.int32), clamp=(C_, S, o, h))

def changing(c, day):
    """The cells that change in an ordinary pattern, or None if it doesn't repeat after a day."""
    b = bbox(c); o = (b[0]-12, b[1]-12); h = b[3]-b[1]+25
    if b[2]-b[0]+25 > 128: return None
    g = rows(c, o, h); z = g.copy(); every = blank(2*h); every[:] = ~every; no = blank(2*h); on, off, cn = blank(2*h), blank(2*h), blank(18*h)
    K.mv(ptr(g), ptr(every), ptr(no), h, ctypes.c_long(day), ptr(on), ptr(off), ptr(cn), ptr(np.zeros((day, 4), np.int32)), ptr(no))
    return cells_of(on & off, o) if (g == z).all() else None

# ---------------------------------------------------------------- the solver

@lru_cache(None)
def clauses(n, k0, counts, me):
    """The shortest rules that keep one cell as it is, given n free neighbors, k0 live fixed ones and the numbers of
    live moving neighbors it ever has. me is 'free', or True or False. Literal n+1 is the cell itself."""
    bad = set()
    for on in itertools.chain.from_iterable(itertools.combinations(range(n), r) for r in range(n+1)):
        m = sum(1 << i for i in on); t = [k0+c+len(on) for c in counts]; dies, born = any(k not in (2, 3) for k in t), 3 in t
        if me == 'free':
            if dies: bad.add(m | 1 << n)
            if born: bad.add(m)
        elif dies if me else born: bad.add(m)
    N = n+(me == 'free'); cur = {(b, 0) for b in bad}; prime = []
    while cur:
        used = set(); up = set()
        for v, d in cur:
            for i in range(N):
                b = 1 << i
                if not d & b and (v ^ b, d) in cur: used.add((v, d)); up.add((v & ~b, d | b))
        prime += [x for x in cur if x not in used]; cur = up
    prime.sort(key=lambda x: -x[1].bit_count()); left = set(bad); out = []
    for v, d in prime:
        hit = {x for x in left if x & ~d == v}
        if hit: left -= hit; out.append(tuple(-(i+1) if v >> i & 1 else i+1 for i in range(N) if not d >> i & 1))
    return out

def rules(m, free, todo):
    """Clauses that keep every cell of todo still. None if one of them can't be."""
    ch, stay, cnt = m['ch'], m['stay'], m['cnt']; edge = near(ch)-ch; var = {p: i+1 for i, p in enumerate(free)}; res = []
    for p in todo:
        if p in ch: continue
        nb = []; k0 = 0
        for i, j in AROUND:
            q = (p[0]+i, p[1]+j)
            if q in var: nb.append(var[q])
            elif q in stay and q in edge: k0 += 1
        me = var.get(p)
        for cl in clauses(len(nb), k0, cnt.get(p, (0,)), 'free' if me else p in stay and p in edge):
            if not cl: return None, None
            v = nb+[me]; res.append([v[l-1] if l > 0 else -v[-l-1] for l in cl])
    return res, var

def support(m, limit, pad=9, slack=5):
    """Still lifes for these moving cells in the smallest box the solver finds under limit: (area, time, still cells).
    'impossible' if nothing can hold them up, None if it can't be done in a small enough box."""
    ch = m['ch']; edge = near(ch)-ch; held = edge & m['stay']; hb = bbox(held); E = {}
    for e, t in zip(*(a.tolist() for a in np.unique(m['bx'], axis=0, return_index=True))):
        e = merge(hb, e)
        if area(e) < limit: E.setdefault(e, t)
    if not E: return None
    x0, y0, x1, y1 = min(e[0] for e in E)-pad, min(e[1] for e in E)-pad, max(e[2] for e in E)+pad, max(e[3] for e in E)+pad
    free = [(x, y) for x in range(x0, x1+1) for y in range(y0, y1+1) if (x, y) not in ch and (x, y) not in edge]
    base, var = rules(m, free, [(x, y) for x in range(x0-1, x1+2) for y in range(y0-1, y1+2)])
    if base is None: return 'impossible'
    sol = Cadical153(bootstrap_with=base)
    if not sol.solve(): return 'impossible'
    side = []                                                           # how far in can each side come by itself?
    for k in range(4):
        v = (max if k < 2 else min)(e[k] for e in E); s = -1 if k < 2 else 1
        while not sol.solve(assumptions=[-var[p] for p in free if (p[k % 2]-v)*s > 0]): v += s
        side.append(v)
    F = {}
    for e, t in E.items(): F.setdefault(merge(side, e), t)
    todo = sorted({(area(g), g, F[f]) for f in sorted(F, key=area)[:6] for q in itertools.product(range(slack), repeat=4) if sum(q) <= 6
                   for g in [(f[0]-q[0], f[1]-q[1], f[2]+q[2], f[3]+q[3])] if area(g) < limit})
    for a, e, t in todo[:120]:
        if sol.solve(assumptions=[-var[p] for p in free if not (e[0] <= p[0] <= e[2] and e[1] <= p[1] <= e[3])]):
            on = {v for v in sol.get_model() if v > 0}; return a, t, held | {p for p in free if var[p] in on}
    return None

def tidy(m, still, box, seconds, rng):
    """The same moving cells in the same box, with as few still cells as can be found in the time."""
    ch = m['ch']; edge = near(ch)-ch; held = edge & m['stay']; x0, y0, x1, y1 = box
    free = [(x, y) for x in range(x0, x1+1) for y in range(y0, y1+1) if (x, y) not in ch and (x, y) not in edge]
    inside = lambda p: x0-1 <= p[0] <= x1+1 and y0-1 <= p[1] <= y1+1
    base, var = rules(m, free, [(x, y) for x in range(x0-1, x1+2) for y in range(y0-1, y1+2)]); s = Glucose4(bootstrap_with=base); s.set_phases([-v for v in var.values()]); s.solve()
    cur = min({p for p, v in var.items() if s.get_model()[v-1] > 0}, set(still)-held, key=len); t0 = time.time()
    while cur and time.time()-t0 < seconds:                             # solve one window again, with fewer cells
        w = rng.choice((10, 13, 16, 20)); c = rng.choice(sorted(cur)); u, v = c[0]-rng.randrange(w), c[1]-rng.randrange(w)
        W = {p for p in free if u <= p[0] < u+w and v <= p[1] < v+w}; ring = [p for p in free if u-3 <= p[0] < u+w+3 and v-3 <= p[1] < v+w+3 and p not in W]
        cl, V = rules(m, sorted(W)+ring, [p for x in range(u-1, u+w+1) for y in range(v-1, v+w+1) for p in [(x, y)] if inside(p)]); s = Cadical153(bootstrap_with=cl)
        for p in ring: s.add_clause([V[p] if p in cur else -V[p]])
        k = len(W & cur)-1; T = ITotalizer([V[p] for p in W], ubound=max(k, 1), top_id=len(V)); got = None
        for c in T.cnf.clauses: s.add_clause(c)
        while k >= 0 and s.solve(assumptions=[-T.rhs[k]]):
            mo = s.get_model(); got = {p for p in W if mo[V[p]-1] > 0}; k = len(got)-1
        if got is not None: cur = (cur-W) | got
    return held | cur

# ---------------------------------------------------------------- arrangements

class Squeezer:
    def __init__(self, kinds, seed):
        self.kinds, self.lib, self.rng, self.seen = kinds, Parts(sorted(set(kinds))), random.Random(seed), {}
        self.day = 120
        for k in kinds: self.day *= COUNT[k]

    def recover(self, J):
        """Which way round the parts of a finished clock are, and how far apart: (gun, [(variant, slide), ...])."""
        cells = frozenset(map(tuple, J['cells'])); lib = self.lib; found = []
        for k, D in zip(self.kinds, J['digits']):
            want = [frozenset(frozenset(map(tuple, s)) for s in st) for st in D['states']]; f = set()
            for vi, v in enumerate(lib.V[k]):
                a = min(v['digit'][0][0])
                for s in want[0]:
                    q = (min(s)[0]-a[0], min(s)[1]-a[1])
                    if all(frozenset(shift(x, q) for x in st) == w for st, w in zip(v['digit'], want)): f.add((vi, q))
            found.append(f)
        best = None
        def go(i, d, p, vf, gi, off):
            nonlocal best
            if i == len(self.kinds):
                n = len(shift(lib.guns[gi]['held'], off) & cells)
                if best is None or n > best[0]: best = n, gi, vf
                return
            for vi, q in found[i]:
                v = lib.V[self.kinds[i]][vi]
                if v['d'] != d: continue
                s = VEC[d]; o = v['out']
                for f in range(-40, 60) if off is None else [(q[0]-off[0]-p[0])*s[0]]:
                    P = (p[0]+f*s[0], p[1]+f*s[1]); w = (q[0]-P[0], q[1]-P[1])
                    if off in (None, w): go(i+1, o[0], (P[0]+o[1][0], P[1]+o[1][1]), vf+[(vi, f)], gi, w)
        for gi, g in enumerate(lib.guns): go(0, g['d'], g['p'], [], gi, None)
        return best and best[1:]

    def fits(self, used, prev, q, P, path=0):
        """None if a moving cell of one part would hit a still one of another."""
        c, h, d = moved(q['cb'], P) | path, moved(q['hb'], P), moved(q['db'], P)
        if h & used[0] or c & used[1]: return None
        o = used[0] & ~prev[0]; n = (c & (o | (used[2] & ~prev[2]))).bit_count()+(d & o).bit_count()
        return n if n <= 400 else None

    def place(self, gi, vf):
        g = self.lib.guns[gi]; used = (g['cb'], g['hb'], g['db']); prev = (g['cb'], 0, g['db']); b, d, p = g['bb'], g['d'], g['p']; chain = []; wait = every = 60
        for k, (vi, f) in zip(self.kinds, vf):
            v = self.lib.V[k][vi]
            if v['d'] != d or f >= 60: return None
            s = VEC[d]; P = (p[0]+f*s[0], p[1]+f*s[1]); path = moved(self.lib.path[d][f], p) if f > 0 else 0
            if path & used[1] or self.fits(used, prev, v, P, path) is None: return None
            prev = moved(v['cb'], P) | path, moved(v['hb'], P), moved(v['db'], P); used = tuple(x | y for x, y in zip(used, prev)); b = merge(b, v['bb'], P)
            chain.append((vi, P, f, -wait % v['per'])); wait += every*v['fires']; every *= COUNT[k]; o = v['out']; d, p = o[0], (P[0]+o[1][0], P[1]+o[1][1])
        return chain, used, prev, b, d, p

    def ends(self, used, prev, b, d, p, limit):
        """Places for the boat-bit, the most compact first."""
        s = VEC[d]; res = []
        for r in range(-6, 18):
            q = (p[0]+r*s[0], p[1]+r*s[1]); path = moved(self.lib.path[d][r], p) if r > 0 else 0
            if path & used[1]: break
            for i, e in enumerate(self.lib.bits[d]):
                a = area(merge(b, e['bb'], q)); n = self.fits(used, prev, e, q, path) if a < limit else None
                if n is not None: res.append((a+4*n, self.rng.random(), (d, i, q, r)))
        return [x[2] for x in sorted(res)]

    def assemble(self, gi, chain, end):
        """Starting cells, cells that may change, and still cells that must be there."""
        g = self.lib.guns[gi]; S = set(g['base']) & (g['ch'] | g['held']); C_ = set(g['ch']); H = set(g['held']); t = g['t']; d, p = g['d'], g['p']
        for k, (vi, P, f, late) in zip(self.kinds, chain):
            v = self.lib.V[k][vi]; t += 4*f; S |= shift(v['phases'][(v['ph']-t+late) % v['per']] & (v['ch'] | v['held']), P); C_ |= shift(v['ch'], P); H |= shift(v['held'], P)
            if f > 0: C_ |= shift(self.lib.cells[d][f], p)
            d, p = v['out'][0], (P[0]+v['out'][1][0], P[1]+v['out'][1][1]); t += v['out'][2]
        _, i, q, r = end; e = self.lib.bits[d][i]; C_ |= shift(e['ch'], q); H |= shift(e['held'], q); S |= shift(e['snake'] & (e['held'] | e['ch']), q)
        if r > 0: C_ |= shift(self.lib.cells[d][r], p)
        return S, C_-H, H

    def judge(self, gi, vf, limit):
        """The smallest clock found with the parts at these places, or None."""
        key = gi, tuple(vf)
        if key in self.seen: return self.seen[key]
        self.seen[key] = None; z = self.place(gi, vf)
        if not z or area(z[3]) >= limit: return None
        chain, used, prev, b, d, p = z; fail = over = 0
        for end in self.ends(used, prev, b, d, p, limit)[:60]:
            m = film(*self.assemble(gi, chain, end), self.day); r = m and support(m, limit)
            if r is None or r == 'impossible':
                if m and r is None: over += 1
                else: fail += 5 if m else 1
                if fail > 8 or over > 5: break
                continue
            self.seen[key] = r[0], gi, chain, end, m, r[1], r[2]; return self.seen[key]
        return None

    def pattern(self, j, still):
        _, gi, chain, end, m, t, _ = j; C_, S, o, h = m['clamp']; a = rows(m['start'], o, h); run(a, C_, S, h, t); return frozenset((cells_of(a, o) & m['ch']) | still)

    def write(self, j, out, seconds):
        """Tidy the still lifes, check a whole day, and save. Returns the size, or None if the check fails."""
        m = j[4]; box = bbox(self.pattern(j, j[6])); c = self.pattern(j, tidy(m, j[6], box, seconds, self.rng))
        if changing(c, self.day) != m['ch']: return None
        b = bbox(c); o = (-b[0], -b[1]); put = lambda s, P: sorted(shift(s, (P[0]+o[0], P[1]+o[1]))); D = []
        for k, (vi, P, _, _) in zip(self.kinds, j[2]): D.append(dict(count=COUNT[k], states=[[put(s, P) for s in st] for st in self.lib.V[k][vi]['digit']]))
        d, i, q, _ = j[3]; D.append(dict(count=2, states=[[[]], [put(self.lib.bits[d][i]['boat'], q)]])); kinds = [*self.kinds, 'boatbit']; w, h = b[2]-b[0]+1, b[3]-b[1]+1
        json.dump(dict(order=[COUNT[k] for k in kinds], parts=kinds, digits=D, cells=sorted(shift(c, o))), open(out+'.json', 'w'))
        open(out+'.rle', 'w').write(write_rle(c, f'#N 24-hour clock, {w} x {h}\n#C Period {self.day}, one generation per second.\n#C Not set to a time of day; run label.py for that.'))
        return w, h, len(c)

def main():
    A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); A.add_argument('json')
    A.add_argument('--seconds', type=float, default=1800); A.add_argument('--seed', type=int, default=1); A.add_argument('--out', default='smaller')
    A.add_argument('--heat', type=float, default=100, help='how much bigger a step may be, in cells, to begin with')
    A.add_argument('--tidy', type=float, default=30, help='seconds to spend removing spare still cells from each clock it finds'); a = A.parse_args()
    J = json.load(open(a.json))
    if J['parts'][-1] != 'boatbit' or any(k not in COUNT or k == 'turn' for k in J['parts']): A.error('this needs a 24-hour clock with no buckaroos')
    t0 = time.time(); q = Squeezer(J['parts'][:-1], a.seed); at = q.recover(J); b = bbox([tuple(c) for c in J['cells']]); best = area(b)
    if not at: A.error('could not recognize the parts of this clock')
    print(f'starting from {b[2]-b[0]+1} x {b[3]-b[1]+1} = {best}', flush=True); rng = q.rng; tries = 0
    while time.time()-t0 < a.seconds:
        gi, vf = at; cur = best+300; heat = a.heat; stale = 0
        while stale < 150 and time.time()-t0 < a.seconds:
            w = list(vf); tries += 1
            for i in rng.sample(range(len(w)), rng.choice((1, 1, 2, 2, 3))): w[i] = w[i][0], w[i][1]+rng.choice((-3, -2, -1, -1, 1, 1, 2, 3))
            if rng.random() < .12: i = rng.randrange(len(w)); w[i] = rng.randrange(len(q.lib.V[q.kinds[i]])), w[i][1]+rng.randrange(-4, 5)
            j = q.judge(gi, w, cur+heat); stale += 1
            if j and (j[0] <= cur or rng.random() < .3):
                if j[0] < cur: stale = 0
                vf, cur = w, j[0]; heat *= .97
                if cur < best:
                    z = q.write(j, a.out, a.tidy)
                    if z: best = cur; at = gi, vf; print(f'{time.time()-t0:5.0f} s  {z[0]} x {z[1]} = {best}, {z[2]} cells', flush=True)
        q.seen.clear()
    print(f'{tries} arrangements tried; best {best}')

if __name__ == '__main__': main()
