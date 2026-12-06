from zigD import stab
import sys
fams = {'(TTTB)^n': lambda n: 'TTTB'*n, '(TTB)^n': lambda n: 'TTB'*n, '(TB)^n': lambda n: 'TB'*n,
        '(TTTTB)^n': lambda n: 'TTTTB'*n, '(BBBT)^n': lambda n: 'BBBT'*n, '(BBT)^n': lambda n: 'BBT'*n,
        '(BBBBBT)^n': lambda n: 'BBBBBT'*n, '(TTBTB)^n': lambda n: 'TTBTB'*n}
for name, f in fams.items():
    res = []
    for L in (20, 40, 60):
        w = f(L // len(f(1)) + 1)[:L]
        res.append(next((D for D in range(1, 6) if stab(w, D)), '>5'))
    print(f"{name:12s} depth at length 20/40/60: {res}", flush=True)
