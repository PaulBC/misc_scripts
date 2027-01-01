#!/bin/sh
# ./improve.sh OUT [ROUNDS]     Improves an automaton made by learn6, which must have left OUT.state beside it.  Each round (default 8) draws seeds that OUT refuses
# and adds the states they need.  About 10 minutes and 4 GB of memory a round on 2 cores.  Run ./run.sh first.  It can be stopped and started again.
set -e
OUT=$1; D="$(dirname "$0")"; [ -s "$OUT.state" ] || { echo "there is no $OUT.state"; exit 1; }
B=$D/../finish_dfa/build
for i in $(seq 1 "${2:-8}"); do
  "$D/build/draw_refused" "$OUT" "$B/contra6.txt" "$B/contra1.txt" 40 150000 > "$OUT.seeds"
  "$D/build/learn6" "$OUT" "$B/contra1.txt" "$B/contra6.txt" from "$OUT.seeds" 100000
done
rm -f "$OUT.seeds"
