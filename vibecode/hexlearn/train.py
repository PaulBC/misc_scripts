#!/usr/bin/env python3
"""
train.py -- train the Hex Connect hint model on positions from make_data.py.

The loss has two parts:

  hint     softmax over the 61 cells, and the loss is minus the log of the
           total probability on the good cells.  Any good cell is a right
           answer, so the model is free to put its weight on whichever good
           cell it finds easiest to see.  (With one good cell this is just
           ordinary softmax cross-entropy.)
  value    squared error of the predicted distance, scaled down by
           --value-weight so it supports the hint rather than drives it.

After each epoch it reports, on the dev set:

  hint     how often the top-scoring cell is a good flip
  hard     the same, on the positions where the obvious rule can go wrong.
           The rule: flip a merge tile (red Y) if there is one, otherwise a
           push tile (two red walls).  It already picks a good flip about 83%
           of the time, because most positions have a merge and most merges
           are good -- so overall accuracy flatters any model.  "Hard" keeps
           the positions where at least one tile the rule allows is a bad
           flip, and "rule" is the rule's own expected score there, picking
           among its allowed tiles at random.
  dist     mean absolute error of the predicted distance

  games    with --val-traps: the share of games from those held-out trap
           boards that the model solves in exactly the fewest flips.  This
           tracks the puzzle library far better than the single-position
           scores, which sit near 99.7% for every decent model.

The checkpoint kept (--out) is the epoch with the best "games" score, or, with
no --val-traps, the best "hard" score.  The last epoch is also saved, as
<out>-last.pt.

Usage:
    python3 train.py --train train.npz --dev dev.npz --val-traps valtraps.txt \
        --epochs 8 --out hexnet.pt
    python3 train.py --train train.npz selfplay.npz ...     # several data files
"""

import argparse
import random
import time

import numpy as np
import torch
import torch.nn.functional as F

from common import Table, read_board_file
from evaluate import ModelPlayer, play
from model import HexNet, count_params, planes, save


def rule_pool(red):
    """(B, 61) 0/1: the tiles the obvious rule allows -- merges if any, else pushes."""
    walls = red.sum(2)
    merge, push = walls == 3, walls == 2
    has_merge = merge.any(1, keepdims=True)
    return np.where(has_merge, merge, push)


def load_npz(paths):
    if isinstance(paths, str):
        paths = [paths]
    parts = [np.load(p) for p in paths]
    z = {k: np.concatenate([q[k] for q in parts]) for k in ("bits", "red", "good", "dist")}
    pool = rule_pool(z["red"])
    good = z["good"].astype(bool)
    n_pool = np.maximum(pool.sum(1), 1)
    return {
        "x": planes(z["bits"], z["red"]),
        "good": torch.from_numpy(z["good"].astype(np.float32)),
        "dist": torch.from_numpy(z["dist"].astype(np.float32)),
        # positions where some tile the rule allows is a bad flip
        "hard": torch.from_numpy((pool & ~good).any(1)),
        # the rule's expected score, choosing among its tiles at random
        "rule": torch.from_numpy(((pool & good).sum(1) / n_pool).astype(np.float32)),
    }


def losses(model, x, good, dist, value_weight):
    logits, pred = model(x)
    logp = F.log_softmax(logits, 1)
    # log of total probability on the good cells
    hint = -torch.logsumexp(logp.masked_fill(good == 0, -1e9), 1).mean()
    value = F.mse_loss(pred, dist)
    return hint + value_weight * value, hint, value, logits, pred


@torch.no_grad()
def evaluate(model, data, batch=2048):
    model.eval()
    hits, hard_hits, abs_err = [], [], []
    for s in range(0, len(data["x"]), batch):
        logits, pred = model(data["x"][s:s + batch])
        good = data["good"][s:s + batch]
        hits.append(good.gather(1, logits.argmax(1)[:, None])[:, 0])
        abs_err.append((pred - data["dist"][s:s + batch]).abs())
    model.train()
    hit, hard = torch.cat(hits), data["hard"]
    return {"hint": hit.mean().item(), "hard": hit[hard].mean().item(),
            "rule": data["rule"][hard].mean().item(), "hard_share": hard.float().mean().item(),
            "dist": torch.cat(abs_err).mean().item()}


def play_games(model, table, boards, seed=12345):
    """Share of boards the model solves in exactly the fewest flips."""
    model.eval()
    player, rng = ModelPlayer(model), random.Random(seed)
    ok = 0
    for b in boards:
        best, used, _ = play(player, table, b, rng)
        ok += used == best
    model.train()
    return ok / len(boards)


def main():
    ap = argparse.ArgumentParser(description="Train the Hex Connect hint model.")
    ap.add_argument("--train", nargs="+", default=["train.npz"])
    ap.add_argument("--dev", default="dev.npz")
    ap.add_argument("--out", default="hexnet.pt")
    ap.add_argument("--epochs", type=int, default=20)
    ap.add_argument("--batch", type=int, default=256)
    ap.add_argument("--lr", type=float, default=2e-3)
    ap.add_argument("--weight-decay", type=float, default=1e-4)
    ap.add_argument("--channels", type=int, default=32)
    ap.add_argument("--blocks", type=int, default=4)
    ap.add_argument("--value-weight", type=float, default=0.05)
    ap.add_argument("--val-traps", help="held-out trap boards to score checkpoints by whole games")
    ap.add_argument("--val-games", type=int, default=300,
                    help="how many of them to play each epoch (default 300)")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--threads", type=int, default=0, help="torch CPU threads (0: default)")
    args = ap.parse_args()

    torch.manual_seed(args.seed)
    if args.threads:
        torch.set_num_threads(args.threads)
    train, dev = load_npz(args.train), load_npz(args.dev)
    val, table = None, None
    if args.val_traps:
        val = read_board_file(args.val_traps)[:args.val_games]
        table = Table()
    model = HexNet(args.channels, args.blocks)
    print(f"{len(train['x'])} training positions, {len(dev['x'])} dev "
          f"({dev['hard'].float().mean().item():.0%} of them hard); "
          f"{count_params(model):,} parameters")

    # Adam with L2 regularisation, and the learning rate decayed linearly to
    # 5% of its start over the run (course 2: Adam, L2, learning rate decay).
    opt = torch.optim.Adam(model.parameters(), lr=args.lr, weight_decay=args.weight_decay)
    steps = args.epochs * ((len(train["x"]) + args.batch - 1) // args.batch)
    sched = torch.optim.lr_scheduler.LambdaLR(opt, lambda t: 1 - 0.95 * t / steps)

    best = -1.0
    for epoch in range(1, args.epochs + 1):
        t0 = time.time()
        perm = torch.randperm(len(train["x"]))
        tot_h = tot_v = 0.0
        nb = 0
        for s in range(0, len(perm), args.batch):
            idx = perm[s:s + args.batch]
            loss, h, v, _, _ = losses(model, train["x"][idx], train["good"][idx],
                                      train["dist"][idx], args.value_weight)
            opt.zero_grad()
            loss.backward()
            opt.step()
            sched.step()
            tot_h += h.item()
            tot_v += v.item()
            nb += 1
        r = evaluate(model, dev)
        games = ""
        if val:
            r["games"] = play_games(model, table, val)
            games = f"  games {r['games']:.1%}"
        print(f"epoch {epoch:2d}  loss hint {tot_h / nb:.3f} dist {tot_v / nb:.2f}  |  "
              f"dev: hint {r['hint']:.1%}  hard {r['hard']:.1%} (rule {r['rule']:.1%})  "
              f"dist err {r['dist']:.2f}{games}  ({time.time() - t0:.0f}s)", flush=True)
        score = r["games"] if val else r["hard"]
        if score >= best:                          # ties go to the later, better-trained epoch
            best, kept = score, epoch
            save(model, args.out, {"epoch": epoch, "dev": r})
    last = args.out.rsplit(".", 1)[0] + "-last.pt"
    save(model, last, {"epoch": args.epochs, "dev": r})
    by = "games solved on held-out traps" if val else "hint accuracy on hard positions"
    print(f"kept epoch {kept} (best {by}) as {args.out}; last epoch as {last}")


if __name__ == "__main__":
    main()
