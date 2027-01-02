# Seams between two skew crystals

Work of January 1 and 2, 2027, for plain skew crystals that lean towards each other.

1. **Every seam of up to 8 columns that can go on for ever can also be ended.**
2. **A seam never gets wider,** except perhaps in its very last row.
3. **A seam that fails does so by row 66,** as far as we know. That is settled for middles of up to 11 columns.

When two skew crystals lean towards each other, there is a narrow strip between them, the **seam**. Some seams run out of choices: the one in the [406-column seed](../hard_seeds/README.md#a-seed-that-fails-after-65-rows) fails at row 66. Others can go on for ever. Paul Callahan's point is that a seam that could go on for ever, but never be ended, would be a counterexample to finitization.

## 1. Endless seams can be ended

A **position** is where a seam has got to: its last two rows, and how the two crystals line up. The programs list every position on or between loops, since a seam that goes on for ever has to end up in those. Then a SAT solver looks for an ending at each one.

| Seam width | Positions | Could not be ended |
|---|---|---|
| 1 | 81 | 0 |
| 2 | 243 | 0 |
| 3 | 781 | 0 |
| 4 | 2,586 | 0 |
| 5 | 9,794 | 0 |
| 6 | 43,985 | 0 |
| 7 | 212,139 | 0 |
| 8 | 961,012 | 0 |

So once an endless seam has settled into these positions, **it can be ended at any row**, with at most 9 new rows and within 18 columns on each side. Beyond that, both crystals stop along their free slant (see [`cuts/`](../cuts/README.md)).

**How it was checked.** Every ending, not a sample, is tested with the Life rule alone by `check()`, which uses nothing from the solver. It also tests that the slanted edges repeat, so they can go on as far as the crystals do. Up to width 7, a separate C++ program gave the same number of positions.

**A named test.** A search in December found a seam 4 columns wide that repeats every 27 rows. Its program is lost, so we can't tell exactly which seam it was. `test.py` finds that 3 of the 27 layouts have one of that kind, takes one from each, and ends it at each of its 27 rows.

### What this doesn't cover

- Seams of 9 or more columns.
- Crystals with Y blocks.
- More than one seam close together, or crystals with less than 18 columns beside the seam.
- **The seed.** This is about the seam only. The two rows of a seed can't be cut, so a seam has to go on until the slanted edges are clear of them. That is about 1/6 of the seed's width when the seam is in the middle.

## 2. A seam never gets wider (`edge.py`)

Take a crystal at least 12 columns wide. **If even one more row can be filled below the next one, the next row is crystal right up to the edge, whatever is beside it.** If not, only the very last column can differ. A SAT solver checks this for all 9 positions of the edge. Shifting the 12 columns along carries it to longer crystals, apart from the last 8 columns at the outer end, which wears away.

So a seam that goes on for ever must settle at one fixed width. In all 104 million moves between failing positions with middles of up to 11 columns (`narrow.cpp`), every outward one had no rows left after it.

## 3. How long a failing seam lasts (`life.cpp`)

*The setup is Paul Callahan's:* the seed is crystal for ever to the left and to the right, with a free middle. Nothing wears away, so how long a middle lasts can be worked out exactly. Columns that only continue a crystal don't count as middle.

| Middle | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Worst row that fails | 6 | 8 | 13 | 21 | 31 | 41 | 53 | **65** | 64 | 59 | 54 |
| Most rows a failing seam stays this wide | 4 | 6 | 9 | 13 | 17 | 29 | 25 | 22 | 26 | 27 | 31 |

This is every seed, about 450 million of them. The first 8 agree with the December table in [`NOTES.md`](../NOTES.md#seams-between-two-crystals). That table counts narrow middles again inside wider ones, so it can't show the drop after 8. Most seeds fail at once or never: with 8 columns, about 61% fail at row 1 and 35% never fail.

**Five seeds fail at row 66,** not counting mirror images, with middles of 12, 13, 16, 17 and 19 columns. The 12 is the one in the 406-column seed. They turned up when rows were put back on top of the deepest seeds (`deep.py above`), with 5 spare columns on each side. None reached row 67, but a few cases hit the limit of the search. A wide seam that has nothing to do with these could still last longer.

**They are all the same seam.** From row 2 on, the five are identical and 8 columns wide. Of 63 of the deepest seeds (those that fail at row 60 or later, and the top few with middles of 10 and 11), 60 belong to just four seams, if two seeds count as the same seam when they meet with at least 40 rows to go. In the last 12 rows only two patterns are left.

The seam of the 406-column seed has no choice in any row. It gets narrower all the way: 12 columns, then 8 for 20 rows, 7, 6, and so on down to 1, where it fails. [`seam_narrowing.png`](examples/seam_narrowing.png) shows it.

**Checked** against a SAT solver that knows nothing about the setup: 263 random seeds with crystals of finite length all fail at the same row. That check also found the reason for one extra free column on each side: without it, about 1 seed in 40 seemed to fail a row too early.

**Open:** why 66? Adding up the stays for 8 columns and less only gives about 125. A family tree of failing seams, grown upward from the two endings, may show why there are only four long branches.

## The 404-column seed

`forced.py` lists every cell that is the same in all still lifes that contain this seed, going by the next 67 rows. Below the seed they fill a triangle with no gaps, **seam included**, which ends in 4 columns at row 65. So no cut can go through this seam. The crystals simply run out at the tip. We already knew that the seed needs 65 rows and that the forced part is a V.

## Running it

```
./run.sh                 the smaller results, a few minutes on 2 cores
python end.py 7          3 minutes
python end.py 8          about 20 minutes
./life 11 50             7 minutes. Lists the seeds that last to row 50 or later.
./narrow 13 1            10 minutes and 1 GB
python deep.py above 64 5
python deep.py same 62
```

| File | What it does |
|---|---|
| `seams.py` | Lists the endless positions |
| `end.py` | Ends each of them and checks the ending |
| `test.py` | The seams that repeat every 27 rows |
| `forced.py` | The cells that the 404-column seed forces |
| `edge.py` | The edge of a crystal never retreats |
| `life.cpp` | The row at which every middle fails |
| `narrow.cpp` | How the width changes, and how long it stays the same |
| `deep.py`, `above.cpp` | The check against SAT, rows on top of deep seeds, and which seeds are the same seam |
| `examples/seam_whole.rle` | A finite still life with a 27-row seam, used twice. It shows the seam and its two ends, not a seed. |
| `examples/seam_404_forced.rle` | The 404-column seed. Yellow and blue cells are forced, green ones are a choice. `seam_404_middle.png` shows the middle close up. |

*Made by Claude.*
