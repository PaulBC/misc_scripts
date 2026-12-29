# Collision searches

The two C programs that led to the boat/blinker divide by 2.

- **`shuttle_pairs.c`** collides two queen bee shuttles, each with a block at its outer end only, at every offset, angle and phase in a window, and keeps whatever settles into an oscillator. Build with `gcc -O3 -march=native shuttle_pairs.c -o shuttle_pairs` and run both halves: `./shuttle_pairs 0 out0.txt` and `./shuttle_pairs 1 out1.txt`. Each line is the period, the rotation, dx, dy, the phase, and the live cells. **Its board has a dead edge**, so anything that throws off gliders is not to be trusted without a second look. (Its "period 60" results are not real; at least two are Gosper guns.)
- **`dividers.c`** puts one or two small objects beside a queen bee shuttle, fires a stream of gliders, and reports any arrangement that cycles and passes on only some of them. It has no edge, and it only places objects where the reaction would touch them. Build with `gcc -O3 -march=native dividers.c -o dividers`; run `./dividers 0 400 out0.txt` and `./dividers 1 400 out1.txt` (which half, seconds, output). It finds the divide by 2 in the first minute or so. The two-object part is a random sample, not a full search.
- **`tile.h`** is the Life engine `dividers.c` uses. It keeps a sorted list of occupied tiles and sweeps two rows at a time while the tile grid slides, so it needs no board, no hashing and no sorting. That is Paul Callahan's method from [`gen2x2.c`](https://github.com/conwaylife/ptbsearch/blob/master/gen2x2.c) in ptbsearch, with 8 × 8 tiles advanced four generations per visit (AVX2) in place of 2 × 2 tiles and a lookup table.

## What they found

- About 589,000 shuttle collisions gave roughly 160 stable pairs, counting different timings separately, all of period 30.
- Dozens of those pairs turn a glider 90° or 180°, and two turn a glider into a lightweight spaceship. See [`../../reactions/`](../../reactions/).
- One shuttle and one object (block, blinker, boat, tub, beehive, ship, loaf or pond): the boat/blinker reaction is the only divider, with gliders 120 generations apart, objects clear of the shuttle's own reaction, and one of the two end-block arrangements.
- Two objects: no divide by 3, after trying a small sample.
