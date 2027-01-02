# Stabilizing two-row seeds of still lifes

Experiments on one question about Conway's Game of Life. Take two consecutive rows of a still life. Can they always be stabilized from below, and how many rows does it take?

**[`NOTES.md`](NOTES.md) says where things stand:** what is known, what was already tried, what is easy to get wrong, and an index of the forum thread.

| Folder | What it has |
|---|---|
| [`six_rows/`](six_rows/README.md) | **A simple set of seeds that always stabilize in 6 rows, at any length.** Avoiding 336 small windows is enough. Checked for all lengths. |
| [`homes/`](homes/README.md) | **Slices where the past can be forgotten: the original version, with a fixed list.** With 141 of them and crystals left out, no seed of up to 24 columns gets stuck. Not known for longer seeds. Extended in `trips/`. |
| [`solver/`](solver/README.md) | **Finishes any seed that needs up to about 10 rows, without a SAT solver.** Exact, for any length, and draws the shallowest way. Start here to try a seed of your own. |
| [`finish_dfa/`](finish_dfa/README.md) | **The exact automaton for "4 rows are enough".** It has 21,367,148 states, and it decides seeds of any length. |
| [`approx_dfa/`](approx_dfa/README.md) | **Automata for 6 and 7 rows that settle nearly every random seed.** One-sided: a yes means it can be done, a no only means "not settled". The best has 1,861,169 states and accepts 99.9999% of random 40-column seeds in 6 rows. |
| [`hard_seeds/`](hard_seeds/README.md) | **What makes a seed need many rows.** Fair samples of hard seeds, a tool that shows what a seed forces, and counterexamples to two simple conjectures. |
| [`width_limits/`](width_limits/README.md) | **How wide every seed can be finished.** All seeds of up to 25 columns, in at most 9 rows. |
| [`forcing/`](forcing/README.md) | **What can keep forcing rows for ever.** Only the S-Y crystals, when whole rows are directly forced. Proved for every repeat length. Also what can happen when nothing repeats. |
| [`hunt/`](hunt/README.md) | **A long-running search for hard seeds without crystals.** Anyone can run it, and results can be added together. |
| [`families/`](families/README.md) | The biggest family of seeds that need 8 rows and have no crystal, worked out for ends up to about 10 columns: a bad left end, 17 fixed columns, and a bad right end. |
| [`traps/`](traps/README.md) | **Can anything but a crystal keep walls out for ever?** Nothing else has turned up among all repeating patterns of up to 16 columns. |
| [`cuts/`](cuts/README.md) | Cutting a patch out of an infinite still life along a good contour, and rows needed along the edges of exactly-4 patterns. |
| [`seams/`](seams/README.md) | **Seams between two skew crystals.** Every one of up to 8 columns that can go on for ever can also be ended. Seams never get wider, and those that fail seem to do so by row 66. |
| [`edges/`](edges/README.md) | **A missing lemma: a filling shouldn't have to spread far sideways.** Proved for the first 10 rows, for seeds of any length: 4 columns past the end of the seed are always enough, and 3 are not. Every depth at once is still open. See [`FRINGE.md`](edges/FRINGE.md). |
| [`home_rule/`](home_rule/README.md) | **A proof that works by always being able to choose a next home.** Any seed that avoids 2,777 banned windows can be finished in 8 rows. That covers 28% of random 40-column seeds, far fewer than the automata in `finish_dfa/` and `approx_dfa/`. It is here for the method. |
| [`trips/`](trips/README.md) | **How far it is from one home to the next, using all 4,096 homes.** In random seeds, every one tried reached another close by, in 9 rows or fewer. Only long crystals get stuck. |
| [`wall_windows/`](wall_windows/README.md) | **Windows that can always be split by a wall, whatever is beside them.** Random ones need about 17 columns. The ones that hold out much longer seem to need a long piece of crystal or stripe. |
| [`resets/`](resets/README.md) | **When a seed can be split in two.** Random seeds forget what was to the left within about 22 columns. |

## What we know so far

[Prior work](PRIOR_WORK.md) says which of these were already known and where that was looked up.

**Proved by complete computer checks, for every length**

- Any seed that avoids one of the window lists in `six_rows/` stabilizes in 6 rows.
- The automata in `finish_dfa/` decide exactly which seeds stabilize in 1, 2, 3 or 4 rows.
- If a pattern that repeats sideways directly forces 5 whole rows in a row, it is an S-Y crystal, and then it forces every row for ever. See `forcing/`.
- If nothing repeats, a stretch with 5 whole rows directly forced can be any width, but all except at most 35 of its columns are S-Y crystal or strips that repeat every 3 columns. See `forcing/`.
- A seed can be split at any reset: it can be finished if and only if both parts can. The parts overlap in the reset.

**Proved for short seeds only**

- Every seed of up to 25 columns that is not contradicted within 6 rows can be finished in 9 rows, with blank sides. Up to 15 columns 6 rows are enough, up to 19 columns 7, and up to 22 columns 8.
- The shortest seeds that need more than 6 rows are 16 columns wide. There are 410 shortest ones up to 20 columns, counting mirror images once and leaving out those with no still life above.
- Up to 23 columns, a seed that needs more than 6 rows always forces a live cell in row 3.
- Among all repeating patterns of up to 16 columns that can be filled, only S-Y crystals keep walls out for ever. If anything is allowed at the two ends, 7 others are still open. This looks 6 rows down. See `traps/`.

**Seen in samples**

- **Forcing is the main cause of depth.** All 71 seeds in a fair sample that need 7 rows force a live cell in row 4 or 5.
- **The deeper you go, the more it is crystals.** A crystal run of 8 or more columns is in 6% of the shortest pieces that need more than 4 rows, 29% for 5 rows and 87% for 6 rows.
- **Almost every random seed can be settled by a fairly small automaton.** One with 1.9 million states in `approx_dfa/` settles 99.9999% of random 40-column seeds and 99.999% of 100-column ones, in 6 rows. It has been tested but not verified state by state.
- **Hard seeds are rare.** About 1 random 40-column seed in 85 needs more than 4 rows, 1 in 24,000 more than 5, and 1 in 4 million more than 6.
- **Every live home tried in a random seed can reach another one nearby**, in 9 rows or fewer. This is a sample of 5 million. See `trips/`.
- **Random windows guarantee a wall within 25 columns.** The wall is in rows 5 and 6, and it doesn't matter what is beside the window. See `wall_windows/`.

**Counterexamples**

- *"A seed that needs k rows forces a live cell in row k - 4 or lower."* False: a 39-column seed needs 7 rows and forces nothing, and a 64-column seed needs 8 and forces nothing. In most of the known cases, settling a single cell forces live cells deep down whichever way it is settled.
- *"Some list of short windows describes the hard seeds."* It doesn't look that way. New shortest hard pieces kept turning up at every width tried, and a crystal can be stretched to any length.

## Next steps

1. **Separate crystals from the rest.** Is there a fixed number of rows that is always enough for a seed with no long crystal run? Nine rows is not enough. Seeds without one are known that need 8 rows (27 columns), 9 rows (44 columns) and 10 rows (81 columns); see `hard_seeds/no_crystal_*.rle`. There may be no such number. [`hunt/`](hunt/README.md) draws such seeds fairly, to see how quickly they get rarer with each extra row. If the drop is steady, there is probably no limit. If they stop turning up, there may be one.
2. **Prove something about crystals alone.** In the cases tried, each S block sends the forcing down one row and Y blocks carry it sideways without loss. A proof that every S-Y crystal can be finished in about as many rows as it has S blocks would settle the case that seems to matter most.
3. **Test a shrinking lemma.** Can every seed that can be continued be continued so that its live part gets a column narrower within some fixed number of rows? That would bound the depth by a multiple of the width.
4. **See whether hidden forcing adds up.** One either/or choice hid about 3 rows of depth in the seeds tried. Several in a row might hide more.
5. **Homes, without a fixed list.** `trips/` asks how far it is from any home to the next. [`home_rule/`](home_rule/README.md) has a rule for choosing the next home that sees only 10 columns of the seed. It is proved, but only for seeds without a banned window. The next step is to ban fewer windows, by seeing further or allowing more rows.
6. **Prove the edge lemma.** Show that 4 columns past the end of a seed are always enough, however deep it goes. This is proved for the first 10 rows. See [`edges/`](edges/README.md).
7. **Resets** haven't paid off yet. They may be useful in a proof, because they say how far apart two parts of a seed can affect each other.

Ideas that haven't been followed up are in [`IDEAS.md`](IDEAS.md).

## Earlier work

These other parts of the [`vibecode`](../README.md) folder came first and led here. Some of their results are used in this folder, but new work goes here. They are listed oldest first.

| Where | What it is |
|---|---|
| [`friezes.py`](../friezes.py) | Makes random still lifes of an exact height and width. |
| [`certify.py`](../certify.py) | For one seed, prints either a way to finish it or a step-by-step proof that it is in no still life. |
| [`zigzag_still_life/`](../zigzag_still_life/README.md) | Seeds with exactly one live cell in every column. If they come in groups of at least 2 in each row, two rows are always enough. |
| [`stabilizer_census/`](../stabilizer_census/README.md) | Samples long random strips for seeds that need 6 or more rows. Its [`periodic/`](../stabilizer_census/periodic/README.md) part asks whether the rows below can end in a repeating pattern instead of dead cells. |
| [`exact4_torus.py`](../exact4_torus.py) | Makes still lifes with exactly 4 live cells in every 3 x 3 window, the kind that crystals are. |
| [`wall_census/`](../wall_census/README.md) | Every seed of 3 to 16 columns between two walls. All that can go on for ever can be finished. [`width_limits/`](width_limits/README.md) gets the same numbers another way and goes on to 19 columns. Its [`context/`](../wall_census/context/README.md) part is where slices were first used. |

## Terms used in all of them

These are the ones that come up most. There are more in the [Glossary of idiosyncratic terms](GLOSSARY.md).

- **Seed:** the two given rows, A above B. Nothing is assumed above A, so row A is not checked. A filling makes row B and everything below it stable.
- **Rows** are counted below the seed: row 1 is the first new row. "Stabilized in 6 rows" means rows 1 to 6 may have live cells and everything from row 7 down is dead.
- **Window:** a few adjacent columns of a seed.
- **Contradiction:** a seed is contradicted within *n* rows if no choice of rows 1 to *n* keeps row B and rows 1 to *n* − 1 stable. Such a seed is in no still life.
- **Forced:** a cell is forced if it has the same state in every stable continuation of the seed.
- **Slice:** two neighbouring columns, from row A down to the last row allowed.
- **Crystal:** a run of the skew pattern below. It forces the rows under it, sometimes for a long way down.

```
oo...oo..oo...oo
..oo..oo...oo..o
```

A crystal is a row of 3 x 3 blocks of two kinds, and repeats every 3 rows. An **S block** moves the pattern one step down, and a **Y block** leaves it at the same level. These are the blocks in their first phase; the other two phases have the same rows in rotation.

```
S:  ...     Y:  ..o
    .oo         .o.
    oo.         oo.
```

In the text files a column of a seed is often one digit: 0 for both cells dead, 1 for A live, 2 for B live, 3 for both.

The questions and several of the main ideas are Paul Callahan's, including looking for a simple language of seeds that needs a constant number of rows, and that forced live cells are what makes a seed deep. Claude (Anthropic's AI model) wrote the code, ran the searches and drafted these notes. The results are computer checks, not peer-reviewed proofs.

*Made by Claude.*
