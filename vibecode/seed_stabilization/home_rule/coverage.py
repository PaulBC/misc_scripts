"""Exact share of seeds that the rule covers, by counting paths in automata.  Needs numpy.

  python coverage.py [CONTRA6]       CONTRA6 is ../finish_dfa/build/contra6.txt; without it, prints counts but no shares

A seed of m columns is any m digits, with blank columns on both sides.  Covered seeds are counted with the automaton that watches for the windows in banned_shortest.txt.
They are compared with the seeds that aren't contradicted within 6 rows, counted with that automaton.  Every covered seed is one of those, because it can be finished."""
import os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); words = open(os.path.join(here, 'banned_shortest.txt')).read().split()

# the automaton: a state is the longest end of what was read that could be the start of a banned window
starts = sorted({w[:i] for w in words for i in range(len(w))}, key=lambda s: (len(s), s)); number = {s: i for i, s in enumerate(starts)}; bad = set(words); DEAD = len(starts)
def after(s, d):
    s += d
    if any(s[i:] in bad for i in range(len(s))): return DEAD
    while s not in number: s = s[1:]
    return number[s]
move = np.array([[after(s, d) for d in '0123'] for s in starts] + [[DEAD] * 4])

# merge states that behave alike
part = (np.arange(DEAD + 1) == DEAD).astype(int); size = 0
while part.max() + 1 != size: size = part.max() + 1; part = np.unique(np.column_stack([part] + [part[move[:, d]] for d in range(4)]), axis=0, return_inverse=True)[1].reshape(-1)
small = np.zeros((size, 4), int); small[part] = part[move]; dead = part[DEAD]; begin = part[0]
print(f'automaton: {size - 1} states, not counting the one for seeds with a banned window')

def table(moves, first, alive, sizes):
    """seeds of each size that survive, with blank columns on both sides"""
    state = first
    ends = np.arange(len(moves))
    for _ in range(40): ends = moves[ends, 0]
    good = alive[ends].astype(float); ways = np.zeros(len(moves)); ways[state] = 1; out = {}; scale = 0.0
    for m in range(1, max(sizes) + 1):
        new = np.zeros(len(moves))
        for d in range(4): new += np.bincount(moves[:, d], weights=ways, minlength=len(moves))
        ways = new * alive; top = ways.max(); ways /= top; scale += np.log(top)
        if m in sizes: out[m] = scale + np.log((ways * good).sum())
    return out
sizes = [5, 10, 15, 20, 25, 30, 40, 50, 60, 80, 100, 150, 200]
alive = np.arange(size) != dead; state = begin
for _ in range(40): state = small[state, 0]
covered = table(small, state, alive, sizes + [400, 500])
if len(sys.argv) < 2:
    for m in sizes: print(m, 'columns:', f'{np.exp(covered[m]):.4g} covered seeds')
    sys.exit()
v = np.array(open(sys.argv[1]).read().split(), dtype=np.int64); n = v[0]; first = v[1:17]; moves = v[17:].reshape(-1, 4); moves = np.where(moves < 0, n, moves); moves = np.vstack([moves, [n] * 4]); alive = np.arange(n + 1) != n
state = first[0]
for _ in range(40): state = moves[state, 0]
possible = table(moves, state, alive, sizes + [400, 500])
print('columns   covered seeds   share of possible seeds')
for m in sizes: print(f'{m:7} {np.exp(covered[m]):15.4g} {100 * np.exp(covered[m] - possible[m]):12.4g}%')
a, b = [np.exp((t[500] - t[400]) / 100) for t in (covered, possible)]; print(f'each extra column multiplies covered seeds by {a:.4f} and possible seeds by {b:.4f}, so the share by {a / b:.4f}: it halves every {np.log(.5) / np.log(a / b):.1f} columns')
