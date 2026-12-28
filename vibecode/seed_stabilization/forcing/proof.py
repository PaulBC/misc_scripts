"""Which patterns directly force every row, for ever?  A complete computer proof, for every repeat length.  Standard library only.

Rows run sideways for ever.  A row is DIRECTLY FORCED if no other row could take its place and keep the row just above it stable, given the two
rows above it.

THEOREM.  Let a pattern repeat sideways, with any period.  If 5 rows in a row are directly forced, then those rows and the two above them
are part of an S-Y pattern with at least one S, or its mirror image.  Conversely, an S-Y pattern with at least one S in each repeat directly forces every row for ever.

5 is the best possible number: the repeating seed 01122013201122123 (0 dead, 1 upper cell live, 2 lower, 3 both) directly forces 4 rows and is not S-Y.

An S-Y pattern repeats every 3 rows and is a row of 3 x 3 blocks, S0 S1 S2 S0 ... in this order with any number of Y's before each S, all carrying its number:
     S0 ...   S1 oo.   S2 .oo      Y0 ..o   Y1 oo.   Y2 .o.
        .oo      ...      oo.         .o.      ..o      oo.
        oo.      .oo      ...         oo.      .o.      ..o

METHOD.  A strip is H rows of the pattern.  Read it column by column.  In row r (r = 2 .. H-1, counting from 0) somebody may try to change some cells, keeping
row r-1 stable.  Whether row r-1 is stable at column j depends only on columns j-1, j, j+1, so all that has to be remembered about a change
is what it did in the last two columns.  A change that has done nothing in the last two columns can stop there for good; then row r was not forced.
So a state is: the last two columns of the strip, and for each row r the set of changes still open (each a pair of bits, not both 0).
A pattern whose rows are forced never lets a change stop, and as it repeats it runs round a loop in the finite graph of these states.
Every loop is kept, so every period is covered.  (Start with no changes and go round and round: the open sets only grow, so they settle into a loop.)
Loops of strips of H rows contain loops of strips of H-1 rows, at the top and at the bottom, so the graph can be built up one row at a time.
"""
import itertools, time

def live_ok(cell, neighbours): return neighbours in (2, 3) if cell else neighbours != 3

def stable(above, row, below):
    """Is the middle cell of `row` stable?  Each argument is three cells."""
    return live_ok(row[1], sum(above) + row[0] + row[2] + sum(below))

BITS = list(itertools.product((0, 1), repeat=3))
OPEN = [(0, 1), (1, 0), (1, 1)]
# For three rows of three cells: None if the middle is unstable or a change can stop here; otherwise, for each set of open changes, the next set
RULE = {}
for up in BITS:
    for mid in BITS:
        for low in BITS:
            if not stable(up, mid, low): continue
            for k in range(8):
                changes = {(0, 0)} | {OPEN[i] for i in range(3) if k >> i & 1}
                new, stopped = 0, False
                for (x, y) in changes:
                    for z in (0, 1):
                        if (x, y, z) == (0, 0, 0): continue
                        if stable(up, mid, (low[0] ^ x, low[1] ^ y, low[2] ^ z)):
                            if (y, z) == (0, 0): stopped = True
                            else: new |= 1 << OPEN.index((y, z))
                if not stopped: RULE[up, mid, low, k] = new

def loops(graph):
    """States that lie on a loop, with only the steps inside the same strongly connected part.  Returns the parts.  (Tarjan, without recursion.)"""
    index, low, onstack, stack, parts = {}, {}, set(), [], []
    for root in graph:
        if root in index: continue
        work = [(root, iter(graph[root]))]; index[root] = low[root] = len(index); stack.append(root); onstack.add(root)
        while work:
            v, it = work[-1]
            for w in it:
                if w not in index:
                    index[w] = low[w] = len(index); stack.append(w); onstack.add(w); work.append((w, iter(graph[w]))); break
                if w in onstack: low[v] = min(low[v], index[w])
            else:
                work.pop()
                if work: low[work[-1][0]] = min(low[work[-1][0]], low[v])
                if low[v] == index[v]:
                    part = set()
                    while True:
                        w = stack.pop(); onstack.discard(w); part.add(w)
                        if w == v: break
                    if len(part) > 1 or v in graph[v]: parts.append({x: [y for y in graph[x] if y in part] for x in part})
    return parts

# A state is (a, b, sets): columns a and b as tuples of H cells, top first, and a tuple of H-2 numbers, the open sets for rows 2 .. H-1
def step(state, c):
    a, b, sets = state; new = []
    for r in range(len(sets)):
        k = RULE.get(((a[r], b[r], c[r]), (a[r + 1], b[r + 1], c[r + 1]), (a[r + 2], b[r + 2], c[r + 2]), sets[r]))
        if k is None: return None
        new.append(k)
    return b, c, tuple(new)

def survivors(height):
    cols = list(itertools.product((0, 1), repeat=3))
    states = {(a, b, (k,)) for a in cols for b in cols for k in range(8)}
    graph = {s: [t for c in cols for t in [step(s, c)] if t] for s in states}
    for h in range(3, height + 1):
        parts = loops(graph); print(f'   {h} rows: {len(graph):7,} states tried, {sum(map(len, parts)):6,} on loops', flush=True)
        if h == height: return parts
        inside = {s: t for p in parts for s, t in p.items()}
        # taller strips: a loop state of rows 0 .. h-1 with a loop state of rows 1 .. h that agrees with it
        by_top = {}
        for (a, b, k) in inside: by_top.setdefault((a[:-1], b[:-1], k[:-1]), []).append((a[-1], b[-1], k[-1]))
        join = lambda s: [((s[0] + (x,)), (s[1] + (y,)), s[2] + (z,)) for x, y, z in by_top.get((s[0][1:], s[1][1:], s[2][1:]), ())]
        states = {t for s in inside for t in join(s)}
        graph = {}
        for s in states:
            top = (s[0][:-1], s[1][:-1], s[2][:-1]); out = []
            for t in inside[top]:
                for x in (0, 1):
                    n = step(s, t[1] + (x,))
                    if n and n in states: out.append(n)
            graph[s] = out

S = [('...', '.oo', 'oo.'), ('oo.', '...', '.oo'), ('.oo', 'oo.', '...')]
Y = [('..o', '.o.', 'oo.'), ('oo.', '..o', '.o.'), ('.o.', 'oo.', '..o')]
def sy(height, mirror):
    """The S-Y patterns as a graph: node -> list of (column of `height` cells, next node).  A node (n,) means the next S must be S_n."""
    g = {}
    for n in range(3):
        for name, block, after in (('S', S[n], (n + 1) % 3), ('Y', Y[n], n)):
            col = [tuple(int(block[r % 3][c] == 'o') for r in range(height)) for c in range(3)]
            for u, x, v in (((n,), col[0], (name, n, 1)), ((name, n, 1), col[1], (name, n, 2)), ((name, n, 2), col[2], (after,))): g.setdefault(u, []).append((x, v))
    if mirror:
        back = {}
        for u in g:
            for x, v in g[u]: back.setdefault(v, []).append((x, u))
        return back
    return g

def is_sy(part, g):
    """Is every endless path of `part` an S-Y pattern?  Follows all places in g where the path could be."""
    first = next(iter(part)); todo = [(first, frozenset(g))]; seen = set(todo)
    while todo:
        s, places = todo.pop()
        for t in part[s]:
            p = frozenset(v for u in places for x, v in g[u] if x == t[1])
            if not p: return False
            if (t, p) not in seen: seen.add((t, p)); todo.append((t, p))
    return True

def solutions_differ(rows):
    """rows: two rows of a repeating pattern, as lists of cells.  Is there more than one endless next row that keeps the second one stable?"""
    a, b = rows; n = len(a); pairs = list(itertools.product((0, 1), repeat=2))
    three = lambda row, j: (row[(j - 1) % n], row[j % n], row[(j + 1) % n]); ok = lambda j, x, y, z: stable(three(a, j), three(b, j), (x, y, z))
    # good[j]: the choices for cells j-1, j that can be continued for ever in both directions
    good = [set(pairs) for _ in range(n)]
    while True:
        new = [{(x, y) for x, y in good[j] if any(ok(j, x, y, z) and (y, z) in good[(j + 1) % n] for z in (0, 1)) and any(ok(j - 1, w, x, y) and (w, x) in good[j - 1] for w in (0, 1))} for j in range(n)]
        if new == good: break
        good = new
    return any(len(g) > 1 for g in good)

def main():
    t0 = time.time(); H = 7; ok = True
    print('1. Loops of strips in which rows 2 and below cannot be changed over any finite stretch')
    parts = survivors(H); rest = []; kinds = []
    for p in parts:
        if is_sy(p, sy(H, False)): kinds.append('S-Y')
        elif is_sy(p, sy(H, True)): kinds.append('mirror')
        else: rest.append(p)
    print(f'2. {kinds.count("S-Y")} parts are S-Y patterns, {kinds.count("mirror")} are mirror images, {len(rest)} are left')
    for p in rest:
        if any(len(t) != 1 for t in p.values()): ok = False; print('   NOT a single repeat:', len(p), 'states'); continue
        s = next(iter(p)); strip = [s[1]]; t = p[s][0]
        while t != s: strip.append(t[1]); t = p[t][0]
        rows = [[c[r] for c in strip] for r in range(H)]
        if not any(solutions_differ(rows[r:r + 2]) for r in range(H - 2)): ok = False; print('   STILL FORCED:', [''.join('.o'[x] for x in r) for r in rows])
    print(f'   each of those is one repeating strip (lengths {sorted({len(p) for p in rest})}) with a row that can be replaced as a whole' if ok else '   FAILED')
    # converse
    good = True
    for mirror in (False, True):
        g = sy(6, mirror)
        # follow every change along every S-Y pattern: it must die at the next S, and can never stop by itself
        paths = {}
        for u in g:
            for x, v in g[u]:
                for y, w in g[v]: paths.setdefault((u, v, w), (x, y))
        for r in range(1, 4):
            tri = lambda x, y, z, i: (x[i], y[i], z[i])
            edges = {(u, v, w, d): [] for (u, v, w) in paths for d in [(0, 0)] + OPEN}
            for (u, v, w, d) in edges:
                x, y = paths[u, v, w]
                for z, q in g[w]:
                    good &= stable(tri(x, y, z, r - 1), tri(x, y, z, r), tri(x, y, z, r + 1))
                    for e in (0, 1):
                        lo = (x[r + 1] ^ d[0], y[r + 1] ^ d[1], z[r + 1] ^ e)
                        if stable(tri(x, y, z, r - 1), tri(x, y, z, r), lo): edges[u, v, w, d].append((v, w, q, (d[1], e)))
            # a change that begins and later stops
            begun = [t for s in edges if s[3] == (0, 0) for t in edges[s] if t[3] != (0, 0)]; seen = set(begun)
            while begun:
                for t in edges[begun.pop()]:
                    if t[3] == (0, 0): good = False
                    elif t not in seen: seen.add(t); begun.append(t)
            # a change that goes on for ever, in either direction, runs round a loop in the end; no such loop may go through an S
            for p in loops({s: [t for t in edges[s] if t[3] != (0, 0)] for s in edges if s[3] != (0, 0)}):
                if any(n[0] == 'S' for s in p for n in s[:3]): good = False
    print('3. Conversely, in every S-Y pattern no change can stop once begun, and none can go on for ever past S blocks:', good)
    print('PROVED' if ok and good else 'NOT PROVED', f'({time.time() - t0:.0f} s)')

if __name__ == '__main__': main()
