# The edge lemma: does a filling have to spread sideways?

**A missing lemma.** Terms are defined in the [Glossary](../GLOSSARY.md).

> **Edge lemma (conjecture).** Take a seed that is blank to the right of column 0. If it can be finished at all, it can be finished with nothing live beyond column 4.

The question is Paul Callahan's: a filling may have to use column 1, but it should not keep going. **It isn't proved.** The 4 is the most that has turned up so far, not a number with a reason behind it.

It hasn't been needed for the automata, which follow the blank columns exactly for a fixed number of rows. An argument that works for every depth would need it, or something like it. For example, it is needed to say that a wide enough gap between two seeds always leaves room for a wall.

**Compare Hickerson's constant-border conjecture** (see [prior work](../PRIOR_WORK.md)). It said that a border of constant width is enough to complete any patch of still life. Skew crystals disproved it, because they can force more and more rows. The edge lemma says that a border of constant width may still be enough *to the sides* of a seed, even if not below it.

## What is proved

**If a seed of any length can be finished in K rows, for K from 1 to 10, it can be finished in K rows with nothing live beyond column 9.** `shut_off.cpp` checks this completely.

It shows something stronger. Take *any* filling that is dead below row K and can be finished somehow. Keep it as it is up to column 0, and it can still be shut off in time.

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

## How many columns are really needed?

`extra_columns.py` finds the fewest extra columns for each side, with a SAT solver. It allows any filling that stays stable for 24 rows.

| Seeds | Most extra columns on one side |
|---|---|
| Every seed of 1 or 2 columns | 0 |
| Every seed of 3 columns | 1 |
| Every seed of 4 or 5 columns | 3, for example `3302` |
| 500 random seeds of 8 to 24 columns | 3, and 0 for over 90% |
| The 23 hardest crystal-free seeds, in `../trips/hard.txt` | 2 |
| 6 crystals | 2 |
| Seeds searched for because they are bad at the edge | **4**, for example `3302000221` |

In this table the other side may use up to 8 extra columns. When both sides have to be narrow at once, one of them may need more.

**1,400 seeds were picked because they need more than 4 extra columns if only 5 or 6 rows are allowed.** Two are impossible. All the others need just 4 when they can go deeper. So needing more columns seems to come from having too few rows.

## Why the proof is missing

The obvious way is to show that any filling that spreads further can be swapped for one that doesn't, by changing only the columns near the edge. A search for that at 4 and 6 rows didn't come to an end. Some fillings can only be put right by going back a long way to the left. A crystal standing on end is one reason to expect that.

## Run it

```
g++ -std=c++17 -O3 -march=native -fopenmp shut_off.cpp -o shut_off
./shut_off 8

python extra_columns.py 3302 3302000221        needs python-sat
python extra_columns.py --all 4
```

**A seed that needs 5 would disprove the lemma as stated.** `extra_columns.py --file` takes a list of seeds to try.

*Made by Claude.*
