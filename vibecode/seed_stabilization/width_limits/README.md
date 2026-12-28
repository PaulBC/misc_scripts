# How wide can every seed be finished?

**Every seed of up to 25 columns can be finished, in at most 9 rows.** This is a complete check, not a sample. The terms are defined in the [parent README](../README.md).

There are three versions of the question. They differ in what may happen beside the seed.

| Rows that are always enough | `blank`: dead cells beside the seed, new rows may spread | `any`: anything may stand beside the seed | `walls`: nothing may ever be alive outside its columns |
|---|---|---|---|
| 3 | 2 columns | | |
| 4 | 5 | | 3 columns |
| 5 | 12 | | 5 |
| 6 | 15 | 15 | 6 |
| 7 | 19 | 17 or more | 11 |
| 8 | 22 | 23 | 16 |
| 9 | **25 or more** | **24 or more** | **19** |

So with blank sides, every seed of up to 19 columns can be finished in 7 rows, and some seed of 20 columns can't. Where it doesn't say "or more", the next width has a seed that needs more rows.

**Which seeds are covered.** All except those that can't be part of any still life for an obvious reason. For `blank` and `any`, that means seeds contradicted within 6 rows below. For `walls`, it means seeds that can't go on forever between the walls.

## What it shows

- **With blank sides, the depth grows by one row for every 3 or 4 columns.** Seeds that need 6, 7, 8 and 9 rows first appear at 13, 16, 20 and 23 columns. That fits the conjecture that a seed of *m* columns needs O(*m*) rows, but it proves nothing about wider seeds.
- **From 7 rows on, the narrowest ones are crystals.** The examples below for 7, 8 and 9 rows have crystal runs of 12, 16 and 23 columns.
- **No strip of up to 24 columns can force live cells forever by itself.** If one did, no seed containing it could be finished, whatever stood beside it. The `any` column rules that out. A strip can still be kept forced with help from its surroundings, so this doesn't settle how forcing works.
- **Walls cause a depth of their own.** `20310102310130013` needs 9 rows between walls, and 3 when the rows may spread out.

## Narrowest seeds that need more

From `examples.txt`. Each was confirmed with a separate SAT solver (`check.py`).

| Version | Rows needed | Columns | Example |
|---|---|---|---|
| `blank` | 4 | 3 | `131` |
| `blank` | 5 | 6 | `101033` |
| `blank` | 6 | 13 | `1130101302033` |
| `blank` | 7 | 16 | `1310221102310022` |
| `blank` | 8 | 20 | `13102211023102211301` |
| `blank` | 9 | 23 | `13102211023102211023023` |
| `any` | 9 | 24 | `322022110231022110222033` |
| `walls` | 9 | 17 | `20310102310130013` |
| `walls` | 10 | 20 | `20310102310221100212` |

## How it works

There are far too many seeds of 25 columns to try one by one, so none of them is listed.

1. **Allow only some slices.** `slices/` has a few thousand for each line of the table. Leaving slices out can only lose ways to finish a seed, so a yes is still right.
2. **Build seeds from the left, up to half the width.** All that matters about a half is the set of slices its filling can end with, and what the contradiction automaton remembers.
3. **Drop the easy halves.** If one half can end in every way another can, whatever finishes the other finishes it too. Only the hardest halves are kept, a few hundred thousand of them.
4. **Match them with right halves**, which are mirror images. A left and a right half fit if they have a slice in common where they overlap. If every pair fits, every seed can be finished.

If a pair doesn't fit, `more_slices.cpp` finds the filling that needs the fewest new slices, adds those, and the check starts again. The lists here are the end result, so checking them takes one pass.

## Compared with the wall census

[`wall_census/`](../../wall_census/README.md) also looks at seeds between walls, in a different way: it works row by row through every pair of rows and finds the exact depth of each. That gives full counts, up to 16 columns. This folder goes to 19, but only says whether *K* rows are always enough.

The two share no code and agree wherever they overlap. The number of seeds that can go on forever is the same at every width from 3 to 16, and the depths fit. The solver in `wall_census/` (`verify_walled.py`) also confirms the 9- and 10-row examples between walls.

## How sure is it?

- `check.py` shares no code with the main search and confirmed the examples. In earlier tests with SAT solvers, 745 seeds of 22 columns with blank sides, 4,938 of 23 columns with any sides and 3,356 of 19 columns between walls were finished within 8, 8 and 9 rows. Many were built around known hard pieces.
- The automaton for walls lets through a few seeds that fail one row deeper. `die_later.txt` lists the 830 that got in the way. `check.py` confirms that none of them can go on.
- The contradiction automaton tells sets apart by 128-bit fingerprints, so a mix-up is possible in principle, with negligible probability.

## Try it

```
pip install python-sat
./run.sh                       check every line of the table: a few minutes, plus about 25 the first time to build two automata
./run.sh grow blank 9 26       add slices until every seed of 26 columns is filled, or one turns up that needs 10 rows

python check.py blank 13102211023102211023023
python check.py --die-later die_later.txt
```

It needs `g++` with OpenMP. Adding slices for 9 rows needs several GB of memory.

*Made by Claude.*
