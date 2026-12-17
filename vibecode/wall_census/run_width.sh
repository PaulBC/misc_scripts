#!/bin/bash
# run_width.sh -- run walled for one width and keep everything it produces.
#
# usage:  ./run_width.sh WIDTH [SEED] [--verify]
#   WIDTH     piece width (memory is 4^WIDTH bytes: 14 = 270 MB, 15 = 1.1 GB, 16 = 4.3 GB)
#   SEED      seed for the random sample; if omitted, one is taken from the clock and printed
#   --verify  afterwards, check the deepest states and the sample with verify_walled.py
#             (set PYTHON to choose the interpreter, e.g. PYTHON=py ./run_width.sh 14 7 --verify)
#
# writes, for width W:
#   walledW.txt   summary, histogram and 4 deepest states with canonical closings
#   walledW.log   progress lines (watch a long run with: tail -f walledW.log)
#   deepW.txt     every state needing 9 or more rows to the empty pair (census depth 7 or more), with closings
#   sampleW.txt   300 random viable and 300 random non-viable states, for independent checking
#   verifyW.txt   verify_walled.py output (with --verify)
set -e
W=$1
if [ -z "$W" ]; then echo "usage: $0 WIDTH [SEED] [--verify]"; exit 1; fi
SEED=$2; VERIFY=0
if [ "$SEED" = "--verify" ]; then SEED=""; VERIFY=1; fi
if [ "$3" = "--verify" ]; then VERIFY=1; fi
if [ -z "$SEED" ]; then SEED=$(date +%s); echo "seed $SEED"; fi
if [ ! -x ./walled ]; then echo "build walled first:  gcc -O3 -march=native -fopenmp -o walled walled.c"; exit 1; fi

echo "width $W: running (progress in walled$W.log)"
start=$(date +%s)
./walled "$W" --show 4 --dump 9 "deep$W.txt" --sample 300 "$SEED" "sample$W.txt" > "walled$W.txt" 2> "walled$W.log"
echo "width $W: done in $(( $(date +%s) - start ))s"
head -3 "walled$W.txt"

if [ $VERIFY = 1 ]; then
  PY=${PYTHON:-python3}
  echo "checking with $PY verify_walled.py (results in verify$W.txt)"
  { $PY verify_walled.py "deep$W.txt"; $PY verify_walled.py "sample$W.txt"; } > "verify$W.txt"
  grep "confirmed" "verify$W.txt"
fi
