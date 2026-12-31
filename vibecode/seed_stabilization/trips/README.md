# How far is it from one home to the next?

**In random seeds, every live home tried could reach another live one nearby.** Nearly all needed 8 rows or fewer. In about 1.73 billion, only one needed more than 10, and that one can't occur in a still life. The only homes that looked stuck are in long crystals, and those may only need a longer trip.

The idea is Paul Callahan's: don't look for a short list of homes. Take them all, and ask how far you can always get from one to the next. It extends the homes in [`homes/`](../homes/README.md), which came from a fixed list of 141. Terms are defined in the [Glossary](../GLOSSARY.md).

## The question

A **home** here is any 4-wall: two neighbouring columns with given cells in rows 1 to 4, and dead below. That gives 4,096 homes, counting the seed above them.

A home is **live** if some filling goes on from it to the right for the rest of the seed. This is only seen to a certain depth, with anything allowed below.

A **trip** goes from one home to a later one. It is a finite filling of the columns between them, with everything stable. Trips share only the homes at their ends, so they can be put one after another. A chain of trips from the blank columns on the left to the blank columns on the right is a finite stabilization of the whole seed.

**So if every live home can reach another live home, you can always go on.** The question is whether that is true, and how far a trip ever has to go.

## Results

"Moved" is how many columns further right the new home is. Moving 1 means that the two homes share a column.

**Random seeds:** 5,057,664 live homes at 40,000 places, with trips of up to 8 rows.

| Columns moved | Share of homes |
|---|---|
| 1 | 85.69% |
| 3 to 5 | 13.78% |
| 6 to 8 | 0.52% |
| 9 to 17 | 0.009% |
| Not within 31 | 151 homes |

At 84% of the places, even the worst home moved 6 columns or fewer.

**All 151 that failed only needed one more row.** With 9 rows, every one of them has a trip that moves 21 columns or fewer. With up to 15 rows, the longest moved 14.

**A longer run:** Paul Callahan ran `run.sh` overnight on December 31, 2026, for about 1.73 billion live homes.

| | Homes |
|---|---|
| Needed more than 8 rows | 53,661, about 1 in 32,000 |
| Needed more than 10 rows | 1 |
| Stuck, or a dead end | 0 |

**The one exception can't occur in a still life.** It needed 11 rows, for the home with cells 12 and 10, in the format of `escape.py`, in the seed `201011230231130122131020313012023220102032001`. But nothing fits to the left of that home:

```
..   A
o.   B
..   row 1
.o   row 2
o.   row 3
oo   row 4
```

The live cell in row 3 already has 3 neighbours, so the cells to its left in rows 2 to 4 are dead. Then the ones in row 1 and row B have to be dead too, to prevent births in rows 2 and 1. That leaves the live cell in row B with at most 1 neighbour. The seed is impossible too: it has `ooo` over `o.o`, where the middle live cell has 4 neighbours before anything is added above.

**The hardest crystal-free seeds:** the 23 in `hard.txt`, which need 8 to 10 rows. Of 86,133 live homes, 98 failed with 8 rows. All 98 have a trip of 10 rows or fewer. With up to 15 rows, the longest moved 16.

**Crystals:** in a piece with 9 S blocks, one home was stuck: no trip moved 21 columns or fewer, even with 15 rows. It is the home that carries on the crystal. That limit may be the only reason, as shown below. The few other homes that needed more than 8 rows moved 8 columns.

## The deepest trips

Counting only homes and seeds that can occur in a still life:

- **Without a long crystal: 10 rows.** The search started from 142 hard homes, and made about 24,000 changes to their seeds. It never reached 11. The example moves 11 columns. See [`examples/home_10_rows.rle`](examples/home_10_rows.rle).
- **In crystals, depth and distance grow with the length.** This is for one home, allowed to move up to 40 columns:

| Skews in the crystal | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|
| Rows | 8 | 10 | 10 | 11 | 13 | 13 |
| Columns moved | 18 | 24 | 24 | 27 | 33 | 33 |

With only 21 columns allowed, the same home looks stuck from 7 skews on. The search program isn't included.

## How close together can the walls be?

On December 16, Callahan asked in the [thread](https://conwaylife.com/forums/viewtopic.php?p=243854#p243854) whether walls can be placed at bounded spacing within a bounded number of rows, outside crystals. `spacing.py` finds the best that one seed allows. A gap of *n* means that each wall starts at most *n* columns after the last.

**3,013 random seeds of 40 columns that need more than 6 rows.** Every one can be finished with walls close together. For the 784 with no piece of crystal over 9 columns, the widest gap that can't be avoided is:

| | Usually | Worst |
|---|---|---|
| With as few rows as possible | 4 to 9 | 14 |
| With up to 12 rows | 4 to 6 | **7** |

The other 2,229 have longer pieces of crystal. Their worst was 12, or 10 with 12 rows.

**The seeds in `hard.txt`.** The 21 short ones, of 25 to 41 columns, have gaps of 7 to 12. The two long ones have 19 and 21. Those two were made by gluing halves that conflict in the middle, and the gap is right there. With up to 13 rows, the 21 doesn't get any smaller.

- [`examples/walls_10_rows.rle`](examples/walls_10_rows.rle): the seed with the gap of 21
- [`examples/walls_random_7_rows.rle`](examples/walls_random_7_rows.rle) and [`walls_random_9_rows.rle`](examples/walls_random_9_rows.rle): the worst random seed, with a gap of 14 in 7 rows, or 6 in 9 rows

**This is about walls, and not about homes.** It shows that close walls exist for these seeds. Trips are a stronger claim: that you can go on from *every* live home, whatever was chosen before.

## How long can a dead end last?

Two walls close together leave a narrow piece between them. Some pieces are **dead ends**: they can't go on for ever. `dead_ends.c` counts how many more rows they can take. This is a complete count.

| Width of the piece | If it lasts this many rows, it lasts for ever |
|---|---|
| 3 columns | 4 |
| 4 | 3 |
| 5 | 2 |
| 6 | 3 |
| 7, 8 | 4 |
| 9 | 3 |
| 10 to 12 | 4 |
| 13 to 15 | 5 |
| 16 | 6 |

At 16 columns, run by Paul Callahan, there are 2,949,079,686 dead ends. 99.3% of them can't take even one more row, and only 12 can take 5.

This matters because a piece that can go on for ever can also be finished: that is checked up to 19 columns in [`width_limits/`](../width_limits/README.md). So for pieces of up to 16 columns, looking 6 rows further down is enough to know that they can be finished.

## An attempt at a proof that didn't work

Start from each home and follow every seed to its right, one column at a time. End a branch once some other home, already reached by a trip, can go on whenever the first one can. If only crystals were left, that would be a proof for every length.

At 4, 5 and 6 rows the branches never ran out. With 5 or 6 rows, their number was still doubling with every column after 40 columns, going by a random sample. The program isn't included.

**Depth seems to be the reason.** Of 575 homes found stuck with 6 rows, 562 reached another live home when 15 were allowed, and the other 13 were dead ends. A search over all seeds can't go that deep, and the SAT solver used here can, but only for one seed at a time.

## What this doesn't show

- **Many of the cases tried can't occur in a still life.** A home is only tested to its right, and random seeds are only tested downwards, not for the row above. So these results cover more than they need to. "None stuck" is still true of the cases that matter, but the shares in the tables are not the shares among real still lifes.
- **It isn't a proof.** Except for the dead ends, everything here is a sample.
- **The seeds for wall spacing had only 40 columns.** A wider seed has more places to go wrong.
- **"Live" is only seen 8 rows deep** in `trips`, and 16 rows deep and up to 45 columns in `escape.py`.
- **Random seeds are easy.** In [`wall_windows/`](../wall_windows/README.md), a careful search found windows twice as long as any random one.

## Run it

You need `g++` with OpenMP, and Python with `python-sat`. First run [`../finish_dfa/run.sh`](../finish_dfa/README.md) if you haven't. It takes about 15 minutes.

```
./run.sh
```

It tries random seeds until you stop it with Ctrl-C, and looks again at every home that fails with 8 rows. Each round takes a minute or so, and is added to a file in `results/`. Look for:

- **`STUCK`:** no trip of 15 rows or fewer that moves 21 columns or fewer. With only short pieces of crystal, that would be **a counterexample to the idea in its present form**.
- **`MORE THAN 10 ROWS`:** rare. The only one known can't occur in a still life, so check that first. The lines for all rounds so far are repeated after every round.

For particular seeds, and for the dead ends:

```
g++ -std=c++17 -O3 -march=native -fopenmp trips.cpp -o trips
./trips - 0 0 100 failed.txt hard.txt
python escape.py failed.txt

gcc -O3 -march=native -fopenmp dead_ends.c -o dead_ends
./dead_ends 15
```

Width 15 takes about 7 minutes on 2 cores and 1 GB of memory. Width 16 took 15 minutes on a laptop, and 4 GB. 17 would need 16 GB.

## How it was checked

`escape.py` works from the rule of Life and shares no code with `trips.cpp`. The number of pieces that last for ever matches [`wall_census/`](../../wall_census/README.md) for every width from 10 to 16.

*Made by Claude.*
