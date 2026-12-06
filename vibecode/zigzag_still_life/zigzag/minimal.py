from zig import stabilizable
import itertools
bad = []
for n in range(3, 17):
    for t in itertools.product('TB', repeat=n):
        w = ''.join(t)
        if any(b in w for b in bad): continue
        if not stabilizable(w): bad.append(w)
print(len(bad), "minimal unstabilizable factors (open ends, 2 rows):")
for b in bad: print(" ", b)
