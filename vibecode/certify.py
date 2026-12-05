"""Readable certificates for two-row boundaries.

    python certify.py TOP BOTTOM [--rows N] [--margin M] [--stab D]

TOP and BOTTOM are strings over o . ? (live, dead, unknown). Nothing is
assumed above the boundary: the top row is only checked for overcrowding.
The sides are open: the outermost columns are not checked.

First it searches for a way the boundary can be stabilized below
within D rows (everything dead after that); if so it prints a stabilization.
Otherwise it proves the boundary impossible within N rows below, with
single-cell deductions, each justified by one cell's rule and citing the
earlier steps it uses, and case splits when deduction alone stalls. Every
branch ends at a cell whose rule cannot be satisfied.
"""
import argparse, itertools, sys

class Search:
    """Backtracking search with single-cell deductions. Cells are (row, col);
    `rules` lists the cells whose Life rule is enforced (row 0: overcrowding only).
    Deductions use a work queue: only rules next to a changed cell are re-checked."""
    def __init__(self, H, W, rules, span=None):
        self.H, self.W = H, W
        self.rules = rules
        self.span = span            # (lo, hi): prefer splitting on cells in these columns
        self.nb = {}
        for i in range(H):
            for j in range(W):
                self.nb[(i, j)] = [(i+a, j+b) for a in (-1,0,1) for b in (-1,0,1)
                                   if (a,b) != (0,0) and 0 <= i+a < H and 0 <= j+b < W]
        self.scope = {p: [p] + self.nb[p] for p in rules}
        self.watch = {}
        for p in rules:
            for q in self.scope[p]: self.watch.setdefault(q, []).append(p)
    def ok(self, p, cur, k):
        if p[0] == 0: return not (cur == 1 and k >= 4)
        return (1 if k == 3 or (cur and k == 2) else 0) == cur
    def check(self, p, val):
        """returns None if the rule cannot hold, else a list of forced (cell, value)"""
        cells = self.scope[p]
        unk = [q for q in cells if q not in val]
        if len(unk) > 9: return []
        and_ = or_ = None
        nbp = self.nb[p]
        for bits in itertools.product((0,1), repeat=len(unk)):
            a = dict(zip(unk, bits))
            cur = val[p] if p in val else a[p]
            k = 0
            for q in nbp: k += val[q] if q in val else a[q]
            if self.ok(p, cur, k):
                if and_ is None: and_ = list(bits); or_ = list(bits)
                else:
                    for t in range(len(bits)): and_[t] &= bits[t]; or_[t] |= bits[t]
        if and_ is None: return None
        return [(q, and_[t]) for t, q in enumerate(unk) if and_[t] == or_[t]]
    def propagate(self, val, queue):
        queue = list(queue); inq = set(queue)
        while queue:
            p = queue.pop(); inq.discard(p)
            forced = self.check(p, val)
            if forced is None: return False
            for q, b in forced:
                if q in val: continue
                val[q] = b
                for r in self.watch.get(q, ()):
                    if r not in inq: inq.add(r); queue.append(r)
        return True
    def solve(self, val, queue=None):
        val = dict(val)
        if not self.propagate(val, self.rules if queue is None else queue): return None
        best = None
        for p in self.rules:
            n = 0; first = None
            for q in self.scope[p]:
                if q not in val:
                    n += 1
                    if first is None: first = q
            if n:
                outside = 0 if self.span is None or self.span[0] <= first[1] <= self.span[1] else 1
                key = (outside, n, p[0])
                if best is None or key < best[0]: best = (key, first)
        if best is None:
            for i in range(self.H):
                for j in range(self.W): val.setdefault((i, j), 0)
            return val
        q = best[1]
        for b in (0, 1):
            v2 = dict(val); v2[q] = b
            r = self.solve(v2, self.watch.get(q, ()))
            if r is not None: return r
        return None

def stabilization(top, bot, D, m):
    """Stabilize below within D rows (then dead); top row open, sides open."""
    W = len(top) + 2 * m; H = 2 + D + 1
    rules = [(i, j) for i in range(H) for j in range(1, W - 1)]
    val = {(H - 1, j): 0 for j in range(W)}
    for j in range(len(top)):
        for i, row in ((0, top), (1, bot)):
            if row[j] != "?": val[(i, m + j)] = 1 if row[j] == "o" else 0
    sol = Search(H, W, rules, span=(m, m + len(top) - 1)).solve(val)
    if sol is None: return None
    rows = ["".join("o" if sol[(i, j)] else "." for j in range(W)) for i in range(H)]
    while rows and set(rows[-1]) == {"."}: rows.pop()
    return rows

ROOT_CACHE = {}

def _sat_grid(top, bot, H, W, m, rule_rows, fixed):
    """CNF for a grid of H rows: rows in rule_rows are checked (row 0 only for
    overcrowding), the outermost columns unchecked; `fixed` maps cells to 0/1."""
    from pysat.solvers import Cadical153
    v = lambda i, j: i * W + j + 1; S = Cadical153()
    for i in rule_rows:
        for j in range(1, W - 1):
            nb = [v(i+a, j+b) for a in (-1,0,1) for b in (-1,0,1) if (a,b) != (0,0) and 0 <= i+a < H]
            x = v(i, j)
            for bits in itertools.product((0,1), repeat=len(nb)+1):
                k = sum(bits[1:])
                bad = (bits[0] == 1 and k >= 4) if i == 0 else ((1 if k == 3 or (bits[0] and k == 2) else 0) != bits[0])
                if bad: S.add_clause([(-y if b else y) for y, b in zip([x]+nb, bits)])
    for (i, j), b in fixed.items(): S.add_clause([v(i, j)] if b else [-v(i, j)])
    return S, v

def stabilization_sat(top, bot, D, m):
    W = len(top) + 2 * m; H = 2 + D + 1
    fixed = {(H - 1, j): 0 for j in range(W)}
    for j in range(len(top)):
        for i, row in ((0, top), (1, bot)):
            if row[j] != "?": fixed[(i, m + j)] = 1 if row[j] == "o" else 0
    S, v = _sat_grid(top, bot, H, W, m, range(H), fixed)
    if not S.solve(): return None
    mdl = set(l for l in S.get_model() if l > 0)
    rows = ["".join("o" if v(i, j) in mdl else "." for j in range(W)) for i in range(H)]
    while rows and set(rows[-1]) == {"."}: rows.pop()
    return rows

USE_SAT = False

class Proof:
    def __init__(self, top, bot, N, m):
        self.top, self.bot, self.N, self.m = top, bot, N, m
        self.W = len(top) + 2 * m; self.H = 2 + N          # last row unchecked
        self.lines = []; self.step = 0; self.maxsplit = 12; self.trace = []; self.leaves = []; self.assumed = []
    def name(self, p):
        return f"r{p[0]+1}c{p[1]-self.m+1}"
    def inb(self, p): return 0 <= p[0] < self.H and 0 <= p[1] < self.W
    def nbh(self, p):
        i, j = p
        return [(i+a, j+b) for a in (-1,0,1) for b in (-1,0,1) if (a,b) != (0,0)]
    def checked(self):
        for i in range(self.H - 1):
            for j in range(1, self.W - 1): yield (i, j)
    def rule_ok(self, p, cur, k):
        if p[0] == 0: return not (cur == 1 and k >= 4)        # top row: overcrowding only
        return (1 if k == 3 or (cur and k == 2) else 0) == cur
    def describe(self, p, val):
        cur = val.get(p)
        known = sum(1 for q in self.nbh(p) if val.get(q) == 1)
        state = {1: "live", 0: "dead", None: "undetermined"}[cur]
        if p[0] == 0: need = "must not be overcrowded"
        elif cur == 1: need = "needs 2 or 3 live neighbours"
        elif cur == 0: need = "must not have exactly 3"
        else: need = "must be stable"
        return f"{self.name(p)} is {state} with {known} live neighbour{'s' if known != 1 else ''} so far and {need}"
    def explain(self, p, q, b, val):
        cur = val.get(p)
        nb = [c for c in self.nbh(p) if self.inb(c)]
        k = sum(1 for c in nb if val.get(c) == 1)
        u = sum(1 for c in nb + [p] if self.inb(c) and c not in val)
        P = self.name(p)
        if q == p:
            return f"{P} has {k} live neighbours, so only {'live' if b else 'dead'} is stable"
        if p[0] == 0 and not b:
            return f"{P} (top row, nothing assumed above) is live with {k} live neighbours; another would overcrowd it"
        if cur == 1 and k == 3 and not b:
            return f"{P} is live and already has 3 live neighbours, so its other neighbours must be dead"
        if cur == 1 and b and k < 2:
            if u == 1:
                return f"{P} is live with only {k} live neighbour{'s' if k != 1 else ''} and needs 2 or 3; this is its only undetermined neighbour"
            return (f"{P} is live with only {k} live neighbour{'s' if k != 1 else ''} and needs 2 or 3; "
                    f"of its {u} undetermined neighbours, every workable choice includes this one")
        if cur == 0 and k == 3 and b:
            return f"{P} is dead with 3 live neighbours, so it needs a 4th to avoid a birth; this is the only neighbour left that can supply it"
        if cur == 0 and k == 2 and not b:
            return f"{P} is dead with 2 live neighbours; making this one live would give it exactly 3 and a birth"
        if cur == 0 and k == 3 and not b:
            return f"{P} is dead with 3 live neighbours; every way to add the needed 4th leaves this one dead"
        return (f"{P} is {'live' if cur == 1 else 'dead' if cur == 0 else 'undetermined'} with {k} live neighbours; "
                f"every stable completion of its neighbourhood has this cell {'live' if b else 'dead'}")
    def picture(self, val, bad, assumed=()):
        marks = {q: ("+" if b else "-") for q, b in assumed}
        out = []
        for i in range(self.H):
            s = ""
            for j in range(self.W):
                c = (i, j)
                if c == bad: s += "X"
                elif c in marks: s += marks[c]
                elif c in val:
                    given = i < 2 and self.m <= j < self.m + len(self.top) and (self.top if i == 0 else self.bot)[j-self.m] != "?"
                    s += ("O" if val[c] else ".") if given else ("o" if val[c] else ",")
                else: s += "?"
            out.append(f"  {s}   row {i+1}")
        return "\n".join(out)
    def propagate(self, val, why, indent):
        """single-cell deductions with a work queue; returns failing cell or None"""
        if not hasattr(self, "_watch"):
            self._rules = list(self.checked())
            self._scope = {p: [p] + [q for q in self.nbh(p) if self.inb(q)] for p in self._rules}
            self._watch = {}
            for p in self._rules:
                for q in self._scope[p]: self._watch.setdefault(q, []).append(p)
        queue = list(reversed(self._rules)); inq = set(queue)
        while queue:
            p = queue.pop(); inq.discard(p)
            cells = self._scope[p]
            unk = [q for q in cells if q not in val]
            if len(unk) > 10: continue
            opts = []
            for bits in itertools.product((0,1), repeat=len(unk)):
                a = dict(zip(unk, bits)); g = lambda q: val.get(q, a.get(q)) if self.inb(q) else 0
                k = sum(g(q) for q in self.nbh(p))
                if self.rule_ok(p, g(p), k): opts.append(bits)
            if not opts:
                used = [why[q] for q in cells if q in why]
                cite = f" (uses steps {', '.join(map(str, sorted(set(used))))})" if used else ""
                self.lines.append(f"{indent}CONTRADICTION: {self.describe(p, val)}, and no setting of "
                                  f"its undetermined neighbours works{cite}.")
                self.lastval = dict(val); self.lastbad = p
                self.leaves.append((dict(val), p, list(self.assumed), len(self.lines) - 1))
                return p
            for t, q in enumerate(unk):
                vs = {o[t] for o in opts}
                if len(vs) == 1 and q not in val:
                    b = vs.pop()
                    used = [why[c] for c in cells if c in why and c != q]
                    self.step += 1
                    cite = f" [uses {', '.join(map(str, sorted(set(used))))}]" if used else ""
                    self.lines.append(f"{indent}{self.step}. {self.name(q)} {'live' if b else 'dead'}: "
                                      f"{self.explain(p, q, b, val)}{cite}")
                    val[q] = b; why[q] = self.step
                    self.trace.append((self.step, q, b, p))
                    for r in self._watch.get(q, ()):
                        if r not in inq: inq.add(r); queue.append(r)
        return None
    def sat_ok(self, val):
        """is the current partial assignment still consistent (within these rows)?"""
        key = (self.top, self.bot, self.N, self.m, tuple(sorted(val.items())))
        if key not in ROOT_CACHE:
            if USE_SAT:
                S, v = _sat_grid(self.top, self.bot, self.H, self.W, self.m, range(self.H - 1), val)
                ROOT_CACHE[key] = S.solve()
            else:
                S = Search(self.H, self.W, list(self.checked()), span=(self.m, self.m + len(self.top) - 1))
                ROOT_CACHE[key] = S.solve(val) is not None
        return ROOT_CACHE[key]
    def choose_near(self, val):
        strat = getattr(self, "strategy", 0)
        if strat in (2, 3): lo, hi = self.m, self.m + len(self.top) - 1
        else: lo, hi = self.m - 1, self.m + len(self.top)
        best = None
        for p in self.checked():
            cells = [p] + [q for q in self.nbh(p) if self.inb(q)]
            unk = [q for q in cells if q not in val and lo <= q[1] <= hi]
            if not unk: continue
            row = min(q[0] for q in unk) if strat in (0, 2) else -max(q[0] for q in unk)
            key = (len([q for q in cells if q not in val]), row)
            pick = min(unk) if strat in (0, 2) else max(unk)
            if best is None or key < best[0]: best = (key, pick)
        return best[1] if best else None
    def choose(self, val):
        # branch on the undetermined cell appearing in the most constrained rule
        best = None
        for p in self.checked():
            unk = [q for q in [p] + self.nbh(p) if self.inb(q) and q not in val]
            known = sum(1 for q in [p] + self.nbh(p) if q in val)
            if 0 < len(unk) and (best is None or (len(unk), -known) < best[0]):
                best = ((len(unk), -known), unk[0])
        return best[1] if best else None
    def prove(self, val, why, indent="", depth=0):
        if self.propagate(val, why, indent): return True
        if depth == 0: self.presplit = dict(val)
        if depth > self.maxsplit: return False
        # Checked once, before the first split: if the starting position is already
        # contradictory then so is every branch below it, since branches only add cells.
        if depth == 0 and self.sat_ok(val): return False
        q = self.choose_near(val) or self.choose(val)
        if q is None: return False
        for b in (1, 0):
            self.lines.append(f"{indent}Case {self.name(q)} {'live' if b else 'dead'}:")
            v2, w2 = dict(val), dict(why)
            self.step += 1; v2[q] = b; w2[q] = self.step
            self.lines.append(f"{indent}  {self.step}. assume {self.name(q)} {'live' if b else 'dead'}")
            self.assumed.append((q, b))
            ok = self.prove(v2, w2, indent + "  ", depth + 1)
            self.assumed.pop()
            if not ok: return False
        return True
    def run(self):
        val = {}; why = {}
        for j in range(len(self.top)):
            for i, row in ((0, self.top), (1, self.bot)):
                if row[j] != "?": val[(i, self.m + j)] = 1 if row[j] == "o" else 0
        return self.prove(val, why)

# The forum's code tags, built from pieces so that this source file never contains
# them literally and can itself be posted inside a code block.
CODE_OPEN = "[" + "code]"
CODE_CLOSE = "[" + "/" + "code]"

def to_phpbb(header, picture_caption, picture, steps, footer=None):
    """header: list of lines; picture: list of lines (shown in a code box);
    steps: proof lines with two-space indentation per case level."""
    out = list(header)
    if picture:
        out.append(picture_caption)
        out.append(CODE_OPEN + "\n" + "\n".join(l.strip() for l in picture) + "\n" + CODE_CLOSE)
    if steps:
        open_lists = 0
        for l in steps:
            d = (len(l) - len(l.lstrip(" "))) // 2; s = l.strip()
            if s.startswith("Case "):
                while open_lists > d + 1: out.append("[/list]"); open_lists -= 1
                if open_lists < d + 1: out.append("[list]"); open_lists += 1
                out.append(f"[*][b]{s}[/b]")
                continue
            while open_lists > d: out.append("[/list]"); open_lists -= 1
            if s.startswith("CONTRADICTION:"):
                s = "[b]Contradiction:[/b]" + s[len("CONTRADICTION:"):]
            out.append(s)
        while open_lists > 0: out.append("[/list]"); open_lists -= 1
    if footer: out += footer
    return "\n".join(out)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("top", nargs="?"); ap.add_argument("bottom", nargs="?")
    ap.add_argument("--batch", metavar="FILE",
                    help="quick verdicts for many boundaries: one 'TOP BOTTOM' pair per line ('-' = stdin)")
    ap.add_argument("--rows", type=int, default=6, help="rows below used in the proof")
    ap.add_argument("--margin", type=int, default=3)
    ap.add_argument("--stab", type=int, default=6, help="depth tried for a stabilization")
    ap.add_argument("--phpbb", action="store_true", help="format the output for a phpBB forum post")
    ap.add_argument("--quick", action="store_true",
                    help="only print the verdict: the depth of the contradiction, or the stabilization depth")
    ap.add_argument("--sat", action="store_true",
                    help="use a SAT solver (python-sat) for the searches; same output, faster")
    ap.add_argument("--verbose", action="store_true",
                    help="also print the numbered steps of the certificate")
    a = ap.parse_args()
    if a.sat:
        USE_SAT = True
        stabilization = stabilization_sat
    def verdict(top, bot):
        for N in range(1, a.rows + 1):
            R = Proof(top, bot, N, a.margin)
            root = {}
            for j in range(len(top)):
                for i, row in ((0, top), (1, bot)):
                    if row[j] != "?": root[(i, a.margin + j)] = 1 if row[j] == "o" else 0
            if not R.sat_ok(root): return f"impossible depth {N}"
        for D in range(1, a.stab + 1):
            if stabilization(top, bot, D, a.margin): return f"stabilizable rows {D}"
        return "undecided"
    if a.batch:
        src = sys.stdin if a.batch == "-" else open(a.batch)
        for line in src:
            f = line.split()
            if len(f) >= 2: print(f"{f[0]} {f[1]} {verdict(f[0], f[1])}", flush=True)
        sys.exit()
    if a.quick:
        print(f"{a.top} {a.bottom} {verdict(a.top, a.bottom)}"); sys.exit()
    if a.quick:
        for N in range(1, a.rows + 1):
            R = Proof(a.top, a.bottom, N, a.margin)
            root = {}
            for j in range(len(a.top)):
                for i, row in ((0, a.top), (1, a.bottom)):
                    if row[j] != "?": root[(i, a.margin + j)] = 1 if row[j] == "o" else 0
            if not R.sat_ok(root):
                print(f"{a.top} {a.bottom} impossible depth {N}"); sys.exit()
        for D in range(1, a.stab + 1):
            if stabilization(a.top, a.bottom, D, a.margin):
                print(f"{a.top} {a.bottom} stabilizable rows {D}"); sys.exit()
        print(f"{a.top} {a.bottom} undecided"); sys.exit()
    intro = ["Columns are numbered from the first boundary column; rows from the top boundary row.",
             "Nothing is assumed above row 1; the sides are open."]
    if not a.phpbb:
        print("\n".join(intro) + "\n")
    for N in range(1, a.rows + 1):
        best = None
        R = Proof(a.top, a.bottom, N, a.margin)
        root = {}
        for j in range(len(a.top)):
            for i, row in ((0, a.top), (1, a.bottom)):
                if row[j] != "?": root[(i, a.margin + j)] = 1 if row[j] == "o" else 0
        if R.sat_ok(root): continue                 # no contradiction within N rows yet
        for strat in (0, 1, 2, 3):
            Q = Proof(a.top, a.bottom, N, a.margin); Q.strategy = strat
            if Q.run() and (best is None or len(Q.lines) < len(best.lines)): best = Q
        P = best
        if P is not None:
            split = any(l.lstrip().startswith("Case") for l in P.lines)
            verdict = f"Impossible: certificate using {N} row(s) below."
            if not split:
                cap = "Forced cells (O/. given, o/, forced, ? undetermined, X = the cell whose rule fails):"
                pic = P.picture(P.lastval, P.lastbad)
            else:
                cap = ("Cells forced before the first case split (O/. given, o/, forced, ? undetermined); "
                       "each case below then ends in its own contradiction:")
                pic = P.picture(P.presplit, None)
            if a.phpbb:
                hdr = [f"[b]Boundary[/b] {a.top} / {a.bottom}", "", " ".join(intro), "", f"[b]{verdict}[/b]", ""]
                footer = []
                if split:
                    footer.append("")
                    footer.append("[b]Each branch at its contradiction[/b] (+/- assumed live/dead, X = the cell whose rule fails):")
                    for val_, bad_, asm, li in sorted(P.leaves, key=lambda t: (-t[1][0], -len(t[0]))):
                        desc = ", ".join(f"{P.name(q)} {'live' if b else 'dead'}" for q, b in asm)
                        footer.append(f"Branch: {desc}")
                        footer.append(CODE_OPEN + "\n" + "\n".join(l.strip() for l in P.picture(val_, bad_, asm).split("\n")) + "\n" + CODE_CLOSE)
                steps = P.lines if a.verbose else []
                print(to_phpbb(hdr, cap, pic.split("\n"), steps, footer))
            else:
                print(verdict + "\n"); print(cap); print(pic)
                if a.verbose:
                    print(); print("\n".join(P.lines))
                if split:
                    print("\nEach branch at its contradiction (+/- assumed live/dead, X = the cell whose rule fails):")
                    for val_, bad_, asm, li in sorted(P.leaves, key=lambda t: (-t[1][0], -len(t[0]))):
                        desc = ", ".join(f"{P.name(q)} {'live' if b else 'dead'}" for q, b in asm)
                        print(f"\nBranch: {desc}")
                        print(P.picture(val_, bad_, asm))
            break
    else:
        for D in range(1, a.stab + 1):
            s = stabilization(a.top, a.bottom, D, a.margin)
            if s:
                msg = (f"Stabilizable below with {D} added row(s), dead after that "
                       f"(top row open, sides open). One stabilization:")
                if a.phpbb:
                    print(to_phpbb([f"[b]Boundary[/b] {a.top} / {a.bottom}", "", msg], "", s, []))
                else:
                    print(msg); print("\n".join(s))
                sys.exit()
        print(f"No certificate within {a.rows} rows below and no stabilization within {a.stab}.")
