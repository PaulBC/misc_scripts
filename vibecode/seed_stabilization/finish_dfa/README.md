# The automaton for "4 rows are enough"

**An exact test, for seeds of any length, of whether a seed can be stabilized in 4 rows.** Read the seed one column at a time, and the state at the end says yes or no. The terms are defined in the [parent README](../README.md).

"Stabilized in 4 rows" means that everything from row 5 down is empty and that the seed has blank columns on both sides.

| Rows | Slices | States in the smallest automaton |
|---|---|---|
| 1 | 51 | 134 |
| 2 | 190 | 3,691 |
| 3 | 692 | 333,299 |
| **4** | 2,475 | **21,367,148** |

The dead state is counted. These are the smallest possible sizes, so no other method can give a smaller deterministic automaton. 5 rows hasn't been tried. It probably needs hundreds of millions of states or more.

4 rows are not enough for every seed, so this doesn't settle the main question. It is a complete answer to a smaller one. For 6 and 7 rows, see the approximate automata in [`../approx_dfa/`](../approx_dfa/README.md).

## How many seeds is that?

These are seeds with no contradiction one row above or below, all equally likely, 2 million per width.

| Columns | 3 rows are enough | 4 rows are enough | Contradicted within 6 rows below | Need more than 4 |
|---|---|---|---|---|
| 6 | 97.68% | 99.93% | 0% | 0.07% |
| 10 | 93.92% | 99.80% | 0.05% | 0.16% |
| 20 | 84.32% | 99.32% | 0.20% | 0.48% |
| 40 | 67.58% | 98.30% | 0.51% | 1.19% |
| 60 | 54.14% | 97.28% | 0.83% | 1.89% |
| 100 | 34.72% | 95.31% | 1.45% | 3.24% |

The last column may include a few seeds whose contradiction is more than 6 rows down.

## Build it

```
./run.sh        1, 2 and 3 rows: seconds, plus the contradiction automata
./run.sh 4      4 rows as well: 9 minutes on 2 cores, about 4 GB of memory, and a 363 MB file
```

The files go in `build/` and are not in the repository. `run.sh` also builds two contradiction automata with [`../homes/no_contradiction.cpp`](../homes/no_contradiction.cpp). The one for 6 rows adds about 15 minutes.

```
echo "oo.o..oo.o oo.oo..o.." | ./build/query build/finish3.bin
./build/share build/finish3.bin build/finish4.bin build/contra1.txt build/contra6.txt
```

`query` reads one seed per line, as two rows or as digits. `share` makes the table above.

## How it works

A state is the set of slices the seed so far can reach. The usual trouble with this is that the sets multiply. Two things keep it manageable:

- **Dropping slices.** If slice *v* can do everything slice *u* can, now and later, then *u* is dropped from any set that has *v*. This doesn't change which seeds are accepted.
- **Fingerprints.** Only the sets of the current length are kept. Older ones are remembered by a 96-bit fingerprint.

Equivalent states are merged at the end. Fingerprints mean that two different states could be confused in principle, with negligible probability.

The answers for 1 to 4 rows agreed with a separate search on 12,000 to 16,000 seeds each. The sizes for 1 to 3 rows also agreed with a version that keeps the full sets.

## Files

| File | What it is |
|---|---|
| `build_dfa.cpp` | Builds the automaton. The file format is described at the top. |
| `slices.hpp` | Slices and which can follow which. Also used by `hard_seeds/` and `resets/`. |
| `dfa.hpp` | Reads the automata, and draws random seeds evenly. |
| `query.cpp`, `share.cpp` | The two programs above. |
| `run.sh` | Builds everything. |

*Made by Claude.*
