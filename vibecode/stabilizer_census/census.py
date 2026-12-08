"""Backtracking test: can D rows below a window be filled in (used by stab_census.py)?
make_check(D, 'stab'): D rows, then an empty row, every cell below the top window row checked.
make_check(D, 'cons'): D rows, the last of them unchecked (is it consistent so far?).
exists(window, check, candidates): search the rows below column by column (open sides)."""
import sys
def ok(a, n): return n in (2, 3) if a else n != 3
def make_check(D, mode, cache_limit=300_000):
    """mode 'stab': D rows then an empty row, all checked. mode 'cons': D rows, the last one unchecked.
    Results are cached; the cache is emptied whenever it reaches cache_limit entries, so memory stays bounded."""
    H = 2 + D; cache = {}
    top = H + 1 if mode == 'stab' else H - 1          # rows 1 .. top-1 are checked
    def check(b3, s3):
        key = (b3, s3)
        r = cache.get(key)
        if r is None:
            col = [[b3[i] & 1, (b3[i] >> 1) & 1] + [(s3[i] >> k) & 1 for k in range(D)] + [0] for i in range(3)]
            r = True
            for row in range(1, top):
                n = sum(col[i][row + dr] for i in range(3) for dr in (-1, 0, 1)
                        if 0 <= row + dr <= H and not (i == 1 and dr == 0))
                if not ok(col[1][row], n): r = False; break
            if len(cache) >= cache_limit: cache.clear()
            cache[key] = r
        return r
    cand = sorted(range(1 << D), key=lambda x: (x.bit_length(), bin(x).count('1')))
    return check, cand
def exists(w, check, cand):
    n = len(w); dead = set()
    sys.setrecursionlimit(10000)
    def dfs(j, p, q):
        if j == n - 1: return True
        for r in cand:
            if (j + 1, q, r) in dead: continue
            if check((w[j-1], w[j], w[j+1]), (p, q, r)):
                if dfs(j + 1, q, r): return True
                dead.add((j + 1, q, r))
        return False
    return any(dfs(1, p, q) for p in cand for q in cand)
