#!/bin/bash
# Looks for traps in every repeating seed of N columns.  See README.md.
#
#   ./run.sh 14          14 columns, in 16 parts
#   ./run.sh 14 15 16    one length after another
#
# Stop it with Ctrl-C whenever you like.  Run it again and it skips the parts that are finished.
# PARTS=32 ./run.sh 16 uses more, shorter parts.  Use the same number each time for one length.
# CXX=g++-14 ./run.sh 14 uses another compiler.
cd "$(dirname "$0")" || exit 1
[ $# -gt 0 ] || { echo "usage: ./run.sh COLUMNS ..."; exit 1; }
trap 'echo; echo "Stopped.  Run it again to carry on."; exit 130' INT
PARTS=${PARTS:-16}
if [ ! -x traps ] || [ traps.cpp -nt traps ] || [ open_slices.hpp -nt traps ]; then
  "${CXX:-g++}" -O3 -march=native -fopenmp traps.cpp -o traps || exit 1
fi
mkdir -p results
for n in "$@"; do
  for ((p = 1; p <= PARTS; p++)); do
    f=results/${n}_${p}_of_$PARTS.txt
    grep -q '^done' "$f" 2>/dev/null && continue
    rm -f "$f"
    ./traps "$n" "$p" "$PARTS" "$f" || exit 1
  done
  echo; echo "== $n columns =="
  python3 check.py results/"${n}"_*_of_"$PARTS".txt
done
