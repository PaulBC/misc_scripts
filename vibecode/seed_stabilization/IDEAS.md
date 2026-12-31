# Ideas to come back to

Short notes, so that they aren't lost. Nothing here has been tested unless it says so. The tests were small ones, and their programs aren't included.

## Births held back by one cell

*From a discussion on December 30, 2026. The observation is Paul Callahan's.*

The awkward cases all seem to be about suppressing a birth, and that is what forces a cell to be live.

Only two things can force a new live cell:

- **A birth to suppress.** A dead cell with exactly three live neighbours needs a fourth.
- **A live cell to support.** It has fewer than two live neighbours.

Overcrowding only ever forces cells to be dead. Suppressing a birth tends to make more trouble than it settles, because the new cell needs support of its own and adds one to the count of every cell around it.

**Skew crystals are the extreme case.** Every 3 x 3 window has exactly 4 live cells ([Callahan, 2019](https://conwaylife.com/forums/viewtopic.php?p=86686#p86686)). So every dead cell has 4 live neighbours and would be born if it lost one, and every live cell has 3 and would die if it gained one. Nothing has any slack.

**At the edge of a seed** the same thing shows up in small. In the cases looked at in [`edges/`](edges/README.md), a T or a similar corner leaves a dead cell with three live neighbours, and a snake is needed to plug it.

## A better contour than a horizontal cut

*Also Paul Callahan's.* The real question is how to carve a finite still life out of an infinite one, patching a little around the boundary. Cutting along a row is only one way. **Cutting along a well-chosen contour may be easier.**

Take a contour, keep everything inside it, and kill everything outside. Near the contour, two things can go wrong:

- **A birth.** A dead cell has exactly three live neighbours inside. It had others outside that were holding the birth back.
- **A death.** A live cell inside is left with fewer than two live neighbours.

Dead cells with exactly 4 live neighbours are the most fragile, since losing any one of them causes a birth. So a good contour would avoid separating such a cell's neighbours three to one. Dead cells with 5 or more matter too, if the cut takes away enough of them to leave three.

**Cut through live-centred neighbourhoods.** *Paul Callahan's hypothesis, tested on the skew crystal.* There, every 3 x 3 window has 4 live cells. If the middle one is live, it can lose a neighbour and survive. If the middle one is dead, losing exactly one neighbour is a birth. So the cut should take single neighbours only from live cells.

It works. **The skew crystal can be cut with no patching at all**, by keeping everything on one side of a line that goes 3 columns across for each row down. The mirror image leans the other way. Here `x` is a removed cell:

```
...OO..OO...OO..OO...OO..OO
.xx...OO..OO...OO..OO...OO.
xx..xx...OO..OO...OO..OO...
...xx..xx...OO..OO...OO..OO
.xx...xx..xx...OO..OO...OO.
xx..xx...xx..xx...OO..OO...
```

Along such a cut, every live cell that is kept loses 0 or 1 neighbours, and no dead cell loses exactly 1. Straight cuts in the other directions tried, including horizontal and vertical, always did some damage.

**This matches the forcing.** An S block is 3 columns wide, and a finite crystal wears away by about one S block per row. The free cut is that slanted edge. It also shows why a horizontal cut is the wrong one for a crystal: patching a crystal with a box around it took a border of 3 for a patch 41 rows by 5 columns, but 13 for one 5 rows by 41 columns.

A finite piece can also be cut out without patching. This still life of 10 cells is part of the crystal:

```
.OO.....
.O..OO..
...OO..O
......OO
```

**A possible way to split the problem.** Around any patch, one of these should be true:

1. There is a closed contour not far away that causes little damage, and it can be patched.
2. Something tight reaches outwards from the patch and crosses every contour.

The hope is that the second only happens with crystals. This is like the usual two cases for paths in a grid, where either a loop goes around or a path gets out. Making it precise needs a definition of "tight" for which exactly one of the two always holds.

**Related work.** If a contour does no damage at all, what is inside is already a still life. Splitting a still life into parts that are stable by themselves is a known question. If it can be done, the pattern is a *pseudo* still life, and if not, a *strict* one ([LifeWiki](https://conwaylife.com/wiki/Pseudo-still-life)). Matthew Cook studied it in "Still life theory" (2000), and it can be decided in [polynomial time](https://en.wikipedia.org/wiki/Still_life_(cellular_automaton)). It doesn't help here, as Callahan points out. It sorts whole islands of touching live cells, and most of our patterns are a single island that has to be cut through. The exception is the skew crystal, where the islands are single tetrominoes and the free cut runs between them.

## A wall is really a trench

*Paul Callahan's remark.* "Wall" is a misnomer, because a wall is empty. It is more of a trench: two columns with nothing in them from some row down, with the pattern carrying on across the top. The word stays as it is in these notes, but the picture to have in mind is a trench.

## Wider trenches

The [edge lemma](edges/FRINGE.md) doesn't directly say that a wall works. It is about an edge with nothing above the blank side. Under a wall, rows 1 to *k* carry on across the top, and there is another live side facing.

It can still be used one level down. If rows *k* + 1 and *k* + 2 both have a gap of dead cells, those two rows act as a new seed, and nothing above them matters. Each side of the gap needs at most 4 columns, and 2 dead ones between them keep them apart. So **a gap of 10 columns, dead in two rows in a row, separates the two sides**, for the 10 rows below row *k* + 2.

A wall is only 2 columns wide and leaves no room for that. Something in between may be enough most of the time: 89% of the repeating seeds in [`edges/`](edges/README.md) needed no extra columns at all. How often gaps of each width can be found hasn't been measured.

*Made by Claude.*
