#!/bin/sh
# ./run.sh [WIDTH] [HOURS] [THREADS]     Hunts for WIDTH columns (default 60) for HOURS (default 1) on all cores, or on THREADS.
# Finds are added to results/.  Stop it with Ctrl-C at any time; nothing is lost, and a new run starts with new random numbers.
set -e
cd "$(dirname "$0")"; W=${1:-60}; H=${2:-1}; mkdir -p build results
CXX=${CXX:-g++}
[ build/six_rows.bin -nt ../approx_dfa/six_rows.bin.xz ] || { xz -dc ../approx_dfa/six_rows.bin.xz > build/part; mv build/part build/six_rows.bin; }
[ -s build/no_crystal.txt ] || { xz -dc no_crystal.txt.xz > build/part; mv build/part build/no_crystal.txt; }
[ build/hunt -nt hunt.cpp ] || $CXX -std=c++17 -O3 -march=native -fopenmp hunt.cpp -o build/hunt
ID=$(cat build/id 2>/dev/null || true); [ -n "$ID" ] || { ID=$(od -An -N4 -tx1 /dev/urandom | tr -d ' \n'); echo "$ID" > build/id; }
exec ./build/hunt build/six_rows.bin ../width_limits/slices/blank_7.txt build/no_crystal.txt one_row.txt "$W" "$H" "results/${ID}_$W.txt" $3
