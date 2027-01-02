# Cutting a finite piece out of an infinite still life

Instead of finishing below a row, **take a patch and look for a good place to cut around it**, using the infinite still life it came from. Work of December 30, 2026. The leading ideas are Paul Callahan's: suppressors as the thing to follow, ordering them to find a grain, using the infinite pattern as a "cheat sheet", and walking around the patch to find a cut.

Most of it is about **exactly-4** patterns, where every 3 x 3 window has 4 live cells. They are the tightest case, and crystals are among them. The recipes are from [Callahan's post of December 12](https://conwaylife.com/forums/viewtopic.php?p=243471#p243471).

## What happens at a cut

In an exactly-4 pattern, a dead cell has 4 live neighbours and a live cell has 3.

| Window | May lose | Must not lose |
|---|---|---|
| Dead centre | 0, 2, 3 or 4 | **1**, which causes a birth |
| Live centre | 0 or 1 | 2 or 3, which leaves it **weak** |

A weak cell is also called an **orphan**. We used to think that births are what makes a cut bad. In dense still lifes they turned out to cost about the same to repair as weak cells: see section 5.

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

But every dash and every stripe end is weak: 18 weak cells for a patch of 9 x 10, and 26 for 9 x 20. We hoped for a birth-free loop within a fixed distance, with weak cells in proportion to its length. **That is false**, even for patterns without a crystal: see section 5.

**Limits.** The patches are small. The ordinary still lifes came from a SAT solver with random starting guesses, 64 x 64 with dead edges, and may not be typical. The search stops when it is within 1 of the cheapest, or runs out of time. Loops that pass close to themselves are found and avoided, but not in a way that is sure to give the cheapest.

Patches of 10 to 80 cells from large periodic still lifes are in section 5.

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

## 5. Births can't always be avoided (`birth_free.py`, `ordinary.py`, `both_kinds.py`)

*Added January 2, 2027.*

**An exact test for exactly-4 patterns.** If 3 of a dead cell's 4 live neighbours are kept, the 4th must be kept too, or there is a birth. So start from the patch and add what that forces. This is nearly the same as following every suppressor, as in section 3. What is new is the conclusion: if it stops, there is a cut with no births, and if it never stops, there is none, **at any distance**.

Here 5 live cells in a box of 2 columns and 4 rows (`#`) force cells for ever (`O`). The pattern repeats every 3 columns, and it isn't a crystal:

```
..o..O..O..O..O..O..O..O
oo.##.OO.OO.OO.OO.OO.OO.
.o..#..O..O..O..O..O..O.
o..#..O..O..O..O..O..O..
o.o#.OO.OO.OO.OO.OO.OO.O
..o..O..O..O..O..O..O..O
```

**But a few births seem to be enough.** These are the fewest births for 216 random exactly-4 patches, keeping only cells within 16 of the patch. All were then finished.

| Patch | Patches | Can't avoid a birth | Most births | Widest border |
|---|---|---|---|---|
| 10 x 10 | 72 | 4 | 2 | 3 |
| 20 x 20 | 72 | 25 | 4 | 4 |
| 40 x 40 | 72 | 38 | 6 | 4 |

None of the 48 skew and S-Y crystal patches needed a birth. So crystals are the hard case for rows, but not for contours.

**Ordinary still lifes** always had a cut with no births. These are 780 patches from six still lifes that repeat every 128 cells:

| Patch | Patches | Usual distance | Farthest |
|---|---|---|---|
| 10 x 10 | 360 | 2 to 4 | 9 |
| 20 x 20 | 240 | 3 to 5 | 9 |
| 40 x 40 | 120 | 4 to 6 | 10 |
| 80 x 80 | 60 | 5 to 7 | 9 |

The distance grows slowly with the size of the patch, so there may be no fixed limit. In an earlier run with other still lifes the farthest was 8. Of 96 patches that were finished, all needed a border of 3 or less. The cut chooses which cells to keep, so it may have holes, which a single loop can't.

**Two kinds of contour.** The walk in section 1 can avoid births and leave weak cells, or the other way round. Around 50 x 50 windows in five dense still lifes (45% live):

| | Only weak cells | Only births |
|---|---|---|
| Bad spots on the contour | 15 to 21 | 15 to 19 |
| New cells to repair them, on average | 3.6 each | 4.1 each |
| Border | at most 3 | at most 3 |

Nothing inside the contour had to change. `both_kinds.py` makes new still lifes of this kind, and three of them gave similar numbers. The examples are `dense_*_orphans.rle`, `dense_*_births.rle` and the picture `two_kinds.png`.

**Each kind alone can fail.** Avoiding births fails in the example above. Avoiding weak cells fails on an endless straight line of live cells with dead rows beside it: each cell has exactly 2 neighbours, so wherever the line is cut, one is left with 1. So a good contour has to allow both.

**Open:** is there a still life in which every loop around some patch has bad spots too close together to repair? The next step is to try to build one, by combining these two examples.

**Limits.** All the still lifes came from a SAT solver and may not be typical. The five dense ones are only five.

## Files

| File | What it does |
|---|---|
| `run.sh` | Builds the programs and repeats the main results, in a few minutes |
| `birth_free.py`, `ordinary.py`, `both_kinds.py` | Section 5. They take about 5, 5 and 15 minutes on 2 cores and aren't part of `run.sh`. |
| `patterns.py` | Makes patterns from the recipes, and S-Y strips |
| `examples/exactly4_patches.rle` | 48 patches, following every suppressor |
| `examples/exactly4_patches_minimal.rle` | The same patches with as little as possible. Yellow cells are forced. |
| `examples/exactly4_algorithm.rle` | Six patches finished by `grow.py` |

*Made by Claude.*
