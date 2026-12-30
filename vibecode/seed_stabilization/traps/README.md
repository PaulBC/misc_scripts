# Can anything but a crystal keep walls out for ever?

A **wall** is two neighbouring columns that are dead from some row down. Walls cut a seed into pieces that can be finished separately, and [`width_limits/`](../width_limits/README.md) shows that narrow pieces can be finished in few rows. So if walls can always be placed close together by some fixed row, no seed needs more than a fixed number of rows.

Crystals break this. A wide one leaves no room for walls until far down. **Does anything else?** This folder looks for it among seeds that repeat sideways. So far nothing else has turned up.

Other terms are defined in the [parent README](../README.md).

## Why repeating seeds

Suppose some family of seeds could keep walls out over wider and wider stretches. In a wide enough one, the same situation must come up twice, and the part in between can then be repeated as often as you like. So any such family has a **repeating middle**, held in place by whatever is at its two ends.

## What is tested

All of this is about 6 rows below the seed, with anything allowed below them. Walls are dead in rows 5 and 6. In the [Glossary](../GLOSSARY.md)'s terms these are 4-walls, checked as far as row 6.

Repeat a middle for ever and look at every way to fill it. A **trap** is a set of endless fillings with no walls, from which you can't switch to a filling with walls and back again.

- **If a middle has no trap, nothing at its ends can keep walls out**, however long or strange the ends are. Ends can only choose among the fillings, and every endless one can be switched to one that has walls again and again.
- **If it has a trap**, the right ends might force the filling into it. `ends.cpp` looks for such ends.

## Results

`traps.cpp` takes every middle of N columns, one for each rotation and mirror image, leaving out those that repeat something shorter.

| Columns | Middles | Can't be filled | No trap | Trap |
|---|---|---|---|---|
| 1 | 4 | 1 | 3 | 0 |
| 2 | 6 | 2 | 4 | 0 |
| 3 | 16 | 2 | 8 | **6** |
| 4 | 45 | 16 | 28 | **1** |
| 5 | 132 | 43 | 89 | 0 |
| 6 | 404 | 135 | 269 | 0 |
| 7 | 1,296 | 539 | 757 | 0 |
| 8 | 4,380 | 1,904 | 2,476 | 0 |
| 9 | 15,064 | 7,042 | 8,021 | **1** |
| 10 | 53,622 | 27,311 | 26,311 | 0 |
| 11 | 192,696 | 104,008 | 88,688 | 0 |
| 12 | 703,895 | 400,994 | 302,898 | **3** |
| 13 | 2,589,300 | 1,553,677 | 1,035,623 | 0 |
| 14 | 9,606,744 | 6,018,636 | 3,588,108 | 0 |
| 15 | 35,824,088 | 23,348,076 | 12,476,006 | **6** |
| 16 | 134,297,280 | 90,716,117 | 43,581,163 | 0 |
| **Total** | 183,288,972 | 122,178,503 | 61,110,452 | **17** |

The 17 middles with a trap:

- **10 are S-Y crystals**, and they are all the S-Y crystals of these lengths.
- **6 are stripes that repeat every 3 columns:** `210`, `211`, `221`, `300`, `310` and `320`.
- **1 is a slanted line that repeats every 4 columns:** `2100`.

**The last 7 have a trap, but no ends that force it are known.** `ends.cpp` tried every pair of ends of up to 8 columns, with anything beyond them. In every case that can be filled, walls fit with at most 19 columns between them. For the plain crystal it does report that walls are blocked, as it should.

`results.txt` has the output for these lengths.

## What it doesn't show

- **Longer middles** haven't been tried, and `traps.cpp` can't do them as it is. The next S-Y crystals are at 18 columns, so any trap at 17 would be something new.
- **Longer ends** for the 7 middles above.
- **Deeper rows.** A wall here is dead in rows 5 and 6. Nothing is checked below that.
- **Why 6 rows:** with only 3, 4 or 5 rows and walls one row from the bottom, some middles that are neither crystals nor stripes have traps too.

## Run it

You need `g++` with OpenMP. The one that comes with a Mac doesn't have it, but the one from Homebrew's `gcc` does (use its name, such as `g++-14`).

```
./run.sh 14
```

This does 14 columns in 16 parts, then says what was found. Stop it with Ctrl-C whenever you like. Run it again and it skips the parts that are finished. `./run.sh 14 15` does one length after the other, and `CXX=g++-14 ./run.sh 14` uses another compiler. It prints progress every minute, and each trap as it comes. **Long stretches with no trap are what we expect.**

Each extra column takes 3 to 4 times as long. On 2 cores, 12 columns takes about 5 minutes and 13 takes 17. On a faster laptop, 14 took about 37 minutes, 15 took an hour and three quarters, and 16 took about five and a half hours, not counting slowdowns from other work. The most it can do is 16.

**To share the work,** run the parts yourself. Each can go on a different machine:

```
g++ -O3 -march=native -fopenmp traps.cpp -o traps
mkdir -p results
./traps 14 1 8 results/14_1.txt      part 1 of 8
./traps 14 2 8 results/14_2.txt      part 2 of 8
```

A part that is stopped early has to be started again, so use more parts if the runs are long.

**To see what was found,** give all the files to `check.py`. It adds up the parts, says if any are missing, and names each trap:

```
python check.py results/*.txt
```

**`SOMETHING NEW` would be big news.** It would mean a middle with a trap that isn't a crystal or one of the 7 above. The next step would be to look for ends that force it:

```
g++ -O3 -march=native -fopenmp ends.cpp -o ends
./ends 320 7                         about 20 seconds; 8 takes 4 times as long
```

## How it was checked

`python check.py` with no files works out the answer for up to 5 columns from the rules of Life. It shares no code with `traps.cpp` and gets the same seeds and the same counts. It takes about a minute and a half.

Two other checks fit. An earlier version that looked 7 rows down found the same traps up to 11 columns. And the crystals it finds are exactly the ones the S-Y rule gives.

## Related work

The full history is in [Prior work](../PRIOR_WORK.md).

[rbgran/life2d-conjectures](https://github.com/rbgran/life2d-conjectures) (December 18, 2026, written with Grok) reports a survey of repeating strips of up to 12 columns that asks a different question: can the strip be finished within 10 rows? Only four can't, and they are the same four crystals found here. It doesn't look at what other ends could do to a repeated middle.
