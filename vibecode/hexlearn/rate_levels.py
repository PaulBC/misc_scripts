#!/usr/bin/env python3
"""
rate_levels.py -- rate puzzle boards by how the trained model does on them.

Reads a board file in the puzzle library's format (hex-connect-levels.txt:
one board per line, 61 characters of 0/1, then its best), has the model play
each board, and writes the same file with a third column:

    <61 bits> <best> <model>

where <model> is the number of flips the model needed beyond the best:

    0    the model solves it in exactly the fewest flips
    2    one wrong move (every bad flip costs exactly two)
    4    two wrong moves, and so on
    -1   the model did not reach one loop within best + 40 flips

The model plays as in evaluate.py: its top-scoring cell each move, never
undoing its last flip, so the rating is deterministic for a given model.
A nonzero rating marks a board that defeats learned intuition, not just the
greedy rule every library board already defeats.

A fourth column then says how hard such a board really is.  A single game
can go wrong on one unlucky choice, so each board with a nonzero third
column is played --samples more times (default 20), each move drawn at
random by the model's own probabilities (softmax of its scores, flattened by
--temperature; never the cell just flipped), and the column records how many
of those games were solved in the fewest flips:

    <61 bits> <best> <model> <solved>/<tries>       e.g.  ... 12 2 3/20
    <61 bits> <best> 0 -                            top choice solves it; not sampled

The model is very sure of itself, so sampling mostly repeats its top choice
and departs from it only where it is unsure.  0/20 marks a board it never
solves optimally; those are the best candidates for truly hard puzzles.
--samples 0 skips this column.

Comment lines (starting with #) are kept, and a header saying which model
did the rating is added.  A board that already has a third column gets it
replaced, so a file can be rated again with a newer model -- or, with
--reuse, kept, so only the fourth column is computed.  Hex Connect and
hexlevels.py read only the first two columns, so the rated file works with
both as it is.  (hexlevels.py --score rewrites the file and may drop the
third column; rate it again afterwards.)

The same works for newly mined boards: mine them with ../hexlevels.py into a
file of their own, rate that file, and keep the lines whose third column is
not 0.

Usage:
    python3 rate_levels.py --jobs 8
        # rates ../hex-connect-levels.txt (the library, beside the game) with
        # hexnet.pt, and writes hex-connect-levels-rated.txt here
    python3 rate_levels.py --levels ../hex-connect-levels-rated.txt --reuse --jobs 8
        # keeps the third column, adds the fourth
    python3 rate_levels.py --levels mined.txt --out mined-rated.txt
"""

import argparse
import datetime
import multiprocessing as mp
import os
import random
import sys
import time
from collections import defaultdict

from common import HERE, from_line, labels

LIBRARY = os.path.join(os.path.dirname(HERE), "hex-connect-levels.txt")
EXTRA_CAP = 40


def read_file(path):
    """Lines as ('comment', text) or ('board', bits string, best or None,
    third column or None)."""
    out = []
    with open(path) as f:
        for raw in f:
            parts = raw.split()
            if not parts:
                continue
            if parts[0].startswith("#"):
                out.append(("comment", raw.rstrip("\n")))
                continue
            from_line(parts[0])                       # validates
            best = int(parts[1]) if len(parts) > 1 and parts[1].lstrip("-").isdigit() else None
            third = int(parts[2]) if len(parts) > 2 and parts[2].lstrip("-").isdigit() else None
            out.append(("board", parts[0], best, third))
    return out


_player = _table = None
SAMPLES, TEMPERATURE = 20, 1.0


def _init(model_path, samples=20, temperature=1.0):
    global _player, _table, SAMPLES, TEMPERATURE
    SAMPLES, TEMPERATURE = samples, temperature
    import torch
    from common import Table
    from evaluate import ModelPlayer
    torch.set_num_threads(1)
    _table = Table()
    _player = ModelPlayer(model_path)


def _sampled_game(bits, best, rng):
    """One game, each move drawn from the model's probabilities; True if it
    reaches one loop in exactly `best` flips."""
    import numpy as np
    import torch
    from common import red_walls
    from model import planes
    bits, last = list(bits), None
    for step in range(best + EXTRA_CAP):
        lab, n = labels(bits)
        if n == 1:
            return step == best
        if step >= best:
            return False                      # already over: cannot be optimal
        with torch.no_grad():
            s = _player.model(planes([bits], [red_walls(bits, lab)]))[0][0].numpy()
        s = s.astype(np.float64) / TEMPERATURE
        if last is not None:
            s[last] = -np.inf
        p = np.exp(s - s.max())
        i = int(rng.choice(len(p), p=p / p.sum()))
        bits[i] ^= 1
        last = i
    return False


def _rate(job):
    """(best, extra or -1, solved-in-samples or None) for one board.
    job: (index, bits string, known third column or None)."""
    import numpy as np
    from evaluate import play
    k, bits_str, known = job
    bits = from_line(bits_str)
    if known is None:
        best, used, _ = play(_player, _table, bits, random.Random(0))
        extra = used - best if used is not None else -1
    else:
        best, extra = _table.label(bits)[0], known
    solved = None
    if SAMPLES and extra != 0:
        rng = np.random.default_rng(1_000_003 + k)       # reproducible per board
        solved = sum(_sampled_game(bits, best, rng) for _ in range(SAMPLES))
    return best, extra, solved


def main():
    ap = argparse.ArgumentParser(description="Rate puzzle boards by the trained model.")
    ap.add_argument("--levels", default=LIBRARY, help="board file to rate (default: the library)")
    ap.add_argument("--model", default=os.path.join(HERE, "hexnet.pt"))
    ap.add_argument("--out", default=None,
                    help="where to write (default: <name>-rated.txt in the current directory; "
                         "the input is never overwritten unless --out names it)")
    ap.add_argument("--jobs", type=int, default=os.cpu_count() or 1)
    ap.add_argument("--samples", type=int, default=20,
                    help="sampled games per board the top choice fails (default 20; 0: none)")
    ap.add_argument("--temperature", type=float, default=1.0,
                    help="above 1 flattens the model's probabilities (default 1)")
    ap.add_argument("--reuse", action="store_true",
                    help="keep an existing third column instead of replaying the top choice")
    args = ap.parse_args()

    out = args.out or os.path.basename(args.levels).rsplit(".", 1)[0] + "-rated.txt"
    lines = read_file(args.levels)
    boards = [x[1] for x in lines if x[0] == "board"]
    jobs = [(k, x[1], x[3] if args.reuse else None)
            for k, x in enumerate(x for x in lines if x[0] == "board")]
    t0 = time.time()
    print(f"rating {len(boards)} boards from {args.levels} with {args.model}", file=sys.stderr)

    results = []
    if args.jobs > 1:
        with mp.Pool(args.jobs, initializer=_init,
                     initargs=(args.model, args.samples, args.temperature)) as pool:
            for k, r in enumerate(pool.imap(_rate, jobs, chunksize=20), 1):
                results.append(r)
                if k % 100 == 0 or k == len(boards):
                    print(f"\r{k}/{len(boards)} boards, {time.time() - t0:.0f}s",
                          end="", file=sys.stderr, flush=True)
    else:
        _init(args.model, args.samples, args.temperature)
        for k, job in enumerate(jobs, 1):
            results.append(_rate(job))
            if k % 100 == 0 or k == len(boards):
                print(f"\r{k}/{len(boards)} boards, {time.time() - t0:.0f}s",
                      end="", file=sys.stderr, flush=True)
    print(file=sys.stderr)

    # write: old comments kept, except an earlier rating header, which is replaced
    stamp = datetime.date.today().isoformat()
    header = [f"# columns: board  best  model  sampled  -- model = flips beyond best when "
              f"{os.path.basename(args.model)} plays its top choice",
              f"#   (0 = solved optimally, 2 per wrong move, -1 = did not finish); sampled = games "
              f"solved optimally when it samples (temperature {args.temperature:g}); rated {stamp}"]
    mismatches = 0
    it = iter(results)
    with open(out, "w", newline="\n") as f:           # \n even under Windows Python
        f.write("\n".join(header) + "\n")
        for x in lines:
            if x[0] == "comment":
                if not x[1].startswith("# columns:") and not x[1].startswith("#   (0 = solved"):
                    f.write(x[1] + "\n")
                continue
            best, extra, solved = next(it)
            if x[2] is not None and x[2] != best:
                mismatches += 1
            fourth = "" if not args.samples else (" -" if solved is None
                                                  else f" {solved}/{args.samples}")
            f.write(f"{x[1]} {best} {extra}{fourth}\n")

    # summary, by loop count
    by = defaultdict(list)
    for b, (best, extra, _) in zip(boards, results):
        by[labels(from_line(b))[1]].append(extra)
    print(f"wrote {out} in {time.time() - t0:.0f}s")
    print("loops  boards  model optimal     +2     +4  +6 or more  did not finish")
    rows = sorted(by.items()) + [("all", [e for v in by.values() for e in v])]
    for n, ex in rows:
        share = lambda f: sum(1 for e in ex if f(e)) / len(ex)
        print(f"{n:>5}  {len(ex):6d}  {share(lambda e: e == 0):12.1%}  {share(lambda e: e == 2):5.1%}  "
              f"{share(lambda e: e == 4):5.1%}  {share(lambda e: e >= 6):10.1%}  "
              f"{share(lambda e: e < 0):14.1%}")
    if args.samples:
        sampled = [r[2] for r in results if r[2] is not None]
        if sampled:
            K = args.samples
            print(f"sampled {len(sampled)} boards {K} times each: never optimal "
                  f"{sum(v == 0 for v in sampled)}, at most {K // 4} of {K} "
                  f"{sum(v <= K // 4 for v in sampled)}, more than half "
                  f"{sum(v > K // 2 for v in sampled)}")
    if mismatches:
        print(f"note: {mismatches} boards had a best in the file that differs from the table; "
              f"the table's value was written", file=sys.stderr)


if __name__ == "__main__":
    main()
