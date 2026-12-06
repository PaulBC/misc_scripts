import itertools, sys
from rowstab import solve
for n in range(int(sys.argv[1]), int(sys.argv[2]) + 1):
    hist = {}; worst = None
    for tup in itertools.product('.o', repeat=n):
        w = ''.join(tup)
        if w > w[::-1]: continue
        k = next((k for k in range(0, 7) if solve(w, k) is not None), None)
        hist[k] = hist.get(k, 0) + 1
        if k is None or worst is None or (worst[0] is not None and k > worst[0]): worst = (k, w)
    print(f"width {n}: rows needed above/below -> count {dict(sorted(hist.items(), key=lambda x: (x[0] is None, x[0] or 0)))}; worst {worst}", flush=True)
