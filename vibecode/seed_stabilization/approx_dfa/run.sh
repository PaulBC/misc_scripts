#!/bin/sh
# ./run.sh     Unpacks the 6-row automaton, builds the 7-row one (a minute), and compiles the programs, all in build/.
# Run ../finish_dfa/run.sh 4 first.  It makes the exact 4-row automaton and the two contradiction automata used here.
set -e
cd "$(dirname "$0")"
D=../finish_dfa; [ -s $D/build/finish4.bin ] || { echo "run ../finish_dfa/run.sh 4 first"; exit 1; }
CXX=${CXX:-g++}; F="-std=c++17 -O3 -march=native -fopenmp"
mkdir -p build
xz -dc six_rows.bin.xz > build/six_rows.bin
$CXX $F -DK=7 $D/build_dfa.cpp -o build/build_dfa7
[ -s build/seven_rows.bin ] || { ./build/build_dfa7 build/part 27 slices_7.txt 2000; mv build/part build/seven_rows.bin; }
$CXX $F -DK=6 learn.cpp -o build/learn6
$CXX $F draw_refused.cpp -o build/draw_refused
$CXX $F -DK=6 generate_hard.cpp -o build/generate_hard6
for k in 6 7; do $CXX $F -DK=$k choose_slices.cpp -o build/choose$k; done
$CXX $F chain.cpp -o build/chain
$CXX $F coverage.cpp -o build/coverage
