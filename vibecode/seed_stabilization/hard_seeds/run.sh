#!/bin/sh
# ./run.sh ROWS SECONDS [WIDTH]     Adds seeds of WIDTH columns (default 40) that need more than ROWS rows (4 to 6) to build/hard_ROWS.txt.
# Build the automata first: ../finish_dfa/run.sh 4
set -e
[ $# -ge 2 ] || { echo "usage: ./run.sh ROWS SECONDS [WIDTH]"; exit 1; }
cd "$(dirname "$0")"
D=../finish_dfa/build; [ -s $D/finish4.bin ] || { echo "run ../finish_dfa/run.sh 4 first"; exit 1; }
mkdir -p build
${CXX:-g++} -std=c++17 -O3 -march=native -fopenmp -DK=$1 sample_hard.cpp -o build/sample_hard$1
./build/sample_hard$1 $D/finish4.bin $D/contra1.txt $D/contra6.txt "${3:-40}" "$2" build/hard_$1.txt
