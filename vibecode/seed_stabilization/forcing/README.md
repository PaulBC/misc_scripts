# What can keep forcing rows for ever?

**Only the S-Y crystals, when whole rows are directly forced.** This is proved, for patterns that repeat sideways with any period. `proof.py` checks the whole proof in about 3 seconds. Other terms are defined in the [parent README](../README.md).

Patterns that **don't** repeat can also force 5 rows at any width, in one other way. See [Patterns that don't repeat](#patterns-that-dont-repeat).

## What forcing means here

Write down two rows of a still life. Sometimes only one row can go underneath.

A row is **directly forced** if no other row could take its place and keep the row just above it stable. A row can also be forced *indirectly*: other choices look fine at first, but every one of them fails a row or more further down.

## S-Y patterns

They are made of two kinds of 3 x 3 block, each in three phases, and repeat every 3 rows:

```
S0 ...   S1 oo.   S2 .oo      Y0 ..o   Y1 oo.   Y2 .o.
   .oo      ...      oo.         .o.      ..o      oo.
   oo.      .oo      ...         oo.      .o.      ..o
```

The S blocks come in the order S0, S1, S2, S0, and so on. Before each S there may be any number of Y's, all carrying that S's number. As a formula: `( Y0* S0 Y1* S1 Y2* S2 )*`. For example, `Y0 S0 S1 Y2 Y2 S2 S0 Y1 S1 S2` is

```
..o...oo..o..o..oo...oo.oo..oo
.o..oo...oo.oo.oo..oo..o...oo.
oo.oo..oo..o..o...oo..o..oo...
```

With no Y's at all it is the plain skew crystal. The Y's make it a much bigger family: a strip that goes on for ever has a free choice before each S, so there are uncountably many, and most never repeat. Every 3 x 3 window of an S-Y pattern has exactly 4 live cells.

## The theorem

Take a pattern that repeats sideways, with any period.

1. **If 5 rows in a row are directly forced, it is an S-Y pattern** with at least one S, or its mirror image.
2. **Every S-Y pattern with at least one S in each repeat directly forces every row, for ever.**

**Five is the best possible number.** The repeating seed `01122013201122123` directly forces 4 rows and is not S-Y:

```
.oo...oo..oo..o.o   given
...oo..oo...oo.oo   given
oo..oo...oo..o...   forced
.oo...oo..oo..oo.   forced
...oo..oo......oo   forced
oo..oo.......o...   forced
```

## Why it is true

**A forced row can't be changed over any finite stretch.** Suppose someone changes a few cells of a row, and the row above it stays stable. Then there were two possible rows, so it wasn't forced. Whether a cell is stable depends only on its own column and the ones beside it. So, reading from left to right, all that has to be remembered about a change is what it did in the last two columns. If it did nothing there, it can stop.

**That makes the problem finite.** Take a strip of the pattern a few rows high. What matters at any point is the last two columns, and which changes are still open in each row. There are only finitely many such situations. A pattern that repeats goes round a loop of them, so checking every loop covers every period at once.

**Then add rows.** Every loop for a strip contains a loop for the strip without its top row, and one for the strip without its bottom row. So taller strips can be built from the survivors:

| Rows in the strip | Situations tried | On loops |
|---|---|---|
| 3 | 512 | 279 |
| 4 | 5,636 | 2,864 |
| 5 | 32,999 | 14,395 |
| 6 | 91,063 | 1,572 |
| 7 | 3,580 | 3,465 |

At 7 rows, 2 given and 5 forced, what is left is the S-Y patterns, their mirror images, and 1,136 single strips that repeat every 3, 4 or 8 columns. In each of those, some row can be replaced as a whole, by a change that never stops. So they aren't forced either.

**The other direction.** In an S-Y pattern, a change can never stop once it has begun, and none can go on past S blocks for ever. As S blocks keep coming, no change is possible. This also holds for S-Y patterns that never repeat, as long as there are endlessly many S blocks both ways.

## Patterns that don't repeat

A stretch in the middle of a seed can be held in place by what is on either side of it. So more is possible than in a pattern that repeats for ever. `wide.cpp` goes through every case for 5 directly forced rows.

**However wide the stretch is, all but at most 35 of its columns belong to one of two things:**

1. an S-Y pattern, or its mirror image
2. a strip that **repeats every 3 columns**. There are 180 of these, counting mirror images separately.

This one is held at both ends. Counting from 0, columns 6 to 38 can't be changed in any of the 5 forced rows, and the middle can be made as long as you like:

```
ooo...oo.....o..o..o..o..o..o..o..o..oo   given
.o..oo...ooo.oo.oo.oo.oo.oo.oo.oo.oo.oo   given
...oo..oo..o..o..o..o..o..o..o..o..o...   forced
ooo...oo..o..o..o..o..o..o..o..o..o..oo   forced
.o..oo...oo.oo.oo.oo.oo.oo.oo.oo.oo.oo.   forced
...oo..oo..o..o..o..o..o..o..o..o..o...   forced
......oo..o..o..o..o..o..o..o..o..o..oo   forced
```

If it repeated for ever, a row could be replaced as a whole, so this doesn't contradict the theorem.

**How wide can a stretch be with neither kind in it?** Suppose no P neighbouring columns of the forced rows are a piece of either kind:

| P | Widest stretch with 5 rows directly forced |
|---|---|
| 4 | 26 columns |
| 6 | 32 columns |
| 9 | 35 columns |
| 12 | 38 columns |

**The 3-column strips get wide, not deep.** `wide_strips.txt` has a real seed for each of the 180. With 8, 16 and 30 repeats in the middle, each needs the same number of rows to finish, at most 5. With other ends some need more, and 7 is the most seen. This is measured, not proved.

### S blocks for ever on one side only

A strip is **semi-infinite** here if its S blocks go on for ever to the left but there is a last one on the right.

- **Every row is forced for ever, up to the end of the last S.** It doesn't matter what comes after that S: dead cells, random ones, or anything else that can be continued. It can't change the crystal, and the crystal doesn't spread into it. `semi_infinite.py` checks this for every such strip.
- **Y blocks after the last S aren't held.** Within 3 rows a second choice opens up, even if the Y blocks go on for ever. In tests, everything a few columns past the last S could then be dead within 9 rows. Another S further right does hold them.

A finite crystal shows the difference between its two ends. The forced part wears away from the left, by about one S block per row, and its right edge stays where it is. `semi_infinite.rle` has the same crystal of 54 S blocks twice, with different random cells to its right. In both, the right edge is straight for over 50 rows.

In a mirror image, left and right change places.

### Depth

**S blocks seem to be what adds depth.** The [December 9 post](https://conwaylife.com/forums/viewtopic.php?p=243129#p243129) already said that each S pays for one forced row and Y blocks add nothing. In 1,260 random pieces of S-Y crystal, up to 174 columns wide, a piece with *s* S blocks never needed more than *s* + 3 rows, however many Y's there were. This is measured too.

"Directly forced" here means forced by everything in the two rows above, including the surroundings. The seed alone may not force those surroundings, which is why a seed in the list can be finished in fewer than 5 rows.

## What it doesn't say

- **Indirect forcing** isn't covered.
- **Partly forced rows** aren't covered. Most hard seeds force only some of the cells in a row.
- **Patterns that never repeat sideways** aren't covered by part 1 of the theorem. They have their own section above.
- **It doesn't prove that every seed can be finished.** Finite seeds can still force cells a long way down. A finite piece of crystal loses about 3 columns for each row it forces, so it always runs out.

What it does suggest is that deep forcing without a crystal has to rely on partly forced rows or indirect forcing. The seeds without a crystal in [`../hard_seeds/`](../hard_seeds/README.md) that need 9 and 10 rows force live cells down to row 6 or 7.

## How sure is it?

- `proof.py` is under 200 lines, uses only the Python standard library, and lists every case. It uses no sampling and no hashing shortcuts.
- `test_proof.py` changes the S-Y rule in two ways, and the proof then fails, as it should.
- It also tries every seed that repeats after at most 9 columns by brute force. The plain crystal and its mirror image keep forcing. Nothing else gets past 3 rows.
- A separate C++ program for the first part found the same numbers of loops for 3 to 6 rows, and the same S-Y growth rate at 7.
- The [wall census](../../wall_census/README.md) found that on cylinders of 4 to 16 columns, the only patterns that can never be finished belong to the crystal family. That includes indirect forcing.

For patterns that don't repeat:

- `check_wide.py` shares no code with `wide.cpp`. It looks for a counterexample with a SAT solver. For P = 4 it finds a stretch of 26 columns and none of 27. For P = 6 it finds 32 and none of 33. It allows 13 columns of surroundings on each side. The other two rows of the table, and the 35, haven't been checked this way.
- The mirror image of each of the 180 strips is also on the list, as it should be. The search treats left and right differently, so this is a real test.
- `wide_examples.py` checks all 180 seeds cell by cell from the definition.

Nobody has reviewed any of this independently yet.

## Related work

The full history is in [Prior work](../PRIOR_WORK.md).

- **The plain crystal** was posted on the ConwayLife forums in 2019 by Extrementhusiast. It showed that no border of constant width is always enough.
- **The S-Y family** was posted in the [still life finitization thread](https://conwaylife.com/forums/viewtopic.php?t=7589) on December 9, 2026. The rule had been checked by computer but not proved.
- **[rbgran/life2d-conjectures](https://github.com/rbgran/life2d-conjectures)** (December 18, 2026, written with Grok) has a formal proof in Lean that every pattern in the same family forces every row for ever. That is part 2 of the theorem here. The family was compared for repeats of up to 21 columns and is the same. The Lean proof was rerun and passes. [`lean/`](lean/README.md) adds a short proof that there are uncountably many of them.

Part 1, that nothing else that repeats can directly force 5 whole rows, is not in the summary of that repository.

## Try it

```
python proof.py
python test_proof.py      about a minute

python semi_infinite.py                               under a second

g++ -O3 -march=native -o wide wide.cpp
./wide graph.txt                                      about a minute
python wide.py graph.txt                              under a minute
python wide_examples.py graph.txt > wide_strips.txt   about 5 minutes
python check_wide.py 27 4                             about 4 minutes
```

The last two need `python-sat`.

The S-Y rule and the question are Paul Callahan's. The rule was posted in December 2026 as something found and checked by computer, not proved.

*Made by Claude.*
