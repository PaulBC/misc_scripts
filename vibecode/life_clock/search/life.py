"""Small Game of Life helpers. A pattern is a frozenset of (x, y) cells."""
import ctypes, os, re, subprocess
from collections import Counter
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
def _load():
    so, src = os.path.join(HERE, 'board.so'), os.path.join(HERE, 'board.c')
    if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(src):
        subprocess.check_call(['gcc', '-O3', '-march=native', '-shared', '-fPIC', src, '-o', so])
    return ctypes.CDLL(so)
C = _load()

def read_rle(text):
    """Live cells of an RLE (B3/S23, or LifeHistory, where A, C and E are alive). Keeps the RLE's own origin."""
    body = ''.join(l.strip() for l in text.splitlines() if l.strip() and l.strip()[0] not in '#x')
    c = set(); x = y = 0
    for n, ch in re.findall(r'(\d*)([bo.A-F$!])', body):
        k = int(n or 1)
        if ch == '!': break
        if ch == '$': y += k; x = 0; continue
        if ch in 'oACE': c |= {(x+i, y) for i in range(k)}
        x += k
    return frozenset(c)

def write_rle(cells, comments='', rule='B3/S23'):
    """cells: a set of live cells, or a dict from cell to LifeHistory letter."""
    d = cells if isinstance(cells, dict) else dict.fromkeys(cells, 'o')
    off = 'b' if rule == 'B3/S23' else '.'
    x0, y0, x1, y1 = bbox(d); rows = []
    for y in range(y0, y1+1):
        r = ''.join(d.get((x, y), off) for x in range(x0, x1+1)).rstrip(off)
        rows.append(re.sub(r'(.)\1*', lambda k: (str(len(k[0])) if len(k[0]) > 1 else '')+k[1], r))
    s = re.sub(r'\$+', lambda k: (str(len(k[0])) if len(k[0]) > 1 else '')+'$', '$'.join(rows))+'!'
    out = []; line = ''
    for t in re.findall(r'\d*[^\d]', s):
        if len(line)+len(t) > 69: out.append(line); line = ''
        line += t
    head = ''.join(f'{l}\n' for l in comments.splitlines())
    return f'{head}x = {x1-x0+1}, y = {y1-y0+1}, rule = {rule}\n' + '\n'.join(out+[line]) + '\n'

def bbox(c):
    xs = [x for x, y in c]; ys = [y for x, y in c]; return min(xs), min(ys), max(xs), max(ys)
def step(c):
    n = Counter((x+a, y+b) for x, y in c for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b)
    return frozenset(p for p, k in n.items() if k == 3 or (k == 2 and p in c))
def advance(c, n, pad=None):
    if n == 0 or not c: return frozenset(c)
    pad = pad or n//2+4; x0, y0, x1, y1 = bbox(c)
    a = np.zeros((y1-y0+1+2*pad, x1-x0+1+2*pad), np.uint8)
    for x, y in c: a[y-y0+pad, x-x0+pad] = 1
    byte_run(a, n); ys, xs = np.nonzero(a)
    return frozenset(zip((xs+x0-pad).tolist(), (ys+y0-pad).tolist()))
def byte_run(a, n): C.byte_run(a.ctypes.data_as(ctypes.c_void_p), a.shape[0], a.shape[1], n)
def shift(c, p): return frozenset((x+p[0], y+p[1]) for x, y in c)
def norm(c):
    x0, y0, _, _ = bbox(c); return shift(c, (-x0, -y0)), x0, y0
def pieces(c):
    """Groups of touching cells."""
    c = set(c); r = []
    while c:
        s = [c.pop()]; q = set(s)
        while s:
            x, y = s.pop()
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    p = (x+a, y+b)
                    if p in c: c.remove(p); q.add(p); s.append(p)
        r.append(frozenset(q))
    return r

# the 8 rotations and reflections
D4 = [(1,0,0,1), (-1,0,0,1), (1,0,0,-1), (-1,0,0,-1), (0,1,1,0), (0,-1,1,0), (0,1,-1,0), (0,-1,-1,0)]
def turn(m, c): return frozenset((m[0]*x+m[1]*y, m[2]*x+m[3]*y) for x, y in c)

# gliders: direction, phase 0 to 3, position of the bounding box
VEC = {'SE': (1, 1), 'SW': (-1, 1), 'NE': (1, -1), 'NW': (-1, -1)}
GLIDERS = {}
for _d, (_sx, _sy) in VEC.items():
    _c = frozenset((x*_sx, y*_sy) for x, y in ((1, 0), (2, 1), (0, 2), (1, 2), (2, 2)))
    for _p in range(4): GLIDERS[norm(_c)[0]] = (_d, _p); _c = step(_c)
SHAPES = {v: k for k, v in GLIDERS.items()}
def glider(d, x=0, y=0): return shift(SHAPES[d, 0], (x, y))
def is_glider(k): return len(k) == 5 and norm(k)[0] in GLIDERS
def leaving(c, b, m=7):
    """Gliders that are more than m cells outside box b and heading away."""
    r = []
    for k in pieces(c):
        if is_glider(k):
            n, x, y = norm(k); d, _ = GLIDERS[n]; sx, sy = VEC[d]
            if (sx > 0 and x > b[2]+m) or (sx < 0 and x < b[0]-m) or (sy > 0 and y > b[3]+m) or (sy < 0 and y < b[1]-m):
                r.append(k)
    return r
def phase0(k, t):
    """Run glider k, seen at time t, to its next phase 0. Returns direction, position, time."""
    while True:
        n, x, y = norm(k); d, p = GLIDERS[n]
        if p == 0: return d, (x, y), t
        k = step(k); t += 1

class Board:
    """A packed board, at most 192 wide and 208 high including the margin."""
    def __init__(self, cells, margin=14):
        b = bbox(cells); self.m = margin; self.b = b
        self.w, self.h = b[2]-b[0]+1+2*margin, b[3]-b[1]+1+2*margin
        self.ok = self.w <= 190 and self.h <= 206
        if not self.ok: return
        self.g = np.zeros((self.h, 3), np.uint64)
        for x, y in cells:
            q = x-b[0]+margin; self.g[y-b[1]+margin, q >> 6] |= np.uint64(1 << (q & 63))
    def run(self, n): C.packed_run(self.g.ctypes.data_as(ctypes.c_void_p), self.h, n)
    def pop(self): return sum(bin(int(z)).count('1') for z in self.g.ravel())
    def array(self):
        by = self.g.astype('<u8').view(np.uint8).reshape(self.h, 24)
        return np.unpackbits(by, axis=1, bitorder='little')[:, :self.w]
    def cells(self):
        ys, xs = np.nonzero(self.array())
        return frozenset(zip((xs+self.b[0]-self.m).tolist(), (ys+self.b[1]-self.m).tolist()))
