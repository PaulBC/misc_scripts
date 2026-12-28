#!/bin/sh
# ./run.sh            checks every line of the tables in README.md, about 10 minutes on 2 cores once the two filters exist
# ./run.sh grow MODE ROWS WIDTH    adds slices until every seed of up to WIDTH columns is filled, or one turns up that needs more rows
set -e
cd "$(dirname "$0")"; mkdir -p build
CXX=${CXX:-g++}; F="-std=c++17 -O3 -march=native -fopenmp"; C=../finish_dfa/build/contra6.txt
if [ ! -s $C ]; then C=build/contra6.txt; [ -s $C ] || { $CXX $F -DK=6 ../homes/no_contradiction.cpp -o build/no_contradiction6; ./build/no_contradiction6 build/part; mv build/part $C; }; fi   # 15 minutes
[ -s build/walls5.txt ] || { $CXX $F -DJ=5 between_walls.cpp -o build/between_walls; ./build/between_walls build/part; mv build/part build/walls5.txt; }                                        # 8 minutes
halves() {   # MODE ROWS WIDTH OUT
  [ -x build/halves$2 ] || $CXX $F -DK=$2 halves.cpp -o build/halves$2
  if [ $1 = walls ]; then ./build/halves$2 $1 $S $PWD/build/walls5.txt $3 $4 die_later.txt; else ./build/halves$2 $1 $S $C $3 $4; fi
}
if [ "$1" = grow ]; then
  [ -x build/more_slices$3 ] || $CXX $F -DK=$3 more_slices.cpp -o build/more_slices$3
  S=build/$2_$3.txt; [ -s $S ] || cp slices/$2_$3.txt $S
  until halves $2 $3 $4 build/left.txt; do
    ./build/more_slices$3 $2 $S build/left.txt build/more.txt 600 | tee build/more.log | tail -1; mv build/more.txt $S
    if grep -q NEEDS build/more.log; then grep NEEDS build/more.log | sort -u; exit 1; fi
  done
  exit
fi
while read -r mode rows width; do S=slices/${mode}_$rows.txt; halves $mode $rows $width build/left.txt; done <<LIST
any 6 15
any 7 17
any 8 23
any 9 24
blank 3 2
blank 4 5
blank 5 12
blank 6 15
blank 7 19
blank 8 22
blank 9 25
walls 4 3
walls 5 5
walls 6 6
walls 7 11
walls 8 16
walls 9 19
LIST
