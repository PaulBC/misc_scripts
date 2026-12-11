#!/usr/bin/env python3
"""
export_js.py -- write a trained model as a small binary that hexnet.js runs.

Batch norm is folded into the convolution before it (at inference a batch
norm is just a per-channel scale and shift), so the browser only does
convolutions, ReLUs and two small dense layers.  The hex kernels are stored
as 7 taps -- the cell itself, then its neighbours in direction k = 0..5 --
rather than as masked 3x3 squares.

File layout, little-endian:
    "HXN1", int32 channels, int32 blocks, int32 number of floats
    float32 weights in this order:
      stem          W[C][8][7], b[C]
      each block    W1[C][C][7], b1[C], W2[C][C][7], b2[C]
      policy        w[C], b
      value         W1[32][C], b1[32], W2[32], b2

--check also writes test cases (board, red walls, expected outputs) as JSON,
so hexnet.js can be checked against PyTorch with node.

Usage:
    python3 export_js.py --model hexnet.pt --out hexnet.bin
    python3 export_js.py --model hexnet.pt --out hexnet.bin --check dev.npz
"""

import argparse
import json
import struct

import numpy as np
import torch

from common import RING
from model import load, planes

# tap t -> (row offset, column offset) in the 9x9 array (row = b, column = a)
TAPS = [(0, 0)] + [(db, da) for da, db in RING]


def fold(conv, bn):
    """Hex conv + batch norm -> (weights [out][in][7], bias [out])."""
    w = (conv.weight * conv.mask).detach().numpy()            # out, in, 3, 3
    scale = (bn.weight / torch.sqrt(bn.running_var + bn.eps)).detach().numpy()
    shift = (bn.bias - bn.running_mean * bn.weight /
             torch.sqrt(bn.running_var + bn.eps)).detach().numpy()
    taps = np.stack([w[:, :, 1 + dr, 1 + dc] for dr, dc in TAPS], axis=2)
    return taps * scale[:, None, None], shift


def export(model):
    parts = []
    parts += fold(model.stem, model.stem_bn)
    for b in model.blocks:
        parts += fold(b.c1, b.b1)
        parts += fold(b.c2, b.b2)
    parts.append(model.policy.weight.detach().numpy().reshape(-1))
    parts.append(model.policy.bias.detach().numpy())
    l1, l2 = model.value[0], model.value[2]
    parts += [l1.weight.detach().numpy(), l1.bias.detach().numpy(),
              l2.weight.detach().numpy().reshape(-1), l2.bias.detach().numpy()]
    return np.concatenate([np.asarray(p, np.float32).reshape(-1) for p in parts])


def main():
    ap = argparse.ArgumentParser(description="Export a trained model for hexnet.js.")
    ap.add_argument("--model", default="hexnet.pt")
    ap.add_argument("--out", default="hexnet.bin")
    ap.add_argument("--check", metavar="NPZ", help="also write test cases from this data file")
    ap.add_argument("--cases", type=int, default=200)
    args = ap.parse_args()

    model, _ = load(args.model)
    flat = export(model)
    c, nb = model.config["channels"], model.config["blocks"]
    with open(args.out, "wb") as f:
        f.write(b"HXN1" + struct.pack("<3i", c, nb, len(flat)))
        f.write(flat.astype("<f4").tobytes())
    print(f"wrote {args.out}: {len(flat):,} weights, {16 + 4 * len(flat):,} bytes")

    if args.check:
        z = np.load(args.check)
        bits, red = z["bits"][:args.cases], z["red"][:args.cases]
        with torch.no_grad():
            logits, dist = model(planes(bits, red))
        cases = [{"bits": b.tolist(), "red": r.reshape(-1).tolist(),
                  "logits": lg.tolist(), "dist": float(d)}
                 for b, r, lg, d in zip(bits, red, logits.numpy(), dist.numpy())]
        path = args.out.rsplit(".", 1)[0] + "-cases.json"
        with open(path, "w") as f:
            json.dump(cases, f)
        print(f"wrote {len(cases)} test cases to {path}")


if __name__ == "__main__":
    main()
