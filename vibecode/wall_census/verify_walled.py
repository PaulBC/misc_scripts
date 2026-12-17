"""verify_walled.py -- independent SAT check of walled.c results.  Shares no code with walled.c or with other tools in this project:
the Life rule is encoded directly, by forbidding every 9-cell neighbourhood whose middle cell would change.

Input: a sample file written by  walled WIDTH --sample K SEED FILE  (lines 'viable D A B' and 'dead A B'),
or a dump file written by  walled WIDTH --dump D FILE  (lines 'D A B row row ...').
Checks:
  viable D A B : the empty pair is reached in D new rows (the last two empty), and not in D-1
  dead A B     : for some K up to KMAX, no continuation of K new rows exists at all
In both, the piece is WIDTH columns between dead walls: cells beyond both ends stay dead and are never born.
usage: python verify_walled.py FILE [KMAX]
requires: python-sat (pip install python-sat)"""
import sys, itertools
from pysat.solvers import Cadical153

BAD = []   # neighbourhoods (centre, 8 neighbours) that are not stable under B3/S23
for bits in itertools.product((0, 1), repeat=9):
    centre, nb = bits[4], sum(bits) - bits[4]
    if (centre and nb not in (2, 3)) or (not centre and nb == 3): BAD.append(bits)

def build(A, B, rows, closed):
    """Variables for `rows` new rows below B; with closed=True everything below them is empty.
    The rule is enforced on B and on every new row that has a row below it (the last new row is free unless closed),
    and on the dead cells just outside the piece in those rows."""
    n = len(A); var = {}
    DEAD, LIVE = 'dead', 'live'          # known cells are strings, never confused with variable numbers
    def cell(r, c):                   # r = 0: A, 1: B, 2..rows+1: new rows
        if c < 0 or c >= n: return DEAD
        if r == 0: return LIVE if A[c] else DEAD
        if r == 1: return LIVE if B[c] else DEAD
        if r > rows + 1: return DEAD
        if (r, c) not in var: var[(r, c)] = len(var) + 1
        return var[(r, c)]
    s = Cadical153()
    last = rows + 2 if closed else rows       # rows whose rule is checked: 1 .. last
    for r in range(1, last + 1):
        for c in range(-1, n + 1):
            cells = [cell(r + a, c + b) for a in (-1, 0, 1) for b in (-1, 0, 1)]
            for bad in BAD:
                clause = []; sat = False
                for x, want in zip(cells, bad):
                    if isinstance(x, str):
                        if (x == LIVE) != bool(want): sat = True; break   # a known cell already differs from the bad pattern
                    else:
                        clause.append(-x if want else x)
                if sat: continue
                if not clause: return None                               # a bad pattern among constants: impossible
                s.add_clause(clause)
    return s

def cell_vals(row): return [1 if ch == 'o' else 0 for ch in row]

def closable(A, B, D):
    """Reachable in D steps to the empty pair, as walled.c counts: after D new rows, the last two rows are empty.
    D = 0: A and B are empty.  D = 1: B is empty and an empty row may follow.  D >= 2: D-2 free rows, then empty."""
    if D == 0: return not any(A) and not any(B)
    if D == 1:
        if any(B): return False
        s = build(A, B, 0, closed=True); return s is not None and s.solve()
    s = build(A, B, D - 2, closed=True)
    return s is not None and s.solve()

def continues(A, B, K):
    s = build(A, B, K, closed=False)
    return s is not None and s.solve()

def main():
    path = sys.argv[1]; KMAX = int(sys.argv[2]) if len(sys.argv) > 2 else 30
    ok = bad = 0; deadk = []
    for line in open(path):
        if line.startswith('#') or not line.strip(): continue
        f = line.split()
        if f[0] == 'viable' or f[0].isdigit():
            D, a, b = (int(f[1]), f[2], f[3]) if f[0] == 'viable' else (int(f[0]), f[1], f[2])
            A, B = cell_vals(a), cell_vals(b)
            good = closable(A, B, D) and (D == 0 or not closable(A, B, D - 1))
        elif f[0] == 'dead':
            A, B = cell_vals(f[1]), cell_vals(f[2]); good = False
            for K in range(1, KMAX + 1):
                if not continues(A, B, K): good = True; deadk.append(K); break
        else: continue
        if good: ok += 1
        else: bad += 1; print('MISMATCH:', line.strip())
    print(f'{path}: {ok} confirmed, {bad} mismatches' + (f'; non-viable states end after at most {max(deadk)} rows' if deadk else ''))

if __name__ == '__main__': main()
