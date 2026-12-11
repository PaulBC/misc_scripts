#!/bin/sh
# run_all.sh -- the whole Hex Connect hint-model experiment, start to finish.
#
#   cd vibecode/hexlearn
#   JOBS=8 sh run_all.sh
#
# PYTHON picks the interpreter (default python3).  Under Cygwin with Windows
# Python, use the py launcher:  PYTHON=py JOBS=8 sh run_all.sh
#
# Rough times on an 8-core laptop: trap mining ~10 min, positions ~5 min,
# each training round ~10-20 min, self-play ~5 min, library test ~5 min.
# Every step writes a file, so a step can be rerun on its own (copy its line).
# Delete traps.txt / valtraps.txt to mine fresh ones; otherwise they are kept.
set -e
JOBS=${JOBS:-4}
PYTHON=${PYTHON:-python3}
export PYTHONUNBUFFERED=1      # show progress as it happens, even through Cygwin's terminal
TABLE=../hex-connect-r4.bin

# 1. Trap boards: 2000 to start training games from, and 300 more, mined with
#    another seed and never trained on, to choose checkpoints by.
[ -f traps.txt ] || $PYTHON ../hexlevels.py --table $TABLE --out traps.txt \
    --loops 5,7,9,11 --count 2000 --seed 777 --jobs $JOBS
[ -f valtraps.txt ] || $PYTHON ../hexlevels.py --table $TABLE --out valtraps.txt \
    --loops 5,7,9,11 --count 300 --seed 778 --jobs $JOBS

# 2. Positions with exact labels.  The dev set starts no games from traps, so it
#    shares no starting boards with training.
$PYTHON make_data.py --positions 300000 --out train.npz --seed 1 --jobs $JOBS
$PYTHON make_data.py --positions 10000 --out dev.npz --seed 2 --p-trap 0 --jobs $JOBS

# 3. First model.
$PYTHON train.py --train train.npz --dev dev.npz --val-traps valtraps.txt \
    --epochs 8 --out round1.pt

# 4. The first model's own games, labelled exactly.
$PYTHON selfplay.py --model round1.pt --positions 100000 --out selfplay.npz --jobs $JOBS

# 5. Final model, on both.
$PYTHON train.py --train train.npz selfplay.npz --dev dev.npz --val-traps valtraps.txt \
    --epochs 8 --out hexnet.pt

# 6. Test on the puzzle library (never trained on, never used to choose), and
#    export for the browser.
$PYTHON evaluate.py --model round1.pt --library --players model --failures failures-round1.txt
$PYTHON evaluate.py --model hexnet.pt --library --players model,rule --failures failures.txt
$PYTHON export_js.py --model hexnet.pt --out hexnet.bin

# 7. Optional: rate the puzzle library with the new model, then deploy both
#    beside the game (this replaces what Hex Connect serves).
# $PYTHON rate_levels.py --jobs $JOBS
# cp hexnet.bin ../hexnet.bin
# mv hex-connect-levels-rated.txt ../hex-connect-levels-rated.txt
