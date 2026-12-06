# All stabilizations of a periodic zigzag (one period, wrap-around), to see the "repeating solutions".
import itertools, sys
from zig import colcheck
cols = list(itertools.product((0, 1), repeat=2))
def periodic_solutions(w):
    n = len(w); out = []
    def ok3(j, a, b, c):
        ww = {0: w[(j-1) % n], 1: w[j % n], 2: w[(j+1) % n]}
        return colcheck(ww, {0: a[0], 1: b[0], 2: c[0]}, {0: a[1], 1: b[1], 2: c[1]}, 1)
    def rec(seq):
        if len(seq) == n:
            if ok3(n - 1, seq[-2], seq[-1], seq[0]) and ok3(0, seq[-1], seq[0], seq[1]): out.append(seq)
            return
        for r in cols:
            if len(seq) >= 2 and not ok3(len(seq) - 1, seq[-2], seq[-1], r): continue
            rec(seq + [r])
    rec([])
    return out
for w in sys.argv[1:]:
    sols = periodic_solutions(w)
    print(f"{w} (periodic): {len(sols)} stabilizations")
    top = ''.join('o' if x == 'T' else '.' for x in w); bot = ''.join('o' if x == 'B' else '.' for x in w)
    for s in sols[:6]:
        print("  " + top + top + "\n  " + bot + bot)
        c = ''.join('o' if x[0] else '.' for x in s); d = ''.join('o' if x[1] else '.' for x in s)
        print("  " + c + c + "\n  " + d + d + "\n")
