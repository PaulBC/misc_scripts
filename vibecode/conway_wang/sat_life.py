"""Life's still-life rule as SAT clauses, shared by find_tiles.py and find_border.py."""
from itertools import combinations, count

I8 = range(8)


class Life:
    """Collects clauses. Literals are integers; T is always true, so -T is a cell known to be dead."""

    def __init__(self):
        self.ids = count(1)
        self.T = next(self.ids)
        self.clauses = [[self.T]]
        self.seen = set()
        self.unstable_vars = {}

    def new(self):
        return next(self.ids)

    def add(self, clause):
        s = set(clause)
        if self.T in s or any(-v in s for v in s):
            return
        s.discard(-self.T)
        self.clauses.append(list(s))

    def take(self):
        """The clauses added since the last call."""
        out, self.clauses = self.clauses, []
        return out

    def stable(self, c, nb):
        """Cell c with neighbors nb does not change."""
        key = (c, tuple(sorted(nb)))
        if key in self.seen:
            return
        self.seen.add(key)
        for s in combinations(nb, 4):
            self.add([-c] + [-v for v in s])
        for s in combinations(nb, 7):
            self.add([-c] + list(s))
        for s in combinations(I8, 3):
            self.add([c] + [-nb[i] for i in s] + [nb[i] for i in I8 if i not in s])

    def unstable(self, c, nb):
        """A literal that, when true, makes cell c change."""
        key = (c, tuple(sorted(nb)))
        if key not in self.unstable_vars:
            u = self.unstable_vars[key] = self.new()
            for k in (2, 3):
                for s in combinations(I8, k):
                    self.add([-u, -c] + [-nb[i] for i in s] + [nb[i] for i in I8 if i not in s])
            for s in combinations(nb, 6):
                self.add([-u, c] + list(s))
            for s in combinations(nb, 4):
                self.add([-u, c] + [-v for v in s])
        return self.unstable_vars[key]
