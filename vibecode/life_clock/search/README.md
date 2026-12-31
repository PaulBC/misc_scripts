# Clock search

Programs that lay out Life clocks, check them, set them to a time of day and label them.

Needs Python 3.10 or later, numpy, gcc and a 64-bit computer. Pillow is optional, for pictures. The C code is compiled the first time you run anything.

## Finding a clock

    python layout.py --order 5,2,2,3,2,3,2 --seconds 300 --seed 2 --out my-clock

`--order` lists the dividers from fastest to slowest. They can be 2, 3, 4 or 5 and must multiply to 720. If the first few multiply to 60, the minutes and hours are separate and `label.py` can label the clock. Add `--ampm` for a 24-hour clock, which ends with a boat-bit in place of the eater. Each time it finds a smaller clock, it writes `my-clock.rle` and `my-clock.json`.

The example above found the first minimal clock, 55 × 80, in under two minutes on two shared cloud cores, with another search running beside it. The search stops by the clock, so the same seed can give different results on a faster or slower computer. Try several. `--limit 4266` looks only for something smaller than the current minimal clock. That one was made from the 55 × 80 layout by [moving the parts closer](../README.md#moving-the-parts-closer), with a program that isn't included.

**How it works.** It is a beam search. It starts with the period-60 gun and adds one divider at a time, trying all eight orientations and every distance along the path of the glider that feeds it. Parts may not share cells that are ever at rest, but they may share space at different times, at a cost. After each addition the chain so far is capped with an eater and run for real, and it is kept only if it repeats with exactly the right period. Testing at every step matters: long chains nearly always fail from chance collisions if you only test them at the end.

**What it doesn't do.** It is random and keeps only a limited number of layouts at each step, so nothing it finds is proved smallest. It uses only the parts it is given, each feeding straight into the next, unless you allow buckaroos with `--turns`. It looks only at size, not at how late the carries arrive.

**Buckaroos.** `--turns 1` lets it add a buckaroo, a queen bee shuttle with an eater that turns a glider 90°, between any two parts. They haven't made a clock smaller so far. Added after each divider of the first legible and minimal clocks (106 × 46 and 55 × 80) in turn, with the rest laid out again, the best came out about 10% bigger than the legible clock and 17% bigger than the minimal one. But they do change the shape. `--apart 4` keeps only clocks with the minutes all to one side of the hours.

## Setting and labeling it

    python label.py my-clock.json --out my-clock --mirror --start 11:50

This runs the whole cycle, works out which second to call 12:00:00 and which shape should stand for which number so that the clock is right as often as possible, and reports how late each digit can be. It writes `my-clock-p43200.rle` (`-p86400` for a 24-hour clock) and `my-clock-labeled.rle`, both starting at the same time. It takes a few minutes. `--mirror` flips the clock left to right, and `--start` picks the starting time (by default, a quiet moment in the ten minutes before 12:00).

The legible and minimal clocks, their first versions, the divide-by-3-first clock and the ring clock, all with AM/PM, are in `examples/`, ready to label again:

    python label.py examples/legible.json --mirror --out legible
    python label.py examples/minimal.json --mirror --out minimal
    python label.py examples/legible-106x46.json --mirror --out legible-106x46
    python label.py examples/minimal-55x80.json --out minimal-55x80
    python label.py examples/divide-by-3-first.json --mirror --out divide-by-3-first
    python label.py examples/ring.json --out ring

The divide-by-3-first clock came from `python layout.py --order 3,5c,2,2,3,2,2 --ampm --longest 140 --seed 1`. Here `5c` is the divide by 5 that turns the glider 90°. It needs gliders at least 90 generations apart, so it can't come first. The ring came from keeping the first legible clock's gun and first two dividers, adding a buckaroo and laying out the rest again, with a one-off script that isn't included.

## Checking it

    gcc -O3 check.c -o check
    ./check my-clock-p43200.rle
    ./check my-clock-p86400.rle 86400

`check.c` shares no code with the search. It reads the RLE, runs it on an ordinary board, and says when it first returns to its start and how much room it ever uses.

## Files

| File | What it is |
| --- | --- |
| `layout.py` | The layout search. |
| `label.py` | Sets a clock to a time and draws the boxes, dots and key. |
| `parts.py` | Works out each part's orientations, timing, reach and digits by running it. |
| `parts/` | The gun, dividers and buckaroos as RLE. (The eater and the boat-bit are in `parts.py`.) Each one but the gun is shown with the glider that is about to reach it, so you can open them in Golly. |
| `life.py`, `board.c` | Life helpers and the fast board: twelve hours of a clock takes about 0.03 seconds. |
| `check.c` | The independent checker. |
| `examples/` | The legible and minimal clocks and their first versions, the divide-by-3-first clock and the ring clock, as `label.py` reads them. |
| [`collisions/`](collisions/README.md) | The searches that found the boat/blinker divide by 2. |

These are cleaned-up versions of the programs that found the first legible and minimal clocks. The older clocks came from earlier programs, which are not included.
