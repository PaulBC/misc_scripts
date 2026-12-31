# Ideas to come back to

Short notes, so that they aren't lost. Nothing here has been tested unless it says so.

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

**A possible way to split the problem.** Around any patch, one of these should be true:

1. There is a closed contour not far away that causes little damage, and it can be patched.
2. Something tight reaches outwards from the patch and crosses every contour.

The hope is that the second only happens with crystals. This is like the usual two cases for paths in a grid, where either a loop goes around or a path gets out. Making it precise needs a definition of "tight" for which exactly one of the two always holds.

**Related work.** If a contour does no damage at all, what is inside is already a still life. Splitting a still life into parts that are stable by themselves is a known question. If it can be done, the pattern is a *pseudo* still life, and if not, a *strict* one ([LifeWiki](https://conwaylife.com/wiki/Pseudo-still-life)). Matthew Cook studied it in "Still life theory" (2000), and it can be decided in [polynomial time](https://en.wikipedia.org/wiki/Still_life_(cellular_automaton)). That work splits patterns between islands, without patching.

*Made by Claude.*
