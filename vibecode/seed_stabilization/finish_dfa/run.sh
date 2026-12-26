#!/bin/sh
# ./run.sh [MAXROWS]     Builds the automata for 1 to MAXROWS rows (default 3) in build/.  4 rows needs about 4 GB of memory, and the contradiction automaton takes 15 minutes.
set -e
cd "$(dirname "$0")"
M=${1:-3}; CXX=${CXX:-g++}; F="-std=c++17 -O3 -march=native -fopenmp"
mkdir -p build
for k in $(seq 1 "$M"); do
  $CXX $F -DK=$k build_dfa.cpp -o build/build_dfa$k
  [ -s build/finish$k.bin ] || { if [ $k -lt 4 ]; then t=21; else t=27; fi; ./build/build_dfa$k build/part $t; mv build/part build/finish$k.bin; }
done
for k in 1 6; do
  $CXX $F -DK=$k ../homes/no_contradiction.cpp -o build/no_contradiction$k
  [ -s build/contra$k.txt ] || { ./build/no_contradiction$k build/part; mv build/part build/contra$k.txt; }
done
$CXX $F query.cpp -o build/query
$CXX $F share.cpp -o build/share
