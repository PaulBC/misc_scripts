from auto import step, full
from collections import deque
def shortest_dead(forbid):
    starts = [((a, b), full) for a in 'TB' for b in 'TB']
    par = {s: None for s in starts}; word = {s: s[0][0] + s[0][1] for s in starts}
    q = deque(starts)
    while q:
        s = q.popleft()
        for x in 'TB':
            w = word[s] + x
            if forbid(w[-3:]): continue
            t = step(s, None, x)
            if not t[1]: return w
            if t not in par: par[t] = s; word[t] = w; q.append(t)
print(shortest_dead(lambda tri: tri == 'BTB'))
