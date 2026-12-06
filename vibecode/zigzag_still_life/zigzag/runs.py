from zig import stabilizable, periodic_ok
import itertools, re
cols = list(itertools.product((0, 1), repeat=2))
def runs(w): return [len(m.group()) for m in re.finditer(r'T+|B+', w)]
def words_minrun(n, k):
    out = []
    for t in itertools.product('TB', repeat=n):
        w = ''.join(t); r = runs(w)
        if len(r) <= 2 or min(r[1:-1]) >= k: out.append(w)
    return out
for k in (2, 3):
    for n in (16, 20):
        bad = [w for w in words_minrun(n, k) if not stabilizable(w)]
        print(f"interior runs >= {k}, length {n}: {len(bad)} unstabilizable", bad[:5])
# which single-letter runs are the problem? T-singletons vs B-singletons
for name, pat in (("no single T", r'BTB'), ("no single B", r'TBT')):
    bad = []
    for t in itertools.product('TB', repeat=16):
        w = ''.join(t)
        if re.search('(?=' + pat + ')', w): continue
        if not stabilizable(w): bad.append(w)
    print(name, "length 16:", len(bad), bad[:4])
