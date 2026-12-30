"""Clock parts in every orientation. Each file in parts/ holds a divider and the glider about to reach it."""
from life import *

def load(name): return read_rle(open(os.path.join(HERE, 'parts', name+'.rle')).read())
def grow(c, r=1): return {(x+a, y+b) for x, y in c for a in range(-r, r+1) for b in range(-r, r+1)}

def pull_back(d, p, t, box, m=1):
    """Slide a departing glider back along its path to the last point near the part."""
    sx, sy = VEC[d]; x, y = p
    while not (x-sx+2 >= box[0]-m and x-sx <= box[2]+m and y-sy+2 >= box[1]-m and y-sy <= box[3]+m):
        x, y, t = x-sx, y-sy, t-4
    return (x, y), t

def variants(name, count):
    """Run one full count, then return the part in all orientations, with the arriving glider at (0, 0), phase 0."""
    c = load(name); g = next(k for k in pieces(c) if is_glider(k)); d, (X, Y), t0 = phase0(g, 0)
    assert t0 == 0; body = shift(c-g, (-X, -Y))
    phases = [body]
    while step(phases[-1]) != body: phases.append(step(phases[-1])); assert len(phases) <= 60
    per = len(phases); gap = 480 if per == 8 else 450 if per == 25 else 420             # a multiple of the part's own period
    whole = frozenset().union(*phases); box = bbox(whole)
    c = body; env = set(); rests = []; out = None; t = 0
    for i in range(count):
        c = c | glider(d)
        for q in range(gap):
            c = step(c); t += 1
            env |= {(x, y) for x, y in c if box[0]-3 <= x <= box[2]+3 and box[1]-3 <= y <= box[3]+3}
            if q % 6 == 0 or q == gap-1:
                for k in leaving(c, box):
                    c -= k; dd, pp, tt = phase0(k, t-i*gap)
                    if out is None: out = (dd,)+pull_back(dd, pp, tt, box); fires = i
        rests.append(c)
    assert out and rests[-1] == body, name
    static = set(whole)
    for r in rests:
        for _ in range(per): static |= r; r = step(r)
    # what the digit looks like after each glider, counted from the one that is passed on
    if count == 2:
        a = next(k for k in pieces(body) if len(k) == 3 and step(step(k)) == k)
        b = next(k for k in pieces(rests[0]) if len(k) == 5 and step(k) == k)
        digit = [[b], [a, step(a)]]                                # boat, blinker
    else:
        same = frozenset.intersection(*rests); s = [r-same for r in rests]
        digit = [[s[(fires+j) % count]] for j in range(count)]
    res = []; seen = set()
    for m in D4:
        d2, p2, t2 = phase0(turn(m, glider(d)), 0); d3, p3, t3 = phase0(turn(m, glider(out[0], *out[1])), out[2])
        S = lambda c: shift(turn(m, c), (-p2[0], -p2[1]))
        v = dict(name=name, count=count, per=per, ph=t2 % per, phases=[S(x) for x in phases], d=d2,
                 out=(d3, (p3[0]-p2[0], p3[1]-p2[1]), t3-t2), env=S(env), static=S(static), digit=[[S(x) for x in q] for q in digit])
        key = d2, v['phases'][v['ph']], d3
        if key not in seen: seen.add(key); res.append(v)
    return res

def gun_variants():
    """The gun in all orientations: cells, direction and position of its glider, and when it gets there."""
    g = load('gun60'); b = bbox(g); env = set(g); x = g
    for _ in range(120):
        x = step(x); env |= {p for p in x if b[0]-1 <= p[0] <= b[2]+1 and b[1]-1 <= p[1] <= b[3]+1}
    k = min(leaving(advance(g, 120, pad=50), b, 1), key=lambda k: norm(k)[1]); d, p, t = phase0(k, 120); res = []
    for m in D4:
        dd, pp, tt = phase0(turn(m, glider(d, *p)), 0)
        res.append(dict(base=turn(m, g), d=dd, p=pp, t=(t+tt) % 60, env=turn(m, env)))
    return res

def eaters():
    """For each direction, eaters placed to stop a glider that starts at (0, 0)."""
    e0 = read_rle('2o$bo$bobo$2b2o!'); res = {}
    for d in VEC:
        res[d] = []
        for m in D4:
            for k in range(-7, 8):
                e = shift(turn(m, e0), (VEC[d][0]*12+k, VEC[d][1]*12))
                if not grow(e) & glider(d) and advance(e | glider(d), 140, pad=40) == e: res[d].append(e)
    return res

def boat_bits():
    """For each direction, snakes that catch a glider starting at (0, 0): one glider leaves a boat, the next removes it."""
    n0 = read_rle('ob2o$2obo!'); res = {}
    for d in VEC:
        res[d] = []
        for m in D4:
            for k in range(-9, 10):
                n = shift(norm(turn(m, n0))[0], (VEC[d][0]*12+k, VEC[d][1]*12)); g = glider(d)
                if grow(n) & g or any(n == q for q, _ in res[d]): continue
                b = advance(n | g, 160, pad=60)-n
                if len(b) == 5 and step(b) == b and advance(n | b | g, 160, pad=60) == n: res[d].append((n, b))
    return res
