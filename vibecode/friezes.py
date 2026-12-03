#!/usr/bin/env python3
"""
friezes.py - generate k x n still lifes from the frieze (strip) graph.

A frieze graph of height k has a node for every pair of adjacent columns
(each column a k-bit word) and an edge for every locally consistent k x 3
window. With closed boundaries (the default) the rows just above and below
the strip are dead, so every path is a still life confined to k rows.

Generated patterns have:
  * a bounding box of exactly k rows by n columns (first and last columns
    live, top and bottom rows live),
  * empty cells all around,
  * at most two consecutive empty columns inside (an empty column can still
    be part of one still life).

Generation never backtracks. For each node the tool stores which exact
numbers of remaining columns can still be finished, up to the first width t0
at which every node can finish (t0 = 7 for k = 10). Beyond t0 every node can
finish at every width, so there is no limit on n. (Choices are random
among feasible ones, not uniform over all still lifes.) Patterns that miss the
top or bottom row are discarded and redrawn.

The graph, minimum distances to the empty state and the finish table are
saved to a cache file (.npz, numpy's compressed archive) and reused.

Boundaries:
  closed       dead rows above and below: true still lifes (default)
  bottom-open  dead row above only; the bottom row is only checked for
               overcrowding, so results are partially stabilised
  open         top and bottom rows only checked for overcrowding
  periodic     the top and bottom rows are neighbours (a cylinder of
               circumference k): every row is checked, nothing is assumed
               outside. Output RLE uses a bounded grid, rule B3/S23:T<w>,<k>,
               and stamps are laid out in a single band.

Examples:
  python friezes.py                       # one 10 x 20 still life
  python friezes.py --n 30 --count 24     # a sheet of 24 stamps
  python friezes.py --k 8 --n 12 --count 10 --separate --out stamps.rle
"""
import argparse
import re
import os
import sys
import time
import numpy as np
from numba import njit

MODES = {"open": 0, "bottom-open": 1, "closed": 2, "periodic": 3}


# ---------------------------------------------------------------- local rule
@njit(cache=True, inline="always")
def column_ok(a, b, c, k, mode):
    """Is the middle column b of the k x 3 window (a, b, c) consistent?"""
    full = (np.uint64(1) << np.uint64(k)) - np.uint64(1)
    one = np.uint64(1)
    if mode == 3:                            # periodic: rows wrap around
        top = np.uint64(k - 1)
        up_a = ((a << one) | (a >> top)) & full
        dn_a = ((a >> one) | (a << top)) & full
        up_b = ((b << one) | (b >> top)) & full
        dn_b = ((b >> one) | (b << top)) & full
        up_c = ((c << one) | (c >> top)) & full
        dn_c = ((c >> one) | (c << top)) & full
    else:
        up_a = (a << one) & full; dn_a = a >> one
        up_b = (b << one) & full; dn_b = b >> one
        up_c = (c << one) & full; dn_c = c >> one
    inputs = (up_a, a, dn_a, up_c, c, dn_c, up_b, dn_b)
    s0 = np.uint64(0); s1 = np.uint64(0); s2 = np.uint64(0); s3 = np.uint64(0)
    for x in inputs:                         # bit-sliced neighbour count
        c0 = s0 & x; s0 ^= x
        c1 = s1 & c0; s1 ^= c0
        c2 = s2 & c1; s2 ^= c1
        s3 |= c2
    high = s2 | s3
    eq2 = ~s0 & s1 & ~high
    eq3 = s0 & s1 & ~high
    nxt = eq3 | (b & eq2)
    if mode == 3:
        return ((nxt ^ b) & full) == 0
    topbit = one
    botbit = one << np.uint64(k - 1)
    closed = np.uint64(0)
    if mode == 1 or mode == 2:
        closed |= topbit
    if mode == 2:
        closed |= botbit
    boundary = (topbit | botbit) & ~closed
    interior = full & ~boundary
    if ((nxt ^ b) & interior) != 0:
        return False
    if (b & high & boundary) != 0:
        return False
    if (a & b & c & closed) != 0:            # birth just outside the strip
        return False
    return True


# ------------------------------------------------------------ graph building
@njit(cache=True)
def prune(k, mode):
    """Nodes (a, b) that lie on paths continuing forever both ways."""
    n = 1 << k
    N = n * n
    outdeg = np.zeros(N, np.int32)
    indeg = np.zeros(N, np.int32)
    for a in range(n):
        for b in range(n):
            for c in range(n):
                if column_ok(np.uint64(a), np.uint64(b), np.uint64(c), k, mode):
                    outdeg[a * n + b] += 1
                    indeg[b * n + c] += 1
    alive = np.ones(N, np.bool_)
    stack = np.empty(N, np.int64)
    top = 0
    for v in range(N):
        if outdeg[v] == 0 or indeg[v] == 0:
            alive[v] = False
            stack[top] = v
            top += 1
    while top > 0:
        top -= 1
        v = stack[top]
        a = v // n
        b = v % n
        for c in range(n):
            w = b * n + c
            if alive[w] and column_ok(np.uint64(a), np.uint64(b), np.uint64(c), k, mode):
                indeg[w] -= 1
                if indeg[w] == 0:
                    alive[w] = False
                    stack[top] = w
                    top += 1
        for x in range(n):
            w = x * n + a
            if alive[w] and column_ok(np.uint64(x), np.uint64(a), np.uint64(b), k, mode):
                outdeg[w] -= 1
                if outdeg[w] == 0:
                    alive[w] = False
                    stack[top] = w
                    top += 1
    return alive


@njit(cache=True)
def edges_of(k, mode, alive):
    """All surviving windows as (a, b, c) rows."""
    n = 1 << k
    cnt = 0
    for a in range(n):
        for b in range(n):
            if not alive[a * n + b]:
                continue
            for c in range(n):
                if alive[b * n + c] and column_ok(np.uint64(a), np.uint64(b), np.uint64(c), k, mode):
                    cnt += 1
    E = np.empty((cnt, 3), np.uint16)
    i = 0
    for a in range(n):
        for b in range(n):
            if not alive[a * n + b]:
                continue
            for c in range(n):
                if alive[b * n + c] and column_ok(np.uint64(a), np.uint64(b), np.uint64(c), k, mode):
                    E[i, 0] = a; E[i, 1] = b; E[i, 2] = c
                    i += 1
    return E


@njit(cache=True)
def finish_masks(src, dst, last, goodend, nnodes):
    """Bit t of M[v] is set when, from node v, exactly t more columns can be
    chosen and the pattern then closed (last column live, empty after).
    Edges from an all-empty node to an all-empty node are excluded (three
    empty columns in a row). Layers are computed until a width t0 at which
    every node can finish; from then on every node can finish at every
    larger width too (take any allowed step, which lands on a node that can
    finish one column sooner). Returns (M, t0), or t0 = -1 if no such width
    appears within 63 columns."""
    M = np.zeros(nnodes, np.uint64)
    cur = np.zeros(nnodes, np.bool_)
    for v in range(nnodes):
        cur[v] = goodend[v]
        if cur[v]:
            M[v] |= np.uint64(1)
    t = 0
    while True:
        allset = True
        for v in range(nnodes):
            if not cur[v]:
                allset = False
                break
        if allset:
            return M, t
        if t == 63:
            return M, -1
        t += 1
        nxt = np.zeros(nnodes, np.bool_)
        for e in range(src.shape[0]):
            if cur[dst[e]] and not (last[src[e]] and last[dst[e]]):
                nxt[src[e]] = True
        bit = np.uint64(1) << np.uint64(t)
        for v in range(nnodes):
            if nxt[v]:
                M[v] |= bit
        cur = nxt


def build(k, mode, log):
    t0 = time.time()
    log(f"building height-{k} graph ({[m for m in MODES if MODES[m] == mode][0]} "
        f"boundaries); this takes a while for k >= 11 ...")
    alive = prune(k, mode)
    E = edges_of(k, mode, alive)
    log(f"  {int(alive.sum())} nodes, {len(E)} windows ({time.time() - t0:.0f}s)")
    return E


def derive(k, E):
    """Node table, CSR adjacency, distances and finish masks from windows."""
    n = 1 << k
    srckey = E[:, 0].astype(np.int64) * n + E[:, 1]
    dstkey = E[:, 1].astype(np.int64) * n + E[:, 2]
    nodes = np.unique(np.concatenate([srckey, dstkey]))
    src = np.searchsorted(nodes, srckey)
    dst = np.searchsorted(nodes, dstkey)
    order = np.argsort(src, kind="stable")
    src, dst = src[order], dst[order]
    E = E[order]
    deg = np.zeros(len(nodes) + 1, np.int64)
    np.add.at(deg, src + 1, 1)
    deg = np.cumsum(deg)
    a = nodes // n
    b = nodes % n
    empty_pair = (a == 0) & (b == 0)                 # two empty columns
    zero = int(np.searchsorted(nodes, 0))
    # a node (x, c) can end the pattern if c != 0 and (x,c)->(c,0)->(0,0) exist
    closes = np.zeros(len(nodes), np.bool_)          # node -> (0,0) is an edge
    closes[src[dst == zero]] = True
    cs = b[src]                                      # last column of the source
    mask = (cs != 0) & (nodes[dst] == cs * n) & closes[dst]
    goodend = np.zeros(len(nodes), np.bool_)
    goodend[src[mask]] = True
    M, t0 = finish_masks(src, dst, empty_pair, goodend, len(nodes))
    if t0 < 0:
        raise RuntimeError("no width at which every state can finish "
                           "within 63 columns; widen the mask")
    # minimum columns to close off (distance to the empty state)
    dist = np.full(len(nodes), -1, np.int64)
    for t in range(t0, -1, -1):
        has = ((M >> np.uint64(t)) & np.uint64(1)).astype(bool)
        dist[has] = t
    return dict(nodes=nodes, src=src, dst=dst, deg=deg, E=E, M=M, t0=t0,
                dist=dist, zero=zero)


def load_or_build(k, mode, cache, rebuild, log):
    if cache and os.path.exists(cache) and not rebuild:
        z = np.load(cache)
        if int(z["k"]) == k and int(z["mode"]) == mode:
            E = z["windows"]
            log(f"loaded {len(E)} windows from {cache}")
            if "t0" in z.files:
                return dict(nodes=z["nodes"], src=z["src"], dst=z["dst"],
                            deg=z["deg"], E=E, M=z["M"], t0=int(z["t0"]),
                            dist=z["dist"], zero=int(z["zero"]))
            log("  cache has windows only (older format or interrupted run): "
                "preparing generation tables and resaving")
            g = derive(k, E)
            save(cache, k, mode, g)
            return g
        log(f"{cache} is for a different k or boundary; rebuilding")
    E = build(k, mode, log)
    if cache:                      # keep the expensive part even if later steps fail
        np.savez(cache, k=k, mode=mode, windows=E)
        log(f"windows saved to {cache}; preparing generation tables ...")
    t0 = time.time()
    g = derive(k, E)
    log(f"  tables ready ({time.time() - t0:.0f}s), t0 = {g['t0']}")
    if cache:
        save(cache, k, mode, g)
        log(f"saved to {cache}")
    return g


def save(cache, k, mode, g):
    np.savez_compressed(cache, k=k, mode=mode, windows=g["E"], nodes=g["nodes"],
                        src=g["src"], dst=g["dst"], deg=g["deg"], M=g["M"],
                        t0=g["t0"], dist=g["dist"], zero=g["zero"])


# ---------------------------------------------------------------- generation
def can_finish(g, v, t):
    return t >= g["t0"] or bool((int(g["M"][v]) >> t) & 1)


def generate_one(g, k, n, rng):
    nodes, dst, deg, zero = g["nodes"], g["dst"], g["deg"], g["zero"]
    N = 1 << k
    v = zero
    cols = []
    for i in range(1, n + 1):
        remaining = n - i
        succ = dst[deg[v]:deg[v + 1]]
        ok = []
        for w in succ:
            c = int(nodes[w] % N)
            if i == 1 and c == 0:
                continue                      # first column must be live
            if nodes[v] == 0 and nodes[w] == 0:
                continue                      # no three empty columns
            if can_finish(g, w, remaining):
                ok.append(w)
        if not ok:
            return None                       # cannot happen if n is feasible
        v = ok[rng.integers(len(ok))]
        cols.append(int(nodes[v] % N))
    return cols


def to_rows(cols, k):
    return ["".join("o" if (c >> r) & 1 else "." for c in cols) for r in range(k)]


def rle(rows, name=None, torus_height=None):
    def enc(row):
        row = row.rstrip(".")
        out, i = [], 0
        while i < len(row):
            j = i
            while j < len(row) and row[j] == row[i]:
                j += 1
            m = j - i
            out.append((str(m) if m > 1 else "") + ("o" if row[i] == "o" else "b"))
            i = j
        return "".join(out)
    enc_rows = [enc(r) for r in rows]
    while enc_rows and enc_rows[-1] == "":
        enc_rows.pop()
    body, i = [], 0
    while i < len(enc_rows):
        body += re.findall(r"\d*[bo]", enc_rows[i])
        j = i + 1
        while j < len(enc_rows) and enc_rows[j] == "":
            j += 1
        if j < len(enc_rows):
            m = j - i
            body.append((str(m) if m > 1 else "") + "$")
        i = j
    items = body + ["!"]
    lines, cur = [], ""
    for it in items:                  # never split a run count from its tag
        if len(cur) + len(it) > 70:
            lines.append(cur)
            cur = ""
        cur += it
    lines.append(cur)
    width = max(len(r) for r in rows)
    head = f"x = {width}, y = {len(rows)}, rule = B3/S23"
    if torus_height:                  # at least two empty columns before wrapping
        head = (f"x = {width + 2}, y = {len(rows)}, "
                f"rule = B3/S23:T{width + 2},{torus_height}")
    pre = [f"#N {name}"] if name else []
    return "\n".join(pre + [head] + lines)


def sheet(patterns, k, n, per_row, gap, band=False):
    rows_out = []
    for start in range(0, len(patterns), per_row):
        group = patterns[start:start + per_row]
        block = [""] * k
        for p in group:
            for r in range(k):
                block[r] += p[r] + "." * gap
        rows_out += block + ([] if band else [""] * gap)
    width = max(len(r) for r in rows_out)
    return [r.ljust(width, ".") for r in rows_out]


def is_still_life(rows, periodic=False):
    """Independent check: pad, run one generation, compare. With periodic,
    rows wrap top to bottom (no vertical padding)."""
    h, w = len(rows), len(rows[0])
    pad = 0 if periodic else 2
    g = np.zeros((h + 2 * pad, w + 4), np.uint8)
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            g[r + pad, c + 2] = ch == "o"
    nb = sum(np.roll(np.roll(g, dr, 0), dc, 1)
             for dr in (-1, 0, 1) for dc in (-1, 0, 1) if (dr, dc) != (0, 0))
    nxt = ((nb == 3) | ((g == 1) & (nb == 2))).astype(np.uint8)
    return bool((nxt == g).all())


# ---------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(
        description="Generate k x n still lifes from the frieze graph.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    ap.add_argument("--k", type=int, default=10, help="height in rows")
    ap.add_argument("--n", type=int, default=20, help="width in columns")
    ap.add_argument("--count", type=int, default=1, help="number of patterns")
    ap.add_argument("--boundary", choices=list(MODES), default="closed",
                    help="treatment of the top and bottom rows")
    ap.add_argument("--seed", type=int, default=None, help="random seed")
    ap.add_argument("--cache", default=None,
                    help="cache file (default friezes_k<K>_<boundary>.npz)")
    ap.add_argument("--rebuild", action="store_true", help="ignore the cache")
    ap.add_argument("--separate", action="store_true",
                    help="one RLE per pattern instead of a single sheet")
    ap.add_argument("--per-row", type=int, default=6, help="stamps per sheet row")
    ap.add_argument("--gap", type=int, default=4, help="empty cells between stamps")
    ap.add_argument("--out", default=None, help="output file (default: stdout)")
    ap.add_argument("--max-tries", type=int, default=1000,
                    help="redraws per pattern before giving up")
    args = ap.parse_args()

    log = lambda s: print(s, file=sys.stderr, flush=True)
    mode = MODES[args.boundary]
    cache = args.cache or f"friezes_k{args.k}_{args.boundary}.npz"
    t_load = time.time()
    g = load_or_build(args.k, mode, cache, args.rebuild, log)
    log(f"graph ready in {time.time() - t_load:.1f}s")

    # is width n achievable at all?
    N = 1 << args.k
    starts = [w for w in g["dst"][g["deg"][g["zero"]]:g["deg"][g["zero"] + 1]]
              if g["nodes"][w] % N != 0 and can_finish(g, w, args.n - 1)]
    if not starts:
        sys.exit(f"no {args.k} x {args.n} still life exists with these settings")

    rng = np.random.default_rng(args.seed)
    t_gen = time.time()
    found, seen, tries = [], set(), 0
    while len(found) < args.count and tries < args.max_tries * args.count:
        tries += 1
        cols = generate_one(g, args.k, args.n, rng)
        if cols is None:
            continue
        rows = to_rows(cols, args.k)
        if "o" not in rows[0] or "o" not in rows[-1]:
            continue                       # bounding box must be exactly k rows
                                           # (periodic: live cells on both sides of the seam)
        key = tuple(cols)
        if key in seen:
            continue
        if args.boundary in ("closed", "periodic") and not is_still_life(
                rows, periodic=args.boundary == "periodic"):
            sys.exit("internal error: generated pattern is not a still life")
        seen.add(key)
        found.append(rows)
    elapsed = time.time() - t_gen
    log(f"generated {len(found)} pattern(s) of size {args.k}x{args.n} in "
        f"{elapsed:.2f}s ({tries} draws, {elapsed / max(len(found), 1) * 1000:.1f} ms "
        f"per pattern)")
    if len(found) < args.count:
        log(f"only found {len(found)} distinct patterns in {tries} tries")

    periodic = args.boundary == "periodic"
    th = args.k if periodic else None
    if args.separate or len(found) == 1:
        text = "\n\n".join(rle(p, f"{args.k}x{args.n} #{i + 1}", th)
                           for i, p in enumerate(found))
    else:
        per_row = len(found) if periodic else args.per_row   # one band on a cylinder
        text = rle(sheet(found, args.k, args.n, per_row, max(args.gap, 2), periodic),
                   f"{len(found)} still lifes, {args.k}x{args.n}", th)
    if args.out:
        with open(args.out, "w") as f:
            f.write(text + "\n")
        log(f"wrote {len(found)} pattern(s) to {args.out}")
    else:
        print(text)


if __name__ == "__main__":
    main()
