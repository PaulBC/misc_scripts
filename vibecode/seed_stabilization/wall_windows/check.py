"""Checks ./windows with a SAT solver, from the rule of Life alone.  It shares no code with windows.cpp.

  python check.py < longest.txt                                         needs python-sat
  echo 1300302223202023200210221 | ./windows test | python check.py

"no": the filling it gives must be stable, and no filling with the same two edges may have a wall.
"guaranteed": tries 1,000 random fillings, each of which must be replaceable by one with a wall.  That can only show a mistake, not prove there is none.
For each "no" it also prints the longest piece of S-Y crystal, and the longest piece that repeats every 1 to 4 columns, in any two neighbouring rows."""
import itertools, os, random, sys
from pysat.solvers import Cadical153
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'hard_seeds'))
from forcing import crystal_run

K = 6                                                        # rows are 0 = A, 1 = B, 2 to 7 = rows 1 to 6
def setup(window):
    n = len(window); sat = Cadical153(); cell = lambda r, c: r * n + c + 1
    for c, d in enumerate(window): sat.add_clause([cell(0, c) if int(d) & 1 else -cell(0, c)]); sat.add_clause([cell(1, c) if int(d) & 2 else -cell(1, c)])
    for r in range(1, K + 1):                                # rows B to 5 are stable, apart from the two outer columns
        for c in range(1, n - 1):
            around = [cell(r + i, c + j) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j]
            for live in itertools.product((0, 1), repeat=8):
                clause = [-x if on else x for x, on in zip(around, live)]
                if sum(live) == 3: sat.add_clause(clause + [cell(r, c)])
                elif sum(live) != 2: sat.add_clause(clause + [-cell(r, c)])
    walls = [(K + 2) * n + 1 + c for c in range(n - 1)]; want = (K + 2) * n + n
    for c, w in enumerate(walls):
        for r, k in itertools.product((K, K + 1), (c, c + 1)): sat.add_clause([-w, -cell(r, k)])
    sat.add_clause([-want] + walls)
    return sat, want, [cell(r, c) for r in range(2, K + 2) for c in (0, 1, n - 2, n - 1)], [cell(r, c) for r in range(2, K + 2) for c in range(n)]
def repeat(d): return max(p + len(list(itertools.takewhile(lambda i: d[i] == d[i - p], range(s + p, len(d))))) for p in range(1, 5) for s in range(max(1, len(d) - p)))

good = True
for line in sys.stdin:
    window, says, *filling = line.split(); n = len(window); sat, want, edges, below = setup(window)
    if says == 'no':
        live = [int(filling[0][2 * c:2 * c + 2], 8) for c in range(n)]
        values = [(r * n + c + 1) * (1 if live[c] >> (r - 2) & 1 else -1) for r in range(2, K + 2) for c in range(n)]; fixed = [v for v in values if abs(v) in set(edges)]
        ok = sat.solve(values) and not sat.solve(fixed + [want])
        rows = [[int(d) & 1 for d in window], [int(d) >> 1 for d in window]] + [[x >> r & 1 for x in live] for r in range(K)]
        pairs = [''.join(str(a + 2 * b) for a, b in zip(rows[r], rows[r + 1])) for r in range(K + 1)]
        note = f'{n} columns, crystal {crystal_run(window)} in the seed and {max(map(crystal_run, pairs))} in any two rows, short repeat {max(map(repeat, pairs))}'
    elif says == 'guaranteed':
        ok = True; tried = 0
        for _ in range(1000):
            sat.set_phases([random.choice((x, -x)) for x in below])
            if sat.solve([random.choice((x, -x)) for x in random.sample(edges, random.randint(0, 8))]):
                m = set(sat.get_model()); tried += 1; ok = ok and sat.solve([x if x in m else -x for x in edges] + [want])
        note = f'{n} columns, {tried} fillings tried'
    else: ok = not sat.solve(); note = 'no filling'
    good &= ok; print('ok   ' if ok else 'WRONG', window, says, '|', note)
print('all ok' if good else 'SOMETHING IS WRONG')
