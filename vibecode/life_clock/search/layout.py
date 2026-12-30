"""Search for compact Life clocks: a period-60 gun, then a chain of dividers, then an eater.

    python layout.py --order 5,3,2,2,3,2,2 --seconds 600 --seed 1 --out my-clock

Each time it finds a smaller clock it writes my-clock.rle and my-clock.json (for label.py).
The dividers must multiply to 720, so that at one generation per second the clock takes 12 hours,
or 24 with --ampm.

How it works: a beam search adds one part at a time. A part can slide along the path of the glider
that feeds it and can be turned or flipped. After each addition the chain so far is capped with an
eater and run for real, and it is kept only if it repeats with the right period. The search is
random, so different seeds give different clocks, and nothing it finds is proved smallest.
In --order, 5c is the 90-degree divide by 5, which can't come straight after the gun.
"""
import argparse, json, random, time
from parts import *

SIZE, ORG = 420, 210                                    # bitmaps are big integers, one bit per cell
def bits(c):
    r = 0
    for x, y in c: r |= 1 << ((y+ORG)*SIZE+x+ORG)
    return r
def moved(m, p):
    k = p[1]*SIZE+p[0]; return m << k if k >= 0 else m >> -k
def merge(b, q, p=(0, 0)): return min(b[0], q[0]+p[0]), min(b[1], q[1]+p[1]), max(b[2], q[2]+p[0]), max(b[3], q[3]+p[1])
def area(b): return (b[2]-b[0]+1)*(b[3]-b[1]+1)

KINDS = {'2': ['div2'], '3': ['div3'], '4': ['div4'], '5': ['div5a', 'div5b'], '5c': ['div5c']}
COUNT = dict(turn=1, div2=2, div3=3, div4=4, div5a=5, div5b=5, div5c=5, boatbit=2)

class Library:
    def __init__(self, kinds):
        self.V = {k: variants(k, COUNT[k]) for k in kinds if k != 'turn'}
        if 'turn' in kinds: self.V['turn'] = [v for i in range(6) for v in variants(f'turn{i}', 1)]    # six kinds of buckaroo
        for vs in self.V.values():
            for v in vs: v['sb'] = bits(grow(v['static'])); v['eb'] = bits(grow(v['env'])); v['bb'] = bbox(v['static'])
        self.guns = gun_variants()
        for g in self.guns: g['eb'] = bits(grow(g['env'])); g['bb'] = bbox(g['env'])
        self.eat = {d: [(e, None, bits(grow(e))) for e in es] for d, es in eaters().items()}
        self.bit = {d: [(n, b, bits(grow(n | b))) for n, b in es] for d, es in boat_bits().items()}
        self.path = {}
        for d, s in VEC.items():
            cells = lambda n: {(x+i*s[0]+a, y+i*s[1]+b) for i in range(n+1) for x, y in glider(d) for a, b in ((0,0), (s[0],0), (0,s[1]))}
            self.path[d] = [bits(grow(cells(n))) for n in range(60)]

def slides(kind, before):
    """How far a part may sit along the glider's path, in cells, measured from where the glider appears."""
    if 'turn' in (kind, before): return range(-22, 16)
    if kind == 'div2':
        if before == 'div2': return range(1, 12)
        if before == 'gun': return range(-9, 8)
        return range(-4, 13) if before in ('div3', 'div4') else [*range(-26, -17), *range(-2, 12)]
    return range(-27, 8) if before == 'gun' else range(-22, 16)

def build(lib, kinds, chain, eater=()):
    g = lib.guns[chain[0]]; c = set(g['base']) | set(eater); t = g['t']
    for k, (vi, P, f, late) in zip(kinds, chain[1:]):
        v = lib.V[k][vi]; t += 4*f
        c |= shift(v['phases'][(v['ph']-t+late) % v['per']], P); t += v['out'][2]
    return frozenset(c)

def cap(lib, b, d, p, used, prev, ampm=False):
    """The eater, or with ampm the boat-bit, that stops the last glider with the smallest box."""
    best = None; s = VEC[d]
    for r in range(-6, 20):
        q = (p[0]+s[0]*r, p[1]+s[1]*r)
        if r+10 > 0 and moved(lib.path[d][r+10], p) & used & ~prev: break
        for e, boat, eb in (lib.bit if ampm else lib.eat)[d]:
            if moved(eb, q) & used: continue
            nb = merge(b, bbox(e | (boat or e)), q)
            if best is None or area(nb) < area(best[0]): best = nb, shift(e, q), boat and shift(boat, q)
    return best

def period(kinds):
    p = 60
    for k in kinds: p *= COUNT[k]
    return p

def runs(cells, kinds, full=False):
    """True if the pattern settles into exactly the period it should have. With full, returns the settled board."""
    B = Board(cells)
    if not B.ok: return False
    P = period(kinds); P1 = P if P % 8 == 0 else 2*P      # the divide by 2 has a period-8 sparker
    n0 = B.pop(); B.run(P1*max(1, -(-2400//P1))); z = B.g.copy(); B.run(P1)
    if (B.g != z).any():
        if B.pop() > n0+150: return False
        z = B.g.copy(); B.run(P1)
    if (B.g != z).any() or abs(B.pop()-n0) > 70+15*len(kinds): return False
    if P1 == P:
        for q in (2, 3, 5):
            if P % q == 0:
                B.g = z.copy(); B.run(P//q)
                if (B.g == z).all(): return False          # some counter is stuck
    else:                                                  # the same check when the period is not a multiple of 8
        for q in (3, 5):
            if P % q == 0:
                B.g = z.copy(); B.run(P1//q)
                if (B.g == z).all(): return False
    B.g = z.copy()
    if full:
        a = B.array()
        if a[:3].any() or a[-3:].any() or a[:, :3].any() or a[:, -3:].any(): return False
        return B
    return True

def search(lib, kinds, width, rng, overlap_cost, jitter, limit, longest, ampm=False):
    """One beam search. Returns finished layouts, smallest box first."""
    beam = [(g['eb'], g['eb'], 0, g['bb'], g['d'], g['p'], (i,)) for i, g in enumerate(lib.guns)]
    for i, k in enumerate(kinds):
        todo = []
        for bi, (used, live, prev, b, d, p, chain) in enumerate(beam):
            s = VEC[d]
            for vi, v in enumerate(lib.V[k]):
                if v['d'] != d: continue
                for f in slides(k, kinds[i-1] if i else 'gun'):
                    P = (p[0]+f*s[0], p[1]+f*s[1]); nb = merge(b, v['bb'], P)
                    if max(nb[2]-nb[0], nb[3]-nb[1]) >= longest or area(nb) >= limit: continue
                    if moved(v['sb'], P) & used: continue
                    path = moved(lib.path[d][f], p) if f > 0 else 0
                    if path & used & ~prev: continue
                    clash = ((moved(v['eb'], P) | path) & live & ~prev).bit_count()     # may share space at different times
                    if clash > 150: continue
                    o = v['out']
                    todo.append((area(nb)*(1+jitter*rng.random())+overlap_cost*clash, rng.random(), bi, nb, o[0], (P[0]+o[1][0], P[1]+o[1][1]), vi, P, f))
        todo.sort(); old, beam, seen, tried = beam, [], {}, 0
        for _, _, bi, nb, od, op, vi, P, f in todo:
            if seen.get((nb, od), 0) >= 2: continue
            tried += 1
            if tried > 8*width: break
            used, live, _, _, d, p, chain = old[bi]; v = lib.V[k][vi]
            sb = moved(v['sb'], P); path = moved(lib.path[d][f], p) if f > 0 else 0; used = used | sb | path
            e = cap(lib, nb, od, op, used, sb)
            if not e: continue
            for late in ((0, 4) if k == 'div2' else (0,)):
                ch = chain+((vi, P, f, late),)
                if runs(build(lib, kinds[:i+1], ch, e[1]), kinds[:i+1]): break
            else: continue
            seen[nb, od] = seen.get((nb, od), 0)+1
            beam.append((used, live | moved(v['eb'], P) | path, sb, nb, od, op, ch))
            if len(beam) >= width: break
        if not beam: return []
    res = [(area(e[0]), e[0], ch, e[1], e[2]) for used, live, prev, b, d, p, ch in beam for e in [cap(lib, b, d, p, used, prev, ampm)] if e]
    return sorted(res, key=lambda r: r[0])

def apart(lib, kinds, chain, boat, minutes):
    """How many cells lie between the first few digits and the rest, across or down. Negative if they overlap."""
    q = [bbox(shift(frozenset().union(*(s for st in lib.V[k][vi]['digit'] for s in st)), P)) for k, (vi, P, _, _) in zip(kinds, chain[1:]) if COUNT[k] > 1]
    if boat: q.append(bbox(boat))
    m, h = q[:minutes], q[minutes:]
    return max(d for i in (0, 1) for d in (min(b[i] for b in h)-max(b[i+2] for b in m), min(b[i] for b in m)-max(b[i+2] for b in h)))

def save(lib, kinds, chain, eater, boat, board, name):
    """Write the pattern, and where its digits are."""
    c = board.cells(); x0, y0, x1, y1 = bbox(c); o = (-x0, -y0)
    digits = []
    for k, (vi, P, _, _) in zip(kinds, chain[1:]):
        if COUNT[k] == 1: continue                          # a buckaroo has no digit
        v = lib.V[k][vi]; q = (P[0]+o[0], P[1]+o[1])
        digits.append(dict(count=COUNT[k], states=[[sorted(shift(s, q)) for s in st] for st in v['digit']]))
    if boat: digits.append(dict(count=2, states=[[[]], [sorted(shift(boat, o))]])); kinds = [*kinds, 'boatbit']
    parts = kinds; kinds = [k for k in kinds if COUNT[k] > 1]; order = ' '.join(str(COUNT[k]) for k in kinds)
    open(name+'.rle', 'w').write(write_rle(c, f'#N {"24-hour" if boat else "Twelve-hour"} clock, {x1-x0+1} x {y1-y0+1}\n#C Period {period(kinds)}, one generation per second. Dividers: {order}.\n#C Not set to a time of day; run label.py for that.'))
    json.dump(dict(order=[COUNT[k] for k in kinds], parts=parts, digits=digits, cells=sorted(shift(c, o))), open(name+'.json', 'w'))
    return x1-x0+1, y1-y0+1

if __name__ == '__main__':
    A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    A.add_argument('--order', default='5,3,2,2,3,2,2', help='dividers in order, e.g. 5,3,2,2,3,2,2 (minutes, then hours)')
    A.add_argument('--seconds', type=float, default=600); A.add_argument('--seed', type=int, default=1)
    A.add_argument('--limit', type=int, default=10**9, help='only look for boxes smaller than this many cells')
    A.add_argument('--longest', type=int, default=115, help='longest side allowed')
    A.add_argument('--ampm', action='store_true', help='end with a boat-bit that shows AM or PM, for a 24-hour clock')
    A.add_argument('--turns', type=int, default=0, help='add up to this many buckaroos, which turn a glider 90 degrees')
    A.add_argument('--apart', type=int, default=0, metavar='N', help='keep only clocks whose first N digits are all to one side of the others (4 for minutes and hours, with --order 5,3,2,2,3,2,2)')
    A.add_argument('--out', default='clock'); a = A.parse_args()
    order = a.order.split(','); n = 1
    for k in order: n *= int(k[0])
    if n != 720 or any(k not in KINDS for k in order): A.error('the dividers must be 2, 3, 4, 5 or 5c and multiply to 720')
    lib = Library({x for k in order for x in KINDS[k]} | ({'turn'} if a.turns else set())); rng = random.Random(a.seed); t0 = time.time(); best = a.limit; tries = 0
    while time.time()-t0 < a.seconds:
        kinds = [rng.choice(KINDS[k]) for k in order]; tries += 1
        for _ in range(rng.randint(1, a.turns) if a.turns else 0): kinds.insert(rng.randrange(len(kinds)), 'turn')
        for A_, b, ch, e, boat in search(lib, kinds, rng.choice([15, 40, 80]), rng, rng.choice([.5, 2, 6]), rng.choice([.05, .2, .5]), best, a.longest, a.ampm)[:40]:
            if A_ >= best: break
            if a.apart and apart(lib, kinds, ch, boat, a.apart) < 0: continue
            B = runs(build(lib, kinds, ch, e), kinds+['boatbit']*a.ampm, full=True)
            if B:
                best = A_; w, h = save(lib, kinds, ch, e, boat, B, a.out)
                print(f'{time.time()-t0:5.0f} s  {b[2]-b[0]+1} x {b[3]-b[1]+1} = {best}  {" ".join(kinds)}', flush=True); break
    print(f'{tries} searches; best {best if best < a.limit else "none"}')
