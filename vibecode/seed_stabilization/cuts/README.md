# Cutting a finite piece out of an infinite still life

Instead of finishing below a row, **take a patch and look for a good place to cut around it**, using the infinite still life it came from. Work of December 30, 2026. The leading ideas are Paul Callahan's: suppressors as the thing to follow, ordering them to find a grain, using the infinite pattern as a "cheat sheet", and walking around the patch to find a cut.

Most of it is about **exactly-4** patterns, where every 3 x 3 window has 4 live cells. They are the tightest case, and crystals are among them. The recipes are from [Callahan's post of December 12](https://conwaylife.com/forums/viewtopic.php?p=243471#p243471).

## What happens at a cut

In an exactly-4 pattern, a dead cell has 4 live neighbours and a live cell has 3.

| Window | May lose | Must not lose |
|---|---|---|
| Dead centre | 0, 2, 3 or 4 | **1**, which causes a birth |
| Live centre | 0 or 1 | 2 or 3, which leaves it **weak** |

Weak cells have been easy to support with a few new cells. Births are what makes a cut bad.

## 1. A walk that finds the cut (`loops.py`, `loop.cpp`)

**The most promising part, and it works for any still life.** Whether a cut is good can be judged locally, so the best closed cut around a patch is a shortest path. A birth costs 20 and a weak cell 2. The path remembers its last few steps.

54 patches, each 10 x 10, searched up to 12 to 16 cells out:

| Patches | No births | Weak cells | Border needed after that |
|---|---|---|---|
| Ordinary still lifes (9) | all 9 | 1 to 5 | 1 |
| Skew and S-Y crystals (10) | all 10 | 8 to 10 | 1 to 3 |
| Recipes 1 to 7 (35) | 28, the others 1 or 2 births | 1 to 15 | 1 to 3 |

Every patch was then finished as a still life. On the skew crystal the walk finds a slanted box, with edges that go 3 across for each row. The picture is [`examples/loops.png`](examples/loops.png).

**Stripes** (`stripes.py`) are a useful extreme, suggested by Paul Callahan: rows of live cells with dead rows between them. A straight cut beside a stripe leaves every dead cell beyond it with exactly 3 neighbours. The walk finds a cut with no births anyway, by keeping only dashes of 1 or 2 cells from the next stripe:

```
..OO..O..O..OO..OO..
....................
OOOOOOOOOOOOOOOOOOOO
```

But every dash and every stripe end is weak: 18 weak cells for a patch of 9 x 10, and 26 for 9 x 20. So the most to hope for is **a birth-free loop within a fixed distance, with weak cells in proportion to its length**.

**Limits.** The patches are small. The ordinary still lifes came from a SAT solver with random starting guesses, 64 x 64 with dead edges, and may not be typical. The search stops when it is within 1 of the cheapest, or runs out of time. Loops that pass close to themselves are found and avoided, but not in a way that is sure to give the cheapest.

**Next:** patches of 10 to 80 cells from large periodic still lifes. Does an ordinary still life always have a birth-free loop within a fixed distance?

## 2. Rows needed along a straight edge (`edge_rows.cpp`)

Any two neighbouring rows of an exactly-4 pattern have columns that follow one of two kinds, up to a shift: 1, 1, 2 or 2, 2, 0 live cells for every 3 rows. So all seven recipes come down to two kinds of edge. For a straight edge of **any length**:

| Edge | Rows that are always enough | One fewer |
|---|---|---|
| 2, 2, 0 | **6** | Not enough. The shortest example found has 53 columns. |
| 1, 1, 2 with S-Y chains of at most 1 skew | **6** | Not enough |
| at most 2 skews | **7** | Not enough |
| at most 3 skews | **8** | Not checked |

So the rule seems to be **the longest chain, plus 5**. If that holds for all chains, an edge *m* columns long needs about *m*/3 + 5 rows.

**Not covered:** chains of 4 or more, and corners. The border may also run on past the ends of the edge. The proofs rest on one program. `check_edges.py` compares the rule with a SAT solver and a separate chain search: 3,094 random edges, with chains of up to 10 skews, had no exceptions.

## 3. Growing only where it's forced (`grow.py`)

Start with a "room" that is just the patch, and try to finish with cells within 3 of the room. If that's impossible, take the windows that prove it, and let the room take in their fourth suppressor. Repeat.

All 374 patches tried were finished, always with a thickness of 3. They include crystals facing their mirror image (`mirror.py`), up to 90 columns wide. The extra rows were at most about 2/3 of the width plus a few. SAT is used here for convenience. A walk along the border could do the same.

Following **every** suppressor is a mistake: the region can grow for ever. Real forcing is much rarer, because other new cells can suppress a birth too. 672 random patches were finished with no growth at all, with borders of at most 5.

## 4. Strands (`strands.py`)

If a cut has to be clean on **both** sides, every dead window must split 4-0 or 2-2. So births become a system of odd and even. The skew crystal is a stack of separate strands, each a chain of skews that is a still life by itself. S-Y crystals aren't: the Y's tie the strands together. A loop only has to be clean on the inside, so good loops are much more common than this suggests.

## Files

| File | What it does |
|---|---|
| `run.sh` | Builds the programs and repeats the main results, in a few minutes |
| `patterns.py` | Makes patterns from the recipes, and S-Y strips |
| `examples/exactly4_patches.rle` | 48 patches, following every suppressor |
| `examples/exactly4_patches_minimal.rle` | The same patches with as little as possible. Yellow cells are forced. |
| `examples/exactly4_algorithm.rle` | Six patches finished by `grow.py` |

*Made by Claude.*
