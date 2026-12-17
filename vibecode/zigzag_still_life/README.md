# Zigzag stabilization: all files

Work by Claude (Anthropic) with Paul Callahan, December 2026. All Python 3; only the files in `related/` need `pysat` (`pip install python-sat`).

## Start here

The simplest tool is the column search: **`zigzag/zigstab.py`**. It is self-contained: copy just that one file anywhere and run it.

```
python zigstab.py TTBBBTTTTBB                # stabilize above and below with open ends (the two end columns are not capped)
python zigstab.py --torus TTBBBBBTTBBBBBTTBBBBB   # treat it as periodic, output torus RLE
python zigstab.py --rows ooo..oo.... ...oo..oooo  # give the zigzag as two Life rows
python zigstab.py --torus --random 6 --len 36     # random zigzags with runs >= 2
```

Use `--torus` to get a pattern that is a genuine still life in Golly. Without it the ends are left open, so the end columns will change when run.

A zigzag is a word over T/B: in each column exactly one of the two rows is live, top (T) or bottom (B). The search keeps the set of possible stabilizer columns (16 states) as it sweeps left to right, then traces back. It is linear time, and it always succeeds with 2 rows on each side when every run has length at least 2.

## Documents

- `zigzag/zigzag.md`: the write-up (results, pictures, algorithm, what is proved and what is only tested).
- `zigzag/zigzag_tables.md`: generated appendix: the short B-run states and every T-run table.

## Examples (Golly RLE, torus format)

- `zig_samples.rle`: seven annotated bands showing the main cases (start with this one).
- `zig_tt5.rle`: TT BBBBB repeated; stabilizer period 21.
- `zig_period2.rle`: TB repeated.
- `zig_random.rle`: six random zigzags.

## Code in `zigzag/`

| file | purpose |
|---|---|
| `zig.py` | the column rules for 2 rows below; `stabilizable`, `periodic_ok` |
| `zigsolve.py` | column search with traceback; `python zigsolve.py WORD` or `p:WORD` for periodic |
| `zigstab.py` | both sides, RLE output (start here; self-contained) |
| `sampler.py` | builds `zig_samples.rle` |
| `auto.py`, `witness.py` | subset-automaton proof for runs ≥ 2; shortest failing words |
| `minimal.py`, `runs.py` | minimal unstabilizable words; tests of run-length conditions |
| `zigD.py`, `autoD.py`, `worst.py`, `fam.py`, `sample1.py` | deeper stabilizations (runs of 1: up to 4 rows) |
| `restricted.py`, `windows.py` | blocks suffice under T runs; junction windows |
| `game.py`, `prefix_test.py` | no greedy rule with bounded lookahead; the B¹² obstruction |
| `rule.py`, `rule2.py` | SAT searches showing no run-local rule exists (need pysat) |
| `runrel.py`, `runDFA.py` | relations between junction states (T runs ≥ 12 join everything) |
| `phase.py`, `phasetab.py`, `phasemodel.py`, `phasemodel2.py` | phase relations (earlier, partial models); the last two save `phasemodel.pkl` and `phasemodel2.pkl` |
| `validate.py` … `validate4.py` | checks of those partial models (validate4 tests "singles under every B run", which fails) |
| `shortB.py`, `shortB.pkl` | short B runs without singles (reads `phasemodel2.pkl`, saves its result in `shortB.pkl`) |
| `model3.py`, `model3.pkl` | the exact run model: `python model3.py check 60` (the .pkl saves the 20-minute `learn` step) |
| `maketables.py` | writes `zigzag_tables.md` |
| `trap.py`, `persols.py` | the greedy dead end and the periodic solutions used in the write-up |

## `related/`

Earlier exploration from the same session that led to the zigzag question (these need `pysat`):

- `forcing_and_depth/`:
  - `chain.py`, `show.py`, `test4.py`: how many rows forcing survives (it collapses after 3 except for the diagonal line).
  - `cutfree.py`, `freedom.py`: cut-free and forced boundaries.
  - `hard.py`, `hard2.py`, `depthof.py`, `depthof_full.py`: required stabilization depth. `hard2.py` checks every cell honestly.
  - `upward.py`, `cases.txt`: whether the contradiction boundaries extend upward.
  - `showstab.py`, `verify.py`: helpers.
- `row_in_strip/`: `rowstab.py`, `mink.py`. Every single row except `o` and `ooo` is a row of a finite still life within its own width (exhaustive to width 10, at most 4 rows on each side).
