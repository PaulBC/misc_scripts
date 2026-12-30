"""Patterns for the search programs, and slow, simple checks on what they find.

    python patterns.py results.txt [shortest-period]

lists the results of beside or rescue again after running each one on a separate, plain simulator, draws them, and
prints an RLE for each. In the drawings O is a live cell, + is a cell with the full period and . has been alive.
"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))

def step(c):
    n = {}
    for x, y in c:
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                if i or j: n[x+i, y+j] = n.get((x+i, y+j), 0)+1
    return {p for p, k in n.items() if k == 3 or k == 2 and p in c}

def read_rle(text):
    body = ''.join(l.strip() for l in text.split('\n') if l and l[0] not in '#x'); x = y = 0; c = set()
    for n, k in re.findall(r'(\d*)([bo$!])', body):
        n = int(n or 1)
        if k == '!': break
        if k == '$': y += n; x = 0
        else: c |= {(x+i, y) for i in range(n)} if k == 'o' else set(); x += n
    return c

def write_rle(c, comments=()):
    x0, y0, x1, y1 = box(c); out = []; last = 0
    for y in sorted({y for _, y in c}):
        row = ''.join('o' if (x, y) in c else 'b' for x in range(x0, x1+1)).rstrip('b')
        if y-y0 > last: out.append((y-y0-last, '$'))
        last = y-y0; out += [(len(m[0]), m[0][0]) for m in re.finditer(r'b+|o+', row)]
    lines = ['']
    for t in [f'{n if n > 1 else ""}{k}' for n, k in out]+['!']:
        if len(lines[-1])+len(t) > 70: lines.append('')
        lines[-1] += t
    return '\n'.join([*comments, f'x = {x1-x0+1}, y = {y1-y0+1}, rule = B3/S23', *lines])+'\n'

def box(c): return min(x for x, _ in c), min(y for _, y in c), max(x for x, _ in c), max(y for _, y in c)
def shift(c, dx, dy): return {(x+dx, y+dy) for x, y in c}
def orient(c, m):
    c = {(-x if m & 1 else x, -y if m & 2 else y) for x, y in c}
    return {(y, x) for x, y in c} if m & 4 else c

def states(c, longest=130):
    """One full cycle, or None if it doesn't repeat."""
    s = [set(c)]
    while len(s) <= longest:
        n = step(s[-1])
        if n == s[0]: return s
        s.append(n)

def pieces(c, gap=2):
    """Separate objects. gap=2 keeps cells together across one empty cell."""
    c = set(c); out = []
    while c:
        q = [c.pop()]; k = set(q)
        while q:
            x, y = q.pop()
            for i in range(-gap, gap+1):
                for j in range(-gap, gap+1):
                    if (x+i, y+j) in c: c.discard((x+i, y+j)); k.add((x+i, y+j)); q.append((x+i, y+j))
        out.append(k)
    return out

def glider(k):
    """Its direction, such as (1, 1), or None if it isn't a glider."""
    if len(k) != 5: return None
    q = k
    for _ in range(4): q = step(q)
    return next((d for d in ((1, 1), (-1, 1), (1, -1), (-1, -1)) if shift(k, *d) == q), None)

SHUTTLE = read_rle('9bo$7bobo$6bobo$2o3bo2bo11b2o$2o4bobo11b2o$7bobo$9bo!')
def open_shuttle():
    """The shuttle without its right-hand block, for as long as it doesn't miss it. It doesn't repeat."""
    s = states(SHUTTLE); block = {p for p in SHUTTLE if p[0] >= 20}; best = []
    ok = [block <= s[t] and block <= s[(t+1) % 30] and step(s[t]-block) == s[(t+1) % 30]-block for t in range(30)]
    for t in range(30):
        n = 0
        while n < 60 and ok[(t+n) % 30]: n += 1
        if n >= len(best): best = [s[(t+i) % 30]-block for i in range(n+1)]
    return best
def whole_shuttle():
    """The whole shuttle, starting in step with open_shuttle(); rescue relies on that."""
    s = states(SHUTTLE); i = next(i for i, c in enumerate(s) if open_shuttle()[0] <= c); return s[i:]+s[:i]

STILLS = {k: read_rle(v) for k, v in dict(block='2o$2o!', tub='bo$obo$bo!', boat='2o$obo$bo!', ship='2o$obo$b2o!', beehive='b2o$o2bo$b2o!',
    loaf='b2o$o2bo$bobo$2bo!', pond='b2o$o2bo$o2bo$b2o!', eater='2o$obo$2bo$2b2o!', snake='2obo$ob2o!', carrier='2o$o2bo$2b2o!', barge='bo$obo$bobo$2bo!',
    long_boat='2o$obo$bobo$2bo!', long_ship='2o$obo$bobo$2b2o!', python='2b2o$o2bo$2o!', hat='2bo$bobo$bobo$2ob2o!', tub_with_tail='bo$obo$bobo$3bo$3b2o!',
    mango='b2o$o2bo$bo2bo$2b2o!', canoe='3b2o$4bo$3bo$obo$2o!', bi_block='2ob2o$2ob2o!', table_on_table='o2bo$4o2$4o$o2bo!').items()}
def oscillators(): return {o['name']: o for o in json.load(open(os.path.join(HERE, 'oscillators.json')))}

def stream(device, g, spacing, gliders=20, keep_in_step=0):
    """Run a real stream at a device: every glider is there from the start, on its way in. g is the first one, at the
    device, and keep_in_step says how many gliders later the device is as given (count-1 for results of react).
    Returns the times gliders came out, the directions they went, and whether the device was whole at the end."""
    d = glider(g); assert d, 'not a glider'
    if keep_in_step:                                       # wind the oscillators on so they are right for that glider
        s = states(device); device = s[-keep_in_step*spacing % len(s)]
    q = set(device); x0, y0, x1, y1 = box(device); out = []
    for k in range(gliders):
        m = -(-k*spacing//4); z = set(g)
        for _ in range(4*m-k*spacing): z = step(z)
        q |= shift(z, -m*d[0], -m*d[1])
    end = spacing*gliders+600
    for t in range(1, end+1):
        q = step(q)
        if len(q) > 3000: return out, set(), False
        if t % 10 == 0:
            for k in pieces(q):
                e = glider(k)
                if not e: continue
                a, b, _, _ = box(k); far = a < x0-30 or a > x1+30 or b < y0-30 or b > y1+30
                if far and (e != d or (a-x0)*d[0] > 0 and (b-y0)*d[1] > 0 and (a < x0-30 if d[0] < 0 else a > x1+30)): out.append((t, e)); q -= k
    s = states(device) or [device]
    return [t for t, _ in out], {e for _, e in out}, q == s[end % len(s)]

def results(name):
    """Lines of beside or rescue: (words before the bar, cells)."""
    for l in open(name):
        h, c = l.split(' |', 1); yield h.split(), {tuple(map(int, p.split(','))) for p in c.split()}

def cell_periods(s):
    L = len(s); ever = set().union(*s)
    return {p: next(d for d in range(1, L+1) if L % d == 0 and all((p in s[t]) == (p in s[(t+d) % L]) for t in range(L))) for p in ever}

if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    for h, c in results(sys.argv[1]):
        if int(h[2]) < int(sys.argv[2] if len(sys.argv) > 2 else 0): continue
        if int(h[5]): print(f'\n{h[0]} + {h[1]}: throws {h[5]} every {h[4]}'); print(write_rle(c)); continue
        s = states(c, 1300)
        if not s: print(f'\n{h[0]} + {h[1]}: NOT CONFIRMED'); continue
        p = cell_periods(s); top = max(p.values()); low = min(s, key=len); x0, y0, x1, y1 = box(p)
        print(f'\n{h[0]} + {h[1]}: period {len(s)}, {len(low)} cells, {x1-x0+1} x {y1-y0+1}; {sum(v == top for v in p.values())} cells have period {top}')
        for y in range(y0, y1+1): print(''.join('O' if (x, y) in low else '+' if p.get((x, y)) == top else '.' if (x, y) in p else ' ' for x in range(x0, x1+1)).rstrip())
        print(write_rle(low))
