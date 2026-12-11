#!/usr/bin/env python3
"""
make_data.py -- training positions for the Hex Connect hint model.

Each "game" starts from a board dealt the way the game deals (3 to 11 loops),
or, some of the time, from a greedy-trap board out of traps.txt.  Trap boards
cost seconds each to mine, so they are mined once, ahead of time, with
../hexlevels.py -- the same tool that made the puzzle library (see README).
Each game is then played to one loop: mostly by random good flips, sometimes
by a random bad one, so the data also has positions just after a mistake.  Every position on the way is saved with its exact
labels:

  bits   the 61 tile bits
  red    the red walls, 61 x 6 (cell, corner)
  good   61 flags: does flipping this cell bring the board one step closer?
  dist   flips still needed to reach one loop
  loops  current loop count

Solved positions are not saved (there is nothing to hint).  Each position is
stored under a random one of the board's six symmetries, so the data has no
preferred orientation.  Boards from the puzzle library (../hex-connect-levels.txt)
are never saved, because the library is the test set, and neither are boards
in any --exclude file (valtraps.txt, the held-out traps train.py scores
checkpoints on, is excluded by default when it exists).

Usage:
    python3 make_data.py --positions 100000 --out train.npz --seed 1 --jobs 4
    python3 make_data.py --positions 10000  --out dev.npz   --seed 2

Output is one .npz file.  About 3 ms per position on one core, so 100,000
positions take a few minutes on a laptop with --jobs 4.
"""

import argparse
import multiprocessing as mp
import os
import random
import sys
import time

import numpy as np

from common import (HERE, N, SYMS, Table, apply_sym, labels, read_board_file,
                    red_walls, word)

sys.path.insert(0, os.path.dirname(HERE))
import hexlevels  # noqa: E402  (deal and mine, exactly as the game and library use them)

LOOPS = [3, 5, 7, 9, 11]
LIBRARY = os.path.join(os.path.dirname(HERE), "hex-connect-levels.txt")


def play_game(table, rng, banned, p_good, p_trap, traps):
    """One game's positions, as a list of (bits, dist, good) tuples."""
    if traps and rng.random() < p_trap:
        bits = list(rng.choice(traps))
    else:
        bits = hexlevels.deal(rng.choice(LOOPS), rng)
    if bits is None:
        return []
    out = []
    dist, good = table.label(bits)
    for _ in range(4 * dist + 20):                 # a game always ends; this is a guard
        if dist == 0:
            break
        if word(bits) not in banned:
            out.append((list(bits), dist, good))
        goods = np.flatnonzero(good)
        if rng.random() < p_good:
            i = int(rng.choice(list(goods)))
        else:
            i = rng.choice([j for j in range(N) if not good[j]])
        bits[i] ^= 1
        dist, good = table.label(bits)
    return out


def banned_boards(exclude):
    """Boards never to train on: the puzzle library and any --exclude files,
    in all six orientations (training positions are stored rotated or
    mirrored, so a turned copy of a test board would be the same board)."""
    banned = set()
    for path in [LIBRARY] + list(exclude or []):
        for b in read_board_file(path):
            banned |= {word(apply_sym(sym, b)) for sym in SYMS}
    return banned


def save_positions(path, rows):
    """rows: (bits, red, good, dist, loops) tuples -> one .npz file."""
    bits, red, good, dist, loops = zip(*rows)
    np.savez_compressed(
        path,
        bits=np.array(bits, np.uint8), red=np.array(red, np.uint8),
        good=np.array(good, np.uint8), dist=np.array(dist, np.int16),
        loops=np.array(loops, np.int16))


def default_exclude():
    v = os.path.join(HERE, "valtraps.txt")
    return [v] if os.path.exists(v) else []


def worker(args):
    seed, count, p_good, p_trap, trap_file, exclude = args
    table = Table()
    banned = banned_boards(exclude)
    traps = [b for b in read_board_file(trap_file) if word(b) not in banned] if trap_file else []
    rng = random.Random(seed)
    rows = []
    while len(rows) < count:
        for bits, dist, good in play_game(table, rng, banned, p_good, p_trap, traps):
            sym = rng.choice(SYMS)
            b, g = apply_sym(sym, bits, good)
            lab, k = labels(list(b))
            rows.append((b, red_walls(list(b), lab), g, dist, k))
    return rows[:count]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[1])
    ap.add_argument("--positions", type=int, default=100000)
    ap.add_argument("--out", default="train.npz")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--jobs", type=int, default=os.cpu_count() or 1)
    ap.add_argument("--p-good", type=float, default=0.85,
                    help="chance each move in a game is a good one (default 0.85)")
    ap.add_argument("--traps", default=os.path.join(HERE, "traps.txt"),
                    help="trap boards to start some games from (default traps.txt; "
                         "make it with ../hexlevels.py, see README)")
    ap.add_argument("--p-trap", type=float, default=0.4,
                    help="share of games that start on a trap board (default 0.4)")
    ap.add_argument("--exclude", nargs="*", default=default_exclude(),
                    help="board files never to save (default: valtraps.txt if present; "
                         "the puzzle library is always excluded)")
    args = ap.parse_args()
    if args.traps and not os.path.exists(args.traps):
        print(f"no {args.traps}: every game starts from an ordinary deal", file=sys.stderr)
        args.traps = None

    t0 = time.time()
    chunk = 500
    tasks, left, s = [], args.positions, 0
    while left > 0:
        tasks.append((args.seed * 1_000_003 + s, min(chunk, left), args.p_good, args.p_trap,
                      args.traps, args.exclude))
        left -= chunk
        s += 1
    rows = []
    with mp.Pool(args.jobs) as pool:
        for part in pool.imap_unordered(worker, tasks):
            rows.extend(part)
            print(f"\r{len(rows)}/{args.positions} positions, {time.time() - t0:.0f}s",
                  end="", file=sys.stderr, flush=True)
    print(file=sys.stderr)

    save_positions(args.out, rows)
    d = np.array([r[3] for r in rows])
    print(f"wrote {len(rows)} positions to {args.out} in {time.time() - t0:.0f}s; "
          f"distance {d.min()}..{d.max()}, mean {d.mean():.1f}", file=sys.stderr)


if __name__ == "__main__":
    main()
