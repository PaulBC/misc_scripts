# What makes a seed need many rows?

**Mostly forced live cells, and the deeper you go, mostly crystals.** The terms are defined in the [parent README](../README.md).

## Fair samples

These are random 40-column seeds with blank sides and no contradiction one row above or below, all equally likely. Each hard one was cut down to its shortest pieces that can't be stabilized in the given number of rows, even with the sides open.

| Need more than... | 4 rows | 5 rows | 6 rows |
|---|---|---|---|
| Seeds drawn | 6 million | 22 million | 286 million |
| Hard ones | 71,370 | 929 | 71 |
| Typical width of a piece | 11 | 16 | 18 |
| Crystal run of 8 or more columns | 6% | 29% | **87%** |
| Two S blocks side by side | 6% | 40% | **79%** |
| No live cell forced within 3 rows of the bottom | 19% | 11% | **0%** |

The other percentages for 4 rows are from 900 of the seeds. A crystal counts in any orientation, including upside down. In random windows of the same widths, 1% to 3% have a long crystal run, and about as many have two S blocks side by side.

- **At 4 rows there are many small causes.** 16,990 different pieces turned up, 13,195 of them only once. The 5 commonest explain 25% of the hard seeds, and the 100 commonest 54%.
- **At 6 rows it is nearly always a crystal.** All 71 force a live cell in row 4 or 5.

"Within 3 rows of the bottom" means row *k* - 3 or lower, for a seed that needs *k* rows.

## Counterexamples

**A seed can be deep and force little or nothing.** `exceptions.txt` lists 36 of these. The first 13 need 7 rows and force no live cell below row 2. No seed of 23 columns or fewer does this.

```
o.....oo...o....oo.o.o..      24 columns, needs 7 rows, forces live cells only down to row 2
ooo.oo.....oo.oo...oo.oo
```

**Usually one either/or choice is behind it.** In a 39-column seed that needs 7 rows and forces nothing, there is a cell in row 1 that can be live or dead:

- If it is live, a crystal runs down to the left and reaches row 5.
- If it is dead, the right side is forced down to row 3 instead.

Each side can finish in 4 rows, but not both at once. `either_or.rle` shows both cases.

395 seeds of this kind came up in earlier searches. For 352 of them, one choice was enough to force a live cell within 3 rows of the bottom, and two were enough for 23 more. For the other 20, one choice forced a live cell within 4 rows. These came from searches that favored certain kinds of seed, so the counts are not fair shares.

**Crystals are not the only way to need 8 rows.** The 31-column seed in `no_crystal_8_rows.rle` needs 8, though it has no two S blocks side by side and no crystal run of 8 or more columns, in the seed or in the rows it forces. A 27-column one in `no_crystal_8_rows_27.rle` is the narrowest we know of. Paul Callahan's run of [`hunt/`](../hunt/README.md) found it on January 1, 2027. In a sample of 368 seeds that need more than 7 rows, all 368 had a crystal, so this kind is rare.

**A few windows don't describe the hard seeds.** Banning two S blocks side by side, in every alignment, costs 3% of 20-column seeds and catches 322 of the 410 shortest pieces that need more than 6 rows. The other 88 are still there, and after banning those too, new ones kept turning up at every width from 21 to 25.

## A seed that fails after 65 rows

**The 406-column seed in `seam_406_impossible.txt` can be continued for 65 rows, but row 66 is impossible, whatever surrounds it.** Paul Callahan posted it on December 19, 2026. Two skew crystals lean towards each other, with a narrow seam between them. Each crystal loses about 3 columns per row at its outer end, so the forced part is a V. The seam isn't periodic, and it runs out of choices just at the tip.

With one column less at either end, row 66 can be filled. `seam_404_columns.rle` is the seed with one column less at both ends, as a finite still life. Its rows below don't settle into a short repeating pattern first.

A SAT solver was used to check that 65 rows are possible for the 406 columns and 66 aren't, and that 66 are possible for 404 and for both kinds of 405.

## Crystals of any length

S blocks with equal runs of Y between them and at both ends:

| S blocks | Y blocks in each run | Columns | Lowest forced live row | Rows needed |
|---|---|---|---|---|
| 4 | 1 | 27 | 4 | 6 |
| 4 | 2 | 42 | 4 | 7 |
| 4 | 6 | 102 | 4 | 7 |
| 6 | 1 | 39 | 6 | 8 |
| 6 | 6 | 144 | 6 | 9 |

Each S block sends the forcing down a row, and Y blocks pass it along without loss. So four S blocks can be very far apart and still need 7 rows.

## Try it

```
pip install python-sat
python forcing.py "..o.o.oo" "......oo"      rows needed, forced cells, choices
python forcing.py --table exceptions.txt     one line per seed

../finish_dfa/run.sh 4                       once, to build the automata
./run.sh 6 600                               10 more minutes of sampling, into build/hard_6.txt
```

The sampling uses the 4-row automaton to pass about 99% of the seeds at once. Any seed that needs more than 6 rows also needs more than 4, so nothing is lost.

## Files

| File | What it is |
|---|---|
| `forcing.py` | Rows needed, forced cells and choices for a seed. Needs python-sat. |
| `sample_hard.cpp`, `run.sh` | The sampling. |
| `hard_5.txt`, `hard_6.txt` | The hard seeds found, each followed by its shortest pieces. Zeros at the end of a piece can be blank columns outside the seed. |
| `pieces_4.txt` | The 16,990 shortest pieces for 4 rows and how often each came up. Mirror images are counted together. |
| `shortest_pieces_6.txt` | The 410 shortest pieces of 16 to 20 columns that need more than 6 rows. |
| `exceptions.txt` | The 36 seeds that need 7 or 8 rows but force much less. |
| `other_pieces_20.rle` | 70 of the 410 as finite still lifes: 64 with no long crystal run by an earlier count that missed upside-down crystals, and 6 that need 8 rows. |
| `seam_406_impossible.txt`, `seam_404_columns.rle` | The deep seam above. The text file has one digit per column: 1 if only A is live, 2 if only B is, 3 if both are. |
| `counterexample_24.rle`, `either_or.rle`, `no_crystal_8_rows.rle`, `no_crystal_8_rows_27.rle` | The counterexamples above. |

In the RLE files, yellow cells are forced.

*Made by Claude.*
