#!/bin/bash
# Looks for homes with no way out, in random seeds.  Runs until you stop it with Ctrl-C.  Nothing is lost: every round is added to results/.
#
#   ./run.sh                 needs g++ with OpenMP, python-sat, and ../finish_dfa/build/contra6.txt (made by ../finish_dfa/run.sh, about 15 minutes)
#
# LANGUAGE=path/to/contra6.txt, CXX=g++-14 and PYTHON=python3.12 can be set in front.  See README.md for what to look for.
cd "$(dirname "$0")" || exit 1
LANGUAGE=${LANGUAGE:-../finish_dfa/build/contra6.txt}; PYTHON=${PYTHON:-python3}
[ -f "$LANGUAGE" ] || { echo "$LANGUAGE is missing.  Run ../finish_dfa/run.sh first."; exit 1; }
"$PYTHON" -c 'import pysat' || { echo "python-sat is missing: $PYTHON -m pip install python-sat"; exit 1; }
if [ ! -x trips ] || [ trips.cpp -nt trips ]; then "${CXX:-g++}" -std=c++17 -O3 -march=native -fopenmp trips.cpp -o trips || exit 1; fi
mkdir -p results; out=results/$(date +%Y%m%d_%H%M%S)_$$.txt; left=results/failed_$$; trap 'rm -f "$left" "$left.log"; echo >&2; echo "Stopped.  Finished rounds are in $out" >&2; exit 130' INT
while :; do
  { ./trips "$LANGUAGE" 400 100 3600 "$left" && "$PYTHON" escape.py "$left"; } > "$left.log" || { cat "$left.log"; exit 1; }
  cat "$left.log" >> "$out"; rm -f "$left.log"
  awk '/live homes/{n+=$3} /of them dead ends/{f+=$1} /^STUCK/{s++} /^MORE/{m++} END{printf "%.0f million homes so far: %d needed more than 8 rows, %d more than 10, %d stuck\n", n/1e6, f, m, s}' "$out"
  grep -hE '^(STUCK|MORE)' "$out" | tail -5
done
