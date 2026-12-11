# How to make hexnet.bin and the rated library

Hex Connect uses two files from this folder's work, both kept one level up,
beside `hex-connect.html`:

| File | What the game does with it | Made from |
|---|---|---|
| `../hexnet.bin` | With `?modelhint`, Hint rings the model's choice. | `hexnet.pt`, in seconds |
| `../hex-connect-levels-rated.txt` | The **+** button deals *enhanced* puzzles. | `hexnet.pt` and the library, in minutes |

`hexnet.pt`, the trained model, is the one file worth keeping in git: making it
takes hours. Everything else here (trap boards, training positions,
intermediate checkpoints) can be regenerated, and `.gitignore` keeps it out.

So there are two recipes: **A**, when `hexnet.pt` is already here (the usual
case), and **B**, to train a new one.

Run everything from `vibecode/hexlearn/`. On Cygwin with Windows Python, use
`py` where this says `python3`. You need `pip install torch numpy`
(numpy 2.0 or newer).

## A. From hexnet.pt: export, rate, deploy

### A1. Export the model for the browser

    python3 export_js.py --model hexnet.pt --out hexnet.bin

It prints the number of weights (60,546 for the default network) and the size
(about 242 KB).

### A2. Rate the puzzle library

    python3 rate_levels.py --jobs 8

This plays every board in `../hex-connect-levels.txt` and writes
`hex-connect-levels-rated.txt` here, with two more columns per board: the extra
flips when the model always plays its top choice, and, where that isn't 0, how
many of 20 sampled games it solved optimally (`3/20`). It takes a few minutes
on a laptop, and ends with a summary. With the current model and library,
expect about 4,584 boards, 467 with a nonzero third column, and 298 enhanced.

If the library already has a rated copy with a current third column and you
only want to redo the fourth (for example with a different `--samples` or
`--temperature`), add `--levels ../hex-connect-levels-rated.txt --reuse`.

### A3. Check the two files

    head -2 hex-connect-levels-rated.txt          # the two header lines
    grep -vc '^#' hex-connect-levels-rated.txt     # boards: same as the library
    grep -c $'\r' hex-connect-levels-rated.txt     # 0: Unix line endings
    awk '!/^#/ && $3 != 0' hex-connect-levels-rated.txt | wc -l

### A4. Deploy beside the game

    cp hexnet.bin ../hexnet.bin
    mv hex-connect-levels-rated.txt ../hex-connect-levels-rated.txt

Then commit the two files in `vibecode/`. To check before pushing, serve the
folder (`python3 -m http.server` in `vibecode/`) and open
`http://localhost:8000/hex-connect.html?modelhint`. The **+** button should
appear after "at least", and Hint should ring a cell. Browsers block the
game's file loading when the page is opened straight from disk, so use a
server.

### When to redo A

- **A new `hexnet.pt`:** all of A.
- **New puzzles in the library** (`hexlevels.py` mined more): A2 to A4. The
  model doesn't change, so `hexnet.bin` doesn't either.
- **Only the "enhanced" cut-off:** nothing to rerun. It's `ENH_SHARE` (0.25)
  near the top of the library code in `hex-connect.html`.

## B. Train a new hexnet.pt

    JOBS=8 sh run_all.sh
    PYTHON=py JOBS=8 sh run_all.sh      # Cygwin, with Windows Python

Set `JOBS` to your number of cores. What it does and how long each step took
on a Windows laptop with 8 jobs:

| Step | Writes | Time |
|---|---|---|
| 1. Mine 2,000 training trap boards | `traps.txt` | about 1 hour |
| 1. Mine 300 held-out trap boards | `valtraps.txt` | about 10 minutes |
| 2. 300,000 training positions, 10,000 dev | `train.npz`, `dev.npz` | about 25 minutes |
| 3. First training round, 8 epochs | `round1.pt` | about 35 minutes |
| 4. 100,000 self-play positions | `selfplay.npz` | about 6 minutes |
| 5. Final training round, 8 epochs | `hexnet.pt` | about 40 minutes |
| 6. Library tests, both models; export | tables, `hexnet.bin` | about 15 minutes |

All of it is regenerable and ignored by git, except `hexnet.pt`.

**Before starting:** `run_all.sh` writes `hexnet.pt`, so move the current one
aside if you want to keep it to compare. The trap files are reused if they
exist; delete them to mine fresh ones.

**Watching it:** after each epoch, `train.py` prints a `games` figure, the
share of the 300 held-out traps solved in the fewest flips; that's what picks
the checkpoint it keeps. The final model reached 88.7% there and 89.9% on the
library. The dev `hint` and `hard` percentages sit near 99.7% and no longer
tell models apart.

**Stopping and resuming:** each step writes its file when done, so a stopped
run can be resumed by running the remaining lines of `run_all.sh` by hand.
`make_data.py` and `selfplay.py` lose their work if stopped partway;
`train.py` keeps the best epoch so far. Don't restart the whole script after
step 2: it would regenerate the positions.

**Then:** compare the new model's library table with the current one's (the
numbers in README.md), and if it's better, do recipe A with it and commit the
new `hexnet.pt` too.

## Notes

- **Line endings.** Windows Python writes text files with `\r\n` unless told
  otherwise. `rate_levels.py` forces `\n`, but files from other tools, such as
  `hexlevels.py` mining into the library, may not. Check with
  `grep -c $'\r' FILE`, and clean with `tr -d '\r'`. Mixed endings once made
  the library look as if it held duplicate lines.
- **File modes.** Committing from Cygwin can mark files executable; run
  `git config core.fileMode false` once in the repository.
- **Matching versions.** `hexnet.bin` and the rated file should come from the
  same `hexnet.pt`: the game's "the trained model needed…" messages describe
  the model that rated the puzzle, while Hint uses `hexnet.bin`.
