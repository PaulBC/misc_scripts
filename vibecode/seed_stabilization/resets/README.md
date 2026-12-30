# Resets: where a seed can be split

**Random seeds forget what was to the left within about 22 columns.** The terms are defined in the [parent README](../README.md). Everything here allows 6 rows.

## The idea

Everything the left part of a seed can do to the right part goes through one slice. Take a stretch of columns, and start from each slice that could stand at its first two columns, one at a time. Follow each to the end of the stretch. The stretch is a **reset** if all of them that don't get stuck can reach exactly the same slices there. Then it can't matter what was to the left.

**So a reset splits the seed.** The left part runs through the end of the reset, and the right part starts at its beginning:

```
seed          =====================================
reset                       [------]
left part     ======================
right part                  =======================
```

The seed can be finished if and only if both parts can. Finishing the left part means getting to the end of the reset without being stuck, and from there the choices are the same as if the seed had started at the reset.

**A test for long seeds.** Pick any width G. If every stretch of G columns is a reset, and every stretch of G + 1 columns can be finished in 6 rows (counting the blank columns at the two ends), then the whole seed can be finished in 6 rows. This holds for every length.

## How common are they?

On 30 random seeds not contradicted within 6 rows, all 17,904 starting columns reached a reset:

| | Columns to a reset |
|---|---|
| half of them | 22 |
| 90% | 26 |
| 99% | 31 |
| longest | 42 |

| G | Seeds of 40 columns in which every stretch of G is a reset | 100 columns | 200 columns |
|---|---|---|---|
| 32 | 98% | 88% | 75% |
| 36 | 99.8% | 98% | 95% |
| 40 | 100% | 99.6% | 98.6% |
| 44 | - | 100% | 100% |

These percentages are estimates from those 30 seeds.

## What this doesn't tell you

- **It is not about how hard a seed is.** The 24 windows in `no_reset_40.rle` have no reset in 40 columns, and all of them can be finished in 3 or 4 rows.
- **Some seeds never reset.** Of the 645 repeating seeds of period 6 or less, 86 never do and 6 were left undecided. The simplest is one live cell in every third column of row A.
- **The test is strict.** It asks every slice to give the same result, even ones that no real left side would give. A stretch that fails it may still forget every real left side.
- **It doesn't describe the seeds that fail.** It only says how far to look for the reason.

## An idea to follow up: windows that always allow a wall

*From a discussion on December 29, 2026. The direct test below has since been run: see [`wall_windows/`](../wall_windows/README.md). The arguments about resets are short but haven't been checked by a program.*

**The goal (Paul Callahan's):** a window that can always be split by a wall some fixed number of rows down, whatever is to its left or right.

**Reset, wall, reset.** Suppose a window starts with one reset and ends with another, and a single filling of it has a wall in between. Then the wall can be used in every seed that contains the window. The first reset can lead from whatever is on the left into that filling, and the second can lead from it to whatever the right side needs. Nothing outside the window has to change. With the resets above, that suggests windows of about 45 columns.

**A direct test** should find shorter windows. For every two slices at the window's edges that some filling joins, ask if a filling with a wall joins them too.

**Not every window can pass.** Long crystals can't, and long stripes may not. The hope is that every window of some fixed length either passes or contains a long piece of one of those.

**What has been tried already**

- [`wall_census/context/`](../../wall_census/context/README.md) looked for walls in windows of 10 to 14 columns, one window at a time. For the windows of 12 columns that can be finished in 4 rows, a list of 68 slices is enough: every window has a filling with one of them. The sides were left open, so the wall may not fit with what is beside the window, or with the wall chosen in the next one.
- [`homes/`](../homes/README.md) uses a fixed list of walls. Which one works depends on the seed around it, and the list had to grow with the width.
- An automaton for "walls are never more than so many columns apart" kept growing and wasn't finished.
- A proof for all windows at once, by asking which fillings can't be switched to one with a wall and back, was finished only for 3 rows. With 4 rows there were too many cases.
- [`traps/`](../traps/README.md) asks the same kind of question about seeds that repeat, up to 16 columns.

What was missing is the same test on windows with both edges held fixed, which is what makes the wall independent of the surroundings. [`wall_windows/`](../wall_windows/README.md) does that.

**Two gaps**

- The resets measured above are for finishing in 6 rows. This needs the version where anything may follow row 6, which `wall_windows/` also measures.
- A wall separates the two sides, but it doesn't show that either side can be finished. If walls are never far apart, there are only finitely many pieces to check.

**A related fact.** Take a shortest piece that can't be finished in 6 rows, so that removing a column from either end makes it possible. There is no reset strictly inside it. If there were, one of the two parts would already be impossible, and it would be shorter.

## Try it

```
mkdir -p build
g++ -std=c++17 -O3 -march=native -fopenmp -DK=6 resets.cpp -o build/resets
./build/resets seed 222002010010012022232
./build/resets loops ../finish_dfa/build/contra6.txt 6
./build/resets random ../finish_dfa/build/contra6.txt 30 420
python check_reset.py 222002010010012022232
```

`contra6.txt` is made by [`../finish_dfa/run.sh`](../finish_dfa/README.md). `check_reset.py` is a separate check, written from the still-life rule alone.

## Files

| File | What it is |
|---|---|
| `resets.cpp` | Finds resets in a seed, in random seeds, and in repeating ones. |
| `check_reset.py` | Checks a stretch independently. Standard library only. |
| `no_reset_40.rle` | 24 random windows with no reset, as finite still lifes with the fewest rows and then the fewest cells, keeping rows A and B empty outside the window. |

*Made by Claude.*
