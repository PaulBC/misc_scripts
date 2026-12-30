"""Builds the programs and checks that they still find what they found before. Takes a minute or two.

    python test.py
"""
import os, subprocess, tempfile
from patterns import *
os.chdir(HERE); T = tempfile.mkdtemp(); PARTS = min(os.cpu_count() or 1, 4)

def search(program, args, *extra):
    with open(f'{T}/in', 'w') as f: subprocess.run(['python3', 'make_input.py', program, *args], stdout=f, check=True)
    ps = [subprocess.Popen([f'./{program}', f'{T}/in', str(i), str(PARTS), '900', f'{T}/out{i}', *extra], stderr=subprocess.DEVNULL) for i in range(PARTS)]
    assert not any([p.wait() for p in ps])
    open(f'{T}/out', 'w').write(''.join(open(f'{T}/out{i}').read() for i in range(PARTS)))
    return [l.rstrip('\n') for l in open(f'{T}/out')]
def check(what, ok): print('ok  ' if ok else 'FAIL', what, flush=True); assert ok

subprocess.run(['make', '-s'], check=True)
O = oscillators()

search('beside', ['--a', 'open', '--b', 'open'])
guns = [(h, c) for h, c in results(f'{T}/out') if h[2] == '30' and h[4:6] == ['60', '2']]
check('beside: two one-ended shuttles make the Gosper gun', guns)

search('beside', ['--a', 'open', '--b', 'p4-64'])
r = [states(c, 100) for h, c in results(f'{T}/out') if h[2] == '60']
check('beside: a period-4 oscillator holds up an open-ended shuttle, for a period of 60', any(s and len(s) == 60 for s in r))

search('rescue', ['--b', 'figure-8', 'p9', 'p13'], 'corners')
r = {}
for h, c in results(f'{T}/out'):
    if int(h[2]) > 30: r.setdefault(int(h[2]), c)
check('rescue: deleting the corner block gives periods 90, 120 and 390', all(k in r and len(states(r[k], 400)) == k for k in (90, 120, 390)))

r = search('streams', ['examples/shuttle-pair.rle'], '30')
r = [l for l in r if '| 2 1 1 |' in l]; check('streams: the shuttle pair divides a period-30 stream by 2', r)
h, _, c = r[0].split(' |'); h = h.split(); c = {tuple(map(int, p.split(','))) for p in c.split()}; D = int(h[3])
g = {(int(h[5])+(-1 if D & 1 else 1)*(x-1), int(h[6])+(-1 if D & 2 else 1)*(y-1)) for x, y in ((1, 0), (2, 1), (0, 2), (1, 2), (2, 2))}
device = set(c)
for k in pieces(c):
    if glider(k): device -= k
t, way, _ = stream(device, g, 30, 30); d = glider(g)
check('  and does so with a real stream, turning it 90 degrees', len(t) >= 10 and {b-a for a, b in zip(t, t[1:])} == {60} and all(e[0]*d[0]+e[1]*d[1] == 0 for e in way))

r = search('react', ['examples/quinti-snark-base.rle', '--count', '5', '--start', '112', '--stop', '200', '--reach', '26', '--b', '30P25'])
r = [l for l in r if 'in 5 out 1' in l]; check('react: 30P25 above the quinti-Snark base makes a divide by 5', r)
c = read_rle(open('examples/quinti-snark-base.rle').read()); g = next(k for k in pieces(c) if glider(k)); b = box(c)
o = 64-(b[0]+b[2])//2, 64-(b[1]+b[3])//2; name, turn, dx, dy, j = r[0].split()[:5]; blocks = open(f'{T}/in').read().split('\n')
i = next(i for i, l in enumerate(blocks) if l.split()[:3] == ['B', name, turn]); x = {tuple(map(int, p.split(','))) for p in blocks[i+2+int(j)].split()[1:]}
t, way, _ = stream(shift(c-g, *o) | shift(x, int(dx), int(dy)), shift(g, *o), 90, 25, keep_in_step=4)
check('  and does so with a real stream 90 apart, turning it 90 degrees', len(t) >= 4 and all(abs(b-a-450) <= 10 for a, b in zip(t, t[1:])) and way == {(1, 1)})
print('all as before')
