"""Load a DFA table such as below_dfa.txt: {state: [next state for letters 0..3]}, plus the dead state."""
def load(path):
    rows = [list(map(int, l.split())) for l in open(path) if l.strip() and not l.startswith('#')]
    T = {r[0]: r[1:] for r in rows}
    dead = next(i for i, t in T.items() if all(x == i for x in t))
    return T, dead
