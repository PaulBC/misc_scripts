"""Crystals whose S blocks go on for ever only to the left.

   python semi_infinite.py        a second or so, standard library only

Part 1.  Two rows are given.  From the left they are an S-Y pattern with S blocks for ever, and after some last S they may be anything.  The program shows that
the next row is forced up to the end of that last S.  The same then holds for the row after it, and so on for ever.

It reads the strip from left to right and follows every way to change some cells of the next row while keeping the row above it stable.  All that matters
about a change is what it did in the last two columns.  Only finitely many situations come up, so all of them are checked, for any numbers of Y blocks.

Part 2.  If only Y blocks follow the last S, the next row has a second choice in one rotation out of three, so a second choice opens up
within 3 rows."""
from proof import S, Y

def stable(up, mid, low):
    n = sum(up) + mid[0] + mid[2] + sum(low)
    return n in (2, 3) if mid[1] else n != 3
def columns(block, r):
    """the block's 3 columns, each as (cell of row r, of the row below it, of the next row)"""
    return [tuple(int(block[(r + k) % 3][c] == 'o') for k in range(3)) for c in range(3)]
def read(states, block, r, new_changes=True):
    """states: (last two columns, what the change did in them, has it changed anything since we started looking?)"""
    for c in columns(block, r):
        new = set()
        for a, b, (x, y), touched in states:
            for z in (0, 1):
                if z and not touched and not new_changes and (x, y) == (0, 0): continue
                if stable((a[0], b[0], c[0]), (a[1], b[1], c[1]), (a[2] ^ x, b[2] ^ y, c[2] ^ z)): new.add((b, c, (y, z), touched or bool(z)))
        states = new
    return frozenset(states)
def next_S(n, states, r):
    """every situation just after the next S, with any number of Y blocks before it"""
    m = (n + 1) % 3; seen, todo, out = set(), [states], set()
    while todo:
        q = todo.pop()
        if q in seen: continue
        seen.add(q); out.add((m, read(q, S[m], r))); todo.append(read(q, Y[m], r))
    return out

if __name__ == '__main__':
    good = True
    for r in range(3):
        # just after some S, far to the left: suppose any change might be under way
        now = set()
        for n in range(3): a, b = columns(S[n], r)[1:]; now.add((n, frozenset((a, b, (x, y), False) for x in (0, 1) for y in (0, 1))))
        passed = 0
        while any(d != (0, 0) for _, q in now for _, _, d, _ in q) and passed < 50:      # how many S blocks until every change from the left is dead?
            now = {(m, frozenset((a, b, d, False) for a, b, d, _ in q)) for n, p in now for m, q in next_S(n, p, r)}; passed += 1
        # from there on, no change may survive or be completed by the time the next S ends
        seen, todo, bad = set(), list(now), 0
        while todo:
            n, p = todo.pop()
            if (n, p) in seen: continue
            seen.add((n, p))
            for m, q in next_S(n, p, r): bad += any(t or d != (0, 0) for _, _, d, t in q); todo.append((m, q))
        ok = passed < 50 and not bad; good &= ok
        print(f'rotation {r}: changes from the left die within {passed} S blocks, and no other change gets past an S:', ok)
    print('Part 1. Every row is forced up to the last S:', good)
    free = []
    for n in range(3):
        for r in range(3):
            a, b = columns(S[(n - 1) % 3], r)[1:]; q = frozenset([(a, b, (0, 0), False)])
            for i in range(100): q = read(q, Y[n], r, i < 10)                              # changes that start in the first 10 blocks
            free.append(any(t for *_, t in q))                                             # still going after 100, so it can go on for ever: or it was completed
    print('Part 2. If only Y blocks follow, the next row has a second choice in one rotation out of three:', all(sum(free[3 * n:3 * n + 3]) == 1 for n in range(3)))
