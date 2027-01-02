# Running the hunt

This program looks for seeds that need 8 or more rows and have no crystal. [Next steps](../README.md#next-steps) in the parent README says why. It is meant to run for hours, on any number of machines.

## What you need

- the whole `seed_stabilization` folder
- `g++` with OpenMP, and `xz`
- about 3.2 GB of free memory
- Python with python-sat (`pip install python-sat`), only to look at the results or draw them

## Start it

```
./run.sh              60 columns, 1 hour, all cores
./run.sh 60 12        12 hours
./run.sh 60 12 6      12 hours on 6 threads
```

If it says permission denied, use `sh run.sh`.

It takes a few seconds to get ready, then prints a line every minute and each find as it comes. On 2 cores, expect around 20 finds a minute.

## Building it

`run.sh` does this for you. The first time, it unpacks two data files into `build/` and compiles `hunt.cpp`, which takes under a minute. It compiles again only if `hunt.cpp` changes. To use another compiler, name it: `CXX=g++-14 ./run.sh`. It must support OpenMP. The `g++` that comes with a Mac doesn't, but the one from Homebrew's `gcc` does.

By hand, in this folder:

```
mkdir -p build results
g++ -std=c++17 -O3 -march=native -fopenmp hunt.cpp -o build/hunt
xz -dc ../approx_dfa/six_rows.bin.xz > build/six_rows.bin
xz -dc no_crystal.txt.xz > build/no_crystal.txt

./build/hunt build/six_rows.bin ../width_limits/slices/blank_7.txt build/no_crystal.txt one_row.txt 60 1 results/mine_60.txt
```

The last three arguments are the width, the hours and the file for the results. `-march=native` makes a program for the machine it is built on, so build it again on each machine rather than copying it.

## Stop it

Press Ctrl-C, or let the time run out. Start it again whenever you like. Every start uses new random numbers, so runs never repeat each other and nobody has to coordinate. A crash loses at most the last 5 minutes of the count, and no finds.

## Look at the results

```
python combine.py results/*.txt
```

This checks each find with a separate solver and writes `finds.txt`. Most finds have a **hidden crystal**: the seed has none, but the rows it forces do. The interesting ones are listed at the end under "Crystal-free, deepest first".

Below that are **their spots**. A spot is the small patch a seed still forces in rows 4 and 5, after most of it has become free. It is written as row 4, a slash and row 5, with `o` live, `.` dead and `?` not forced. Mirror images get the same name. For example, `o..o/..oo` is

```
o..o
..oo
```

Many seeds share a few spots, so **a spot seen only once is worth a look**. The seed is printed next to it.

A `finds.txt` from before spots were added still works. Only its crystal-free seeds are checked again.

To see one as a pattern, give `draw.py` the part in brackets from its "found" line. It prints RLE for Golly or LifeViewer:

```
python draw.py 330203101032113020210201
python draw.py --crystal-free > crystal_free.rle      all the crystal-free ones, after combine.py
```

Red and white are the seed, yellow are the live cells it forces, and green are the other live cells, which are one choice.

## Share them

Send the files in `results/`. They are small text files, named with a random code for the machine and the width. To add other people's, put their files in `results/` and run `combine.py` again.

**Please stay with 60 columns**, so that everyone's results can be added together. The narrowest known seeds without a crystal have 27 columns for 8 rows and 44 for 9, so 60 leaves room for both.

## Speed

Two cores of an ordinary server draw about 10,000 seeds a second at 60 columns, and find about 20 a minute. That is with the 6-row table of 1,861,169 states. The one before it, with 1,124,169 states, drew more but found about 4 a minute.

Two hours on a laptop with 4 threads and the older table gave 381 finds on January 1, 2027. Together with a 6-minute run before it, 394 were checked. All but 2 need exactly 8 rows. Those 2 need 9 and have a hidden crystal. 8 have no crystal, so about 1 in 50, and none of those needs 9. Results from different tables can be put together.

A second run that day, 2 hours with the new table, gave 3,006 finds. In all, 42 of the 3,400 have no crystal, and 8 need 9 rows (all with a hidden crystal). The ones without a crystal come in families: see [`families/`](../families/README.md).

*Made by Claude.*
