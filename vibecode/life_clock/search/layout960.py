"""Search for compact Life clocks that run at 16 generations per second, on a period-960 gun.

    python layout960.py --order 5,3,2,2,3,2,2 --seconds 600 --seed 2 --out fast

The clock keeps the same dividers as the slow ones, so carries take as many generations to arrive, but that is a
sixteenth of the time. The search is the one in layout.py, with three changes for a gun that is much bigger than
the period-60 one and has a long open path between its two halves:

- Parts can sit right beside the glider's path, and glider paths can cross.
- While a chain is being built it is tested without the gun, by dropping in a glider every 240 generations. The
  finished clock is run with its gun for two whole days.
- Several places are tried for the boat-bit at the end, not just the tightest.
"""
import argparse, json, random, time
import layout
from layout import *

PERIOD, SPEED, DROP = 960, 16, 240

def gun():
    """The gun: its cells, the cells its two halves ever use, and where and when its glider is first on its own."""
    g = load('gun960'); b = bbox(g); states = []; x = g
    for t in range(PERIOD):
        states.append(x); x = step(x)
        if t % 4 == 0: x -= frozenset().union(*leaving(x, b, 2))
    ends = [phase0(k, t) for t in range(PERIOD-400, PERIOD) for k in pieces(states[t]) if is_glider(k)]; d, p, t = max(ends, key=lambda e: e[1][0]*VEC[e[0]][0]); s = VEC[d]
    while t >= 4 and any(k == glider(d, p[0]-s[0], p[1]-s[1]) for k in pieces(states[t-4])): p, t = (p[0]-s[0], p[1]-s[1]), t-4
    body = set()
    for u, c in enumerate(states):
        n = (u-t) % PERIOD//4                               # leave out the glider once it is on its way
        if n < 100: c = c-frozenset().union(*(k for k in pieces(c) if is_glider(k) and all(-1 <= x-p[0]-n*s[0] < 5 and -1 <= y-p[1]-n*s[1] < 5 for x, y in k)))
        body |= c
    return g, frozenset(body), d, p, t

class Library960(Library):
    def __init__(self, kinds):
        super().__init__(kinds); g, body, d, p, t = gun()
        self.gun = dict(base=g, d=d, p=p, t=t, eb=bits(grow(body)), clear=bits(grow(body, 2)), bb=bbox(body)); self.guns = [self.gun]

def slides(kind, before):
    if kind == 'div2':
        if before == 'gun': return range(-9, 50)
        if before == 'div2': return range(1, 12)
        return range(-4, 13) if before in ('div3', 'div4') else [*range(-26, -17), *range(-2, 40)]
    return range(-6, 50) if before == 'gun' else range(-22, 45 if before in ('div5a', 'div5b') else 22)

def quick(lib, kinds, chain, eater, extra=1):
    """Does the chain count properly by itself? extra is 2 if it ends with a boat-bit."""
    g = lib.gun; c = set(eater); t = 0; n = extra
    for k, (vi, P, f, late) in zip(kinds, chain[1:]):
        v = lib.V[k][vi]; t += 4*f; c |= shift(v['phases'][(v['ph']-t+late) % v['per']], P); t += v['out'][2]; n *= COUNT[k]
    gl = glider(g['d'], *g['p']); c = frozenset(c)
    if grow(gl) & c: return False
    B = Board(c | gl)
    if not B.ok: return False
    G = np.zeros_like(B.g); n0 = B.pop(); warm = max(n, 12); seen = {}
    for x, y in gl: q = x-B.b[0]+B.m; G[y-B.b[1]+B.m, q >> 6] |= np.uint64(1 << (q & 63))
    for i in range(warm+n+1):
        if i >= warm and (i-warm in (0, n) or any((i-warm)*q == n for q in (2, 3, 5))): seen[i-warm] = B.g.copy()
        if i % 6 == 5 and B.pop() > n0+110: return False
        if i: B.g |= G
        B.run(DROP)
    return (seen[0] == seen[n]).all() and not any(0 < j < n and (seen[0] == seen[j]).all() for j in seen)

def caps(lib, b, d, p, used, still, prev, ampm):
    """Ways to stop the last glider, smallest box first."""
    s = VEC[d]; res = []
    for r in range(-6, 20):
        q = (p[0]+s[0]*r, p[1]+s[1]*r)
        if r+10 > 0 and moved(lib.path[d][r+10], p) & still & ~prev: break
        for e, boat, eb in (lib.bit if ampm else lib.eat)[d]:
            if not moved(eb, q) & used: res.append((merge(b, bbox(e | (boat or e)), q), shift(e, q), boat and shift(boat, q)))
    return sorted(res, key=lambda z: area(z[0]))[:12]

def search(lib, kinds, width, rng, cost, jitter, limit, longest, ampm):
    """One beam search, as in layout.py. used is still parts and paths, still is only the parts."""
    g = lib.gun; beam = [(g['eb'], g['eb'], g['eb'], g['eb'], g['bb'], g['d'], g['p'], (0,))]
    for i, k in enumerate(kinds):
        todo = []
        for bi, (used, still, live, prev, b, d, p, chain) in enumerate(beam):
            s = VEC[d]
            for vi, v in enumerate(lib.V[k]):
                if v['d'] != d: continue
                for f in slides(k, kinds[i-1] if i else 'gun'):
                    P = (p[0]+f*s[0], p[1]+f*s[1]); nb = merge(b, v['bb'], P)
                    if max(nb[2]-nb[0], nb[3]-nb[1]) >= longest or area(nb) >= limit or moved(v['sb'], P) & used or moved(v['eb'], P) & g['clear']: continue
                    path = moved(lib.path[d][f], p) if f > 0 else 0
                    if path & still & ~prev: continue
                    clash = ((moved(v['eb'], P) | path) & live & ~prev).bit_count()
                    if clash > 150: continue
                    o = v['out']; todo.append((area(nb)*(1+jitter*rng.random())+cost*clash, rng.random(), bi, nb, o[0], (P[0]+o[1][0], P[1]+o[1][1]), vi, P, f))
        todo.sort(); old, beam, seen, tried = beam, [], {}, 0
        for _, _, bi, nb, od, op, vi, P, f in todo:
            if seen.get((nb, od), 0) >= 2: continue
            tried += 1
            if tried > (900 if i < 2 else 25*width): break
            used, still, live, _, _, d, p, chain = old[bi]; v = lib.V[k][vi]; sb = moved(v['sb'], P); path = moved(lib.path[d][f], p) if f > 0 else 0
            used |= sb | path; still |= sb; e = caps(lib, nb, od, op, used, still, sb, False)
            if not e: continue
            for late in ((0, 4) if k == 'div2' else (0,)):
                ch = chain+((vi, P, f, late),)
                if quick(lib, kinds[:i+1], ch, e[0][1]): break
            else: continue
            seen[nb, od] = seen.get((nb, od), 0)+1; beam.append((used, still, live | moved(v['eb'], P) | path, sb, nb, od, op, ch))
            if len(beam) >= (150 if i == 0 else width): break
        if not beam: return []
    res = [(area(e[0]), e[0], ch, e[1], e[2]) for used, still, live, prev, b, d, p, ch in beam for e in caps(lib, b, d, p, used, still, prev, ampm)
           if area(e[0]) < limit and quick(lib, kinds, ch, e[1], 1+ampm)]
    return sorted(res, key=lambda r: r[0])

def main():
    A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    A.add_argument('--order', default='5,3,2,2,3,2,2', help='dividers in order, as for layout.py (but not 5c)')
    A.add_argument('--seconds', type=float, default=600); A.add_argument('--seed', type=int, default=1); A.add_argument('--limit', type=int, default=10**9)
    A.add_argument('--longest', type=int, default=130, help='longest side allowed'); A.add_argument('--ampm', action='store_true', help='a 24-hour clock, with a boat-bit')
    A.add_argument('--apart', type=int, default=0, metavar='N', help='keep the first N digits all to one side of the others'); A.add_argument('--out', default='fast'); a = A.parse_args()
    order = a.order.split(','); n = 1
    for k in order: n *= int(k[0])
    if n != 720 or any(k not in KINDS or k == '5c' for k in order): A.error('the dividers must be 2, 3, 4 or 5 and multiply to 720')
    layout.period = lambda kinds: count(kinds)*PERIOD                # used by runs() and save()
    lib = Library960({x for k in order for x in KINDS[k]}); rng = random.Random(a.seed); t0 = time.time(); best = a.limit; tries = 0
    while time.time()-t0 < a.seconds:
        kinds = [rng.choice(KINDS[k]) for k in order]; tries += 1
        for A_, b, ch, e, boat in search(lib, kinds, rng.choice([15, 40, 80]), rng, rng.choice([.5, 2, 6]), rng.choice([.05, .2, .5]), best, a.longest, a.ampm)[:40]:
            if a.apart and apart(lib, kinds, ch, boat, a.apart) < 0: continue
            B = runs(build(lib, kinds, ch, e), kinds+['boatbit']*a.ampm, full=True)
            if B:
                best = A_; save(lib, kinds, ch, e, boat, B, a.out); J = json.load(open(a.out+'.json')); json.dump(dict(J, gun=PERIOD, speed=SPEED), open(a.out+'.json', 'w'))
                t = open(a.out+'.rle').read().replace('one generation per second', f'{SPEED} generations per second'); open(a.out+'.rle', 'w').write(t)
                print(f'{time.time()-t0:5.0f} s  {b[2]-b[0]+1} x {b[3]-b[1]+1} = {best}  {" ".join(kinds)}', flush=True); break
    print(f'{tries} searches; best {best if best < a.limit else "none"}')

def count(kinds):
    n = 1
    for k in kinds: n *= COUNT[k]
    return n

if __name__ == '__main__': main()
