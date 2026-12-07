"""Row-by-row forcing below a two-row window (standard library only).

Row k+1 is deduced from rows k-1 and k alone. Each cell of row k whose own value and 8 neighbours in
rows k-1 and k are all known allows only certain combinations of the three cells below it. A cell of
row k+1 is forced if every way of filling row k+1 that meets all these constraints agrees on it (a
forward and a backward pass along the row find exactly these). Unknown cells give no constraints.
Starts from the window itself (top row a, bottom row b, both known); nothing deeper is looked at.

    rows, contradiction = row_forced(window, depth)
window: list of columns (bit 0 = top row, bit 1 = bottom row). rows[i] is row i+1 below the window,
a list over the window's columns of 1 (forced live), 0 (forced dead) or None (unknown)."""

def _ok(alive, n):
    return n in (2, 3) if alive else n != 3

TRIPLES = [(x, y, z) for x in (0, 1) for y in (0, 1) for z in (0, 1)]

def next_row(up, cur):
    """forced cells of the row below `cur` (given `up` above it); None if no row fits"""
    n = len(cur)
    get = lambda row, c: row[c] if 0 <= c < n else None
    allowed = []
    for c in range(n):
        vals = [get(cur, c)] + [get(up, c + d) for d in (-1, 0, 1)] + [get(cur, c - 1), get(cur, c + 1)]
        if any(v is None for v in vals): allowed.append(None); continue
        k = sum(vals[1:])
        allowed.append({t for t in TRIPLES if _ok(vals[0], k + sum(t))})
    fits = lambda c, t: allowed[c] is None or t in allowed[c]
    # states (x[c-1], x[c]); the cells just outside the window's columns are free
    fwd = [{(a, b) for a in (0, 1) for b in (0, 1)}]
    for c in range(n):
        fwd.append({(b, d) for (a, b) in fwd[c] for d in (0, 1) if fits(c, (a, b, d))})
    if not fwd[n]: return None
    bwd = [None] * (n + 1); bwd[n] = fwd[n]
    for c in range(n - 1, -1, -1):
        bwd[c] = {(a, b) for (a, b) in fwd[c] for d in (0, 1) if (b, d) in bwd[c + 1] and fits(c, (a, b, d))}
    out = []
    for c in range(n):
        vals = {b for (a, b) in bwd[c]}
        out.append(vals.pop() if len(vals) == 1 else None)
    return out

def row_forced(window, depth=9):
    rows = [[x & 1 for x in window], [(x >> 1) & 1 for x in window]]
    for _ in range(depth):
        r = next_row(rows[-2], rows[-1])
        if r is None: return rows[2:], True
        rows.append(r)
        if all(v is None for v in r): break
    return rows[2:], False
