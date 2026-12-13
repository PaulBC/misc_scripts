# Stabilizer census

Experiments on stabilizing a two-row strip of a Life pattern **from below**: adding finitely many
rows underneath so that everything below the strip becomes a still life. These two programs look for
the rare strips that need many rows, and draw them closed off as finite still lifes.

*Code and README written by Claude (Anthropic's AI assistant) in collaboration with Paul Callahan.
Offered as-is; please check anything you rely on.*

## The setting

- **Window.** Two adjacent rows of cells, of some width. The top row is *unchecked*: it may break the
  rule itself, because rows above it are not considered. The window is open at both ends.
- **Stabilized with D rows.** D rows are added below, then an empty row. Every cell of the window's
  bottom row, of the D added rows and of the empty row obeys the still-life rule: a live cell has 2
  or 3 live neighbours, and a dead cell does not have exactly 3.
- **Needs D rows.** D rows suffice and D − 1 do not.
- **Fails at D rows.** Not even D rows below can be made consistent, ignoring the last of them. Then
  no stabilization exists at any depth.

Windows are drawn uniformly at random from those with **no immediate contradiction below**: some
single row underneath makes every bottom-row cell obey the rule. That language is recognized by the
66-state automaton in `below_dfa.txt`.

Almost every window is easy. Roughly speaking, a strip needs 5 rows about once per 5,000 columns, 6
rows about 1.5–2 times per million columns, and 7 rows about 5 times per billion.

## Files

| file | used by | what it is |
|---|---|---|
| `stab_census.py` | — | the census (run this) |
| `make_sheet.py` | — | draws census hits as a Golly sheet (run this) |
| `stabdfa.py` | census | builds the D-row stabilization automaton |
| `census.py` | census | backtracking test: can D rows below be filled in? |
| `sample_table.py` | census | loads `below_dfa.txt` (or the `--dfa` table) |
| `below_dfa.txt` | census | the window filter, as a table |
| `exact4_dfa.txt` | census, with `--dfa` | the two-row strips of exactly-4 still lifes, as a table |
| `finite.py` | sheet | closes a window off as a finite still life (SAT) |
| `mincells.py` | sheet | the same with the fewest added cells (MaxSAT) |
| `row_forcing.py` | sheet | cells forced row by row below a window |
| `forced_rows.py` | sheet | SAT encoding for `--forced global` only |

Keep them all in one folder.

## Installing

1. **Python 3** (3.8 or later) from [python.org](https://www.python.org/downloads/). Depending on
   your system the command is `python` or `python3`.
2. **python-sat**, needed only by `make_sheet.py`:
   ```
   python -m pip install python-sat
   ```
3. **PyPy (optional, for the census only).** `stab_census.py` uses only the standard library, and
   under PyPy it runs about 2–3 times faster. Download the PyPy3 archive for your system from
   [pypy.org](https://www.pypy.org/download.html) and unzip it anywhere. There is no installer.
   Run the `pypy3` program from the unzipped folder, giving its path if it is not on your PATH.
   Nothing else needs installing for PyPy.

Run `make_sheet.py` with ordinary Python: python-sat is a compiled extension and may not install
under PyPy.

## Running the census

```
pypy3 stab_census.py --minutes 10
python stab_census.py --hours 2 --procs 4
```

It samples long random strips and scans every column. It runs automata for 4 and then 5 rows below
along the strip to find the short pieces that 5 rows cannot handle, and classifies each such piece
exactly with a backtracking search. Hits are **appended** to the output file as they are found, so
an interrupted run (Ctrl-C) keeps everything found so far. A one-line summary of each run is added
to `stab_census_log.txt`.

| option | meaning | default |
|---|---|---|
| `--seconds` / `--minutes` / `--hours` | how long to sample | 60 seconds |
| `--seed` | process *i* uses seed SEED·1000 + *i* | a fresh random seed, printed and logged |
| `--procs` | worker processes | all cores |
| `--strip-length` | columns per random strip | 4000 |
| `--dfa` | table of the windows to sample | `below_dfa.txt` |
| `--out` | hits file (appended to) | `stab_census_hits.jsonl`, or `exact4_census_hits.jsonl` with `exact4_dfa.txt` |
| `--report-depth` | print each hit needing at least this many rows when found (0 = never) | 7 |
| `--progress` | seconds between progress lines (0 = none) | 60 |
| `--cache` | step-cache entries per automaton | 500,000 |

Setup (building the automata) takes several seconds before sampling starts.

**Exactly-4 strips.** With `--dfa exact4_dfa.txt` the census samples only two-row strips cut from
exactly-4 still lifes (every 3×3 window holds exactly 4 live cells), uniformly, extendable forever in
both directions. Everything else is the same, and `make_sheet.py --hits exact4_census_hits.jsonl`
draws the hits. These strips rarely fail at 4 rows, so the scan runs faster than on general windows.

```
pypy3 stab_census.py --hours 1 --dfa exact4_dfa.txt
```

**Memory.** Each worker process levels off at roughly 0.5 GB with the default `--cache` (measured
under ordinary Python; about 0.8 GB and still slowly growing at 2,000,000, which runs about 20% faster).
Total memory is about that times `--procs`, so on a machine with little memory use fewer processes
or a smaller `--cache`.

A progress line looks like:

```
[   0.7 min] 9,088,000 columns (209,875/s); hits 15 (fail 3: 6, needs 6: 9)
```

**What is saved.** Pieces needing 6 or more rows (`needs 6`, `needs 7`, …), and pieces that fail at
3 or more rows (`fail 3`, …). Pieces still unresolved at 9 rows would be saved as `open`; none have
been seen.

**The hits file.** One JSON object per line:

| field | meaning |
|---|---|
| `kind` | `stab` (needs `depth` rows), `fail` (fails at `depth` rows) or `open` |
| `depth` | rows |
| `piece` | the minimal piece: a list of columns, 0–3 (bit 0 = top row live, bit 1 = bottom row live) |
| `window` | the surrounding stretch of the strip (up to 40 columns each side) |
| `piece_start` | where `piece` starts within the strip |
| `seed`, `draw`, `strip_length` | the process seed and strip number that produced it |
| `dfa` | the table the strip was sampled from |

**Seeds and reproducing.** By default each run picks a fresh random seed and prints it (it is also in
the log), so separate runs sample different strips. A given seed and strip length always produce the
same sequence of strips, so `--seed N` repeats a run's strips, and a hit can be regenerated from its
`seed` and `draw`. Rerunning with a seed already used only finds the same hits again, and they are
appended to the hits file as duplicates. How many strips a run reaches depends on machine speed, so
two timed runs with the same seed agree on what they have in common but may stop at different
points.

## Drawing the hits

```
python make_sheet.py
python make_sheet.py --min-depth 6 --max-depth 6 --mark-dead --out sheet6.rle --max 100 --per-row 5
python make_sheet.py --hits stab_census_hits.jsonl --forced global
```

It takes the distinct `stab` hits (a piece and its mirror image count once), deepest first, then
narrowest. It closes each one off as a finite still life with the fewest rows below, then with the
fewest added live cells (MaxSAT). The result is a LifeHistory RLE file, a grid of still lifes that
Golly can open (rule LifeHistory). The program checks the whole sheet against the rule and reports
how many cells are wrong; this should be 0.

| option | meaning | default |
|---|---|---|
| `--hits` | hits file | `stab_census_hits.jsonl` |
| `--min-depth` | include pieces needing at least this many rows | 7 |
| `--max-depth` | … and at most this many | no limit |
| `--out` | output RLE | `sheet.rle` |
| `--max` | at most this many pieces | 200 |
| `--per-row` | still lifes per row of the sheet | 4 |
| `--no-min-cells` | skip the fewest-cells step (faster, bulkier still lifes) | off |
| `--forced` | how forced cells are found: `row`, `global` or `none` | `row` |
| `--mark-dead` | also mark forced dead cells (row mode) | off |

**Colours (LifeHistory states).**

| state | meaning |
|---|---|
| 3 / 4 | the window (live / dead) |
| 5 | cells forced live below the window |
| 2 | cells forced dead below the window (`--mark-dead`) |
| 1 | the other added cells |

**Forced cells.**

- `row`: each row below is deduced from the two rows above it alone. Each cell whose value and
  neighbours above are known restricts the three cells under it, and deductions travel along the row
  in both directions. This is the default. It shows the "forced triangle" under the deep windows.
- `global`: a cell is forced if every consistent continuation of 9 rows below agrees on it. This
  finds somewhat more cells, deeper, and is slower.

A few pieces cannot be completed from above, because the top row of a window is unchecked. The
sheet tries boxes of up to 12 rows above and 5 columns each side; pieces still not closed off are
counted (`skipped (not closed off within 12 rows above)`) and left out. Some exactly-4 pieces need the
larger boxes: their skew runs force several rows upward as well as downward.

## Typical workflow

```
pypy3 stab_census.py --hours 1                              # collect hits
python make_sheet.py --min-depth 7 --mark-dead              # needs-7 windows -> sheet.rle
python make_sheet.py --min-depth 6 --max-depth 6 --out sheet6.rle
```

Then open the `.rle` files in Golly.
