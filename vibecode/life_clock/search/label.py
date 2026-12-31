"""Set a clock found by layout.py to a real time, and label its digits.

    python label.py my-clock.json --out my-clock --mirror --start 11:50

Writes my-clock-p43200.rle (B3/S23; p86400 for a 24-hour clock) and my-clock-labeled.rle (LifeHistory), both starting at the
same time, and my-clock-labeled.png if Pillow is installed. It runs the clock for its whole cycle to
work out which shape should stand for which number, and reports how late each digit can be.
"""
import argparse, json
from collections import Counter
from life import *

FONT = {'0':'111 101 101 101 111','1':'010 110 010 010 111','2':'111 001 111 100 111','3':'111 001 111 001 111','4':'101 101 111 001 001',
        '5':'111 100 111 001 111','6':'111 100 111 101 111','7':'111 001 001 010 010','8':'111 101 111 101 111','9':'111 101 111 001 111',
        'M':'10001 11011 10101 10001 10001','I':'111 010 010 010 111','N':'1001 1101 1011 1001 1001','H':'101 101 111 101 101','R':'110 101 110 101 101',
        'A':'111 101 111 101 101','P':'111 101 111 100 100'}
GUN = {60: '#C Gun: Caleb R. Hilton.\n', 960: '#C Gun: period 960, from Catagolue, discoverer not listed. A period-30 stream passes a\n#C period-64 oscillator, and one glider in 32 gets through.\n'}
HALF = 43200                                               # seconds in 12 hours
CREDIT = dict(turn='buckaroo, which turns a glider 90 degrees (Dave Buckingham)',
              div2='divide by 2: boat/blinker reaction (Paul Callahan, found with Claude) with a\n#C blocker (Robert Wainwright) as sparker, an idea from KtT',
              div3='divide by 3: tremi-Snark (Tanner Jacobi)', div4='divide by 4: quadri-Snark (Tanner Jacobi)',
              boatbit='AM/PM: boat-bit',
              div5c='divide by 5, 90 degrees: quinti-Snark base (Tanner Jacobi), p25 in place of two catalysts',
              div5a='divide by 5: quinti-Snark (Tanner Jacobi)', div5b='divide by 5: quinti-Snark (Tanner Jacobi)')
def width(t): return sum(len(FONT[c].split()[0])+1 for c in t)-1

def watch(cells, digits, DAY, speed=1, m=8):
    """Run the whole cycle. Returns each digit's shape at every second (-1 while it changes), and all cells ever alive."""
    x0, y0, x1, y1 = bbox(cells); a = np.zeros((y1-y0+1+2*m, x1-x0+1+2*m), np.uint8)
    for x, y in cells: a[y-y0+m, x-x0+m] = 1
    start = a.copy(); ever = a.copy(); look = []
    for d in digits:
        U = sorted({p for st in d for s in st for p in s}); I = np.array([y-y0+m for x, y in U]), np.array([x-x0+m for x, y in U])
        look.append((I, {tuple(int(u in s) for u in U): j for j, st in enumerate(d) for s in st}))
    seq = np.full((len(digits), DAY), -1); pops = np.zeros(DAY, int)
    for t in range(DAY):
        pops[t] = a.sum()
        for i, (I, tab) in enumerate(look): seq[i, t] = tab.get(tuple(a[I].tolist()), -1)
        for _ in range(speed): byte_run(a, 1); ever |= a
    assert (a == start).all(), f'does not repeat after {DAY*speed} generations'
    ys, xs = np.nonzero(ever)
    return seq, pops, frozenset(zip((xs+x0-m).tolist(), (ys+y0-m).tolist()))

def settle(seq, brief=12):
    """Ignore shapes seen for under 12 seconds (or as given), and count a digit that is changing as its next value."""
    out = seq.copy(); DAY = seq.shape[1]
    for i in range(len(seq)):
        q = np.concatenate([seq[i]]*2); st = 0
        for t in range(1, len(q)+1):
            if t == len(q) or q[t] != q[st]:
                if t-st < brief: q[st:t] = -1
                st = t
        q = np.concatenate([q, q]); nxt = -1
        for t in range(len(q)-1, -1, -1):
            if q[t] >= 0: nxt = q[t]
            else: q[t] = nxt
        out[i] = q[DAY:2*DAY]
    return out

def set_clock(seq, counts, weights, ampm):
    """Choose which second is 12:00:00 and which shape is which number, to be right as often as possible."""
    DAY = seq.shape[1]; T = np.arange(DAY); first = sorted(set(((np.nonzero(np.diff(np.append(seq[0], seq[0][0])))[0]+1) % 60).tolist())); best = None
    for noon in (60*m+s for m in range(DAY//60) for s in first):
        bad = np.zeros(DAY, bool); names = []
        for i, n in enumerate(counts):
            want = ((T-noon) % DAY)//weights[i] % n; C = np.zeros((n, n), int); np.add.at(C, (seq[i], want), 1); f = C.argmax(1)
            if len(set(f.tolist())) < n or (ampm and i == len(counts)-1 and f[0] != 0): break     # no boat means AM
            bad |= f[seq[i]] != want; names.append(f)
        else:
            if best is None or bad.sum() < best[0]: best = int(bad.sum()), noon, names, bad
    return best

def main():
    A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    A.add_argument('json'); A.add_argument('--out', default='clock'); A.add_argument('--mirror', action='store_true', help='flip left to right')
    A.add_argument('--start', help='start near this time, hh:mm (default: a quiet moment before 12:00)'); a = A.parse_args()
    J = json.load(open(a.json)); speed = J.get('speed', 1); counts = J['order']; weights = [60]
    for n in counts: weights.append(weights[-1]*n)
    if 3600 not in weights: A.error('the first dividers must multiply to 60, so that hours and minutes are separate')
    nm = weights.index(3600); weights_end = weights[-1]; weights = weights[:-1]; ampm = weights_end == 2*HALF
    if weights_end not in (HALF, 2*HALF): A.error('this is not a 12- or 24-hour clock')
                  # digits before nm are minutes
    digits = [[[frozenset(map(tuple, s)) for s in st] for st in d['states']] for d in J['digits']]
    cells = frozenset(map(tuple, J['cells'])); DAY = weights_end; raw, pops, ever = watch(cells, digits, DAY, speed); seq = settle(raw, 12 if speed == 1 else 3)
    wrong, noon, names, bad = set_clock(seq, counts, weights, ampm); T = np.arange(DAY)
    value = [w//60 if i < nm else w//3600 for i, w in enumerate(weights)]; title = ['AM/PM' if ampm and i == len(counts)-1 else f'{v} {"MIN" if i < nm else "HR"}' for i, v in enumerate(value)]
    print(f'reads correctly {100*(1-wrong/DAY):.0f}% of the time'); lag = []
    for i, n in enumerate(counts):
        off = ((T-noon) % weights[i])[names[i][seq[i]] != ((T-noon) % DAY)//weights[i] % n]
        l = int(max(off[off < weights[i]/2], default=-1))+1; e = int(max(weights[i]-off[off >= weights[i]/2], default=0))
        lag.append(f'{title[i]} ' + (' or '.join([f'{l} s late']*(l > 0)+[f'{e} s early']*(e > 0)) or 'on time')); print('  at worst,', lag[-1])
    sec = (T-noon) % DAY; ok = ~bad & (raw >= 0).all(0)
    if a.start:
        h, mi = map(int, a.start.split(':')); s = (h*3600+mi*60) % DAY; ok &= (sec-s) % DAY < 600
    else: ok &= (sec-(HALF-600)) % DAY < 600
    t0 = int(min(np.nonzero(ok)[0], key=lambda t: pops[t])); g0 = int(sec[t0]); hms = f'{g0//3600 % 12 or 12:02d}:{g0//60%60:02d}:{g0%60:02d}' + (' AM' if g0 < HALF else ' PM')*ampm
    now = advance(cells, t0*speed, pad=12)

    # digit shapes by value; a blinker is drawn one way only
    shapes = [[digits[i][int(np.nonzero(names[i] == j)[0][0])][0] for j in range(n)] for i, n in enumerate(counts)]
    if a.mirror:
        w = bbox(ever)[0]+bbox(ever)[2]; flip = lambda c: frozenset((w-x, y) for x, y in c)
        now, ever, shapes = flip(now), flip(ever), [[flip(s) for s in d] for d in shapes]
    marks = set()
    def text(x, y, t):
        for ch in t:
            rows = FONT[ch].split(); marks.update((x+i, y+j) for j, r in enumerate(rows) for i, b in enumerate(r) if b == '1'); x += len(rows[0])+1
    def frame(x0, y0, x1, y1, i):
        marks.update({(x, y) for x in range(x0, x1+1) for y in (y0, y1)} | {(x, y) for y in range(y0, y1+1) for x in (x0, x1)})
        n = i if i < nm else i-nm; x = x0+(x1-x0+1-(2*n-1))//2      # dots: below for minutes, above for hours
        marks.update((x+2*j, y1+2 if i < nm else y0-2) for j in range(n))
    size = []
    for i, d in enumerate(shapes):
        x0, y0, x1, y1 = bbox(frozenset().union(*d)); size.append((x0, y0, x1-x0+5, y1-y0+5)); frame(x0-2, y0-2, x1+2, y1+2, i)
    def group(i, x, y, ly):
        x0, y0, w, h = size[i]; g = 8 if title[i] == 'AM/PM' else 4 if counts[i] < 5 else 3
        for j, s in enumerate(shapes[i]):
            frame(x, y, x+w-1, y+h-1, i); marks.update((x+2+px-x0, y+2+py-y0) for px, py in s)
            t = ('AM', 'PM')[j] if title[i] == 'AM/PM' else str(j*value[i]); text(x+(w-width(t))//2, ly, t); x += w+g
        return x-g
    # the key: two-state digits share the top row, then one digit per row, largest first
    cols = []
    for ids in (range(nm, len(counts)), range(nm)):
        ids = sorted(ids, reverse=True); last = [[i] for i in ids if title[i] == 'AM/PM']; ids = [i for i in ids if title[i] != 'AM/PM']
        two = [i for i in ids if counts[i] == 2]; cols.append(([two] if two else [])+[[i] for i in ids if counts[i] != 2]+last)
    left = min(x for x, y in ever | marks); top = max(y for x, y in ever | marks)+9; x = left
    for name, rows in zip(('HR', 'MIN'), cols):
        text(x, top, name); y = top+10; far = x
        for r in range(max(map(len, cols))):
            tall = max(size[i][3] for c in cols if r < len(c) for i in c[r]); ly = y+tall+4
            if r < len(rows):
                q = x
                for i in rows[r]: q = group(i, q, y, ly)+9; far = max(far, q-9)
            y = ly+11
        x = far+14

    cell = {p: 'B' for p in ever}; cell.update({p: 'D' for p in marks}); cell.update({p: 'C' if p in marks else 'A' for p in now})
    x0, y0, x1, y1 = bbox(now); dim = f'{x1-x0+1} x {y1-y0+1}'; kind = '24-hour' if ampm else 'Twelve-hour'
    base = f'#C Period {DAY*speed}, {"one generation" if speed == 1 else f"{speed} generations"} per second. Generation 0 is {hms}.\n'
    how = (f'#C Minutes = {" + ".join(title[i] for i in range(nm))}. Hours = {" + ".join(t for t in title[nm:] if t != "AM/PM")}, where 0 means 12.\n'
           + '#C The hour box with the most dots is empty for AM and has a boat for PM.\n'*ampm +
           
           (f'#C Generation = seconds since {"midnight" if ampm else "12:00:00"}, plus {(-g0) % DAY} (mod {DAY}).\n' if speed == 1 else
              f'#C Generation = {speed} times (seconds since {"midnight" if ampm else "12:00:00"}, plus {(-g0) % DAY}) (mod {DAY*speed}).\n'))
    note = '#C Changes at worst: ' + ';\n#C '.join(', '.join(lag[k:k+3]) for k in range(0, len(lag), 3)) + '.\n'
    key = ('#C Each red box holds one digit. Find its shape in the key below, then add.\n#C Hour boxes have dots above, minute boxes dots below; more dots means a bigger value.\n'
           '#C Red marks do not affect the pattern. Blue is every cell that is ever alive.\n')
    credit = GUN[J.get('gun', 60)] + ''.join(f'#C {c[0].upper()+c[1:]}.\n' for c in sorted({CREDIT[p] for p in J['parts']}))
    open(f'{a.out}-p{DAY*speed}.rle', 'w').write(write_rle(now, f'#N {kind} clock, {dim}\n'+base+how+credit.rstrip()))
    open(a.out+'-labeled.rle', 'w').write(write_rle(cell, f'#N {kind} clock, {dim}, labeled\n'+base+key+how+note+credit.rstrip(), 'LifeHistory'))
    print('starts at', hms)
    try: from PIL import Image
    except ImportError: return
    x0, y0, x1, y1 = bbox(cell); im = Image.new('RGB', (x1-x0+7, y1-y0+7), (48, 48, 48)); col = dict(A=(0, 255, 0), B=(0, 0, 160), C=(216, 255, 216), D=(255, 0, 0))
    for (x, y), c in cell.items(): im.putpixel((x-x0+3, y-y0+3), col[c])
    im.resize((im.width*6, im.height*6), 0).save(a.out+'-labeled.png')

if __name__ == '__main__': main()
