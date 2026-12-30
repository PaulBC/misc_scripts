# Glossary of idiosyncratic terms

Most of these words are not standard. They were made up along the way by Claude (Anthropic's AI model), which has a habit of naming things and then using the name as if everyone knew it. **Where a term isn't marked, the idiosyncrasy is Claude's.** Terms marked **(PC)** come from Paul Callahan (pcallahan on the forums). Terms marked **(standard)** are used by other people too, in Life or in computer science.

Rows are written with `o` for a live cell and `.` for a dead one.

## The basics

**Still life** (standard). A Life pattern that doesn't change. Every live cell has 2 or 3 live neighbours, and no dead cell has exactly 3.

**Stable** (standard). A cell is stable if it stays as it is in the next generation. A row is stable if all its cells are, which depends on the rows just above and below it.

**Seed.** Two rows of cells, called A and B, with A on top. This is the starting point: can rows be added below it to make a still life? What is above row A is ignored.

**Row 1, row 2 ...** The rows added below the seed. "After 3 rows" means 3 new rows, not counting A and B.

**Digits 0 to 3.** A short way to write a seed, one digit for each column:

| Digit | A | B |
|---|---|---|
| 0 | `.` | `.` |
| 1 | `o` | `.` |
| 2 | `.` | `o` |
| 3 | `o` | `o` |

So `131` is `ooo` above `.o.`.

**Window** (standard). A few neighbouring columns of a seed.

**Filling.** One way to choose the cells below a seed so that everything checked is stable.

**Stabilize** (PC). To complete a seed below with finitely many live cells, so that everything from some row down is dead. "Finish" means the same thing.

**Finitization** (standard). The question behind all of this, known as the still life finitization problem: if a finite patch occurs in some still life, does it also occur in a finite one? [LifeWiki](https://conwaylife.com/wiki/Problem) credits the problem to Dean Hickerson, and the name was in use by 2018. See [Prior work](PRIOR_WORK.md).

**Needs *k* rows.** The seed can be finished in *k* rows but not in fewer. *k* is also called its **depth**, and a seed with a large *k* is **deep** or **hard**.

**Enough.** "6 rows are enough" means the seed needs 6 or fewer.

**Contradicted within *n* rows.** No filling lasts *n* rows, so the seed isn't in any still life.

**Blank sides, any, walls.** Three answers to "what is beside the seed?" With *blank sides*, everything beside the seed's two rows is dead, but new rows may spread out. With *any*, anything may be there. With *walls*, nothing outside the seed's columns may ever be alive.

## Forcing

**Forced.** A cell is forced if it is the same in every filling. A row is forced if all its cells are.

**Directly forced.** Only one choice keeps the row just above stable.

**Indirectly forced.** Other choices look fine at first, but they all fail further down.

**Look-ahead.** How many extra rows have to be tried to see that a cell is forced. Directly forced means no look-ahead.

**Spot.** The small patch that a hard seed still forces a few rows down, after the rest has become free. It is what makes the seed deep. For example, many crystal-free seeds that need 8 rows end up forcing this in rows 4 and 5:

```
o..o
..oo
```

## Crystals

**Skew crystal** (PC). A slanted pattern made of S tetrominoes. A wide piece of it forces many rows. "Crystal" on its own means this or one of its variants.

```
oo...oo..oo...oo
..oo..oo...oo..o
```

**Exactly-4.** A pattern in which every 3 x 3 box has exactly 4 live cells. The crystals are of this kind. Paul Callahan pointed out the property in 2019; only the name is Claude's.

**S block, Y block.** The two 3 x 3 pieces that crystals are built from. An S block moves the pattern one row down, and a Y block carries it sideways at the same level. Each also comes with its rows rotated.

```
S:  ...     Y:  ..o
    .oo         .o.
    oo.         oo.
```

**S-Y pattern, S-Y crystal.** Any row of S and Y blocks that fit together. It has to have some S blocks to force rows for ever.

**Crystal run.** A stretch of neighbouring columns that belong to a crystal.

**Hidden crystal.** The seed has no long crystal run, but the rows it forces do.

**Crystal-free.** No crystal run of 8 or more columns and no two S blocks side by side, either in the seed or in the rows it forces.

**Stripe.** A pattern that repeats every 3 columns, such as `oo.oo.oo.` above `..o..o..o`.

## Cutting a seed into pieces

**Wall.** Two neighbouring columns that are dead from some row down. The two sides can't affect each other below that row, so each can be finished separately.

**k-wall** (PC). A wall with at most *k* rows used below the seed: its two columns are dead from row *k* + 1 down. They may be live in A, B and rows 1 to *k*. So a 0-wall has nothing live under the seed, and a seed finished in *k* rows has a k-wall at every pair of neighbouring columns.

| | Rows that may be live | Dead from |
|---|---|---|
| 0-wall | A, B | row 1 |
| 4-wall | A, B, 1 to 4 | row 5 |
| 5-wall | A, B, 1 to 5 | row 6 |

The programs in `traps/` and `wall_windows/` look for 4-walls but only see down to row 6, so they check that rows 5 and 6 are dead. Whether the columns can stay dead below that is a separate question. The homes in `homes/` are 5-walls.

**Guaranteed wall.** A window guarantees a wall if every filling can be swapped for one with a wall, keeping the two columns at each end the same. What is beside the window then doesn't matter. See `wall_windows/`.

**Stretch.** The columns between one wall and the next. "The widest stretch" means the widest one when the walls are placed as well as possible.

**Home.** A k-wall with every cell above it fixed too, so what is to its left and to its right can be settled separately. There are 4^(*k* + 2) of them for each *k*. The word was first used for a list of 141 chosen 5-walls, in `homes/`. It now means any of them: `trips/` uses all 4,096 homes with *k* = 4.

**Live home.** One from which some filling goes on for the rest of the seed, seen to a certain depth.

**Dead end.** A pair of rows between two walls that can't go on for ever.

**Trip.** A finite filling between two homes.

**Stuck.** In `homes/`: no chain of homes and trips from the list covers the seed. It may still be possible to finish it.

**Reset.** A stretch of the seed after which nothing further left matters any more. The seed can be split there. This is also called **forgetting**.

## Repeating seeds

**Middle.** A piece of seed repeated sideways many times.

**Ends.** Whatever stands to the left and right of a repeated middle.

**Trap.** A set of fillings of a repeated middle that go on for ever with no walls, and that can't be switched to a filling with walls and back.

**Blocked.** Every filling has a wide stretch with no wall.

## Computing

**Slice.** Two neighbouring columns, from row A down to the last row being looked at. Fillings are built by laying slices side by side, each overlapping the last by one column.

**Automaton, DFA** (standard). A machine that reads a seed one column at a time and then says yes or no. The number of **states** is how many different situations it can tell apart.

**One-sided.** Said of an automaton whose yes can be trusted, but whose no only means "not settled".

**SAT solver** (standard). A general program for yes-or-no puzzles with many conditions. It is used here for checking, because it shares no code with the other programs.

**Core-hour** (standard). One processor core working for one hour. Eight cores for one hour make 8 core-hours.

**Fair sample.** Random seeds drawn so that every allowed seed is equally likely.
