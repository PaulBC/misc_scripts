"""Tries to break proof.py in three ways.  Standard library only, about a minute.

1. With the S-Y rule altered, the proof must fail.
2. Brute force: every seed that repeats after at most 9 columns, followed down as long as each row is directly forced.
3. The example that directly forces 4 rows without being S-Y, which shows that 5 rows is the best possible number.
"""
import contextlib, io, itertools
import proof
from proof import S, Y, solutions_differ, stable

def verdict(**changed):
    old = {k: getattr(proof, k) for k in changed}
    for k, v in changed.items(): setattr(proof, k, v)
    out = io.StringIO()
    with contextlib.redirect_stdout(out): proof.main()
    for k, v in old.items(): setattr(proof, k, v)
    return out.getvalue().strip().split('\n')[-1]

def forced_row(a, b):
    """The only row that keeps b stable under a, or None.  Rows repeat for ever; replacements with a different period count too."""
    n = len(a); three = lambda row, j: (row[j - 1], row[j], row[(j + 1) % n])
    if solutions_differ([a, b]): return None
    fits = [c for c in itertools.product((0, 1), repeat=n) if all(stable(three(a, j), three(b, j), three(c, j)) for j in range(n))]
    return list(fits[0]) if len(fits) == 1 else None

def follow(seed, most=12):
    """The rows below a repeating seed (digits 0-3), as long as each is directly forced."""
    a, b = [int(d) & 1 for d in seed], [int(d) >> 1 for d in seed]; rows = []
    while len(rows) < most:
        c = forced_row(a, b)
        if c is None: break
        a, b = b, c; rows.append(c)
    return rows

if __name__ == '__main__':
    print('as it is:              ', verdict())
    print('Y1 and Y2 swapped:     ', verdict(Y=[Y[0], Y[2], Y[1]]))
    print('S blocks in other order:', verdict(S=[S[0], S[2], S[1]]))
    print('\nEvery seed repeating after at most 9 columns, one of each rotation:'); count = {}
    for n in range(1, 10):
        for w in itertools.product('0123', repeat=n):
            if any(w[i:] + w[:i] < w for i in range(1, n)) or any(n % p == 0 and w == w[:p] * (n // p) for p in range(1, n)): continue
            count.setdefault(len(follow(w)), []).append(''.join(w))
    for k, seeds in sorted(count.items()): print(f'   {k if k < 12 else "12 or more"} rows directly forced: {len(seeds):,} seeds' + (f'   {" ".join(seeds)}' if len(seeds) < 5 else ''))
    seed = '01122013201122123'; print('\nDirectly forces 4 rows, but is not S-Y:', seed)
    show = lambda row: '   ' + ''.join('.o'[x] for x in row) * 2
    for r in (0, 1): print(show([int(d) >> r & 1 for d in seed]), '  given')
    for i, row in enumerate(follow(seed), 1): print(show(row), '  forced', i)
