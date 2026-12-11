#!/usr/bin/env python3
"""
selfplay.py -- training positions from the model's own games.

The model plays games from trap boards (and some ordinary deals) the way
evaluate.py plays them: its top-scoring cell each move, never undoing its last
flip.  Every position it reaches is saved with exact labels from the table,
in the same format as make_data.py, so train.py can take both files.

The point is to put training data where the model actually goes.  make_data.py
plays games by random good flips; the model's own games wander into the
positions it finds hard -- including the ones just after its own mistakes,
where it has to recover -- so those get labelled and practised.

Usage:
    python3 selfplay.py --model round1.pt --positions 100000 --out selfplay.npz --jobs 8
"""

import argparse
import multiprocessing as mp
import os
import random
import sys
import time

import numpy as np
import torch

from common import SYMS, Table, apply_sym, labels, read_board_file, red_walls, word
from evaluate import ModelPlayer
from make_data import LOOPS, banned_boards, default_exclude, hexlevels, save_positions


def worker(args):
    seed, count, model_path, trap_file, p_trap, exclude = args
    torch.set_num_threads(1)
    table = Table()
    player = ModelPlayer(model_path)
    banned = banned_boards(exclude)
    traps = [b for b in read_board_file(trap_file) if word(b) not in banned]
    rng = random.Random(seed)
    rows = []
    while len(rows) < count:
        if traps and rng.random() < p_trap:
            bits = list(rng.choice(traps))
        else:
            bits = hexlevels.deal(rng.choice(LOOPS), rng)
            if bits is None:
                continue
        best, good = table.label(bits)
        dist, last = best, None
        for _ in range(best + 12):
            if dist == 0:
                break
            lab, _ = labels(bits)
            red = red_walls(bits, lab)
            if word(bits) not in banned:
                b, g = apply_sym(rng.choice(SYMS), bits, good)
                lab_b, k = labels(list(b))
                rows.append((b, red_walls(list(b), lab_b), g, dist, k))
            i = player.choose(bits, red, last, rng)
            bits[i] ^= 1
            last = i
            dist, good = table.label(bits)
    return rows[:count]


def main():
    ap = argparse.ArgumentParser(description="Training positions from the model's own games.")
    ap.add_argument("--model", required=True)
    ap.add_argument("--positions", type=int, default=100000)
    ap.add_argument("--out", default="selfplay.npz")
    ap.add_argument("--traps", default="traps.txt")
    ap.add_argument("--p-trap", type=float, default=0.8,
                    help="share of games from trap boards; the rest are ordinary deals (default 0.8)")
    ap.add_argument("--exclude", nargs="*", default=default_exclude())
    ap.add_argument("--seed", type=int, default=3)
    ap.add_argument("--jobs", type=int, default=os.cpu_count() or 1)
    args = ap.parse_args()

    t0 = time.time()
    chunk, tasks, left, s = 500, [], args.positions, 0
    while left > 0:
        tasks.append((args.seed * 1_000_003 + s, min(chunk, left), args.model, args.traps,
                      args.p_trap, args.exclude))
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
    print(f"wrote {len(rows)} positions to {args.out} in {time.time() - t0:.0f}s", file=sys.stderr)


if __name__ == "__main__":
    main()
