#!/usr/bin/env python3
"""
heuristics.py -- rule-based players for Hex Connect, scored against the exact table.

How far do simple rules get, compared with the trained model?  Every player
here keeps the loop count from rising: it merges when it can, and otherwise
pushes.  They differ in which push.

walk     merge if any, else a random push
truchet  merge if any, else a push that makes a merge (hex_truchet.py's
         push pair), else a random push
force+   as force, but also chooses among merges by the PHI they leave
force    merge if any, else the push that most lowers PHI, where
         PHI = min over cells c of the sum of c's hex distances to the three
         nearest different loops (a loop's cells: those its arcs pass through).
         PHI = 0 exactly when some tile touches three loops.  Ties at random.

est<a>   one scale for every move: the push or merge that leaves the lowest
         (loops - 1)/2 + a * PHI, e.g. est0.5 (does worse: it wanders)

Each player plays SAMPLE_SIZE random library puzzles and as many fresh deals,
and the table gives each board's best.  Reported: share solved in the fewest
flips, and extra flips (mean, median, max).  First results (500 boards each):
force solved 77% of fresh deals optimally with 0.8 extra flips on average,
but wasted about 4 flips per library puzzle, which are built to defeat
merging first.

Usage:
    python3 heuristics.py 300                       # walk, truchet, force, force+
    python3 heuristics.py 300 force,est0.5
"""
import os
import random
import sys
from collections import deque

import numpy as np

from common import CELLS, HERE, INDEX, N, RING, Table, labels, read_board_file

sys.path.insert(0, os.path.dirname(HERE))
import hexlevels  # noqa: E402

NBR = [[INDEX[(a + da, b + db)] for da, db in RING if (a + da, b + db) in INDEX]
       for a, b in CELLS]


def tile_kinds(bits):
    lab, n = labels(bits)
    kinds = []
    for i in range(N):
        k = len({lab[6 * i + e] for e in range(6)})
        kinds.append(k)           # 3 merge, 2 push, 1 split
    return lab, n, kinds


def phi(bits):
    lab, n, _ = tile_kinds(bits)
    if n < 3:
        return 0
    INF = 99
    dist = np.full((n, N), INF, np.int32)
    for L in range(n):
        q = deque()
        for i in range(N):
            if any(lab[6 * i + e] == L for e in range(6)):
                dist[L, i] = 0
                q.append(i)
        while q:
            i = q.popleft()
            for j in NBR[i]:
                if dist[L, j] > dist[L, i] + 1:
                    dist[L, j] = dist[L, i] + 1
                    q.append(j)
    d3 = np.sort(dist, axis=0)[:3]          # three nearest different loops, per cell
    return int(d3.sum(axis=0).min())


def choose(name, bits, rng):
    _, n, kinds = tile_kinds(bits)
    if name.startswith("est"):
        # every move costs one flip; pick the one leaving the lowest estimate
        # (loops - 1) / 2 + ALPHA * PHI of flips still needed
        alpha = float(name[3:])
        best, pick = None, []
        for i in range(N):
            if kinds[i] == 1:
                continue                      # splits never
            bits[i] ^= 1
            n_after = labels(bits)[1]
            e = (n_after - 1) / 2 + alpha * phi(bits)
            bits[i] ^= 1
            if best is None or e < best - 1e-9:
                best, pick = e, [i]
            elif abs(e - best) < 1e-9:
                pick.append(i)
        return rng.choice(pick)
    merges = [i for i in range(N) if kinds[i] == 3]
    if merges and name == "force+":
        return min_phi(bits, merges, rng)
    if merges:
        return rng.choice(merges)
    pushes = [i for i in range(N) if kinds[i] == 2]
    if name == "walk":
        return rng.choice(pushes)
    if name == "truchet":
        setup = []
        for i in pushes:
            bits[i] ^= 1
            if any(k == 3 for k in tile_kinds(bits)[2]):
                setup.append(i)
            bits[i] ^= 1
        return rng.choice(setup or pushes)
    if name in ("force", "force+"):
        return min_phi(bits, pushes, rng)


def min_phi(bits, cands, rng):
    best, pick = None, []
    for i in cands:
        bits[i] ^= 1
        p = phi(bits)
        bits[i] ^= 1
        if best is None or p < best:
            best, pick = p, [i]
        elif p == best:
            pick.append(i)
    return rng.choice(pick)


def play(name, table, bits, rng, cap=400):
    bits = list(bits)
    best, _ = table.label(bits)
    for step in range(cap):
        if labels(bits)[1] == 1:
            return best, step
        bits[choose(name, bits, rng)] ^= 1
    return best, None


def main():
    k = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    table = Table()
    rng = random.Random(7)
    lib = read_board_file(os.path.join(os.path.dirname(HERE), "hex-connect-levels.txt"))
    lib = rng.sample(lib, k)
    deals = []
    while len(deals) < k:
        b = hexlevels.deal(rng.choice([3, 5, 7, 9, 11]), rng)
        if b:
            deals.append(b)
    for set_name, boards in (("library", lib), ("fresh deals", deals)):
        print(f"\n{set_name} ({k} boards)")
        print(f"{'player':8}  optimal  mean extra  median extra  max extra  unfinished")
        for name in sys.argv[2].split(",") if len(sys.argv) > 2 else ("walk", "truchet", "force", "force+"):
            prng = random.Random(11)
            ex = []
            for b in boards:
                best, used = play(name, table, b, prng)
                ex.append(None if used is None else used - best)
            done = [e for e in ex if e is not None]
            print(f"{name:8}  {np.mean([e == 0 for e in done]) * len(done) / len(ex):7.1%}  "
                  f"{np.mean(done):10.2f}  {np.median(done):12.1f}  {max(done):9d}  "
                  f"{sum(e is None for e in ex):10d}", flush=True)


if __name__ == "__main__":
    main()
