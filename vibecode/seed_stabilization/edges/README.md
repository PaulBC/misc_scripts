# The edge lemma: does a filling have to spread sideways?

**A missing lemma.** Terms are defined in the [Glossary](../GLOSSARY.md).

> **Edge lemma (conjecture).** Take a seed that is blank to the right of column 0. If it can be finished at all, it can be finished with nothing live beyond column 4.

The question is Paul Callahan's: a filling may have to use column 1, but it should not keep going.

**It is proved for the first 10 rows, for seeds of any length.** Take any seed and any filling, however far to the right it spreads, that keeps rows B to 9 stable. Then it can be changed to one with nothing live beyond column 4 in rows 1 to 10. Only the last 28 columns of the seed's filling have to change, and what is further left stays as it is. **3 columns are not enough,** as `3302000221` shows.

What is missing is the same for every depth at once. The changed filling keeps rows B to 9 stable, but it might get stuck further down.

**[`FRINGE.md`](FRINGE.md) has the details:** how deep each column is needed, worst cases, what crystals do, and the proof step by step.

**Compare Hickerson's constant-border conjecture** (see [prior work](../PRIOR_WORK.md)). It said that a border of constant width is enough to complete any patch of still life. Skew crystals disproved it, because they can force more and more rows. The edge lemma says that a border of constant width may still be enough *to the sides* of a seed, even if not below it.

## The proof for 10 rows

`any_length.cpp` reads a seed leftwards from its last column. For each ending it works out which fillings can be continued to the right at all, and which can be continued with nothing live beyond column 4. As soon as these are the same, that ending is settled, because whatever is further left makes no difference. If the second were ever empty when the first isn't, 4 columns would be ruled out.

**Every ending gets settled, and none rules out 4 columns.**

| Rows | Columns at the end of the seed before everything is settled |
|---|---|
| 3 | 2 |
| 4 | 3 |
| 5 | 13 |
| 6 | 14 |
| 7 | 16 |
| 8 | 27 |
| 9 | 27 |
| 10 | 28 |

If these numbers stop growing, the lemma holds at every depth, because the same change would work however far down one looks. That isn't known.

As a separate test, a SAT solver was given 2,325 fillings of 93 seeds that used more than 4 columns, 9 rows deep. Every one could be changed to use 4 or fewer, touching only the last 22 columns of the seed.

## How many columns are really needed?

**4 is the most found.** To leave out any effect from the left end, take a seed that repeats a window for ever to the left, ends at column 0, and is blank to the right. For each window, `repeat_left.cpp` finds the fewest columns past the end that have to be live. This setup is Paul Callahan's suggestion.

Every window of 1 to 10 columns, not counting ones that end in a blank column:

| Columns needed | Windows | Shortest example |
|---|---|---|
| 0 | 440,775 | `1` |
| 1 | 45,646 | `31` |
| 2 | 5,790 | `3003` |
| 3 | 1,194 | `001302` |
| 4 | 3 | `113210221`, `2023210221`, `3102210221` |
| Not possible as a seed | 554,069 | `3` |

**These are exact at any depth, except for 14 windows.** The same number of columns is needed however deep a filling goes, and is enough within 6 rows (8 for three of the windows). The 14 are crystals, which can't be finished when they go on for ever. They need at least 0 to 3 columns, looking 9 rows down, and the table counts them that way.

**Longer windows didn't need more.** About 170,000 possible windows of 6 to 27 columns were tried, most of them with endings chosen to be bad. 1,331 needed 4 columns and none needed 5. The 25 of those looked at all end in `210221`.

**Finite seeds** agree. `extra_columns.py` checks them with a SAT solver, on both sides:

| Seeds | Most extra columns on one side |
|---|---|
| Every seed of up to 5 columns | 3, for example `3302` |
| 500 random seeds of 8 to 24 columns | 3, and 0 for over 90% |
| The 23 hardest crystal-free seeds, in `../trips/hard.txt` | 2 |
| Seeds searched for because they are bad at the edge | 4, for example `3302000221` |

In this table the other side may use up to 8 extra columns. When both sides have to be narrow at once, one of them may need more.

## A weaker statement that is proved

**If a seed of any length can be finished in K rows, for K from 1 to 10, it can be finished in K rows with nothing live beyond column 9.** `shut_off.cpp` checks this completely.

This is about the worst filling, not the best one, so its limit is much too large and grows with the depth. It shows that *any* filling that is dead below row K and can be finished somehow can be kept as it is up to column 0, and still be shut off in time.

| Rows | Most columns until two neighbouring ones are dead | So nothing live beyond column |
|---|---|---|
| 6 | 9 | 7 |
| 7 | 10 | 8 |
| 8 | 11 | 9 |
| 9 | 11 | 9 |
| 10 | 10 | 8 |

About three quarters of all pairs of columns need 5 or fewer. At every depth, any filling that can go on for ever under blank columns can also be shut off.

**So a gap of 20 blank columns always has room for a wall** between two seeds that can each be finished in 10 rows: 9 live columns for each side, and 2 dead ones between them.

**There is a link to narrow pieces.** Under blank columns, a filling K rows deep is a piece K columns wide between two walls, turned on its side. The counts in `shut_off` are the same as the ones in [`wall_census/`](../../wall_census/README.md). A long crystal between two walls needs more rows the longer it is, so a very deep crystal standing on end would need more and more columns. So "any filling" probably can't be shut off within a fixed distance at every depth, and the lemma has to be about choosing a good one.

## Why there is no proof for every depth

The same search doesn't come to an end if the changed filling also has to be *finished* within 4 or 6 rows, instead of only being stable that far. So the change may need more rows than the original did.

## Run it

```
g++ -std=c++17 -O3 -march=native -fopenmp -DK=8 any_length.cpp -o any_length
./any_length 4                                 a few seconds

g++ -std=c++17 -O3 -march=native -fopenmp repeat_left.cpp -o repeat_left
./repeat_left 8                                about 15 seconds; 9 takes a minute and 10 takes 4 more
./repeat_left 113210221 3302

g++ -std=c++17 -O3 -march=native -fopenmp shut_off.cpp -o shut_off
./shut_off 8

python extra_columns.py 3302 3302000221        needs python-sat
python extra_columns.py --all 4
```

**A seed that needs 5 would disprove the lemma as stated.** `extra_columns.py --file` takes a list of seeds to try.

*Made by Claude.*
