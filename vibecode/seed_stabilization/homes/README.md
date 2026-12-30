# Homes: slices where the past can be forgotten

**With 141 homes and crystals left out, no seed of 24 columns or fewer gets stuck.** This is an exhaustive check of those widths. It is not known to hold for longer seeds. The terms are defined in the [parent README](../README.md).

> **Homes have since been extended.** This folder used a fixed list of 141, and the list had to keep growing. The newer version, suggested by Paul Callahan, drops the list: a home is **any** [k-wall](../GLOSSARY.md) with its cells filled in. The question is no longer how few homes are enough, but how far you ever have to go from one to the next. That work is in [`trips/`](../trips/README.md). What follows is the original version, and its results still stand.

## The idea

- **Home:** two adjacent columns fixed from row A down to row 5, and dead from row 6 down. What is to its left and what is to its right can then be settled separately.
- **Trip:** a finite filling between two homes with 0 to 8 seed columns between them, up to 20 rows deep. Two homes may also overlap by one column.
- **Stuck:** a seed is stuck if no chain of homes and trips gets along it. It may still have a stabilization that these homes don't find.

If some fixed list of homes never got stuck at any width, and seeds could also be closed off at both ends, then every seed covered by the list would stabilize within a fixed number of rows.

## Results

"Clear through" is the largest width at which no seed gets stuck.

| Homes | Seeds left out | Clear through | Stuck at the next width |
|---|---|---|---|
| **141** | those with a crystal | **24** | 47 |
| 167 | those with a crystal | 23 | 32,700 |
| 167 | none | 22 | 123 |

The 141 were found by trimming the 167 and adding back what the search showed was missing. Smaller lists cleared less: 74 homes got through 18 columns, 98 through 21.

What the first line says exactly: take any seed of 11 to 24 columns such that

- every 10-column window can be finished within 5 rows, with its sides open
- no window is in `crystal_windows.txt` (3,068 ten-column windows with a crystal run of 8 or more columns)
- it is not contradicted within 6 rows, either below or, read upside down, above

Then some chain of homes and trips covers it, except for at most 10 columns at each end.

## What is not shown

- **Longer seeds.** The list has had to grow as the width grew, and may have to keep growing.
- **The ends of a finite seed.** The all-dead slice was trimmed out of the 141, so this list doesn't close seeds off. It is still in the 167.
- **Crystals.** These need a separate argument.
- **An independent check.** Two versions of the search agreed, but they share code.

## Can one home do it alone?

These homes work together: which one to use depends on the seed that follows. A stricter kind would be a single slice from which *every* later seed can be finished.

That was tested on the [186-window seeds](../six_rows/README.md), all of which stabilize in 6 rows. Of 4,856,791 cases (a slice together with the state of the automaton) only 88 work, and random seeds go about 10,000 columns between them on average. Some seeds that repeat forever never meet one, including the blank seed. Yet a typical column of such a seed has about 1,300 possible slices. So those seeds always stabilize because the choice can be put off, not because there are a few safe slices to return to. This was a single run and hasn't been checked separately.

## Run it

```
./run.sh homes_141.txt crystal_windows.txt 25      # the first line of the table
./run.sh homes_167.txt - 23                        # the third line
```

Expect to need 8 GB of memory and 2.5 GB of disk for each list. On 2 cores the trip tables take 5 to 10 minutes and the search 3 to 4 minutes, but building `dfa6.txt` the first time takes about 15 more. It is kept for later runs.

| File | What it is |
|---|---|
| `homes_141.txt`, `homes_167.txt` | The homes, one per line: rows A, B and 1 to 5, two cells each. Mirror images are listed separately. |
| `crystal_windows.txt` | The windows left out: row A, then row B. |
| `run.sh` | Builds everything and runs the search. |
| `trip_tables.c` | Works out which trips exist. |
| `windows10.cpp` | Lists the 596,038 ten-column windows that can be finished within 5 rows. |
| `no_contradiction.cpp` | Builds the automaton for seeds not contradicted within 6 rows (441,137 states). |
| `check_seeds.cpp`, `common.hpp` | The search for stuck seeds, shortest first. |

*Made by Claude.*
