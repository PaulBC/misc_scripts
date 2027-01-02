# Can every seam between two crystals be ended?

**Up to 8 columns wide, yes, for plain skew crystals.** Work of January 1 and 2, 2027.

When two skew crystals lean towards each other, there is a narrow strip between them, the **seam**. Some seams run out of choices: the one in the [406-column seed](../hard_seeds/README.md#a-seed-that-fails-after-65-rows) fails at row 66. Others can go on for ever. Paul Callahan's point is that a seam that could go on for ever, but never be ended, would be a counterexample to finitization.

## The result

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

## What this doesn't cover

- Seams of 9 or more columns.
- Crystals with Y blocks.
- More than one seam close together, or crystals with less than 18 columns beside the seam.
- **The seed.** This is about the seam only. The two rows of a seed can't be cut, so a seam has to go on until the slanted edges are clear of them. That is about 1/6 of the seed's width when the seam is in the middle.

## The 404-column seed

`forced.py` lists every cell that is the same in all still lifes that contain this seed, going by the next 67 rows. Below the seed they fill a triangle with no gaps, **seam included**, which ends in 4 columns at row 65. So no cut can go through this seam. The crystals simply run out at the tip. We already knew that the seed needs 65 rows and that the forced part is a V.

## Running it

```
./run.sh                 widths 1 to 6, about 2 minutes on 2 cores
python end.py 7          3 minutes
python end.py 8          about 20 minutes
```

| File | What it does |
|---|---|
| `seams.py` | Lists the endless positions |
| `end.py` | Ends each of them and checks the ending |
| `test.py` | The seams that repeat every 27 rows |
| `forced.py` | The cells that the 404-column seed forces |
| `examples/seam_whole.rle` | A finite still life with a 27-row seam, used twice. It shows the seam and its two ends, not a seed. |
| `examples/seam_404_forced.rle` | The 404-column seed. Yellow and blue cells are forced, green ones are a choice. `seam_404_middle.png` shows the middle close up. |

*Made by Claude.*
