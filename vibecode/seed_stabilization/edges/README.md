# The edge lemma: does a filling have to spread sideways?

**A missing lemma.** Terms are defined in the [Glossary](../GLOSSARY.md).

> **Edge lemma (conjecture).** Take a seed that is blank to the right of column 0. If it can be finished at all, it can be finished with nothing live beyond column 4.

The question is Paul Callahan's: a filling may have to use column 1, but it should not keep going. **It isn't proved.** The 4 is the most that has turned up so far, not a number with a reason behind it.

It hasn't been needed for the automata, which follow the blank columns exactly for a fixed number of rows. An argument that works for every depth would need it, or something like it. For example, it is needed to say that a wide enough gap between two seeds always leaves room for a wall.

**Compare Hickerson's constant-border conjecture** (see [prior work](../PRIOR_WORK.md)). It said that a border of constant width is enough to complete any patch of still life. Skew crystals disproved it, because they can force more and more rows. The edge lemma says that a border of constant width may still be enough *to the sides* of a seed, even if not below it.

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

So what matters seems to be the last few columns of the seed. That may be the way to a proof.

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

## Why the proof is missing

The obvious way is to show that any filling that spreads further can be swapped for one that doesn't, by changing only the columns near the edge. A search for that at 4 and 6 rows didn't come to an end. Some fillings can only be put right by going back a long way to the left. A crystal standing on end is one reason to expect that.

## Run it

```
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
