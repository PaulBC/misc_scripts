"""Writes the input for the search programs.

    python make_input.py beside --a open whole --b p4 blocker > in.txt
    python make_input.py rescue --b p8 > in.txt
    python make_input.py streams pattern.rle [more.rle ...] > in.txt
    python make_input.py react device.rle --count 5 --start 112 --stop 200 --reach 26 --b all stills > in.txt

Objects can be: a name from oscillators.json or a still life in patterns.py; pN for every oscillator of period N;
"all" oscillators; "stills"; "whole" or "open", the queen bee shuttle with two blocks or one; or an RLE file.
For react, the RLE file has a glider about to arrive, and --count is how many it takes to set off the reaction, whose
interesting part runs from --start to --stop generations after the last one is there. Objects are then tried up to
--reach cells from the device.
"""
import argparse, sys
from patterns import *

def find(word):
    """(name, states, does it repeat) for each object a word stands for."""
    O = oscillators()
    if word == 'open': return [('open', open_shuttle(), False)]
    if word == 'whole': return [('whole', whole_shuttle(), True)]
    if word == 'stills': return [(k, [c], True) for k, c in STILLS.items()]
    if word in STILLS: return [(word, [STILLS[word]], True)]
    if word == 'all' or re.fullmatch(r'p\d+', word): return [(o['name'], states(read_rle(o['rle'])), True) for o in O.values() if word in ('all', f'p{o["period"]}')]
    if word in O: return [(word, states(read_rle(O[word]['rle'])), True)]
    if not os.path.exists(word): sys.exit(f'no object or file called {word}')
    s = states(read_rle(open(word).read()), 1000)
    if not s: sys.exit(f'{word} does not repeat')
    return [(os.path.splitext(os.path.basename(word))[0], s, True)]

def centred(s):
    """Where to put it so that it is in the middle of the 128 x 128 board."""
    b = box(set().union(*s)); return 64-(b[0]+b[2])//2, 64-(b[1]+b[3])//2
def line(c, o): return f'{len(c)} '+' '.join(f'{x+o[0]},{y+o[1]}' for x, y in sorted(c))
def write(kind, name, s, cyclic, turn=None):
    o = centred(s); print(kind, name.replace(' ', '_'), *([] if turn is None else [turn])); print(int(cyclic), len(s))
    for c in s: print(line(c, o))
def write_all(words):
    for w in words:
        for name, s, cyclic in find(w):
            seen = set(); n = 0
            for m in range(8):                             # skip orientations that are the same thing again
                t = [orient(c, m) for c in s]; b = box(set().union(*t)); t = [frozenset(shift(c, -b[0], -b[1])) for c in t]
                i = min(range(len(t)), key=lambda i: sorted(t[i])) if cyclic else 0; key = tuple(t[i:]+t[:i])
                if key in seen: continue
                seen.add(key); write('B', name, t, cyclic, n); n += 1

if __name__ == '__main__':
    A = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    A.add_argument('program', choices=['beside', 'rescue', 'streams', 'react']); A.add_argument('files', nargs='*')
    A.add_argument('--a', nargs='+', default=['open']); A.add_argument('--b', nargs='+', default=['all'])
    A.add_argument('--count', type=int, default=1); A.add_argument('--spacing', type=int, default=300)
    A.add_argument('--start', type=int, default=0); A.add_argument('--stop', type=int, default=200); A.add_argument('--reach', type=int, default=25)
    a = A.parse_args()
    if a.program == 'streams':
        for f in a.files: write('A', *find(f)[0])
    elif a.program == 'react':
        c = read_rle(open(a.files[0]).read()); g = next(k for k in pieces(c) if glider(k)); dev = c-g; q = set(dev); x0, y0, x1, y1 = box(dev)
        if not states(dev) or a.spacing % len(states(dev)): sys.exit("the device must repeat, with a period that divides the spacing")
        for _ in range(a.count-1):
            q |= g
            for _ in range(a.spacing): q = step(q)
            for k in pieces(q):
                b = box(k)
                if glider(k) and (b[0] < x0-15 or b[2] > x1+15 or b[1] < y0-15 or b[3] > y1+15): q -= k
        o = centred([dev | g]); print(a.spacing, a.start, a.stop, a.reach); print(line(dev, o)); print(line(q, o)); print(line(g, o))
        n = sum((find(w) for w in a.b), []); skip = [k for k, s, _ in n if a.spacing % len(s)]
        if skip: print(f'{len(skip)} oscillators left out: their periods do not divide {a.spacing}', file=sys.stderr)
        write_all([k for k, s, _ in n if a.spacing % len(s) == 0])
    else:
        for w in (['open', 'whole'] if a.program == 'rescue' else a.a):
            for x in find(w): write('A', *x)
        write_all(a.b)
