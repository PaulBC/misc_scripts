# Windows that guarantee a wall

**A random window of about 17 columns can always be split by a wall, whatever is beside it.** Of 23,665 windows cut from random seeds, all guarantee one within 25 columns. The ones that hold out much longer all have a long piece of crystal or stripe, as far as the search has found.

The question is Paul Callahan's. Terms are defined in the [Glossary](../GLOSSARY.md).

## The question

A **wall** is two neighbouring columns that are dead from some row down. Here that means dead in rows 5 and 6. There are 6 rows below the seed, with anything allowed after them.

Fix the two columns at each end of a window, all the way down. A window **guarantees a wall** if every filling can be swapped for one that has a wall, without touching those end columns. Then nothing outside the window has to change, so it doesn't matter what is there.

If any part of a window guarantees a wall, the whole window does.

## Random windows

These were cut from random seeds that aren't contradicted within 6 rows, starting at every column and stopping at the shortest window that works.

| Share of windows | Columns for a guaranteed wall | Columns for a reset |
|---|---|---|
| Half | 17 | 17 to 18 |
| 90% | 19 | 21 |
| 99% | 21 | 26 |
| 99.9% | 23 | 31 |
| All 23,665 | 25 | 35 |

A **reset** forgets everything to its left. It is a stronger condition, so it often takes longer. These numbers are smaller than those in [`resets/`](../resets/README.md), which are for finishing in 6 rows.

## The windows that hold out longest

`windows grow` builds fillings column by column, and keeps those that can't be swapped for one with a wall.

| Not allowed | Longest found |
|---|---|
| Nothing | No limit: a stripe can go on for ever |
| 8 columns of crystal, or 9 columns of a short repeat, in the seed | 69 columns |
| The same, in the seed **or any two neighbouring rows below it** | **50 columns** |

"Short repeat" means repeating every 1 to 4 columns.

**The rows below matter.** The 69-column seed looks harmless, but rows B and 1 have 24 columns of crystal.

With the last rule, changing what counts as long gave:

| Crystal | Short repeat | Longest found |
|---|---|---|
| 6 columns | 7 columns | 30 columns |
| 7 | 8 | 46 |
| 8 | 9 | 50 |
| 10 | 11 | 49 |

`longest.txt` has one filling for each of these results, and `check.py` confirms them all.

A looser rule allows everything a stricter one does, so the 49 only shows that the search didn't look hard enough there.

## What this doesn't show

- **None of the longest ones is proved to be the longest.** The search drops most of what it finds to save memory. Nine runs with the 8 and 9 rule stopped between 43 and 50 columns, and more searching could find longer ones.
- **Whether there is a limit at all.** If there is, every longer window either guarantees a wall or has a long piece of crystal or short repeat in some two rows of the filling that resists. [`traps/`](../traps/README.md) supports this for seeds that repeat every 16 columns or less.
- **That the pieces between walls can be finished.** A wall separates two sides, but a filling with a wall could still get stuck below row 6.
- **Other depths.** All of this is for walls in rows 5 and 6.

## Run it

You need `g++` with OpenMP.

```
g++ -std=c++17 -O3 -march=native -fopenmp windows.cpp -o windows
echo 1300302223202023200210221 | ./windows test   does this window guarantee a wall?
./windows grow 300000 8 9 all 300                look for long ones that don't, for up to 300 seconds
```

For `grow`, the numbers are how many fillings to keep, the columns of crystal and of short repeat that aren't allowed, and the time limit. Use `seed` in place of `all` to apply the rule to rows A and B only, and 0 for no rule. Keeping more finds longer windows but needs memory: 300,000 takes 1 to 2 GB. Each run uses new random numbers, and ends by printing the longest window with its filling. **Anything over 50 columns with `8 9 all` would beat the table.** If a run ever says that nothing was dropped, that would be a proof.

For random windows, first run [`../finish_dfa/run.sh`](../finish_dfa/README.md), which takes about 15 minutes. It makes the list of allowed seeds:

```
./windows random ../finish_dfa/build/contra6.txt 60 400 300
```

That is 60 seeds, 400 starting columns in each, and at most 300 seconds.

## How it was checked

`check.py` uses a SAT solver and shares no code with `windows.cpp`:

```
python check.py < longest.txt
echo 1300302223202023200210221 | ./windows test | python check.py
```

If the answer is "no", it confirms that the filling is stable and that a wall is impossible with the same end columns. That agreed on 150 windows one column shorter than a guaranteed one, and on everything in `longest.txt`. If the answer is "guaranteed", it tries random fillings and looks for a mistake. It found none in 24 windows, with 33,000 fillings tried. That part can't prove the answer.

*Made by Claude.*
