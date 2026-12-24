"""Stabilize a two-row seed below in a fixed number of rows, using as few live cells as possible.

    python stabilize.py "oo..o.oo" "oo.o...."            picture
    python stabilize.py "oo..o.oo" "oo.o...." --rle      LifeHistory RLE

The seed is empty outside the given columns.  The top row is not checked, since nothing is known above it,
so the result is a still life from the second row down, not a complete one.
Also lists any of the 336 windows the seed contains.  With none, 6 rows always suffice.
"""
import argparse, functools, os, re, sys

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('top'); p.add_argument('bottom')
    p.add_argument('--rows', type=int, default=6, help='rows allowed below the seed (default 6)')
    p.add_argument('--pad', type=int, default=24, help='empty columns allowed on each side (default 24)')
    p.add_argument('--rle', action='store_true')
    a = p.parse_args()
    if len(a.top) != len(a.bottom) or not a.top or set(a.top + a.bottom) - set('.o'):
        sys.exit('give two rows of the same length, using . and o')
    R = a.rows
    word = [(x == 'o') + 2 * (y == 'o') for x, y in zip(a.top, a.bottom)]

    windows = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'windows_336.txt')).read().split()
    text = '0' * 8 + ''.join(map(str, word)) + '0' * 8
    found = [(i - 8, w) for i in range(len(text)) for w in windows if text.startswith(w, i)]
    if found:
        print('# contains', len(found), 'of the listed windows, starting at columns (first seed column = 1)', *sorted({i + 1 for i, _ in found}), file=sys.stderr)
    else:
        print('# contains none of the listed windows', file=sys.stderr)

    # A column is an int: bit 0 = top row, bit 1 = bottom row, bit 1+i = row i below.
    @functools.lru_cache(maxsize=None)
    def following(l, m, d):
        out = []
        def grow(r, y):                      # cells 0..y of the right column are set; check the middle cell in row y-1
            if y >= 2:
                k = y - 1
                n = sum((l >> k + j & 1) + (r >> k + j & 1) for j in (-1, 0, 1)) + (m >> k - 1 & 1) + (m >> k + 1 & 1)
                if (n not in (2, 3)) if m >> k & 1 else n == 3:
                    return
            if y == R + 3:
                out.append(r)
            else:
                grow(r, y + 1)
                if y + 1 <= R + 1:
                    grow(r | 1 << y + 1, y + 1)
        grow(d, 1)
        return out

    seq = [0] * a.pad + word + [0] * a.pad
    best, trace = {(0, 0): 0}, []
    for d in seq + [0, 0]:
        new, back = {}, {}
        for (l, m), c in best.items():
            for r in following(l, m, d):
                v = c + bin(r >> 2).count('1')
                if v < new.get((m, r), 1 << 30):
                    new[m, r] = v; back[m, r] = l
        best = new; trace.append(back)
        if not best:
            sys.exit(f'not possible in {R} rows')
    if (0, 0) not in best:
        sys.exit(f'not possible in {R} rows' + (' with this padding' if a.pad < 24 else ''))
    s, cols = (0, 0), []
    for back in reversed(trace):
        cols.append(s[1]); s = (back[s], s[0])
    cols = cols[::-1][:len(seq)]
    lo, hi = a.pad, a.pad + len(word)
    while lo and any(cols[:lo]): lo -= 1
    while hi < len(cols) and any(cols[hi:]): hi += 1
    height = max(max(c.bit_length() for c in cols), 2)
    if not a.rle:
        for y in range(height):
            print(''.join('o' if c >> y & 1 else '.' for c in cols[lo:hi]))
        return
    seed = range(a.pad, a.pad + len(word))
    rows = [''.join(('C' if c >> y & 1 else 'D') if y < 2 and x in seed else 'A' if c >> y & 1 else '.'
                    for x, c in enumerate(cols) if lo <= x < hi).rstrip('.') for y in range(height)]
    body = '$'.join(re.sub(r'(.)\1+', lambda m: str(len(m[0])) + m[1], r) for r in rows)
    body = re.sub(r'\$\$+', lambda m: f'{len(m[0])}$', body)
    print(f'#C Seed (marked rows) and a filling below it.\n#C Row 1 is not checked: nothing is given above it.\nx = {hi - lo}, y = {height}, rule = LifeHistory')
    print('\n'.join(re.findall(r'(?:\d*[A-Z.$]){1,30}', body)) + '!')

main()
