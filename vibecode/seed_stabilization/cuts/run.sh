#!/bin/sh
# Build everything and repeat the main results. Needs g++, python3 and python-sat (pip install python-sat).
set -e
cd "$(dirname "$0")"
for K in 6 7; do g++ -O3 -march=native -fopenmp -std=c++17 -DK=$K edge_rows.cpp -o edge_rows; [ $K = 6 ] && ./edge_rows 220 && ./edge_rows 112 500 2; [ $K = 7 ] && ./edge_rows 112 500 3; done
python3 check_edges.py 60
g++ -O3 -march=native -std=c++17 loop.cpp -o loop
python3 loops.py 1
