"""Does the rule cover a seed?  And as an independent test, can it really be finished in 8 rows?

  python seeds.py 0123001 ...          says if each seed (digits 0-3) is covered, and which windows are banned if not
  python seeds.py --test 200           draws random seeds that the rule covers and finishes each with a SAT solver (needs python-sat), from the rule of Life alone"""
import itertools, os, random, sys
SEE, ROWS = 10, 8
TEXT = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'banned_10.txt')).read().strip()
def is_banned(window): n = int(window, 4); return int(TEXT[n // 4], 16) >> n % 4 & 1
def banned_in(seed): s = '0' * SEE + seed + '0' * SEE; return [w for w in (s[i:i + SEE] for i in range(len(s) - SEE + 1)) if is_banned(w)]

def finishes(seed, rows=ROWS):
    from pysat.solvers import Cadical153
    side = 10; n = len(seed) + 2 * side; height = rows + 4; cell = lambda r, c: r * n + c + 1; sat = Cadical153()          # row 0 is A, row 1 is B
    for c in range(n):
        d = int(seed[c - side]) if 0 <= c - side < len(seed) else 0
        sat.add_clause([cell(0, c) if d & 1 else -cell(0, c)]); sat.add_clause([cell(1, c) if d & 2 else -cell(1, c)])
        for r in range(2, height):
            if r > rows + 1 or c in (0, n - 1): sat.add_clause([-cell(r, c)])
    for r in range(1, height - 1):
        for c in range(1, n - 1):
            near = [cell(r + i, c + j) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j]
            for live in itertools.product((0, 1), repeat=8):
                if sum(live) != 2: sat.add_clause([-x if on else x for x, on in zip(near, live)] + [cell(r, c) if sum(live) == 3 else -cell(r, c)])
    return sat.solve()

if __name__ == '__main__':
    if sys.argv[1:2] == ['--test']:
        want = int(sys.argv[2]); done = 0; longest = 0
        while done < want:
            s = '0' * SEE; end = SEE + random.randint(5, 60)
            while len(s) < end:
                next_ = [d for d in '0123' if not is_banned(s[1 - SEE:] + d)]
                if not next_: break
                s += random.choice(next_)
            s = s[SEE:]
            if banned_in(s): continue
            if not finishes(s): print('COUNTEREXAMPLE', s); sys.exit(1)
            done += 1; longest = max(longest, len(s))
        print(f'{done} covered seeds of up to {longest} columns, all finished in {ROWS} rows')
    else:
        for seed in sys.argv[1:]:
            bad = banned_in(seed); print(seed, 'covered: it can be finished in 8 rows' if not bad else 'not covered, because of ' + ' '.join(bad[:5]) + (' ...' if len(bad) > 5 else ''))
