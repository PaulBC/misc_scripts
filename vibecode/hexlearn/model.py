"""
model.py -- a small hex convolutional network for Hex Connect.

The board sits in a 9x9 array in axial coordinates (row = b, column = a), so
a cell's six neighbours are six of the eight cells around it in a 3x3
square; the other two, at (+1,-1) and (-1,+1), are two steps away on the
hexagonal board.  A 3x3 convolution with those two kernel entries held at
zero is therefore an exact hex convolution: each cell looks at itself and its
six neighbours, nothing else.

The network is a plain residual stack (ResNet, as in course 4 of the deep
learning specialization) with batch norm and ReLU, and two heads:

  policy  one score per cell; softmax over the 61 cells gives the hint
  value   one number, the predicted flips still needed to reach one loop

After every layer the padding cells are zeroed again, so nothing leaks in
from outside the board.  With the defaults (32 channels, 4 residual blocks,
so 9 hex convolutions) a cell can see 9 steps away, which covers the whole
board, and the model has about 70,000 parameters.
"""

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

from common import COL, N, N_PLANES, ONBOARD, ROW, SIDE


class HexConv(nn.Conv2d):
    """3x3 convolution restricted to a cell and its six hex neighbours."""

    def __init__(self, cin, cout):
        super().__init__(cin, cout, 3, padding=1, bias=False)
        mask = torch.ones(1, 1, 3, 3)
        mask[0, 0, 2, 0] = mask[0, 0, 0, 2] = 0     # the two non-neighbours
        self.register_buffer("mask", mask)

    def forward(self, x):
        return F.conv2d(x, self.weight * self.mask, None, 1, 1)


class Block(nn.Module):
    def __init__(self, ch):
        super().__init__()
        self.c1, self.b1 = HexConv(ch, ch), nn.BatchNorm2d(ch)
        self.c2, self.b2 = HexConv(ch, ch), nn.BatchNorm2d(ch)

    def forward(self, x, m):
        y = F.relu(self.b1(self.c1(x))) * m
        y = self.b2(self.c2(y)) * m
        return F.relu(x + y) * m


class HexNet(nn.Module):
    def __init__(self, channels=32, blocks=4):
        super().__init__()
        self.stem = HexConv(N_PLANES, channels)
        self.stem_bn = nn.BatchNorm2d(channels)
        self.blocks = nn.ModuleList(Block(channels) for _ in range(blocks))
        self.policy = nn.Conv2d(channels, 1, 1)
        self.value = nn.Sequential(nn.Linear(channels, 32), nn.ReLU(), nn.Linear(32, 1))
        self.register_buffer("onboard", torch.tensor(ONBOARD).view(1, 1, SIDE, SIDE))
        self.register_buffer("row", torch.tensor(ROW))
        self.register_buffer("col", torch.tensor(COL))
        self.config = {"channels": channels, "blocks": blocks}

    def forward(self, x):
        """x: (batch, N_PLANES, 9, 9).  Returns (policy logits (batch, 61),
        predicted distance (batch,))."""
        m = self.onboard
        h = F.relu(self.stem_bn(self.stem(x))) * m
        for b in self.blocks:
            h = b(h, m)
        logits = self.policy(h)[:, 0, self.row, self.col]
        pooled = h.sum((2, 3)) / N
        dist = self.value(pooled)[:, 0]
        return logits, dist


def planes(bits, red):
    """Network input for a batch, from tile bits (B, 61) and red walls
    (B, 61, 6) -- the same planes as common.features, built for many boards
    at once."""
    bits = np.asarray(bits)
    red = np.asarray(red)
    b = bits.shape[0]
    x = np.zeros((b, N_PLANES, SIDE, SIDE), np.float32)
    x[:, 0] = ONBOARD
    x[:, 1, ROW, COL] = bits
    for k in range(6):
        x[:, 2 + k, ROW, COL] = red[:, :, k]
    return torch.from_numpy(x)


def save(model, path, extra=None):
    torch.save({"config": model.config, "state": model.state_dict(), **(extra or {})}, path)


def load(path):
    ck = torch.load(path, map_location="cpu", weights_only=False)
    model = HexNet(**ck["config"])
    model.load_state_dict(ck["state"])
    model.eval()
    return model, ck


def count_params(model):
    return sum(p.numel() for p in model.parameters() if p.requires_grad)
