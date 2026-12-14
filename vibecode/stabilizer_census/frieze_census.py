#!/usr/bin/env python3
"""
frieze_census.py - find two-row strips that are not part of any still life repeating every K rows.

A frieze of period K is a still life on a cylinder of circumference K: rows wrap around, every cell
is checked, nothing is assumed outside. A two-row strip "fits" if it is two adjacent rows of such a
frieze, extendable forever to the left and right. With K = 8 the six other rows have to support the
strip from below and from above at once; almost every strip that is part of some still life fits.

The census draws long strips uniformly from the windows with no immediate contradiction above or
below (window_dfa.txt), scans each one for minimal pieces that do not fit, and writes every such piece
to a hits file (JSON lines). With --depth D it also finds, for each piece, how many rows it needs below
and how many above (the depth census test of stab_census.py, and the same test with the rows swapped).
The two sides are independent, so a piece with both finite is part of a finite still life: those are
the interesting hits, strips that are genuinely part of still lifes but fit no frieze of period K.

The frieze test is exact: the cylinder's column graph (pairs of K-bit columns, pruned to paths that go
on forever both ways) is built once and cached; scanning keeps, for each possible column, the set of
columns that can precede it.

Needs numpy and numba (CPython), like friezes.py; the --depth option also needs census.py and
stabdfa.py from stabilizer_census. Keep K at 10 or less (the table grows as 8^K).

examples
  python frieze_census.py --minutes 10
  python frieze_census.py --hours 2 --strip-length 4000 --depth 7 --out fr8_hits.jsonl
  python frieze_census.py --k 9 --minutes 30
"""
import argparse, json, os, random, sys, time
import numpy as np
from numba import njit

HERE = os.path.dirname(os.path.abspath(__file__))


# ---------------------------------------------------------------- the cylinder rule
@njit(cache=True, inline="always")
def column_ok(a, b, c, k):
    """middle column b of the k x 3 window (a, b, c) on a cylinder obeys the still-life rule"""
    full = (np.uint64(1) << np.uint64(k)) - np.uint64(1)
    one = np.uint64(1); top = np.uint64(k - 1)
    up_a = ((a << one) | (a >> top)) & full; dn_a = ((a >> one) | (a << top)) & full
    up_b = ((b << one) | (b >> top)) & full; dn_b = ((b >> one) | (b << top)) & full
    up_c = ((c << one) | (c >> top)) & full; dn_c = ((c >> one) | (c << top)) & full
    s0 = np.uint64(0); s1 = np.uint64(0); s2 = np.uint64(0); s3 = np.uint64(0)
    for x in (up_a, a, dn_a, up_c, c, dn_c, up_b, dn_b):          # bit-sliced neighbour count
        c0 = s0 & x; s0 ^= x
        c1 = s1 & c0; s1 ^= c0
        c2 = s2 & c1; s2 ^= c1
        s3 |= c2
    high = s2 | s3
    eq2 = ~s0 & s1 & ~high
    eq3 = s0 & s1 & ~high
    nxt = eq3 | (b & eq2)
    return ((nxt ^ b) & full) == 0


@njit(cache=True)
def prune(k):
    """alive[a, b]: the column pair lies on a path continuing forever both ways"""
    n = 1 << k
    outdeg = np.zeros((n, n), np.int32); indeg = np.zeros((n, n), np.int32)
    for a in range(n):
        for b in range(n):
            for c in range(n):
                if column_ok(np.uint64(a), np.uint64(b), np.uint64(c), k):
                    outdeg[a, b] += 1; indeg[b, c] += 1
    alive = np.ones((n, n), np.bool_)
    stack = np.empty((n * n, 2), np.int64); top = 0
    for a in range(n):
        for b in range(n):
            if outdeg[a, b] == 0 or indeg[a, b] == 0:
                alive[a, b] = False; stack[top, 0] = a; stack[top, 1] = b; top += 1
    while top > 0:
        top -= 1
        a = stack[top, 0]; b = stack[top, 1]
        for c in range(n):                       # (a, b) gone: (b, c) loses a predecessor
            if alive[b, c] and column_ok(np.uint64(a), np.uint64(b), np.uint64(c), k):
                indeg[b, c] -= 1
                if indeg[b, c] == 0:
                    alive[b, c] = False; stack[top, 0] = b; stack[top, 1] = c; top += 1
        for x in range(n):                       # and (x, a) loses a successor
            if alive[x, a] and column_ok(np.uint64(x), np.uint64(a), np.uint64(b), k):
                outdeg[x, a] -= 1
                if outdeg[x, a] == 0:
                    alive[x, a] = False; stack[top, 0] = x; stack[top, 1] = a; top += 1
    return alive


@njit(cache=True)
def predecessor_masks(k, alive):
    """P[b, c, :] = bitmask of the columns a with (a, b), (b, c) alive and the window (a, b, c) valid"""
    n = 1 << k; words = max(1, n // 64)
    P = np.zeros((n, n, words), np.uint64)
    for b in range(n):
        for c in range(n):
            if not alive[b, c]:
                continue
            for a in range(n):
                if alive[a, b] and column_ok(np.uint64(a), np.uint64(b), np.uint64(c), k):
                    P[b, c, a >> 6] |= np.uint64(1) << np.uint64(a & 63)
    return P


def build(k, cache):
    if cache and os.path.exists(cache):
        d = np.load(cache)
        if int(d['k']) == k:
            return d['alive'], d['P']
    t = time.time()
    alive = prune(k); P = predecessor_masks(k, alive)
    print(f'built the period-{k} cylinder graph: {int(alive.sum())} live column pairs ({time.time()-t:.0f}s)', flush=True)
    if cache:
        np.savez_compressed(cache, k=k, alive=alive, P=P)
    return alive, P


# ---------------------------------------------------------------- scanning
# A state is A[b, :]: for each possible current column b, the bitmask of columns a that can precede it
# on a valid path through the strip so far. Strip letter x = (bit 0: top row, bit 1: bottom row) fixes
# the two low bits of each column.

@njit(cache=True)
def run(w, start, step, stop, k, alive, P):
    """read w[start], w[start + step], ... (step = +1 or -1); return the index of the first letter at
    which no path is left, or stop if none"""
    n = 1 << k; words = P.shape[2]; low = 3
    A = np.zeros((n, words), np.uint64)
    x0 = w[start]; x1 = w[start + step]
    for a in range(n):
        if (a & low) != x0: continue
        for b in range(n):
            if (b & low) == x1 and alive[a, b]:
                A[b, a >> 6] |= np.uint64(1) << np.uint64(a & 63)
    i = start + 2 * step; prev = x1
    B = np.zeros((n, words), np.uint64)
    while i != stop:
        x = w[i]
        B[:, :] = 0
        any_left = False
        for b in range(n):
            if (b & low) != prev: continue
            nonzero = False
            for q in range(words):
                if A[b, q] != 0: nonzero = True; break
            if not nonzero: continue
            for c in range(n):
                if (c & low) != x or not alive[b, c]: continue
                for q in range(words):
                    if A[b, q] & P[b, c, q]:
                        B[c, b >> 6] |= np.uint64(1) << np.uint64(b & 63)
                        any_left = True
                        break
        if not any_left:
            return i
        A, B = B, A
        prev = x; i += step
    return stop


def minimal_pieces(w, k, alive, P):
    """minimal pieces of the strip w (as (lo, hi), inclusive) that fit no frieze"""
    arr = np.array(w, np.int64); L = len(w); out = []; s = 0
    while s < L - 1:
        j = run(arr, s, 1, L, k, alive, P)
        if j == L: break
        i = run(arr, j, -1, -1, k, alive, P)       # mirror symmetry: the same graph works leftward
        if i == -1: i = 0                          # cannot happen: w[s..j] already fails
        out.append((i, j)); s = i + 1
    return out


# ---------------------------------------------------------------- sampling (as in stab_census.py)
def load_table(path):
    T = {}; dead = None
    for line in open(path):
        if line.startswith('#') or not line.strip(): continue
        s, *nx = map(int, line.split()); T[s] = nx
    for s, nx in T.items():
        if all(t == s for t in nx) and s != 0: dead = s
    return T, dead

def strip_sampler(T, dead, L):
    """uniform strips of length L from the language of the table (counts by dynamic programming)"""
    states = sorted(T)
    cnt = [{s: (0 if s == dead else 1) for s in states}]
    for _ in range(L):
        prev = cnt[-1]
        cnt.append({s: (0 if s == dead else sum(prev[T[s][x]] for x in range(4))) for s in states})
    def draw(rng):
        s = 0; w = []
        for left in range(L, 0, -1):
            r = rng.randrange(cnt[left][s])
            for x in range(4):
                c = cnt[left - 1][T[s][x]]
                if r < c: w.append(x); s = T[s][x]; break
                r -= c
        return w
    return draw


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[1], formatter_class=argparse.RawDescriptionHelpFormatter,
                                 epilog=__doc__.split('examples')[1] if 'examples' in __doc__ else None)
    ap.add_argument('--k', type=int, default=8, help='frieze period (rows around the cylinder), default 8')
    ap.add_argument('--minutes', type=float, default=0); ap.add_argument('--hours', type=float, default=0)
    ap.add_argument('--strip-length', type=int, default=2000, help='columns per sampled strip (default 2000)')
    ap.add_argument('--table', default=os.path.join(HERE, 'window_dfa.txt'), help='window filter table (default window_dfa.txt)')
    ap.add_argument('--seed', type=int, default=None, help='random seed (default: a fresh one)')
    ap.add_argument('--depth', type=int, default=0, help='also find the rows each piece needs below and above, up to this many (0 = skip)')
    ap.add_argument('--context', type=int, default=20, help='columns of the strip saved on each side of a piece (default 20)')
    ap.add_argument('--out', default=None, help='hits file, appended to (default frieze<K>_hits.jsonl)')
    ap.add_argument('--cache', default=None, help='graph cache file (default frieze_graph_k<K>.npz)')
    ap.add_argument('--progress', type=float, default=60, help='seconds between progress lines (0 = none)')
    a = ap.parse_args()
    seconds = a.minutes * 60 + a.hours * 3600 or 60
    seed = a.seed if a.seed is not None else random.randrange(10**9)
    out = a.out or f'frieze{a.k}_hits.jsonl'
    cache = a.cache or os.path.join(HERE, f'frieze_graph_k{a.k}.npz')
    alive, P = build(a.k, cache)
    T, dead = load_table(a.table); draw = strip_sampler(T, dead, a.strip_length)
    depth_of = None
    if a.depth:
        sys.path.insert(0, HERE)
        from census import make_check, exists
        tests = {D: (make_check(D, 'stab'), make_check(D, 'cons')) for D in range(1, a.depth + 1)}
        def depth_of(piece):
            for D in range(1, a.depth + 1):
                (sc, scand), (cc, ccand) = tests[D]
                if exists(piece, sc, scand): return D
                if not exists(piece, cc, ccand): return 'impossible'
            return f'>{a.depth}'
    rng = random.Random(seed)
    print(f'frieze census: period {a.k}, strips of {a.strip_length} columns from {os.path.basename(a.table)}, '
          f'seed {seed}, {seconds/60:.0f} min; hits to {out}', flush=True)
    t0 = time.time(); last = t0; cols = 0; strips = 0; hits = 0; tally = {}
    with open(out, 'a') as f:
        while time.time() - t0 < seconds:
            w = draw(rng); strips += 1; cols += len(w)
            for lo, hi in minimal_pieces(w, a.k, alive, P):
                piece = w[lo:hi + 1]; hits += 1
                rec = {'k': a.k, 'piece': piece, 'seed': seed, 'draw': strips - 1, 'lo': lo, 'hi': hi,
                       'window': w[max(0, lo - a.context): hi + 1 + a.context]}
                if depth_of:
                    below = depth_of(piece); above = depth_of([((x & 1) << 1) | (x >> 1) for x in piece])
                    rec['below'] = below; rec['above'] = above
                    both = isinstance(below, int) and isinstance(above, int)
                    rec['still_life'] = both
                    # fields make_sheet.py reads: pieces of finite still lifes as 'stab' with their depth below
                    rec['kind'] = 'stab' if both else ('fail' if 'impossible' in (below, above) else 'more')
                    rec['depth'] = below if both else None
                    key = f'{below}/{above}' if both else 'not closeable on one side'
                    tally[key] = tally.get(key, 0) + 1
                f.write(json.dumps(rec) + '\n'); f.flush()
            if a.progress and time.time() - last > a.progress:
                last = time.time()
                print(f'  {cols/1e6:.2f}M columns, {hits} pieces, {cols/(last-t0):.0f} columns/s', flush=True)
    dt = time.time() - t0
    summary = (f'period {a.k}, seed {seed}: {cols} columns in {strips} strips, {dt:.0f}s; {hits} pieces that fit no '
               f'frieze ({hits / cols * 1e6:.2f} per million columns)')
    if tally:
        closed = sum(n for key, n in tally.items() if '/' in key)
        summary += (f'; {closed} of them part of a finite still life (rows below/above: '
                    + ', '.join(f'{key}: {n}' for key, n in sorted(tally.items()) if '/' in key) + ')')
    print(summary)
    with open(os.path.join(HERE, 'frieze_census_log.txt'), 'a') as g:
        g.write(time.strftime('%Y-%m-%d %H:%M ') + summary + '\n')

if __name__ == '__main__':
    main()
