# Stabilizing zigzag boundaries with two rows

*Written by Claude (Anthropic) working with Paul Callahan. The results are computational: some are proved by exhaustive automaton checks and some are only verified by large random tests. Each section says which. Not peer-reviewed; please check before relying on it.*

## 1. Setup

A **zigzag** is a two-row boundary with exactly one live cell in every column, either in the top row or the bottom row. Write it as a word over `T` and `B`:

```
TTTBBTTBBBB  =   ooo..oo....
                 ...oo..oooo
```

The cells of a zigzag form a path that steps horizontally along a run and diagonally between runs.

Two facts make the problem clean:

1. Every live cell in the bottom row has exactly 2 live neighbours within the zigzag, so it can take **at most one** more from the row below.
2. Every dead cell in the bottom row (a `T` column) has exactly 3 live neighbours within the zigzag, so it needs **at least one** live neighbour from the row below to stop a birth.

The rows below the zigzag only touch the bottom row, and the rows above only touch the top row. So the two sides are **independent**. Stabilizing above is the same problem as stabilizing below for the word with `T` and `B` swapped, flipped vertically. Everything below is about the rows *below*. Here "2 rows" means two rows of stabilizer, then dead cells.

## 2. Main result

> **Theorem.** If every run of a zigzag has length at least 2, the zigzag can be stabilized with 2 rows below. Applying this to both sides, 2 rows above and 2 below stabilize the whole zigzag.

**Proof (computational, all lengths).** Sweep left to right, keeping the set of possible stabilizer states: the cells of the last two columns in the two rows below, 16 possibilities. This is a finite automaton over the letters `T`/`B`. Its subset construction, restricted to words with no run of length 1, never reaches the empty set (`auto.py`). By compactness the result also holds for bi-infinite zigzags.

**Runs of length 1** are harder. The shortest zigzag that 2 rows can't handle is `BBTBBBBBTBB`. Some need 3 rows, and `(TTTB)ⁿ` needs 4 rows at every length tested (21 to 100). No zigzag has been found that can't be stabilized at all, but "4 rows always suffice" is unproved. The rest of this note assumes runs of length at least 2.

## 3. What goes under each run

**Under a B run the fill is forced.** If every column is `B`, the window graph has exactly 3 states and a single cycle: singles every 3 columns, with nothing in the second row. The only freedom is the **phase** mod 3, and a B run carries it rigidly from one end to the other.

```
.............
ooooooooooooo
..o..o..o..o.
.............
```

**Under a T run, blocks suffice.** Except within 2 columns of a junction, the stabilizer can always be a row of blocks separated by gaps of 1 or 2. This is verified for all words by the automaton with this restriction added (`restricted.py`). A gap of 2 shifts the phase by one, so T runs are where the phase can change.

```
ooooooooooooo
.............
.oo.oo..oo.oo
.oo.oo..oo.oo
```

So a stabilization consists of singles under the B runs, blocks with occasional gaps of 2 under the T runs, and a small window at each junction.

## 4. Phases and the T-run tables

For a B run, let

- `s` = offset of its first single from the start of the run (0, 1 or 2), and
- `e` = offset of its last single from the end of the run.

For a B run of length `m` ≥ 5, **`s + e ≡ m − 1 (mod 3)`**, so its state is just its phase.

A T run of length `k` between two long B runs allows only certain pairs (`e` of the left B run, `s` of the right one). In each table, rows are `e = 0, 1, 2` and columns are `s = 0, 1, 2`:

```
k = 2      k = 3      k = 4      k = 5      k = 6      k = 7      k ≥ 8
X . X      X . X      X X X      X X X      X X X      X X X      X X X
. . X      . . .      X . X      X X X      X X .      X . X      X X X
X X .      X . X      X X X      X X .      X . X      X X X      X X X
```

Short T runs **couple** the phases on their two sides. `TTT` even rules out phase 1 on both sides entirely. T runs of length 8 or more **decouple** them completely.

**Example: a bad choice made a whole run earlier.** Take `T⁸ B¹³ TTT B⁸`. The B¹³ run has `e ≡ 12 − s`, and `TTT` needs `e ∈ {0, 2}`:

- `s = 1` (so `e = 2`) works:

```
oooooooo.............ooo........
........ooooooooooooo...oooooooo
..oo..o..o..o..o..o..oo.o..o...o
..oo..oo.............o.o......oo
```

- `s = 0` (so `e = 0`) works:

```
oooooooo.............ooo........
........ooooooooooooo...oooooooo
..o.oo..o..o..o..o...o..o..o...o
..oo.o..............oo........oo
```

- `s = 2` (so `e = 1`) looks fine for 13 columns and then dies at the `TTT`.

This is exactly how a greedy left-to-right choice fails.

## 5. The periodic picture

When B runs are joined by short T runs, the phase behaves like one long period-3 wire. Compare two periodic words:

**`TT BBBB`, period 6 ≡ 0 (mod 3).** There are stabilizations with period 6. Three of them differ only in phase:

```
oo....oo....     oo....oo....     oo....oo....
..oooo..oooo     ..oooo..oooo     ..oooo..oooo
..o..o..o..o     .o..o..o..o.     o..o..o..o..
oo....oo....     oo....oo....     oo....oo....
```

**`TT BBBBB`, period 7 ≡ 1 (mod 3).** There is **no** stabilization with period 7. Each period advances the phase by one, and `TT` is too short to slip it back. There are stabilizations with period 21, in which the singles run straight through the `TT`s:

```
oo.....oo.....oo.....oo.....oo.....oo.....
..ooooo..ooooo..ooooo..ooooo..ooooo..ooooo
..o..o..o..o..o..o..o..o..o..o..o..o..o..o
.......oo.....oo............oo.....oo.....
```

Here it is stabilized on both sides, on a torus 21 wide:

```
x = 21, y = 8, rule = B3/S23:T21,8
2b2ob2ob2o2b2o2b2ob2o$2bob2o3bo2bo2bob2obo$2o5b2o5b2o$2b5o2b5o2b5o$2bo
2bo2bo2bo2bo2bo2bo$7b2o5b2o$$!
```

## 6. Short B runs

B runs of length 2, 3 or 4 don't always need singles: the cells under the neighbouring T runs can support them. Sometimes they have to go without. `BB TTT BB` has no stabilization with singles under both B runs, but it does have this one:

```
oooooo..ooo..oooooo
......oo...oo......
..o.oo..o.o..o..o.o
..oo.o..oo..oo..oo.
```

For these runs the phase isn't enough, and the state is the actual pattern of stabilizer cells under the run. There are 8 such states for length 2, 10 for length 3 and 9 for length 4. They are pictured, with every T-run table involving them, in `zigzag_tables.md`.

**Status.** Every table comes from exact search on two B runs separated by one T run. The claim that the tables combine correctly, so that a long word's achievable states are exactly the chains the tables allow, was checked against the full column search on 92,916 random words with runs of lengths 2–8 and 2–5 B runs. There were no mismatches. That is evidence, not a proof. T runs of length 12 or more are proved to join everything, by a check on the junction cells.

## 7. The algorithm

1. **Cut** the zigzag at T runs of length 12 or more (8 or more if both neighbours are B runs of length ≥ 5). The pieces are independent.
2. Within a piece, give each B run a **state**: its phase if it has length ≥ 5, otherwise one of its pictured patterns.
3. **Right to left:** for each B run, compute which of its states can still be continued to the right, using the T-run tables.
4. **Left to right:** pick any allowed state for each B run that is compatible with the previous choice. The theorem guarantees the set from step 3 is never empty.
5. **Paint:** singles under the B runs, blocks under the T runs with gaps of 2 where the phase has to slip, and a junction window at each end.

There is also a one-pass, constant-memory version, which is your "keep a constant set of options" idea. Carry the set of states still alive: at most 3 phases for a long B run, at most 10 patterns for a short one. Commit the output for everything to the left whenever the options merge, which always happens at a long T run. The memory is constant but the delay isn't: the stabilizer under a long B run can't be written out until its far end is seen.

**Why there is no simpler local rule.** Two kinds of local rule were checked by computer and fail:

- a rule that picks the stabilizer column from a fixed window of the word, even looking up to 8 columns ahead;
- a rule that uses only the lengths of a column's own run and its neighbouring runs.

The obstruction is the B run itself: for the prefix `B¹²`, no choice at the start works for every continuation. Once 14 letters are visible, a safe choice for the first column always exists (tested against all continuations up to length 20). So the information needed is how the current B run ends, plus the coupling through short T runs shown in section 4.

## 8. Files

All files are in this folder and need only Python 3.

| file | what it does |
|---|---|
| `zig.py`, `zigsolve.py` | column rules for 2 rows below; column search and solution recovery |
| `zigstab.py` | stabilizes zigzags on both sides and writes RLE (`--torus`, `--rows TOP BOTTOM`, `--random N`) |
| `auto.py` | the subset-automaton proof for runs ≥ 2 |
| `zigD.py`, `autoD.py`, `worst.py` | any depth; used for the runs-of-1 results |
| `restricted.py` | checks that blocks suffice under T runs away from junctions |
| `game.py`, `prefix_test.py` | the lookahead game and the prefix test for section 7 |
| `trap.py`, `persols.py` | the greedy dead end in section 4 and the periodic solutions in section 5 |
| `model3.py` | the run-level model: `python model3.py learn`, then `python model3.py check SECONDS` |
| `maketables.py` | writes `zigzag_tables.md` from the model |
| `zig_random.rle`, `zig_period2.rle`, `zig_tt5.rle` | examples, stabilized on both sides, as torus RLE |
