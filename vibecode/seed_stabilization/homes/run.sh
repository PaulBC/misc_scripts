#!/bin/sh
# ./run.sh HOMES EXCLUDED|- MAXWIDTH     Builds what is missing in build/, then lists the shortest stuck seeds up to MAXWIDTH columns.
set -e
[ $# -eq 3 ] || { echo "usage: ./run.sh HOMES EXCLUDED|- MAXWIDTH"; exit 1; }
cd "$(dirname "$0")"
mkdir -p build
CXX=${CXX:-g++}; CC=${CC:-gcc}; F="-O3 -march=native -fopenmp"
$CXX -std=c++17 $F windows10.cpp -o build/windows10
$CXX -std=c++17 $F no_contradiction.cpp -o build/no_contradiction
$CXX -std=c++17 $F check_seeds.cpp -o build/check_seeds
$CC $F trip_tables.c -o build/trip_tables
name=$(basename "$1" .txt); homes=../$1; excluded=$2; [ "$excluded" = - ] || excluded=../$excluded
cd build
[ -s windows10.txt ] || ./windows10
[ -s dfa6.txt ] || { ./no_contradiction dfa6.part; mv dfa6.part dfa6.txt; }
mkdir -p tables_$name
for m in 0 1 2 3 4 5 6 7 8; do
  [ -s tables_$name/t$m.bin ] || { ./trip_tables $m $homes tables_$name/part > /dev/null; mv tables_$name/part tables_$name/t$m.bin; }
done
./check_seeds $homes tables_$name $excluded $3 stuck_$name.txt
echo "stuck seeds: build/stuck_$name.txt"
