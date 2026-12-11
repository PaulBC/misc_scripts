#!/usr/bin/env python3
"""
evaluate.py -- play whole games with the hint model, and compare it with rules.

A player starts from a board, flips the cell it likes best, looks again, and
repeats until the board is one loop.  A game is "optimal" when it gets there
in exactly the board's best (fewest possible flips).  Because every flip
moves the distance by exactly one, a game is optimal exactly when every flip
was a good one, so the first bad flip is where the player went wrong.

Players:
  model   the trained network: the top-scoring cell, never the cell it just
          flipped (so it cannot undo and loop forever)
  rule    flip a merge tile (red Y) if there is one, else a push tile, at random
  greedy  the rule hexlevels.py uses to define a trap: a merge if there is
          one, else the push that starts a shortest run of pushes to a merge

Test sets:
  --library   the puzzle library, ../hex-connect-levels.txt (never trained on);
              by construction "greedy" fails these at 5 loops and up
  --deals N   N fresh boards, dealt the way the game deals

Writes the model's failures (board, its best, the step and cell of its first
bad flip) to --failures, one board per line in the library's format, so they
can be opened in the game with ?board=.

Usage:
    python3 evaluate.py --model hexnet.pt --library
    python3 evaluate.py --model hexnet.pt --deals 2000 --players model,rule,greedy
"""

import argparse
import os
import random
import sys
from collections import defaultdict

import numpy as np
import torch

from common import (HERE, N, Table, labels, read_board_file, red_walls,
                    to_line)
from model import load, planes

sys.path.insert(0, os.path.dirname(HERE))
import hexlevels  # noqa: E402

LIBRARY = os.path.join(os.path.dirname(HERE), "hex-connect-levels.txt")


class ModelPlayer:
    def __init__(self, model):
        """model: a checkpoint path, or a HexNet already in memory."""
        self.model = load(model)[0] if isinstance(model, str) else model

    def choose(self, bits, red, last, rng):
        with torch.no_grad():
            logits, _ = self.model(planes([bits], [red]))
        logits = logits[0].numpy()
        if last is not None:
            logits[last] = -np.inf
        return int(logits.argmax())


class RulePlayer:
    def choose(self, bits, red, last, rng):
        walls = red.sum(1)
        pool = np.flatnonzero(walls == 3)
        if not len(pool):
            pool = np.flatnonzero(walls == 2)
        pool = [i for i in pool if i != last] or list(range(N))
        return int(rng.choice(pool))


class GreedyPlayer:
    def choose(self, bits, red, last, rng):
        moves = hexlevels.greedy_moves(list(bits))
        if not moves:                          # search too deep: fall back to the rule
            return RulePlayer().choose(bits, red, last, rng)
        return int(rng.choice(sorted(moves)))


def play(player, table, bits, rng):
    """(best, flips used or None if it gave up, (step, cell) of the first bad flip or None)."""
    bits = list(bits)
    best, good = table.label(bits)
    dist, last, first_bad = best, None, None
    for step in range(best + 40):
        if dist == 0:
            return best, step, first_bad
        lab, _ = labels(bits)
        i = player.choose(bits, red_walls(bits, lab), last, rng)
        if first_bad is None and not good[i]:
            first_bad = (step, i)
        bits[i] ^= 1
        last = i
        dist, good = table.label(bits)
    return best, None, first_bad                # gave up


def main():
    ap = argparse.ArgumentParser(description="Play games with the hint model.")
    ap.add_argument("--model", default="hexnet.pt")
    ap.add_argument("--players", default="model,rule",
                    help="any of model,rule,greedy (greedy is slow: it searches push chains)")
    ap.add_argument("--library", action="store_true", help="test on the puzzle library")
    ap.add_argument("--deals", type=int, default=0, help="test on N fresh deals")
    ap.add_argument("--limit", type=int, default=0, help="use only the first N boards")
    ap.add_argument("--failures", default="failures.txt")
    ap.add_argument("--seed", type=int, default=12345)
    args = ap.parse_args()

    rng = random.Random(args.seed)
    if args.library:
        boards, name = read_board_file(LIBRARY), "library"
    elif args.deals:
        boards = []
        while len(boards) < args.deals:
            b = hexlevels.deal(rng.choice([3, 5, 7, 9, 11]), rng)
            if b:
                boards.append(b)
        name = "fresh deals"
    else:
        ap.error("give --library or --deals N")
    if args.limit:
        boards = boards[:args.limit]

    table = Table()
    makers = {"model": lambda: ModelPlayer(args.model), "rule": RulePlayer, "greedy": GreedyPlayer}
    players = {p: makers[p]() for p in args.players.split(",")}
    loops = [labels(b)[1] for b in boards]

    print(f"{len(boards)} boards ({name}); share solved in exactly the fewest flips:")
    header = "loops  boards  " + "  ".join(f"{p:>7}" for p in players)
    print(header)
    results = {p: [] for p in players}
    extra = {p: [] for p in players}            # flips over the best, None if it gave up
    failures = []
    for p, player in players.items():
        prng = random.Random(args.seed)
        for b in boards:
            best, used, bad = play(player, table, b, prng)
            ok = used == best
            results[p].append(ok)
            extra[p].append(None if used is None else used - best)
            if p == "model" and not ok:
                failures.append((b, best, bad))
    by = defaultdict(list)
    for j, n in enumerate(loops):
        by[n].append(j)
    for n in sorted(by):
        row = "  ".join(f"{np.mean([results[p][j] for j in by[n]]):7.1%}" for p in players)
        print(f"{n:5d}  {len(by[n]):6d}  {row}")
    row = "  ".join(f"{np.mean(results[p]):7.1%}" for p in players)
    print(f"  all  {len(boards):6d}  {row}")

    # How far off: every bad flip costs exactly two (the flip, and one more to
    # make up for it), so the excess over the best is always even.
    for p in players:
        print(f"\n{p}: flips over the fewest possible")
        print("loops  boards  optimal       +2       +4       +6  +8 or more  gave up   mean extra")
        groups = [(str(n), by[n]) for n in sorted(by)] + [("all", list(range(len(boards))))]
        for label, js in groups:
            ex = [extra[p][j] for j in js]
            done = [e for e in ex if e is not None]
            share = lambda f: sum(1 for e in ex if e is not None and f(e)) / len(ex)
            cells = [share(lambda e: e == 0), share(lambda e: e == 2), share(lambda e: e == 4),
                     share(lambda e: e == 6), share(lambda e: e >= 8),
                     sum(1 for e in ex if e is None) / len(ex)]
            mean = f"{np.mean(done):10.2f}" if done else "         -"
            print(f"{label:>5}  {len(js):6d}  " + "  ".join(f"{c:7.1%}" for c in cells[:4])
                  + f"  {cells[4]:9.1%}  {cells[5]:7.1%}  {mean}")

    if "model" in players:
        with open(args.failures, "w") as f:
            f.write("# boards the model did not solve in the fewest flips:\n"
                    "# bits  best  first-bad-step  first-bad-cell\n")
            for b, best, bad in failures:
                step, cell = bad if bad else ("-", "-")
                f.write(f"{to_line(b)} {best} {step} {cell}\n")
        print(f"{len(failures)} model failures written to {args.failures}")


if __name__ == "__main__":
    main()
