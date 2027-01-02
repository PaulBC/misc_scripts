"""What the 404-column seed forces. python forced.py [file.rle]

Reads the two marked rows of ../hard_seeds/seam_404_columns.rle, finds the fewest rows that finish them below, and every
cell that is the same in all still lifes with these two rows, going by the next 67 rows. Takes under a minute.
"""
import os
import random
import re
import sys
from itertools import combinations
from pysat.solvers import Glucose4

HERE = os.path.dirname(os.path.abspath(__file__))
DEEP, SIDE = 67, 10


def read(path):
    cells, r, c, n = {}, 0, 0, ''
    for ch in ''.join(l.strip() for l in open(path) if l[0] not in '#x'):
        if ch.isdigit():
            n += ch
            continue
        k, n = int(n or 1), ''
        if ch == '$':
            r, c = r + k, 0
        elif ch != '!':
            for _ in range(k):
                cells[r, c] = '.ABCDEF'.index(ch)
                c += 1
    return cells


def seed(path):
    marked = {q: s == 3 for q, s in read(path).items() if s in (3, 4)}
    r, c = min(marked)
    n = len(marked) // 2
    return [marked[r, c + i] + 2 * marked[r + 1, c + i] for i in range(n)]


def forced(d):
    """(rows needed, {(row, column): live})"""
    W = len(d) + 2 * SIDE
    v = lambda r, c: (r + 1) * W + c + 1                  # rows -1 and 0 are the seed
    S = Glucose4()
    for i, x in enumerate(d):
        for r, b in ((-1, x & 1), (0, x >> 1)):
            S.add_clause([v(r, SIDE + i) if b else -v(r, SIDE + i)])
    for r in range(DEEP):
        for c in range(1, W - 1):
            near, me = [v(r + i, c + j) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j], v(r, c)
            for s in combinations(near, 4):
                S.add_clause([-me] + [-x for x in s])
            for x in near:
                S.add_clause([-me] + [y for y in near if y != x])
            for s in combinations(near, 3):
                S.add_clause([me] + [-x for x in s] + [x for x in near if x not in s])
    for k in range(DEEP):
        if S.solve(assumptions=[-v(r, c) for r in range(k + 1, DEEP + 1) for c in range(W)]):
            break
    else:
        return None
    live = {x for x in S.get_model() if x > 0}
    maybe = {v(r, c): v(r, c) in live for r in range(1, DEEP + 1) for c in range(W)}
    rng = random.Random(1)
    for _ in range(25):                                   # random answers rule out most cells quickly
        S.set_phases([x if rng.random() < .5 else -x for x in maybe])
        S.solve()
        live = {x for x in S.get_model() if x > 0}
        maybe = {x: b for x, b in maybe.items() if (x in live) == b}
    todo, sure = list(maybe), {}
    while todo:
        x = todo.pop()
        if S.solve(assumptions=[-x if maybe[x] else x]):
            live = {y for y in S.get_model() if y > 0}
            todo = [y for y in todo if (y in live) == maybe[y]]
        else:
            sure[(x - 1) // W - 1, (x - 1) % W - SIDE] = maybe[x]
    return k, sure


if __name__ == '__main__':
    d = seed(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '../hard_seeds/seam_404_columns.rle'))
    k, f = forced(d)
    print(len(d), 'columns, needs', k, 'rows below')
    last = max(r for r, c in f)
    for r in range(1, last + 1):
        cs = [c for q, c in f if q == r]
        gaps = max(cs) - min(cs) + 1 - len(cs)
        if r % 8 == 1 or r == last or gaps:
            print(f'row {r}: forced from column {min(cs)} to {max(cs)}, {gaps} gaps')
