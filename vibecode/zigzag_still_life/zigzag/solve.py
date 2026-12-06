import itertools, sys
from zig import colcheck
cols = list(itertools.product((0, 1), repeat=2))
def solve(w, periodic=False):
    n = len(w)
    if periodic:
        W = w * 1
        for s0 in cols:
            for s1 in cols:
                layers = [{(s0, s1): None}]
                for j in range(1, n):
                    nxt = {}
                    for (p, q) in layers[-1]:
                        for r in cols:
                            jj = j + 1
                            if jj == n and r != s0: continue
                            idx = {j-1: (j-1) % n, j: j % n, j+1: (j+1) % n}
                            c = {j-1: p[0], j: q[0], j+1: r[0]}; d = {j-1: p[1], j: q[1], j+1: r[1]}
                            ww = {k: w[idx[k]] for k in idx}
                            if colcheck(ww, c, d, j) and (q, r) not in nxt: nxt[(q, r)] = (p, q)
                    layers.append(nxt)
                # final check at column 0 (wrap): columns n-1, 0, 1
                for (p, q) in layers[-1]:
                    if q != s0: continue
                    c = {-1: p[0], 0: s0[0], 1: s1[0]}; d = {-1: p[1], 0: s0[1], 1: s1[1]}
                    ww = {-1: w[-1], 0: w[0], 1: w[1]}
                    if colcheck(ww, c, d, 0):
                        st = (p, q); seq = []
                        for L in range(len(layers) - 1, 0, -1):
                            seq.append(st[1]); st = layers[L][st]
                        seq.append(st[1]); seq.append(st[0]); seq = seq[::-1][:n]
                        return seq
        return None
    layers = [{(p, q): None for p in cols for q in cols}]
    for j in range(1, n - 1):
        nxt = {}
        for (p, q) in layers[-1]:
            for r in cols:
                c = {j-1: p[0], j: q[0], j+1: r[0]}; d = {j-1: p[1], j: q[1], j+1: r[1]}
                if colcheck(w, c, d, j) and (q, r) not in nxt: nxt[(q, r)] = (p, q)
        layers.append(nxt)
        if not nxt: return None
    st = next(iter(layers[-1])); seq = [st[1], st[0]]
    for L in range(len(layers) - 1, 0, -1):
        st = layers[L][st]; seq.append(st[0])
    return seq[::-1]
def picture(w, seq):
    a = ''.join('o' if x == 'T' else '.' for x in w); b = ''.join('o' if x == 'B' else '.' for x in w)
    c = ''.join('o' if s[0] else '.' for s in seq); d = ''.join('o' if s[1] else '.' for s in seq)
    return "\n".join([a, b, c, d])
if __name__ == "__main__":
    for w in sys.argv[1:]:
        per = w.startswith('p:'); w = w[2:] if per else w
        s = solve(w, per); print(w, "periodic" if per else ""); print(picture(w, s) if s else "none"); print()
