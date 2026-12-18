#!/bin/bash
# run_width_wrapped.sh -- run walled --wrap (cylinders) for one circumference and keep everything it produces.
#
# usage:  ./run_width_wrapped.sh WIDTH
#   WIDTH   circumference, 3..16 (memory is 4^WIDTH bytes: 14 = 270 MB, 15 = 1.1 GB, 16 = 4.3 GB)
#
# writes, for circumference W:
#   cylinderW.txt     summary, histogram, 4 deepest states with canonical closings, a few states that never empty
#   cylinderW.log     progress lines (watch a long run with: tail -f cylinderW.log)
#   deep_cylW.txt     every state needing 9 or more rows to the empty pair (census depth 7 or more), with closings
#   never_cylW.txt    every viable state that never reaches the empty pair ('A B' per line)
set -e
W=$1
if [ -z "$W" ]; then echo "usage: $0 WIDTH"; exit 1; fi
if [ ! -x ./walled ]; then echo "build walled first:  gcc -O3 -march=native -fopenmp -o walled walled.c"; exit 1; fi

echo "cylinder $W: running (progress in cylinder$W.log)"
start=$(date +%s)
./walled "$W" --wrap --show 4 --dump 9 "deep_cyl$W.txt" --never "never_cyl$W.txt" > "cylinder$W.txt" 2> "cylinder$W.log"
echo "cylinder $W: done in $(( $(date +%s) - start ))s"
head -3 "cylinder$W.txt"
echo "states that never empty: $(wc -l < "never_cyl$W.txt") (listed in never_cyl$W.txt)"
