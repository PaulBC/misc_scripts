# Finishing a seed without a SAT solver

**Give it two rows of a still life. It says how many rows it takes to finish them below, and draws the shallowest way to do it.** The answers are exact, and seeds can have any length. The only limit is the depth, about 10 rows.

A **seed** is the two rows, live only in a finite stretch. **Finishing** it means adding rows below, and then nothing, so that everything is stable. Other terms are in the [Glossary](../GLOSSARY.md).

## Try it

```
./run.sh
```

This builds everything and tries seven seeds. For your own, put one seed on a line, as two words of `o` and `.`, or as digits: 0 for nothing, 1 for a live cell in the first row, 2 in the second, 3 in both.

```
echo "oo.oo..o.oo .o.o..oo..o" | ./build/fill7
```

## Which seeds it can do

| Seed | Does it work? |
|---|---|
| Random seeds, any length | Yes |
| Random hard seeds, which need 7 to 9 rows | Yes, all 3,013 tried |
| The hardest seed without a long crystal, 77 columns and 10 rows | Yes, in about a minute with K = 10 |
| Short crystals, up to 8 or 10 rows deep | Yes |
| **Long crystals, and the [404-column seam](../hard_seeds/README.md) that takes 65 rows** | **No** |

So it covers everything except long crystals, as far as is known: no seed without one has needed more than 10 rows. Past its limit it only says "needs more than K rows, or is impossible". It can't tell which.

## How it works

Cut a finished pattern into columns. A **slice** is two neighbouring columns of the part below the seed. Two slices can follow each other if they share a column and the cells there are stable. So a way to finish the seed is a path from slice to slice, from nothing on the left to nothing on the right.

That makes one small machine, an NFA, whose only setting is the number of rows K. There are two ways to run it:

| | `decide` | `fill` |
|---|---|---|
| Question | Can this be done in K rows? | How many rows does it need, and how does it look? |
| Method | Follows all paths at once: a **lazy DFA** | Follows the **cheapest** path |
| Remembers between seeds | Yes | No |
| Good for | Millions of seeds | Looking at one |
| Rows | Up to 7 | Up to about 10 |

Each extra row makes about 4 times as many slices. That is why depth is the limit.

Neither idea is new. Lazy DFAs are used to search text, and the cheapest path through such a machine is found by the Viterbi algorithm. They suit this problem because a seed is long and thin.

### `decide`: states made only when needed

A state is the set of slices the seed so far can reach. The complete DFA has a state for every set that can come up. For 4 rows that is [21 million](../finish_dfa/README.md), and for 6 rows far too many. But real seeds only visit a small part of it. So a state is worked out the first time it is met, and looked up after that.

Random seeds of 40 columns, 6 rows, starting from nothing:

| Seeds read | States so far | Steps that had to be worked out |
|---|---|---|
| 1,000 | 18,073 | 61% |
| 100,000 | 208,726 | 6.6% |
| 1,000,000 | 503,378 | 1.5% |
| 10,000,000 | 1,058,068 | 0.3% |
| 30,000,000 | 1,462,375 | 0.13% |

The number has to stop growing at some point, but it hadn't yet. The whole run took a little over 5 minutes. Seeds that are nearly hard need many more new states, and are slower.

If you name a file, the states are saved there and used again next time, so it keeps growing with use:

```
./build/decide6 my.states < seeds.txt
```

If the memory runs out, it stops saving new states and works them out each time. It gets slower, but not wrong. `MAX_MB` sets the limit, 3000 by default.

**Compared with [`approx_dfa/`](../approx_dfa/README.md):** the automata there are finished in advance, with the rare states left out. They are faster to use, but a no from them only means "not settled". Here a no is exact. The best one there was made by running random seeds through this program and keeping the states used most, and then learning from its mistakes.

### `fill`: three kinds of shallow

```
./build/fill8 [rows|total|wells] [OUT.rle] < seeds.txt
```

| Setting | What it looks for |
|---|---|
| `rows` | As few rows as possible, then the smallest total depth |
| `total` | The smallest total depth, even if one column goes deeper |
| `wells` | As few columns deeper than 4 rows as possible, then the smallest total depth |

It prints the depth of each column, with `.` for 0 and `a` for 10. Here is one seed with the fewest rows, and then with the smallest total depth in up to 9 rows:

```
7 rows, total 127:  .11...11232...331.221655437767577676673.
9 rows, total  97:  .11...11232...331.2213324559966133244122
```

**Letting one spot go deeper makes the rest shallower.** That is typical of hard seeds without a long crystal: shallow nearly everywhere, with one or two deep spots. In 260 random ones, with 12 rows allowed, at most 4 columns in a row had to go deeper than 4 rows, and usually 2.

With a file name, it draws each seed as a finite still life, with the seed in red and white. The side above is finished in the same way. If nothing fits above a seed, it isn't drawn, and it can't be part of a still life.

## Is it useful for finding hard seeds?

**As a judge, yes.** Every method so far makes candidates and then has to check them, and this checks them exactly. A quick test changed and spliced random 7-row seeds of 40 columns, and kept what needed more. In about 7 minutes on 2 cores it found over 2,800 seeds that need 8 rows and contain no piece of crystal over 9 columns. Among ordinary random seeds, about 1 in 4 million needs even 7 rows. The script isn't included.

- Many of those 2,800 are close relatives. Some will have a **hidden crystal**, one that only appears in the rows below. That wasn't checked.
- None needed 9 rows.
- **Filter out impossible seeds first**, with the contradiction automaton from [`homes/`](../homes/README.md). They look the same as very hard ones here, and without the filter nearly everything "found" was impossible.

`fill` could also give a search something to climb: the total depth goes up in small steps, while the number of rows hardly ever changes. That hasn't been tried.

## How it was checked

- 47,042 seeds known to need more than 6 rows: `decide` with 6 rows says no to all.
- 400 seeds near the limit: the same answers as a SAT solver.
- 3,013 hard seeds: `fill` gives the same number of rows as a SAT solver, 7 for 2,992 of them, 8 for 20 and 9 for one. `decide` with 7 rows agrees.
- Every drawing is tested against the rule of Life before it is saved.

`examples.rle` has the drawings of the seven seeds in `examples.txt`.

*Made by Claude, working with Paul Callahan.*
