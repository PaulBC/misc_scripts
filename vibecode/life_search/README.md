# Life search

Four programs that look for reactions in Conway's Game of Life by brute force: put things next to each other, or fire gliders at them, in every position and timing, and keep what repeats. They came out of work on the [Life clocks](../life_clock/README.md).

They all use the same engine, `tile.h`, which keeps a sorted list of occupied tiles and sweeps two rows at a time, with no board edge, no hashing and no sorting. That is Paul Callahan's method from [`gen2x2.c`](https://github.com/conwaylife/ptbsearch/blob/master/gen2x2.c) in ptbsearch, with 8 × 8 tiles advanced four generations per visit (AVX2) in place of 2 × 2 tiles and a lookup table.

## Try it

You need gcc or clang, Python 3, and a processor with AVX2.

    make
    python test.py

The test rediscovers the results below from scratch in about a minute. After that:

    python make_input.py beside --a open --b p20 > in.txt
    ./beside in.txt 0 1 300 out.txt
    python patterns.py out.txt 60

That tries every period-20 oscillator beside a queen bee shuttle that is missing one block, then checks, draws and prints an RLE for everything with a period of 60 or more. The numbers after `in.txt` are which part to run, how many parts there are, and a time limit in seconds. To use two processors, run parts `0 2` and `1 2` at the same time.

## The programs

| Program | What it does |
| --- | --- |
| `beside.c` | Puts B beside A at every offset, orientation and timing, and keeps whatever settles into something with a longer period, or throws gliders. |
| `rescue.c` | Collides two queen bee shuttles in every way, finds the pairs that nearly work, and looks for an oscillator that saves them. With `corners` it first finds pairs that would run for ever if one leftover object were deleted on every pass, which is much quicker. |
| `streams.c` | Fires steady glider streams at a pattern, on every lane, from every direction and at every timing. |
| `react.c` | Takes a device that counts gliders, and looks for other ways to catch the reaction that the last glider sets off. |

`make_input.py` writes the input for each of them, and `patterns.py` checks the results on a separate, slow simulator. `python make_input.py --help` explains the options. `oscillators.json` holds 559 oscillators with periods from 3 to 48.

## What they found

In December 2026. Nobody has checked whether these were already known.

- **A divide by 2 for period-30 gliders:** two queen bee shuttles at right angles, with a block as the memory (`examples/shuttle-pair.rle`). It works only at period 30 exactly.
- **Oscillators of period 90, 120, 210, 240, 330 and 390:** two shuttles at right angles leave a block in the corner, and it can be deleted at any time in the next 20 generations. So nearly any small oscillator that can delete a block will keep the pair going, and the total period is the first multiple of 30 and its own. Paul Callahan spotted this.
- **Open-ended shuttles of period 60:** a period 4, 12 or 20 oscillator can stand in for a shuttle's end block.
- **New outputs for the quinti-Snark:** its base and sparker count to five by themselves. The eater and beehive above only turn a loose blob into a glider, and other things can do that. That gives a divide by 5 that turns 90°, another that goes straight on, a divide by 6 and a divide by 9. All need gliders at least 90 generations apart. Swapping out those two pieces was Paul Callahan's idea.

## Things to know

- **Two objects can affect each other from two cells apart,** through the cells between them. An earlier version of these programs only allowed for one, and missed the quinti-Snark's own eater.
- **Not everything settles.** About 8% of collisions in `beside` haven't repeated after 1,200 generations, and are only counted.
- **Repeats are checked at multiples of 60 generations.** That suits shuttles, but it would miss a period such as 62.
- **A result can be trivial.** Two oscillators side by side whose sparks happen to meet count as period 60 if one cell between them does.
- **A glider that comes straight back** looks fine in `streams`, which adds gliders close by, but it would hit the rest of a real stream. `stream()` in `patterns.py` runs a real one.
- **Speed:** roughly 4,000 to 5,000 full runs a second on one processor for `beside`. `rescue` and `react` are faster per placement, because most fail early.

## Credits

Ideas and direction by Paul Callahan. Programs by Claude (Anthropic).

The oscillators are from the oscillator stamp collection that comes with [Golly](https://golly.sourceforge.io/), by Dean Hickerson, David Raucci and others, and from the [Life Lexicon](https://conwaylife.com/ref/lexicon/lex_home.htm). Both name the discoverers. The queen bee shuttle and the Gosper gun are Bill Gosper's, and the quinti-Snark is Tanner Jacobi's.
