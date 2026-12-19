#!/bin/bash
# run_width.sh -- run walled for one width and keep everything it produces.
#
# usage:  ./run_width.sh [--open | --wrap] WIDTH [SEED] [--verify]
#   --open    no walls: the cells beyond both ends are free (walled --open)
#   --wrap    a cylinder of circumference WIDTH (walled --wrap)
#             with neither, the piece has dead walls on both sides
#   WIDTH     width or circumference (memory is 4^WIDTH bytes: 14 = 270 MB, 15 = 1.1 GB, 16 = 4.3 GB)
#   SEED      seed for the random sample; if omitted, one is taken from the clock and printed
#   --verify  afterwards, check the deepest states and the sample with verify_walled.py (walled pieces only)
#             (set PYTHON to choose the interpreter, e.g. PYTHON=py ./run_width.sh 14 7 --verify)
#
# writes, for width W, with NAME = walled, open or cylinder:
#   NAMEW.txt          summary, histogram, 4 deepest states with canonical closings
#   NAMEW.log          progress lines (watch a long run with: tail -f NAMEW.log)
#   NAMEW_deep.txt     every state needing 9 or more rows to the empty pair (census depth 7 or more), with closings
#   NAMEW_never.txt    every viable state that never reaches the empty pair
#   NAMEW_sample.txt   300 random viable and 300 random non-viable states, for independent checking
#   NAMEW_verify.txt   verify_walled.py output (with --verify)
set -e
MODE=""; NAME=walled; W=""; SEED=""; VERIFY=0
for a in "$@"; do
  case "$a" in
    --open) MODE=--open; NAME=open ;;
    --wrap) MODE=--wrap; NAME=cylinder ;;
    --verify) VERIFY=1 ;;
    *) if [ -z "$W" ]; then W=$a; else SEED=$a; fi ;;
  esac
done
if [ -z "$W" ]; then echo "usage: $0 [--open | --wrap] WIDTH [SEED] [--verify]"; exit 1; fi
if [ $VERIFY = 1 ] && [ -n "$MODE" ]; then echo "--verify checks walled pieces only"; exit 1; fi
if [ -z "$SEED" ]; then SEED=$(date +%s); echo "seed $SEED"; fi
if [ ! -x ./walled ]; then echo "build walled first:  gcc -O3 -march=native -fopenmp -o walled walled.c"; exit 1; fi

P=$NAME$W
echo "$NAME $W: running (progress in $P.log)"
start=$(date +%s)
./walled "$W" $MODE --show 4 --dump 9 "${P}_deep.txt" --sample 300 "$SEED" "${P}_sample.txt" --never "${P}_never.txt" \
  > "$P.txt" 2> "$P.log"
echo "$NAME $W: done in $(( $(date +%s) - start ))s"
head -3 "$P.txt"
echo "states that never empty: $(wc -l < "${P}_never.txt") (listed in ${P}_never.txt)"

if [ $VERIFY = 1 ]; then
  PY=${PYTHON:-python3}
  echo "checking with $PY verify_walled.py (results in ${P}_verify.txt)"
  { $PY verify_walled.py "${P}_deep.txt"; $PY verify_walled.py "${P}_sample.txt"; } > "${P}_verify.txt"
  grep "confirmed" "${P}_verify.txt"
fi
