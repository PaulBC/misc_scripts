#!/bin/sh
# Repeats the smaller results in a few minutes. Needs g++ with OpenMP, python3, numpy and python-sat.
set -e
cd "$(dirname "$0")"
python3 end.py 1 2 3 4 5 6
python3 test.py
python3 forced.py
for p in life narrow above; do ${CXX:-g++} -O3 -march=native -fopenmp $p.cpp -o $p; done
for w in 1 2 3 4 5 6 7 8; do ./life $w | head -1; done
./narrow 10 1
python3 edge.py
python3 deep.py check
