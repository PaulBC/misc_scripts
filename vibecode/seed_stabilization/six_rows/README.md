# Seeds that always stabilize in 6 rows

**Any finite seed that contains none of 336 windows can be stabilized in 6 rows, whatever its length.** The windows are 3 to 8 columns wide, and there are 172 of them if mirror images count once. The terms are defined in the [parent README](../README.md).

There are two versions:

| | Windows only | Windows and no contradiction |
|---|---|---|
| A seed qualifies if | it avoids 336 windows | it avoids 186 windows and is not contradicted within 6 rows |
| Can be tested by | looking at 8 columns at a time | running a 2,104-state automaton |
| 10-column windows kept | 55% | 68% |
| 20 columns | 23% | 38% |
| 40 columns | 4% | 12% |

The percentages are shares of the seed windows of that width that are not contradicted within 6 rows. So the rule covers many short seeds, but few long random ones.

The second version needs an automaton because contradictions can't be described by a finite list of windows: new shortest ones keep appearing at every even width tried (12 to 20).

## Try it

```
python stabilize.py "oo.o..oo.o" "oo.oo..o.."
python stabilize.py "oo.o..oo.o" "oo.oo..o.." --rle
```

This prints the seed with a filling that uses as few live cells as possible, and says whether the seed contains any of the 336 windows. Having one doesn't mean it fails: this example has two and still needs only 2 rows. Standard library only.

## Why it holds for every length

Read a seed from left to right and keep the set of all possible fillings of the last two columns, 6 rows deep. Only finitely many such sets exist. So it is enough to follow every reachable set once and see that none is empty, and that the seed can always be closed off where it ends. A set can be skipped if one of its subsets was already followed from the same place, since the larger set can do anything the smaller one can.

`check.cpp` does this:

| Version | Sets followed | Problems | Time |
|---|---|---|---|
| 336 windows | 77,886 | 0 | 2 minutes |
| 186 windows and the automaton | 364,714 | 0 | 11 minutes |

For the second version it also checks that the automaton turns away only seeds that contain a listed window or are contradicted within 6 rows.

The checker was written separately from the search that found the windows, and shares no code with it. The windows came from a trial-and-error search, which isn't included because the check doesn't depend on it. The lists are not claimed to be the smallest possible. With 5 rows instead of 6, the 336-window version fails.

```
g++ -std=c++17 -O3 check.cpp -o check
./check windows_336.txt 6
./check windows_186.txt 6 machine_186.txt
```

## What about the excluded windows?

Many seeds that contain an excluded window still stabilize in 6 rows; the rule just doesn't promise it. Some do need more. Every 10-column window that is not contradicted can be finished in 6 rows with its sides open, and the narrowest that can't is 16 columns wide.

In one experiment, excluded windows were allowed if at least 16 clean columns separated them. The search found 6,904 seeds that need more than 6 rows. All but 673 finish in 7, and all of them finish in 8. That search did not run to completion, so it proves nothing in general.

## Files

| File | What it is |
|---|---|
| `windows_336.txt` | The 336 windows, one digit per column. 14 of them are contradicted outright; the other 322 are choices. |
| `windows_336.rle` | The same as pictures, one of each mirror pair. For viewing only; the pieces are not stable patterns. |
| `windows_186.txt` | The 186 windows for the second version. |
| `machine_186.txt` | Its automaton: the number of states, 16 starting states (for the first two columns, first + 4 × second), then 4 transitions per state, −1 meaning not allowed. |
| `check.cpp` | The check described above. |
| `stabilize.py` | Stabilizes one seed. |

*Made by Claude.*
