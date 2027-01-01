# A rule for choosing the next home

**Any finite seed that contains none of 2,777 banned windows can be finished in 8 rows, whatever its length.** The windows are 3 to 10 columns wide and are listed in `banned_shortest.txt`, and `check.cpp` proves it in under a minute. Blank columns on both sides of the seed count as part of it.

**This is not our best coverage.** The automata settle far more seeds, in fewer rows: at 40 columns, the exact one for 4 rows in [`finish_dfa/`](../finish_dfa/README.md) accepts about 98%, and the approximate one for 6 rows in [`approx_dfa/`](../approx_dfa/README.md) accepts 99.9999%. This rule covers 28%. What it offers instead is a short list of windows, a proof that runs in under a minute, and a method that works with homes in place of all fillings, so it may go to more rows more easily. That hasn't been shown yet.

Among rules that only look at windows, it covers more than the one in [`six_rows/`](../six_rows/README.md), which needs only 6 rows:

| Random seeds | `six_rows/`, 336 windows | This rule |
|---|---|---|
| 10 columns | 55% | 73% |
| 20 | 23% | 53% |
| 40 | 4.0% | 28% |
| 80 | 0.10% | 7.8% |

These are shares of 20,000 random seeds of each width that aren't contradicted within 6 rows. The seeds were drawn separately from the ones used in the search. `six_rows/` also has a second version, with an automaton, that covers 12% at 40 columns.

**It doesn't cover every seed that can be finished in 8 rows.** Most long seeds still contain a banned window, and nearly all of those can probably be finished anyway.

Paul Callahan's version of homes is what makes this work: use every possible [home](../GLOSSARY.md), and ask how to get from one to the next. See [`trips/`](../trips/README.md).

## Exact coverage

Watching for banned windows takes an automaton with 1,802 states, so the covered seeds can be counted exactly. `coverage.py` does that, and divides by the number of seeds that aren't contradicted within 6 rows.

| Columns | Share covered |
|---|---|
| 5 | 86% |
| 10 | 73% |
| 20 | 53% |
| 30 | 39% |
| 40 | 28% |
| 60 | 15% |
| 80 | 7.7% |
| 100 | 4.0% |
| 200 | 0.16% |

For long seeds, each extra column multiplies the share by 0.968, so **it halves every 21.5 columns**. Any fixed list with something to ban will fade like this. The rate is a good single number for comparing lists.

## How it works

Think of it as a game.

- You stand on a home: two columns that are dead from row 5 down.
- You see 10 digits of the seed: the two above your home and the next 8.
- You choose a trip of up to 4 columns to another home. A trip is a finite filling that is dead from row 9 down.
- Then the next digits of the seed are shown. They can be anything, as long as no 10 in a row are banned.

If you can always make another move, you can get along a seed of any length. Trips share only their homes, so together they make one finite filling.

`check.cpp` works out when that is possible:

1. Start by assuming that every home is good, for every allowed window.
2. Take away a home if it has no trip to one that is good whatever digits follow.
3. Repeat until nothing changes. This takes 39 rounds.

What is left can go on for ever, because each home left has a move to another that is left. Two more things are checked: the blank home is one of them, so there is a place to start, and every good home in blank columns can reach the blank home, so there is a way to end.

At the end, every allowed window has at least one good home left, and 121 on average.

## The banned windows

**The list comes down to 2,777 windows of 3 to 10 columns,** in `banned_shortest.txt`. 157 of them are contradicted outright within 6 rows, so no seed that can be finished has one. The other 2,620 are choices.

`banned_10.txt` says the same thing in the form the programs use, as 143,153 windows of exactly 10 columns. `shortest.py` turns one into the other. It also bans windows that can't occur in a covered seed anyway, because every way of reaching them, or of getting back to blank columns, is banned. Leaving those as "allowed" does no harm, but it makes the count of allowed windows look bigger than it is: only 487,090 windows of 10 columns can really occur, out of 596,038 that aren't contradicted.

The choices were made by trial and error in `search.cpp`. **When to ban a window mattered more than anything else.** Banning one only when no good home was left let trouble spread, and about half of all windows ended up banned. Banning it once it had lost half of its homes gave about 14%.

What else was tried:

| Change | Share of random 40-column seeds covered, not counting blank sides |
|---|---|
| This rule | 37% |
| Seeing 9 columns instead of 10 | 31% |
| Trips of up to 6 columns instead of 4 | 38% |

## What this doesn't show

- **Nothing about the seeds it leaves out.** They include crystals, but most have only short pieces of one. They are left out because the rule can't promise anything, not because they are known to be hard.
- **The list isn't the smallest possible.** Seeing 11 columns should do better, but needs more memory and time.
- **Some seeds need more than 8 rows,** so something always has to be banned. None of the 23 seeds in `../trips/hard.txt` is covered, as expected.

## Run it

You need `g++` with OpenMP, and about 1 GB of memory.

```
g++ -std=c++17 -O3 -march=native -fopenmp check.cpp -o check
./check 10 4 banned_10.txt
```

It ends with `PROVED`. To look up a seed, or test the rule on random ones:

```
python seeds.py 0123001
python seeds.py --test 200          needs python-sat
```

For the exact coverage, after running [`../finish_dfa/run.sh`](../finish_dfa/README.md) (needs numpy):

```
python coverage.py ../finish_dfa/build/contra6.txt
```

To look for a better list:

```
g++ -std=c++17 -O3 -march=native -fopenmp search.cpp -o search
./search 10 4 0.5 3 300 new.txt
./check 10 4 new.txt
```

The numbers are the columns seen, the longest trip, the share of homes at which a window is banned, the fewest homes to keep, and the time limit in seconds. Add a file of typical seeds at the end to try the most common windows first. That was done for `banned_10.txt`. Compile both with `-DROWS=6` or another number to change the number of rows, up to 8.

`banned_10.txt` is one long hexadecimal number. Read a window as a number in base 4. Each hexadecimal digit covers four windows in order, lowest bit first, and a 1 means banned.

## How it was checked

- **The end result:** a SAT solver finished every covered seed it was given in 8 rows, working from the rule of Life alone. That was 400 random seeds of 40 and 80 columns with two earlier versions of the list, and 200 more with this one.
- **The trips:** 1,500 entries of the table were compared with a SAT solver. It never claimed a trip that isn't there.
- **The game:** a second program confirmed the good homes for two earlier versions of the list.
- **A wrong list:** with no windows banned, `check` says `NOT PROVED`.

*Made by Claude.*
