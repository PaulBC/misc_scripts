"""Named test: seams 4 columns wide that repeat every 27 rows, ended at each of the 27 rows.

NOTES.md mentions one such seam from a search in December whose program is lost, so we can't tell which it was.
This finds every layout that has one, takes one from each, and ends it everywhere.
"""
import random
import numpy as np
from seams import LAYOUTS, endless
from end import STARTS, Ending, check

W, ROWS = 4, 27


def loop(ok, alive, rng):
    """Random closed walk of 27 rows that isn't a shorter one repeated, or None."""
    nexts = {}
    for t in range(3):
        for x, y in zip(*np.where(alive[t])):
            nexts[t, int(x), int(y)] = [((t + 1) % 3, int(y), int(z)) for z in np.where(ok[t][x, y] & alive[(t + 1) % 3][y])[0]]
    for start in rng.sample(sorted(nexts), len(nexts)):
        back = [{start}]                                  # positions from which start is reached in n steps
        for _ in range(ROWS):
            back.append({s for s in nexts if any(q in back[-1] for q in nexts[s])})
        if start not in back[ROWS]:
            continue
        for _ in range(50):
            walk = [start]
            for n in range(ROWS - 1, 0, -1):
                walk.append(rng.choice([q for q in nexts[walk[-1]] if q in back[n]]))
            if all(walk != walk[:d] * (ROWS // d) for d in (3, 9)):
                return walk
    return None


if __name__ == '__main__':
    rng, found = random.Random(1), 0
    for l in LAYOUTS:
        walk = loop(*endless(W, *l), rng)
        if walk is None:
            continue
        found += 1
        for t, x, y in walk:
            for start in STARTS:
                e = Ending(W, *l, t, start)
                g = e.solve(x, y)
                if g is not None:
                    check(g, W, *l, e.r0, x, y)
                    break
            else:
                raise SystemExit(f'layout {l}: could not be ended at {(t, x, y)}')
        print(f'layout {l}: a seam that repeats every 27 rows, {len(set(walk))} different positions, ended at each of its 27 rows', flush=True)
    assert found
    print(found, 'of 27 layouts have one')
