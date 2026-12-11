# hexlearn: a learned hint for Hex Connect

A small PyTorch network that looks at a radius-4 Hex Connect board and picks a
flip on a shortest path to one loop. It sees the board as the game's `?walls`
view draws it: tile bits plus red walls, the walls between arcs on different
loops. Played move by move, it solves 90% of the puzzle library in the fewest
possible flips, and it misses the rest mostly by a single move. It trains on a
laptop CPU; nothing here needs a GPU.

What the game uses from here is deployed beside it, one folder up:
`../hexnet.bin` (the model, for `hex-connect.html?modelhint`) and
`../hex-connect-levels-rated.txt` (the library with the model's ratings, for
the **+** "enhanced" puzzles). This folder is how they were made, and
[HOWTO.md](HOWTO.md) is the step-by-step recipe for making them again: from
the trained model `hexnet.pt` in a few minutes, or from scratch in a few
hours.

The scripts use `../hextable.py` for the board geometry, `../hexlevels.py` for
dealing and trap mining, `../hex-connect-r4.bin` (all 1,848,868 single-loop
tilings) for exact labels, and `../hex-connect-levels.txt` (the puzzle library)
as the test set. Keep the folder inside `vibecode/`.

## Setup

    pip install torch numpy        # numpy >= 2.0 (for bitwise_count)

## Run everything

    JOBS=8 sh run_all.sh
    PYTHON=py JOBS=8 sh run_all.sh      # Cygwin, with Windows Python

Six steps, each writing a file, so any step can be rerun on its own by copying
its line from `run_all.sh`:

1. **Mine trap boards** with `../hexlevels.py`, the tool that made the puzzle
   library: 2,000 for training games to start from, and 300 more
   (`valtraps.txt`, another seed) that are never trained on. These are kept
   between runs; delete them to mine fresh ones. This is the slow step: about
   an hour on a Windows laptop.
2. **Generate positions** with exact labels (`make_data.py`): 300,000 for
   training, 40% of games starting from traps, and a 10,000-position dev set.
3. **Train a first model** (`train.py`). After each epoch it plays games from
   the 300 held-out traps and keeps the epoch that solves the most optimally.
4. **Self-play** (`selfplay.py`): the first model plays games, mostly from
   training traps, and every position it reaches is labelled exactly. That puts
   training data where the model actually goes, including just after its own
   mistakes.
5. **Train the final model** on both data sets.
6. **Test** both models on the puzzle library, and export the final one for
   the browser (`hexnet.bin`).

A seventh, commented-out step rates the library and copies both files up beside
the game.

`make_data.py` and `selfplay.py` write their file only when they finish, so
stopping one loses its work. `train.py` saves the best epoch so far after every
epoch, so stopping it leaves a usable model.

Test boards never leak into training: a position that is a puzzle-library board
or a held-out trap, in any of the board's six orientations, is never saved.

## Files

| File | What it is |
|---|---|
| `common.py` | The board, loop labels, red walls, the six board symmetries, and exact labels from the table. |
| `make_data.py` | Training positions from dealt and trap-start games. |
| `selfplay.py` | Training positions from a model's own games. |
| `model.py` | The network: hex convolutions in PyTorch. |
| `train.py` | Training, with checkpoints chosen by games on held-out traps. |
| `evaluate.py` | Plays whole games on the library or fresh deals; tables of optimal solves and extra flips. |
| `rate_levels.py` | Adds the model's ratings to a puzzle file (see below). |
| `export_js.py` | Writes `hexnet.bin` for the browser. |
| `hexnet.js`, `check.js` | A standalone JavaScript runner for `hexnet.bin`, and a check of it against PyTorch (`node check.js`). The game has its own copy built in. |
| `heuristics.py` | Rule-based players (random push walk, `hex_truchet.py`'s push pairs, a "force" rule) scored the same way, for comparison. |
| `run_all.sh` | The whole pipeline. |
| `HOWTO.md` | Making `hexnet.bin` and the rated library, and deploying them. |
| `hexnet.pt` | The trained model (PyTorch), matching `../hexnet.bin`. |

## What the model sees and predicts

**Input.** Eight 9×9 planes in axial coordinates: on-board, tile bit, and one
plane per corner direction marking a red wall. A red Y is a merge, two red
walls a push, none a split. The network never sees which loop is which, only
where different loops touch. Loop membership is computed beforehand on
purpose: at this size a person sees it at a glance.

**Network** (`model.py`). A residual stack of hex convolutions. A 3×3
convolution with two opposite corners of the kernel fixed at zero covers
exactly a cell and its six neighbours, so every layer is local and the same
rule applies at every cell. With 4 blocks a cell can see 9 steps, the whole
board. About 60,500 weights once batch norm is folded in. Two heads:

- **hint:** a score per cell; softmax, and the loss is minus the log of the
  total probability on the good cells, so any good flip counts as right.
- **value:** the predicted number of flips still needed, a small auxiliary
  loss.

**Labels** (`common.py`). Every single-loop tiling has exactly 24 ones, so
every flip changes the distance to one loop by exactly one. A cell is a good
flip exactly when some nearest solution differs from the board there. One
numpy scan of the table gives the distance and all 61 labels.

**Symmetry.** Three rotations and three mirrors keep the cap pairing along the
border; each training position is stored under a random one of them.

## Reading the numbers

`train.py` reports, after each epoch, the share of **games** from the held-out
traps solved in the fewest flips; that is what picks the checkpoint. It also
reports single-position accuracy on the dev set, overall and on **hard**
positions (where "merge if you can, otherwise push" could pick a bad flip).
Those sit near 99.7% for any decent model and no longer tell models apart.

`evaluate.py` counts a game as solved only if it took exactly the fewest flips,
and tabulates the extra flips (always even: each bad flip costs two).

## Results

| Run | Library solved optimally | Mean extra flips |
|---|---|---|
| "Merge if you can, else push" rule | 0.4% | 17.9 |
| 60k positions, 272 trap boards | 51.7% | — |
| 200k positions, 272 trap boards | 66.6% | 0.78 |
| `run_all.sh`, first model (2,000 traps, 300k positions) | 73.2% | 0.63 |
| `run_all.sh`, final model (+ 100k self-play) | **89.9%** | **0.21** |

The library counts here are of the old library, 4,952 lines with 368
duplicates; the deduplicated one has 4,584 boards. The final model solves all
3-loop puzzles; 5 loops is the hardest (86.7%). On 99.6% of puzzles it is at
most one move off. Self-play gave the largest gain.

One more residual block (5 blocks) did worse on whole games in a single run,
with checkpoints then chosen by the dev score, which is why `train.py` now
chooses by games on held-out traps.

For comparison, `heuristics.py`'s "force" rule (merge if you can, otherwise the
push that brings three loops closest together) solves 77% of fresh deals
optimally, but wastes about 4 flips per library puzzle: those are built so that
merging at the first chance is wrong.

## Rating puzzles

    python3 rate_levels.py --jobs 8
    python3 rate_levels.py --levels ../hex-connect-levels-rated.txt --reuse --jobs 8 --out rated.txt

This has the model play every board in a puzzle file (by default the library,
`../hex-connect-levels.txt`) and writes a copy in the current directory with
two more columns:

    <61 bits> <best> <top> <sampled>

- **top:** flips beyond the best when the model plays its top choice every
  move. 0 means it solved the board optimally; each wrong move adds 2; -1 means
  it never reached one loop.
- **sampled:** for boards where top isn't 0, how many of 20 games were solved
  optimally when the model chose each move at random by its own probabilities,
  written as `3/20`; `-` where top is 0. One game can go wrong on a single
  unlucky choice; sampling separates those from boards the model really can't
  see.

`--reuse` keeps an existing third column and only adds the fourth. Hex Connect
calls a puzzle *enhanced* when the model solves it optimally in at most a
quarter of the sampled games (`ENH_SHARE` in `hex-connect.html`). With the
final model that is 298 of the 4,584 library puzzles, 124 of which it never
solved optimally in 20 tries. Hex Connect and `hexlevels.py` ignore columns
they don't use, so the rated file works with both. (`hexlevels.py --score`
rewrites a file and may drop the extra columns.)

New puzzles work the same way: mine them with `../hexlevels.py` into a file of
their own, rate it with `--levels`, and keep the hard ones.

## In the browser

    python3 export_js.py --model hexnet.pt --out hexnet.bin

writes the weights (batch norm folded in) as one small binary file, about
240 KB. `hex-connect.html` has a built-in runner and loads `../hexnet.bin` only
with `?modelhint` in the address; Hint then rings the model's top choice, and
Solution stays exact. One board takes a few milliseconds.

`hexnet.js` is the same runner as a standalone script, and `check.js` compares
it with PyTorch on cases that `export_js.py --check dev.npz` writes; the largest
difference was 1e-5, and the top cell always agreed.

## Notes

- **Windows.** Run with `PYTHON=py`. Windows Python writes text files with
  `\r\n` line endings by default; mixed endings once made the library look as
  if it held duplicate lines. The scripts here write `\n`.
- **Speed.** Mining trap boards is the slow step, about 0.1 boards per second
  per core on a Windows laptop. The rest of `run_all.sh` took about two more
  hours there, mostly the two training rounds.

## Things to try

- More rounds of self-play: play the new model, add its positions, retrain.
- `--policy-loss spread`, not written yet: make the model give every good move
  a share of its probability instead of one favourite, which might make it
  more robust.
- Rate with several models (`round1.pt`, `hexnet.pt`, and the `-last`
  versions) and keep the puzzles all of them miss.
- A locality curve: train with 0 to 4 blocks (each cell seeing 1 to 9 steps)
  to see how much of the play needs how much reach.
