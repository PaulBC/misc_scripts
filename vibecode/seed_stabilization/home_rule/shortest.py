"""Boils banned_10.txt down to the shortest windows that say the same thing.  Needs numpy.

  python shortest.py > banned_shortest.txt

First bans every window that can't occur in a covered seed anyway, because all ways of reaching it from blank columns, or of getting back to them, are banned.
Then a shorter window counts as banned if every window one column longer that contains it on the left, or on the right, is banned."""
import os, sys
import numpy as np
SEE = 10; ALL = 4 ** SEE
text = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'banned_10.txt')).read().strip()
banned = (np.array([int(c, 16) for c in text])[:, None] >> np.arange(4) & 1).reshape(-1).astype(bool)
def reach(step):
    seen = np.zeros(ALL, bool); seen[0] = True; new = np.array([0])
    while len(new): new = np.unique(np.concatenate([step(new, d) for d in range(4)])); new = new[~banned[new] & ~seen[new]]; seen[new] = True
    return seen
usable = reach(lambda w, d: (w << 2 | d) & (ALL - 1)) & reach(lambda w, d: w >> 2 | d << 2 * (SEE - 1))
out = {SEE: ~usable}
for n in range(SEE - 1, 0, -1): b = out[n + 1]; out[n] = b.reshape(-1, 4).all(1) | b.reshape(4, -1).all(0)
total = 0
for n in range(1, SEE + 1):
    w = np.arange(4 ** n); new = out[n] & ~(out[n - 1][w >> 2] | out[n - 1][w & 4 ** (n - 1) - 1]) if n > 1 else out[n]; found = np.flatnonzero(new); total += len(found)
    print(n, 'columns:', len(found), file=sys.stderr)
    for x in found: print(''.join(str(x >> 2 * (n - 1 - i) & 3) for i in range(n)))
print('usable windows of', SEE, 'columns:', usable.sum(), ' shortest banned windows:', total, file=sys.stderr)
