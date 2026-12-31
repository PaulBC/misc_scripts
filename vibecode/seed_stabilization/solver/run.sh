#!/bin/sh
# Builds the programs in build/ and tries them on examples.txt.  Needs g++ with OpenMP.  CXX=g++-14 can be set in front.
set -e
cd "$(dirname "$0")"
CXX=${CXX:-g++}; F="-std=c++17 -O3 -march=native -fopenmp"; mkdir -p build
for k in 6 7; do $CXX $F -DK=$k decide.cpp -o build/decide$k; done
for k in 7 8 9; do $CXX $F -DK=$k fill.cpp -o build/fill$k; done
echo "Can they be finished in 6 rows?"; ./build/decide6 < examples.txt
echo; echo "The shallowest way, in up to 8 rows:"; ./build/fill8 rows build/examples.rle < examples.txt
echo; echo "The drawings are in build/examples.rle"
