import random, time
from zigD import stab
rng = random.Random(7); t0 = time.time(); stats = {}; ex = {}
while time.time() - t0 < 500:
    w = ''; t = rng.choice('TB')
    while len(w) < 30:
        w += t * rng.choice([1, 1, 1, 2, 3, 4]); t = 'B' if t == 'T' else 'T'
    w = w[:30]
    D = next((D for D in (2, 3, 4) if stab(w, D)), '>4')
    stats[D] = stats.get(D, 0) + 1; ex.setdefault(D, w)
print(stats, ex)
