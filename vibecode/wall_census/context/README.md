# Standard cut slices and the context depth test

Two programs:

- `cutslices.cpp`: how the 20 standard slices were chosen, and what share of windows they cut
- `ctx.c`: depth of every window placed between two of the 20 slices (all 400 pairs)

Census depth throughout means the number of nonempty rows below the seed before the first empty row.

## 1. What a slice is

A slice is two neighbouring columns, 6 cells tall each: the 2 seed cells (rows A and B) and the 4 cells below them. Below that it is dead.

In `slices.txt` each line is one slice, 6 tokens from top to bottom: row A, row B, rows 1 to 4. Each token is 2 characters: left column, then right column. Example:

```
oo o. .. oo .o ..     row A = oo, row B = o., row 1 = .., row 2 = oo, row 3 = .o, row 4 = ..
```

## 2. How the 20 were chosen (`cutslices.cpp`)

**Windows** are two seed rows, m columns wide, that can be completed by 4 rows below and then an empty row. The left and right sides are open (not checked). At m = 12 there are 8,279,123 of them.

A window is **cut** by a slice if some completion of the window contains that slice in two neighbouring columns, with at least MARGIN window columns on each side of it. All 12 cells of the slice must match: the seed cells and the 4 rows below. The default margin is 2. A window counts once, however many completions it has.

**Greedy:** start with no slices, then repeatedly add the slice that cuts the most windows not yet cut. The standard 20 are the first 20 picks at m = 12, margin 2. `greedy_m12.txt` has the full run and `all68_m12.txt` the full list. All windows are cut after 68 picks. This is greedy, not minimal.

Share of the m = 12 windows cut after each pick:

| Pick | Slice | Cut so far |
|---|---|---|
| 1 | `.. .. .. .. .. ..` | 35.279% |
| 2 | `.o o. .. .. .. ..` | 60.531% |
| 3 | `oo o. .. oo .o ..` | 77.222% |
| 4 | `.. o. .o .. oo ..` | 87.690% |
| 5 | `o. o. .. oo .. ..` | 92.746% |
| 6 | `o. .. oo .. .. ..` | 95.391% |
| 7 | `.o oo .. oo .o ..` | 97.201% |
| 8 | `oo .o .. oo o. ..` | 98.141% |
| 9 | `o. .o .. .. .. ..` | 98.640% |
| 10 | `.. o. oo .. oo ..` | 99.012% |
| 11 | `.. oo .. .. .. ..` | 99.214% |
| 12 | `oo .. .. .. .. ..` | 99.363% |
| 13 | `.o .o .. oo .. ..` | 99.487% |
| 14 | `o. oo .. oo .o ..` | 99.560% |
| 15 | `.. .o oo .. oo ..` | 99.624% |
| 16 | `.. .. .o .o .. ..` | 99.675% |
| 17 | `.o .. .o oo o. .o` | 99.718% |
| 18 | `o. .. .o .o .o ..` | 99.758% |
| 19 | `o. .. o. oo .o o.` | 99.797% |
| 20 | `.o .. o. o. o. ..` | 99.828% |

Greedy runs at other widths are in `greedy_m10_counts.txt` and `greedy_m11_counts.txt`. These use their own picks, not the standard 20. They cut every window after 59 and 67 picks.

### Windows the standard 20 do not cut

Share of all windows of that width (completed within 4 rows), by width and margin:

| Width \ Margin | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|
| 10 | 0.39% | 2.38% | 21.8% | | |
| 11 | 0.25% | 1.17% | 7.67% | | |
| 12 | 0.17% | 0.66% | 3.29% | 24.4% | |
| 13 | 0.14% | 0.41% | 1.64% | 9.20% | |
| 14 | 0.11% | 0.28% | 0.92% | 4.01% | 26.6% |

The number of allowed positions is width − 1 − 2 × margin. With the same number of positions, a larger margin misses more, because cuts near an edge are less constrained.

Allowing 5 rows (build with `-DK=5`) counts every window that can be completed at all at width 10: there are 596,038, and none needs 6 rows. It also gives more completions for a slice to fit into. At width 10, margin 2:

- 1,023 windows are not cut, 0.17%, so 99.83% are cut.
- Of the 310 windows that need the fifth row, 292 are cut and 18 are not.

### Build and run

```
g++ -O3 -march=native -fopenmp -DK=4 cutslices.cpp -o cutslices     # needs frieze.hpp
./cutslices 12 20                       # greedy, 20 picks, margin 2
./cutslices 12 0 4 slices.txt           # share not cut by the standard 20 at margin 4

g++ -O3 -march=native -fopenmp -DK=5 cutslices.cpp -o cutslices5
./cutslices5 10 0 2 slices.txt          # same, 5 rows allowed

DUMP=1 ./cutslices 10 0 2 slices.txt | grep '^W'    # every window with its cut flag
```

Usage: `./cutslices M P [MARGIN [slices.txt]]`. A slices file preloads those slices as already chosen; with K = 5 they are padded with dead rows. In the `DUMP` output each window is a string of letters, one per column, where letter = row A bit + 2 × row B bit, followed by 1 if cut, 0 if not.

Measured on 2 cores: about 3 minutes per pass at m = 14. Each extra column costs about 4 times more.

## 3. Context depth test (`ctx.c`)

Every 2 × m seed window is placed between two slices, one on each side, for all 20 × 20 pairs. The slices' cells are fixed and everything below row 5 of the slices is dead, so the piece is walled from there down. For each pair, the program reports how many windows can be completed (joinable) and the deepest census depth needed. The first line is the plain walled census (dead walls).

Results so far (exhaustive):

| Width | Deepest, dead walls | Deepest, worst of 400 contexts |
|---|---|---|
| 3 | 4 | 9 |
| 4 | 5 | 11 |
| 5 | 5 | 10 |
| 6 | 6 | 10 |
| 7 | 7 | 11 |
| 8 | 7 | 10 |
| 9 | 7 | 10 |
| 10 | 7 | 10 |
| 11 | 7 | 11 |
| 12 | 8 | 10 |

So any piece up to 12 columns wide that can be completed between two of the 20 slices needs at most census depth 11. At width 12 only 9 (window, context) cases reach depth 10, in 6 of the 400 contexts, and each of those contexts uses slice 16, 17 or 19.

### The two ends act almost independently

Write J(s, t) for the number of joinable windows with slice s on the left and t on the right. Slice 1 is dead below the seed. If the two ends did not affect each other, J(s, t) would equal J(s, 1) × J(1, t) / J(1, 1). At width 12 this holds within 2% for all 400 contexts, and within 1% for 397 of them. At width 11 it is within 3% for all, and within 1% for 389.

| Left, right | Left end alone | Right end alone | Product | Actual (width 12) |
|---|---|---|---|---|
| 19, 17 | 20.9% | 20.9% | 4.39% | 4.35% |
| 17, 17 | 28.4% | 20.9% | 5.95% | 5.90% |
| 20, 18 | 79.0% | 79.0% | 62.3% | 62.2% |

These are totals. They do not rule out rare windows where the two ends do interact.

### Build and run

```
gcc -O3 -march=native -fopenmp ctx.c -o ctx
./ctx 11 slices.txt > o11.txt
./ctx 12 slices.txt > o12.txt
```

- `ctx.c` needs no other files.
- Run width 11 first as a timing check.
- Measured on 2 cores: m = 8 takes 13 s and m = 9 takes 58 s. Each extra column costs about 4.5 times more, so m = 12 is about 1.5 hours on 2 cores.
- Memory is about 4^m bytes per table (16 MB at m = 12), with a few tables per thread.
- Without `-fopenmp` it runs single-threaded.
- Each context's line is written as soon as that context finishes.

### Output

- **Line 1:** the walled census for that width (viable windows, deepest depth with dead walls).
- **Then 400 lines**, one per (left slice, right slice): joinable windows, deepest census depth, how many windows reach it, and an example. These come out in thread order, not sorted.
- **Last line:** the deepest depth over all 400 contexts. It is followed by a histogram over windows of how much deeper the worst context is than the dead-wall depth.

### Why width 12

Windows of width m laid side by side, each cut at the given margin or more from its edges, can leave up to 2m − 4 − 2 × margin columns between neighbouring cuts. For windows of width 10 at margin 2 that is 12 columns, so width 12 in this test covers every such piece.

This test does not check that neighbouring cuts can be chosen to join each other. It only bounds the depth once they are placed.

*Made by Claude.*
