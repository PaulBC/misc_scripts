# Periodic tails

Can the rows below a two-row strip be filled so that, after a few transient rows, they repeat with a
fixed period? If every strip of an infinite still life has such a tail, the lower half-plane can be
replaced by one that is periodic vertically, a still life on a cylinder.

A strip *fits* with period P and T transient rows if the rows below it can be filled so that row T+P
equals row T, row T+P+1 equals row T+1, and so on forever, with every cell under the strip obeying the
still-life rule. The strip's ends are open, as in the census.

The results so far, and the conjecture they support, are collected in [RESULTS.md](RESULTS.md).

## Files

| file | what it does |
|---|---|
| `deep_window_dfa.py` | builds the automaton of two-row strips that extend k rows above and k rows below |
| `tail_survey.py` | tests random strips (and optionally a hits file) for a periodic tail |

Both need only Python; `tail_survey.py` also needs PySAT (`pip install python-sat`).

## Running

```
python deep_window_dfa.py 2 wd2.txt
python tail_survey.py --hours 0.4
```

The first line builds `wd2.txt` (28,518 states) in a few seconds; with k = 1 it reproduces
`window_dfa.txt`. The survey draws strips uniformly from it.

| option | meaning | default |
|---|---|---|
| `--period` | period of the tail | 6 |
| `--transient` | transient rows before the period starts | 3 |
| `--hours` | how long to sample | 0.4 |
| `--count` | instead of `--hours`: test exactly this many random strips per width, then stop | none |
| `--progress` | seconds between progress lines (0 for none) | 60 |
| `--widths` | strip widths, comma-separated | `30,60,100` |
| `--hits` | also test the `piece` and `window` strips of a hits file | none |
| `--ext` | rows above and below a failure must extend to count as genuine | 8 |
| `--dfa` | strip automaton to sample from | `wd2.txt` |
| `--procs` | worker processes | 2 |
| `--seed` | random seed | fresh each run |
| `--batch` | random strips per work unit | 200 |

A failing strip that cannot be extended `--ext` rows above and below cannot come from an infinite still
life, and is counted as junk. For a genuine failure the transient rows it actually needs are printed.
Every failure is written to `tail_survey_<seed>.jsonl`. A progress line shows the strips tested at
each width, the total columns, the rate, and the failures so far. With `--count` and a fixed `--seed`
a run is exactly repeatable.

### Speed

For each width the SAT problem is built once, with the strip's cells left free, and every strip is
tested by solving under assumptions that fix those cells; the solver is rebuilt every 5,000 strips.
The still-life rule is encoded with 134 clauses per cell (prime implicants of the forbidden
neighbourhoods) instead of 228. With period 6 and 3 transient rows, one core:

| width | earlier version | this version | columns per second |
|---|---|---|---|
| 30 | 0.123 s per strip | 0.0022 s | 13,400 |
| 60 | 0.244 s | 0.0073 s | 8,200 |
| 100 | 0.449 s | 0.016 s | 6,300 |
| 300 | 1.37 s | 0.088 s | 3,400 |
| 1000 | 6.3 s | 0.59 s | 1,700 |

Short strips are the efficient ones per column. With the default widths, two processes test about
11,600 columns a second, about 42 million an hour. A strip of width W only catches failures at most
W wide; the failures found so far are 13 to 20 wide.

## Results so far

An exact automaton search found the shortest strips that need more transient rows:

| transient rows allowed | shortest failing width, period 3 | shortest failing width, period 6 |
|---|---|---|
| 0 | 7 | 13 |
| 1 | 10 | 17 |
| 2 | 14 | at most 20 |
| 3 | 20 | not known |

The width-20 strip needs 4 transient rows with period 3, 3 with period 6, and none with period 9:

```
ooo...oo..o....o.o.o
.o..oo...oo.o.o..oo.
```

With period 6 and 3 transient rows, a survey of 6,000 random strips (widths 30, 60 and 100) and the
needs-6 and needs-7 pieces of the laptop survey found no genuine failures. That is sampling only:
the strips that need more transient rows are rare, and none of the ones above turned up at random.
