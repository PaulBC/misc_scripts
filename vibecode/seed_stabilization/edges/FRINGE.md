# The fringe: how far, and how deep, a filling has to spread past the end of a seed

*The question, and the idea that the answer should be a function that only goes down, are Paul Callahan's. The proof and programs are by Claude.*

Take a seed whose last live column is column 0, with blank columns to the right. A filling may have to use some columns past the end. Call that part the **fringe**.

**The farther out a column is, the sooner it stops being needed:**

| Column past the end | Deepest row, no long crystal | With a crystal |
|---|---|---|
| 1 | 5 | goes on for ever |
| 2 | 5 | goes on for ever |
| 3 | 4 | goes on for ever |
| **4** | **2** | **4** |
| 5 or more | never | never |

"Needed down to row r" means that some seed has no filling without a live cell at row r or below, in that column or beyond it.

## What is proved, and what isn't

For seeds of any length:

- **Column 5 and beyond are never needed**, looking up to 10 rows deep.
- **Column 4 is never needed below row 4**, looking 6 to 10 rows deep.

"Looking K rows deep" means that rows B to K - 1 are stable, and anything may follow row K.

The other numbers in the table are the worst examples found, so the true ones could be higher. "Goes on for ever" was seen down to row 14.

**Not proved: the same for every depth at once.** A filling with a small fringe is only known to be stable as far down as was looked. It might get stuck below that, while one with a larger fringe doesn't. The gap is real: a [406-column seed](../hard_seeds/seam_406_impossible.txt) can be continued for exactly 65 rows and no more.

## Worst cases

Column 0 is just left of the `|`. All are complete still lifes, in [`examples/`](examples/).

```
column 4, row 2       column 3, row 4            column 2, row 5         column 1, row 5
3302000221            322022110310121023222002   322022110310130020111   3302031010230202

A   . . . o|. . . .   A   . . . .|. . . .        A   . o o o|. . . .     A   . . . .|. . . .
B   . o o .|. . . .   B   o . . o|. . . .        B   . . . .|. . . .     B   . o . o|. . . .
1   . . o .|o . o o   1   o . . o|o o . .        1   o . o o|. . . .     1   . o o .|o . . o
2   o o . .|o o . o   2   . . . .|. . o .        2   . . . o|. . . .     2   o . . .|o o o o
3   . o . o|. . . .   3   . o . .|. o . o        3   . o o .|. . o o     3   . . o o|. . . .
4   . . o o|. . . .   4   . o o o|. . o .        4   . . o .|o . . o     4   . o o .|. o . .
                      5   o . . .|o o . .        5   . o . .|. o o .     5   . . . .|o o . .
                      6   . . o o|. . . .        6   . o o .|. . . .
                      7   o o . o|. . . .
```

Each one was searched for the shallowest filling of the column named. The others may go deeper than they have to.

**The first case can be followed by hand.** The seed forces live cells at row 1, column 1 and at row 2, columns 1 and 2, and dead ones at row 1, column 2 and at row 3, columns 1 to 3.

1. The dead cell at row 1, column 2 touches three live cells, so it needs a fourth: row 1 or row 2 of column 3.
2. If both are live, the cell at row 2, column 2 has four neighbours and dies.
3. If one is live, it has one live neighbour so far, and the only place left for another is column 4.

## Crystals

**A crystal can need its fringe for ever.** Paul Callahan had seen that it can go out 2 columns indefinitely, and that is right. Whether it does depends on where the crystal is cut off. This one repeats every 3 rows. Only forced cells are shown, with `?` for the rest:

```
ends in 022110231          ends in 023102211

A   o . . o o|. . . .      A   . . . o o|. . . .
B   . . o o .|. . . .      B   . o o . .|. . . .
1   o o . . .|o . . ?      1   o o . . o|o o . .
2   o . . o o|. o . ?      2   . . . o o|. . o .
3   . . o o .|. o ? ?      3   . o o . .|. ? ? ?
4   o o . . .|o ? ? ?      4   o o . . o|o ? ? ?
5   o . . o o|. ? ? ?      5   . . . o o|. . ? ?
6   . . o o .|. ? ? ?      6   . o o . .|. ? ? ?
7   o o . . .|o ? ? ?      7   o o . . o|o ? ? ?
```

- **On the left,** column 1 is forced every 3 rows for ever. Column 2 was needed down to row 9.
- **On the right,** column 1 is forced every 3 rows, and something in column 3 was needed as far down as was looked, 14 rows. So a crystal's fringe can be **3** columns wide.
- Of the 14 ways to cut off this crystal that leave a live last column, 7 need no fringe at all. None needed column 4.

These were tests of finite crystals with about 15 S blocks, not proofs.

## The proof

Fix the depth K. A **slice** is what a filling has in two neighbouring columns, rows 1 to K. Whether a column is stable depends only on it and the columns on either side, so a filling is a chain of slices.

Read the seed leftwards from its last column. For each ending, define two sets of slices at its left edge:

- **ANY:** those from which the filling can go on to the right for ever, with no limit.
- **FEW:** those from which it can, with nothing live beyond column 4.

FEW is part of ANY. Both are worked out one column at a time, and each step uses only the two sets, the last two digits, and the new digit.

1. **If ANY is empty,** no seed with that ending is possible. Drop it.
2. **If FEW is empty and ANY isn't,** that ending needs more than 4 columns. The claim is false.
3. **If FEW and ANY are equal, the ending is settled.** Whatever is further left, they stay equal. So any filling can keep everything to the left of that point and be changed to the right of it so that nothing is live beyond column 4.
4. **Otherwise** try all four digits to the left. Two endings with the same sets and the same last two digits behave alike, so only one is followed.

There are finitely many sets, so this must end or repeat. **It ends: every ending is dropped or settled, and case 2 never happens.** With 10 rows, the longest ending needed has 28 columns.

The limit on column 4 is proved in the same way, with FEW also not allowing anything there below row 4.

## If you doubt it

The proof relies on the programs. Here is what there is to check them with.

- **`check_small.py` is a second version for 3 to 6 rows.** It is about 60 lines of plain Python, follows the definitions above directly, and shares no code with `any_length.cpp`. Both settle at the same lengths: 13 columns for 5 rows, and 14 for 6.
- **A SAT solver** changed all 2,325 fillings it was given to use 4 columns or fewer, 9 rows deep.
- **`repeat_left.cpp`** agrees for every seed that repeats 1 to 10 columns, where the answer is exact at any depth except for crystals.

Points that deserve a careful look:

- **Row A isn't checked.** A seed counts even if nothing could go above it. That only makes the claim stronger.
- **Row K isn't checked** either. This is the gap between "10 rows deep" and a real stabilization.
- **"For ever" in ANY** means as many blank columns as you like, for K rows. It doesn't mean that the filling is finite.
- `any_length.cpp` recognises repeated sets by a 128-bit fingerprint, so two different ones could in principle be confused. `check_small.py` compares the sets themselves.

## Run it

```
python check_small.py 5                        a few seconds; 6 takes about 20

g++ -std=c++17 -O3 -march=native -fopenmp -DK=8 any_length.cpp -o any_length
./any_length 4                                 4 columns are enough
./any_length 4 4 4                             nothing from column 4 on is needed below row 4
./any_length 4 4 1                             prints an ending that shows row 1 isn't enough

-DK=10 takes about 2 minutes on 2 cores. -DK=11 hasn't been done. It needs a few GB, and probably half an hour or more.
```

*Made by Claude.*
