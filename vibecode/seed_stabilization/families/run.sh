#!/bin/sh
# Repeats the small cases in a few minutes.  Needs ../finish_dfa/build/contra6.txt, which ../finish_dfa/run.sh makes.
set -e
cd "$(dirname "$0")"
mkdir -p build
CXX=${CXX:-g++}; F="-std=c++17 -O3 -march=native -fopenmp"; C=../finish_dfa/build/contra6.txt; M=22010203002110001
[ -s $C ] || { echo "run ../finish_dfa/run.sh first"; exit 1; }
$CXX $F -DK=7 ends.cpp -o build/ends7
$CXX $F -DK=8 fits.cpp -o build/fits8
$CXX $F -DK=7 middles.cpp -o build/middles7
./build/ends7 $C $M 8 7 300 > build/ends.txt
# the kind of left end that some right end makes hard
bad=$(awk '$1 == "R" { print $2; exit }' build/ends.txt)
awk -v k="$bad" '$1 == "L" && $2 == k { print $3 }' build/ends.txt > build/lefts.txt
awk -v k="$bad" '$1 == "R" && $2 == k { print $3 }' build/ends.txt > build/rights.txt
echo "$(wc -l < build/lefts.txt) bad left ends of 8 columns, $(wc -l < build/rights.txt) shortest bad right ends of up to 7"
./build/fits8 $C $M build/lefts.txt build/rights.txt 7 300
./build/middles7 $C 0013210 123 2 15 build/middles.txt
