"""Stabilizer census: scan uniformly random strips for windows that need many rows below.

Samples long strips uniformly from the two-row windows accepted by a DFA table: by default
below_dfa.txt (no immediate contradiction below); with --dfa exact4_dfa.txt, the two-row strips of
exactly-4 still lifes (every 3x3 window holds 4 live cells). Scans every column for minimal pieces
that cannot be stabilized with 4 rows, then with 5 rows around those, and classifies each such piece:
  needs D rows    (kind "stab"): D rows below, then an empty row, stabilize it; D - 1 do not
  fails at D rows (kind "fail"): not even D consistent rows exist below it
Pieces needing 6 or more rows, or failing at 3 or more, are saved (one JSON line each) with the seed
and position that reproduce them. Top row unchecked, open sides.

examples
  python stab_census.py --minutes 10              # fresh random seed, printed and logged
  python stab_census.py --minutes 10 --seed 7     # the same strips as an earlier run with seed 7
  pypy3 stab_census.py --hours 24 --procs 6
  pypy3 stab_census.py --hours 2 --report-depth 6 --progress 300
  pypy3 stab_census.py --hours 2 --dfa exact4_dfa.txt   # strips cut from exactly-4 still lifes

Needs, in the same folder: stabdfa.py, census.py, sample_table.py, below_dfa.txt (or the --dfa file).
Standard library only, so it runs under PyPy (about 2.7x faster)."""
import argparse, json, os, random, sys, time
import multiprocessing as mp
from sample_table import load
from stabdfa import build
from census import make_check, exists

REACH = 40      # pieces up to this many columns wide are found
DMAX = 9        # classification gives up here (reported as "open")

class NFA:
    """the depth-D stabilization automaton, run as an NFA with a cache of steps"""
    def __init__(self, D, cache_limit):
        S, T = build(D)
        self.T = T; self.full = (1 << (S * S)) - 1; self.memo = {}; self.limit = cache_limit
    def step(self, b0, b1, mask, b2):
        key = (b0, b1, mask, b2)
        r = self.memo.get(key)
        if r is None:
            m = self.T[(b0, b1, b2)]; r = 0; x = mask
            while x:
                low = x & -x; x ^= low
                r |= m.get(low.bit_length() - 1, 0)
            if len(self.memo) >= self.limit: self.memo.clear()
            self.memo[key] = r
        return r
    def accepts(self, w, a, b):
        mask = self.full
        for j in range(a + 2, b + 1):
            mask = self.step(w[j - 2], w[j - 1], mask, w[j])
            if not mask: return False
        return True
    def scan(self, w, lo, hi):
        """leftmost-shortest minimal pieces of w[lo:hi] that cannot be stabilized"""
        s = lo; out = []
        while s + 2 < hi:
            mask = self.full; failed = None
            for j in range(s + 2, hi):
                mask = self.step(w[j - 2], w[j - 1], mask, w[j])
                if not mask: failed = j; break
            if failed is None: break
            a = failed - 2
            while a > s and self.accepts(w, a, failed): a -= 1
            out.append((a, failed)); s = a + 1
        return out

def strip_sampler(T, dead, L):
    """uniform strips of length L (per-length normalised float counts)"""
    C = [{q: (0.0 if q == dead else 1.0) for q in T}]
    for _ in range(L):
        prev = C[-1]; cur = {q: sum(prev[t] for t in T[q]) for q in T}
        m = max(cur.values()); C.append({q: v / m for q, v in cur.items()})
    def draw(rng):
        q, w = 0, []
        for k in range(L, 0, -1):
            weights = [C[k - 1][T[q][x]] for x in range(4)]
            r = rng.random() * sum(weights); x = 0
            while x < 3 and (r >= weights[x] or weights[x] == 0):
                r -= weights[x]; x += 1
            while weights[x] == 0: x -= 1
            w.append(x); q = T[q][x]
        return w
    return draw

def classify(w, tests):
    for D in range(1, DMAX + 1):
        (sc, scand), (cc, ccand) = tests[D]
        if exists(w, sc, scand): return ('stab', D)
        if not exists(w, cc, ccand): return ('fail', D)
    return ('open', DMAX)

def worker(index, seconds, seed, L, cache_limit, progress, queue, dfa):
    T, dead = load(dfa); draw = strip_sampler(T, dead, L); rng = random.Random(seed)
    n4, n5 = NFA(4, cache_limit), NFA(5, cache_limit)
    tests = {D: (make_check(D, 'stab'), make_check(D, 'cons')) for D in range(1, DMAX + 1)}
    queue.put(('ready', index))
    t0 = time.time(); last = t0; strips = 0; cols = 0; hits = 0
    while time.time() - t0 < seconds:
        w = draw(rng); strips += 1; cols += L; seen = set()
        for a, b in n4.scan(w, 0, L):
            lo, hi = max(0, a - REACH), min(L, b + REACH + 1)
            for x, y in n5.scan(w, lo, hi):
                if (x, y) in seen: continue
                seen.add((x, y))
                piece = w[x:y + 1]; kind, depth = classify(piece, tests)
                if kind == 'fail' and depth <= 2: continue
                hits += 1
                queue.put(('hit', {"seed": seed, "draw": strips, "kind": kind, "depth": depth,
                                   "piece_start": x, "piece": piece, "window": w[lo:hi], "strip_length": L, "dfa": os.path.basename(dfa)}))
        if time.time() - last >= progress:
            queue.put(('progress', index, cols, hits)); last = time.time()
    queue.put(('done', index, cols, hits))

def pic(u):
    return ("".join("o" if x & 1 else "." for x in u), "".join("o" if x & 2 else "." for x in u))

def main():
    ap = argparse.ArgumentParser(description="Stabilizer census: hunt for windows needing many rows below.",
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__.split("examples")[1])
    t = ap.add_mutually_exclusive_group()
    t.add_argument('--seconds', type=float, help="how long to sample")
    t.add_argument('--minutes', type=float)
    t.add_argument('--hours', type=float)
    ap.add_argument('--seed', type=int, default=None,
                    help="seed; process i uses SEED*1000+i (default: a fresh random seed, printed and logged)")
    ap.add_argument('--procs', type=int, default=os.cpu_count(), help="worker processes (default: all cores)")
    ap.add_argument('--strip-length', type=int, default=4000, help="columns per sampled strip (default 4000)")
    ap.add_argument('--dfa', default='below_dfa.txt',
                    help="DFA table of the windows to sample (default below_dfa.txt; exact4_dfa.txt for exactly-4 strips)")
    ap.add_argument('--out', default=None,
                    help="hits file, appended to (default stab_census_hits.jsonl, or exact4_census_hits.jsonl with exact4_dfa.txt)")
    ap.add_argument('--report-depth', type=int, default=7,
                    help="print every hit needing at least this many rows as it is found (default 7; 0 = never)")
    ap.add_argument('--progress', type=float, default=60, help="seconds between progress lines (default 60; 0 = none)")
    ap.add_argument('--cache', type=int, default=500_000, help="step-cache entries per automaton (default 500000); larger is a little faster but uses more memory")
    a = ap.parse_args()
    seconds = a.seconds if a.seconds is not None else (a.minutes * 60 if a.minutes is not None else
              (a.hours * 3600 if a.hours is not None else 60))
    progress = a.progress if a.progress > 0 else float('inf')
    if a.out is None:
        a.out = 'exact4_census_hits.jsonl' if 'exact4' in os.path.basename(a.dfa) else 'stab_census_hits.jsonl'
    queue = mp.Queue()
    fresh = a.seed is None
    if fresh: a.seed = random.SystemRandom().randrange(1, 10**6)
    procs = [mp.Process(target=worker, args=(i, seconds, a.seed * 1000 + i, a.strip_length, a.cache, progress, queue, a.dfa))
             for i in range(a.procs)]
    print(f"stabilizer census ({a.dfa}): {a.procs} processes, seed {a.seed}{' (random)' if fresh else ''}, {seconds:.0f} s, strips of {a.strip_length}; "
          f"hits -> {a.out}", flush=True)
    for p in procs: p.start()
    cols = [0] * a.procs; hits_by = [0] * a.procs; done = 0; ready = 0; t_start = None
    tally = {}; deep = 0; last_print = 0.0
    out = open(a.out, 'a')
    try:
        while done < a.procs:
            msg = queue.get()
            if msg[0] == 'ready':
                ready += 1
                if ready == a.procs:
                    t_start = time.time(); print("setup finished, sampling...", flush=True)
            elif msg[0] == 'hit':
                h = msg[1]; out.write(json.dumps(h) + "\n"); out.flush()
                k = (h['kind'], h['depth']); tally[k] = tally.get(k, 0) + 1
                if a.report_depth and h['kind'] in ('stab', 'open') and h['depth'] >= a.report_depth:
                    deep += 1; top, bot = pic(h['piece'])
                    print(f"\n*** needs {h['depth']} rows (width {len(h['piece'])}, seed {h['seed']}, strip {h['draw']}):"
                          f"\n    {top}\n    {bot}\n", flush=True)
            elif msg[0] in ('progress', 'done'):
                cols[msg[1]] = msg[2]; hits_by[msg[1]] = msg[3]
                if msg[0] == 'done': done += 1
                if msg[0] == 'done' and done < a.procs: continue
                if msg[0] == 'progress' and time.time() - last_print < 0.9 * progress: continue
                last_print = time.time()
                el = time.time() - (t_start or time.time())
                rate = sum(cols) / el if el > 0 else 0
                summary = ", ".join(f"{'needs' if k[0] == 'stab' else k[0]} {k[1]}: {n}" for k, n in sorted(tally.items()))
                print(f"[{el / 60:6.1f} min] {sum(cols):,} columns ({rate:,.0f}/s); hits {sum(tally.values())}"
                      + (f" ({summary})" if summary else ""), flush=True)
    except KeyboardInterrupt:
        print("\ninterrupted: stopping workers (hits so far are saved)")
        for p in procs: p.terminate()
    finally:
        out.close()
    for p in procs: p.join()
    summary = ", ".join(f"{'needs' if k[0] == 'stab' else k[0]} {k[1]}: {n}" for k, n in sorted(tally.items()))
    line = (f"{a.dfa}, seed {a.seed}, {a.procs} procs, {seconds:.0f} s, strips {a.strip_length}: {sum(cols):,} columns; "
            f"{sum(tally.values())} hits ({summary or 'none'})")
    with open('stab_census_log.txt', 'a') as f: f.write(line + "\n")
    print("done: " + line)

if __name__ == "__main__":
    main()
