# What can keep forcing rows for ever?

**Only the S-Y crystals, when whole rows are directly forced.** This is proved, for patterns that repeat sideways with any period. `proof.py` checks the whole proof in about 3 seconds. Other terms are defined in the [parent README](../README.md).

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

## What it doesn't say

- **Indirect forcing** isn't covered.
- **Partly forced rows** aren't covered. Most hard seeds force only some of the cells in a row.
- **Patterns that never repeat sideways** are covered only by part 2. Something that isn't S-Y throughout but forces 5 rows hasn't been ruled out there.
- **It doesn't prove that every seed can be finished.** Finite seeds can still force cells a long way down. A finite piece of crystal loses about 3 columns for each row it forces, so it always runs out.

What it does suggest is that deep forcing without a crystal has to rely on partly forced rows or indirect forcing. The seeds without a crystal in [`../hard_seeds/`](../hard_seeds/README.md) that need 9 and 10 rows force live cells down to row 6 or 7.

## How sure is it?

- `proof.py` is under 200 lines, uses only the Python standard library, and lists every case. It uses no sampling and no hashing shortcuts.
- `test_proof.py` changes the S-Y rule in two ways, and the proof then fails, as it should.
- It also tries every seed that repeats after at most 9 columns by brute force. The plain crystal and its mirror image keep forcing. Nothing else gets past 3 rows.
- A separate C++ program for the first part found the same numbers of loops for 3 to 6 rows, and the same S-Y growth rate at 7.
- The [wall census](../../wall_census/README.md) found that on cylinders of 4 to 16 columns, the only patterns that can never be finished belong to the crystal family. That includes indirect forcing.

Nobody has reviewed it independently yet.

## Try it

```
python proof.py
python test_proof.py      about a minute
```

The S-Y rule and the question are Paul Callahan's. The rule was posted in December 2026 as something found and checked by computer, not proved.

*Made by Claude.*
