# wall_census

Exhaustive check that every walled piece of a Life still life can be finished.

A **walled piece** of width *w* is a pair of rows, each *w* cells wide, with dead cells beyond both ends that must
stay dead. Rows are added below one at a time. A new row may follow when every cell of the row above it obeys the
still-life rule and none of the dead cells just outside the piece is born. As in the stabilizer census, the top
row of the starting pair (the seed) is not checked.

A piece is **viable** if rows can be added forever. The question is whether every viable piece can also be
**finished**: brought to an empty row after finitely many rows, so the half-plane below is empty.

## Result

For every width from 3 to 16, every viable walled piece can be finished.

| width | viable pieces | never finish | deepest (census-style) | pieces at that depth |
|---|---|---|---|---|
| 3 | 46 | 0 | 4 | 4 |
| 4 | 181 | 0 | 5 | 8 |
| 5 | 675 | 0 | 5 | 10 |
| 6 | 2,572 | 0 | 6 | 10 |
| 7 | 9,637 | 0 | 7 | 4 |
| 8 | 35,825 | 0 | 7 | 12 |
| 9 | 134,084 | 0 | 7 | 28 |
| 10 | 500,776 | 0 | 7 | 36 |
| 11 | 1,865,699 | 0 | 7 | 114 |
| 12 | 6,961,710 | 0 | 8 | 4 |
| 13 | 25,964,833 | 0 | 7 | 472 |
| 14 | 96,796,585 | 0 | 8 | 18 |
| 15 | 360,958,474 | 0 | 8 | 68 |
| 16 | 1,345,887,610 | 0 | 8 | 102 |

"Census-style depth" is the number of nonempty rows below the seed before a single empty row, as in the
stabilizer census. The program itself counts rows until two empty rows in a row (its state is a pair of rows), so
its number is the census depth plus 2.

Width 14 takes about 9 minutes on 2 cores and 270 MB. Each extra column multiplies time and memory by about 4:
width 15 needs 1.1 GB, width 16 needs 4.3 GB. On an 11-core laptop, width 15 took 20 minutes and width 16 just
under 2 hours.

### Comparing with the census

The setting differs from the stabilizer census in three ways, so the depths are not directly comparable:

1. **Sides.** A census window has open ends: the stabilizing rows may spread sideways. A walled piece is confined
   to its columns. For the same seed, the walled depth is at least the open-ended depth and can be much more. The
   deepest walled seeds at widths 12 and 14 all fit in finite still lifes with at most 4 rows below the seed once
   they may use a few extra columns on each side (checked by SAT, minimizing the bounding box).
2. **Which seeds count.** The census counts genuine windows: ones that extend several rows up and down with open
   ends. Here, viable means continuing forever between the walls.
3. **The seed's surroundings.** A census window is cut from a longer strip. A walled seed has dead cells beside
   it in both seed rows too.

At width 12 the deepest cases contain no skew-crystal windows. By eye, they look like short skew edges that cannot
leave the piece and have to be finished against a wall. At width 15 a short stretch of skew crystal first shows
up among the deepest pieces.

## Cylinders

With `--wrap` the piece is a cylinder: column w−1 is next to column 0, and there are no dead cells outside. A
cylinder state is a pair of rows of a strip that repeats with period dividing w. A viable cylinder state that never
reaches the empty pair is a periodic strip that cannot be stabilized by an empty half-plane.

| circumference | viable states | never finish | deepest (census-style) |
|---|---|---|---|
| 3 | 57 | 27 | 4 |
| 4 | 163 | 0 | 8 |
| 5 | 693 | 0 | 5 |
| 6 | 2,729 | 0 | 6 |
| 7 | 9,544 | 0 | 5 |
| 8 | 36,787 | 0 | 5 |
| 9 | 139,206 | 18 | 6 |
| 10 | 512,661 | 0 | 6 |
| 11 | 1,926,873 | 0 | 6 |
| 12 | 7,207,693 | 72 | 7 |
| 13 | 26,819,835 | 0 | 6 |
| 14 | 100,191,431 | 0 | 8 |
| 15 | 373,822,587 | 180 | 7 |
| 16 | 1,393,417,843 | 0 | 7 |

Counts include every rotation and reflection of a state. On a laptop with 11 cores, circumference 15 took 47
minutes and 16 took 3.8 hours.

At circumference 3 the states that never finish belong to a comb: vertical lines 3 columns apart, each with a
one-cell tooth every third row (rows `o..`, `o..`, `oo.` repeating). With period 3 every line must be ended the
same way, and that is impossible. On cylinders of circumference 6 or 9 the same rows can be finished, because
neighbouring lines may then be ended differently.

From circumference 4 on, every state that never finishes belongs to the skew crystal family, and each repeats
every 3 rows:

- at 9, the skew crystal itself: one row pair up to rotation and reflection, `...oo..oo` over `.oo...oo.`;
- at 12, the crystal with one 3-column insert, a single tooth-and-line unit of the comb (its 3 row pairs are one
  pattern in its 3 phases);
- at 15, the crystal with two inserts, either side by side or apart (2 patterns, 180 states).

Deleting an insert from a 12- or 15-column pattern leaves the pattern 3 columns shorter. So states that never
finish should occur only at circumferences 9 + 3k, and 13, 14 and 16 have none.

## Open pieces

With `--open` there are no walls. The cells beyond both ends are free and are never checked, and a cell in the first
or last column only has to obey the rule for some choice of the three outside cells next to it. That choice is
made afresh at every step: the outside is not remembered, so the only condition on the sides is that they cannot
immediately contradict the piece. This allows every continuation that real open ends would allow, and possibly a
few more, so its depths are lower bounds for open-ended pieces.

| width | viable pieces | never finish | deepest (census-style) | pieces at that depth |
|---|---|---|---|---|
| 2 | 16 | 0 | 0 | 12 |
| 3 | 58 | 0 | 2 | 3 |
| 4 | 219 | 0 | 2 | 21 |
| 5 | 825 | 0 | 3 | 23 |
| 6 | 3,073 | 0 | 4 | 2 |
| 7 | 11,481 | 0 | 4 | 53 |
| 8 | 42,863 | 0 | 5 | 2 |
| 9 | 159,819 | 0 | 5 | 22 |
| 10 | 596,038 | 0 | 5 | 171 |
| 11 | 2,222,698 | 0 | 5 | 1,105 |
| 12 | 8,287,179 | 0 | 6 | 2 |
| 13 | 30,899,404 | 0 | 6 | 14 |
| 14 | 115,209,245 | 0 | 6 | 128 |
| 15 | 429,548,728 | 0 | 6 | 859 |
| 16 | 1,601,553,663 | 0 | 6 | 4,881 |

Every viable open piece finishes, about two rows sooner than walled pieces of the same width. Open pieces are
slower to compute than walled ones (width 13 took 165 s on 2 cores), because the first and last columns can only be
checked loosely. On an 11-core laptop, width 14 took 7 minutes, width 15 took 42 and width 16 took 2 hours 39 minutes.

## Comparing the three counts

Viable pieces for each kind of edge (for cylinders, width means circumference):

| width | walled | cylinder | open | cylinder / walled | open / walled |
|---|---|---|---|---|---|
| 3 | 46 | 57 | 58 | 1.239 | 1.261 |
| 4 | 181 | 163 | 219 | 0.901 | 1.210 |
| 5 | 675 | 693 | 825 | 1.027 | 1.222 |
| 6 | 2,572 | 2,729 | 3,073 | 1.061 | 1.195 |
| 7 | 9,637 | 9,544 | 11,481 | 0.990 | 1.191 |
| 8 | 35,825 | 36,787 | 42,863 | 1.027 | 1.196 |
| 9 | 134,084 | 139,206 | 159,819 | 1.038 | 1.192 |
| 10 | 500,776 | 512,661 | 596,038 | 1.024 | 1.190 |
| 11 | 1,865,699 | 1,926,873 | 2,222,698 | 1.033 | 1.191 |
| 12 | 6,961,710 | 7,207,693 | 8,287,179 | 1.035 | 1.190 |
| 13 | 25,964,833 | 26,819,835 | 30,899,404 | 1.033 | 1.190 |
| 14 | 96,796,585 | 100,191,431 | 115,209,245 | 1.035 | 1.190 |
| 15 | 360,958,474 | 373,822,587 | 429,548,728 | 1.036 | 1.190 |
| 16 | 1,345,887,610 | 1,393,417,843 | 1,601,553,663 | 1.035 | 1.190 |

From width 6 on, open pieces outnumber walled ones by less than 20%, and the ratio settles at about 1.19. Cylinders
settle at about 1.035 times the walled count.

Open is always the largest, because dead walls and wrapping around are each one of the choices that the free outside
cells allow: every viable walled piece and every viable cylinder state is also a viable open piece.

The ratios stay fixed because all three counts grow by the same factor, about 3.73 per extra column. This suggests
that the edge rule matters only near the ends of a typical piece: a few columns in, the cells no longer depend on
what the edge was, so changing the edge rule multiplies the count by a constant instead of changing its growth rate.

This is a statement about typical pieces, not all of them. Rare long-range effects do not show up in the counts. The
skew crystal, for example, accounts for only 18 of the 139,206 viable states at circumference 9.

## Build and run

```
gcc -O3 -march=native -fopenmp -o walled walled.c
./walled 12
```

OpenMP is optional; without `-fopenmp` the program runs on one core. Options:

| option | meaning |
|---|---|
| `--show K` | print K of the deepest pieces with a canonical closing (default 2) |
| `--dump D FILE` | write every viable piece needing at least D rows (program's count), with its canonical closing |
| `--sample K SEED FILE` | write K random viable and K random non-viable pieces, for independent checking |
| `--open` | no walls: the cells beyond both ends are free (see Open pieces) |
| `--wrap` | cylinder of circumference WIDTH (3 to 16) instead of a walled piece |
| `--never FILE` | write every viable state that never reaches the empty pair |
| `--quiet` | no progress lines |

The **canonical closing** is the one taken step by step: from each pair, the next pair one row closer to the end
whose new row has the fewest live cells, ties broken by reading the row left to right with `.` before `o`. It is
consistent: a piece's closing is its first new row followed by the canonical closing of the pair that row makes.

### Method

The program stores one byte per pair of rows (4^width of them) and no edges. Legal next rows are generated when
needed, by a backtracking search across the columns. Viability is found by repeated passes that delete pairs with
no viable next row, until nothing changes. Distances to the empty pair are then assigned level by level.

### Running one width and keeping the outputs

`run_width.sh` runs `walled` for one width and saves everything it produces:

```
./run_width.sh 15 2718            # walled piece of width 15, sample seed 2718
./run_width.sh 15 2718 --verify   # the same, then check the results with verify_walled.py
./run_width.sh 16                 # seed taken from the clock and printed
./run_width.sh --open 14          # open piece (no walls)
./run_width.sh --wrap 15          # cylinder of circumference 15
```

With NAME = `walled`, `open` or `cylinder`, for width W it writes `NAMEW.txt` (summary, histogram and 4 deepest
closings), `NAMEW.log` (progress), `NAMEW_deep.txt` (every state needing 9 or more rows to the empty pair, i.e.
census depth 7 or more, with closings), `NAMEW_never.txt` (every viable state that never empties),
`NAMEW_sample.txt` (300 random viable and 300 random non-viable states) and, with `--verify`, `NAMEW_verify.txt`.
`--verify` works for walled pieces only. Set `PYTHON` to choose the interpreter for the check, e.g.
`PYTHON=py ./run_width.sh 15 2718 --verify`.

### Drawing the deepest pieces

`walled_rle.py` turns a dump file into a LifeHistory RLE for Golly:

```
python walled_rle.py walled15_deep.txt deep15.rle            # the deepest pieces in the file
python walled_rle.py walled15_deep.txt deep15.rle --min 9    # everything needing 9 or more rows
```

It keeps one piece of each mirror pair and draws each twice. First, completed between walls: the canonical
closing from the file below the seed, and above it the closing with the fewest rows, then fewest cells, using up
to 6 free columns on each side. Second, the same seed in its smallest finite still life with no walls: the fewest
rows, then the narrowest, then the fewest cells (`--no-box` skips this). The seed window is marked: live cells in
state C, dead cells in state D.

Because a seed's top row is not checked, a few seeds have a top row that no row above can make stable, so they are
not part of any still life with dead cells beside the piece. They are listed in the file's comments and left out of
the picture; `--unstable` draws them anyway, in a separate last row that is not stable. At width 15, 3 of the 34
deepest seeds (up to reflection) are like this. The whole picture is checked cell by cell before the file is
written. The script needs python-sat and makes its own still-life clauses.

## Independent check

`verify_walled.py` checks pieces by SAT and shares no code with `walled.c`. It encodes the still-life rule
directly, by forbidding every 3-by-3 neighbourhood whose middle cell would change.

```
pip install python-sat
./walled 12 --dump 9 deep12.txt
python verify_walled.py deep12.txt
./walled 12 --sample 300 12345 sample12.txt
python verify_walled.py sample12.txt
```

- **A viable piece said to need D rows:** it confirms the empty pair is reached in D rows and not in D − 1.
- **A non-viable piece:** it confirms that for some depth up to a limit (default 30), no continuation exists.

Checked so far, with no mismatches:
- every piece needing the most rows at widths 12, 13, 14, 15 and 16 (160, 472, 1,712, 68 and 102 pieces);
- 300 random viable and 300 random non-viable pieces at each of widths 8, 10, 12, 13, 14, 15 and 16.

## Histograms for widths 15 and 16

Rows to the empty pair (census depth + 2): number of pieces.

```
width 15: 0:1 1:10608 2:1330235 3:15677234 4:82386869 5:179501404 6:73793202 7:7836092 8:418368 9:4393 10:68
width 16: 0:1 1:19512 2:3395874 3:47730071 4:290021903 5:688332660 6:285470577 7:29372555 8:1530203 9:14152 10:102
```

An earlier version of the program that stored all edges and used a queue gave identical counts and histograms for
widths 3 to 12.
