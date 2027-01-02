# Where things stand

**Read this first**, whether you are a person or an AI assistant picking this up. It says what is known, what was already tried, and what is easy to get wrong. The [README](README.md) describes the folders, the [Glossary](GLOSSARY.md) the terms, and [PRIOR_WORK](PRIOR_WORK.md) who did what. Last updated January 2, 2027.

## The question

Take two neighbouring rows of a still life, live only in a stretch *m* columns wide. **Can they always be finished below in a number of rows proportional to *m*?** That is Paul Callahan's Conjecture 2, from the [thread](https://conwaylife.com/forums/viewtopic.php?t=7589). The larger question is whether any finite patch of a still life also occurs in a finite one.

The belief behind most of this work: **only crystals need more than about 10 rows.**

## Easy to get wrong

1. **Being fine for K rows doesn't mean being fine for ever.** A [406-column seed](hard_seeds/seam_406_impossible.txt) can be continued for exactly 65 rows, and row 66 is impossible, whatever is beside it. Callahan posted it on December 19. Two crystals lean towards each other, and the narrow seam between them runs out of choices. With one column less at either end, row 66 can be filled. Every result here that "looks K rows deep" has this gap.
2. **A seed that isn't contradicted within 6 rows may still be impossible.** That is how "random seeds" are drawn in most folders. At 40 columns or so, deeper contradictions are very rare.
3. **Random seeds are easy.** They say little about the worst case. Searches that aim for bad cases have found far worse ones every time.
4. **"No crystal in the seed" isn't enough.** A crystal can first show up in the rows below. Check every pair of rows.
5. **A wall doesn't guarantee that its two sides can be finished.** Putting it in changes the rows, and a side can become a dead end.
6. **Coverage of random seeds is a solved problem.** The automata in `finish_dfa/` and `approx_dfa/` settle 99.9999% of them at 40 columns. A new method is only interesting if it does something for the hard ones, or proves something.
7. **Look before calling something new or untried.** Search this file, the thread, [`wall_census/`](../wall_census/README.md) and PRIOR_WORK. The same ideas have come back several times.
8. **Check that a "record" can occur in a still life.** Test the row above the seed, and both sides of a home. An 11-row record from an overnight run turned out to be impossible.
9. **A home is a wall with its cells written down.** Pictures of finished seeds only show that walls exist. What homes add is the claim that you can go on from every one of them.

## What is known

| | Status | Where |
|---|---|---|
| S-Y crystals force every row for ever | Proved, by rbgran in Lean | `forcing/` |
| Nothing else that repeats sideways directly forces 5 rows | Proved by computer | `forcing/` |
| Every seed of up to 25 columns can be finished, in at most 9 rows, unless it is contradicted within 6 | Proved by computer | `width_limits/` |
| Every piece of up to 19 columns between walls that can go on for ever can be finished in 9 more rows | Proved by computer | `width_limits/`, `wall_census/` |
| Up to 16 columns, only the crystal family can't be finished on a cylinder, apart from a comb at 3 columns | Proved by computer | `wall_census/` |
| 4 columns past the end of a seed are enough, for the first 10 rows | Proved by computer, any length | [`edges/`](edges/FRINGE.md) |
| 4 columns are enough at every depth | Open | `edges/` |
| Every seam of up to 8 columns between two plain skew crystals that can go on for ever can be ended, at any row once it has settled | Proved by computer. The seam only, not the seed above it. | [`seams/`](seams/README.md) |
| A seam between two plain skew crystals never gets wider, except perhaps in its last row | Proved by computer, any width | [`seams/`](seams/README.md) |
| A seam that fails does so by row 66 | Settled for middles of up to 11 columns. Beyond that, only known deep seams were followed upward. | [`seams/`](seams/README.md) |
| Some exactly-4 patches without a crystal have no birth-free cut at any distance | Proved, by an example with 5 live cells | [`cuts/`](cuts/README.md) |
| Ordinary still lifes have a birth-free cut not far from any patch | Seen in 780 patches, within 10 cells. It grows slowly with the patch. | [`cuts/`](cuts/README.md) |
| A crystal piece with *s* S blocks is finished by row *s* + 3 | Seen in 1,260 samples | `forcing/` |
| Seeds without a long crystal that need 8, 9 and 10 rows | Examples | `hard_seeds/` |
| Every straight edge of an exactly-4 pattern whose S-Y chains have at most 1, 2 or 3 skews can be finished in 6, 7 or 8 rows | Proved by computer, any length, corners not covered | [`cuts/`](cuts/README.md) |
| Walls can be at most 7 columns apart, with 12 rows, in random hard seeds of 40 columns with no long crystal | Seen in 784 samples. A seed built on purpose needs 21. | [`trips/`](trips/README.md) |
| Random hard seeds without a long crystal never need more than 4 columns in a row deeper than 4 rows, if 12 rows are allowed | Seen in 260 samples, usually 2 columns | [`solver/`](solver/README.md) |
| There is a limit on depth for seeds without a crystal | Open | |

## What was tried, and why it stopped

| Idea | What happened |
|---|---|
| Follow every set of fillings (subset construction) | Exact up to 4 rows, 21 million states. Explodes after that. Making only the states that are needed works well: see [`solver/`](solver/README.md). |
| 3 rows, then a tail that repeats every 6 | Callahan's conjecture of December 14. The strong form is **false**: he posted counterexamples on December 22, crystals with a seam. |
| Limit the average depth, how fast it changes, or how wide a deep spot may be | Fewer slices, but more states, and fewer seeds settled. With fewer ways to go on, the past matters for longer. |
| Delete slices that another slice can always replace, to shrink the exact 6-row machine | Only 146 of 33,181 can go. But about 2,500, chosen by need, are enough for nearly every random seed. This helps the program that builds a DFA, not the DFA: the smallest exact one depends only on which seeds can be finished. |
| A lazy DFA with a limited number of states, throwing out the least recently used or the least often used | On random seeds, least often is a little better. On seeds that are related to each other, least recently is much better. Keeping the most used states and then repairing mistakes gave the best [complete automaton](approx_dfa/README.md). |
| Next row with the fewest live cells | Makes gaps, and usually works. No proof. |
| Walls close together | Can't be done inside a crystal. For everything else it looks true, but every attempt at a proof grew too big. |
| A fixed list of homes | The list kept growing. Replaced by using all of them, in `trips/`. |
| Listing the bad windows | New ones turn up at every width. |
| Follow every suppressor in an exactly-4 pattern | Makes a slanted box around a crystal, but can grow for ever in other patterns. Most of that growth isn't forced. But if it grows for ever, there is no cut without births. |
| Always having a next home to go to | Proved for some seeds, in `home_rule/`. Covers far fewer than the automata. |

## Ideas still open

- **Cut along a contour** instead of a row. Callahan thinks this is the most promising way to a real proof (January 1). The skew crystal can be cut for free along a slanted line. See [IDEAS](IDEAS.md).
- **Walking around a patch** to find a good cut in the still life it came from. New on December 30, and the most promising so far. See [`cuts/`](cuts/README.md).
- **Build a still life that no contour can cut.** Is there one in which every loop around some patch has bad spots too close together to repair? Avoiding births alone can fail, and so can avoiding orphans alone. Combine the two examples in `cuts/`, so that a loop has to meet both. If that always fails, the reason may be the start of a proof.
- **A precise definition of a good contour.** It needs a list of bad spots that can be repaired, and how far apart they must be. Repeating strips of repairs have to be allowed, since the upright ends of crystals need them.
- **The edge lemma at every depth.**
- **Seams.** What can live in the strip between two crystals, and for how long? The seam in the 406-column seed isn't periodic. Callahan's point: a seam that could be repeated for ever, but not ended, would be a **counterexample to finitization**. There is none up to 8 columns wide between plain skew crystals: see [`seams/`](seams/README.md). Wider seams and crystals with Y's are open.
- **Hunting** for deep seeds without crystals, in `hunt/`, and for stuck homes, in `trips/`.
- **A DFA for 7 rows, learned the way the 6-row one was.** It would learn from fair samples of seeds that need more than 6 rows, which `approx_dfa/generate_hard.cpp` draws. Then seeds that need 8 or more could be drawn directly. The hunt still throws away about 25,000 draws for each find. A small trial on January 1 went badly with few slices: with the 6,731 most useful ones, 1 random seed in 30,000 can't be finished at all, which is worse than the 6-row automaton. With all of them, each seed took about 180 times as long as for 6 rows. Removing mistakes from the 6-row one helped more.
- **What explains the seeds that need more than 6 rows?** Each one contains a shortest piece that can't be finished, whatever is beside it. The list is complete up to 20 columns: 410 pieces, in [`shortest_pieces_6.txt`](hard_seeds/shortest_pieces_6.txt). How many hard seeds of 40 columns do those explain, and are the rest a few families or an endless list? Crystal-free seeds may come in families too: the 27-column one and a 28-column one found twice later that day, `0202321022010203112110001123`, are alike in most columns and have the same deep part. They do: see [`families/`](families/README.md), where the biggest family is worked out. Next: the other shapes, and a rule for the ends.

### Noted on January 1, 2027, not being pursued: exact answers up to a fixed length

Callahan asked whether the states for 6 rows explode only after a certain length. They do. These are the sets of slices that come up in the first columns of a seed, before equivalent ones are merged:

| Columns | 3 rows | 4 rows | 5 rows | 6 rows |
|---|---|---|---|---|
| 5 | 712 | 764 | 785 | 797 |
| 10 | 48,305 | 70,134 | 77,727 | 83,243 |
| 13 | 171,944 | 483,421 | 425,572 | 436,648 |
| 17 | 333,044 | 3,901,671 | 2,666,135 | |
| 20 | 380,148 | 11,499,244 | | |
| Any | 399,306 | over 21 million | | |

Up to 13 columns, 6 rows needs no more states than 4. And a seed can be read **from both ends at once**. Mirror images behave alike, so one table does for both halves, and at the end the two sets are checked for a slice they can share. So every seed of up to 40 columns could be settled exactly with the states for 20 columns. For 6 rows that may be about 10 million. This is a guess from the growth up to 13 columns, and nothing has been built.

**What it could be good for.** It says exactly which seeds of up to 40 columns are bad: those whose two halves share no slice. That might allow proofs about all of them, such as "every crystal-free seed of up to 40 columns can be finished in 8 rows". Complete results stop at 25 columns now. The difficulty is the number of pairs of states, about 10^14, unless the easy ones can be skipped.

**Going past 20 columns a side.** Merging equivalent states won't help much: it saved 5% for 2 rows and 17% for 3, and each further column costs a factor of about 1.6. Two things might help more: merging states that no right half *of up to 20 columns* can tell apart, and leaving out seeds that are contradicted.

**Forgetting.** If a seed forgot everything more than 20 columns back, the counts would stop growing at 20. For 2 rows they do, and for 3 rows they are at 95%. For 6 rows they are still growing by 63% per column at 13. Crystals aren't the only ones with a long memory: some plain stripes never reset either (see [`resets/`](resets/README.md)). With the complete 3-row automaton, resets could be counted exactly for each length, and the windows that don't reset could be looked at.

It wasn't pursued because `solver/` already settles single seeds exactly, and this says nothing about long seeds. There are about 10^16 seeds of 40 columns that need more than 6 rows (1 in 4 million), so they can be sampled but not listed.

## Seams between two crystals

From a search around December 19 of every seam 1 to 13 columns wide between two plain skew crystals that lean towards each other. It was only in private notes until now.

| Seam width | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 to 11 | 12 to 13 |
|---|---|---|---|---|---|---|---|---|---|
| First row that is impossible, at worst | 6 | 8 | 13 | 21 | 31 | 41 | 53 | 65 | 66 |

**Worked out again on January 2, 2027,** with every seed counted at its true width: the worst is 65 at 8 columns, then 64, 59 and 54 at 9, 10 and 11. The deep ones are nearly all the same four seams. See [`seams/`](seams/README.md). The table above counts narrow seams again inside wider ones.

Callahan's explanation for why it levels off: a wide seam has choices left, so it no longer has to break. Some seams can go on for ever by choice. One of 4 columns repeats every 27 rows. Up to 8 columns, all of them can be ended: see [`seams/`](seams/README.md). Not covered by the December search: seams of 14 or more columns, and crystals with Y's.

## The thread, post by post

[Still life finitization conjecture](https://conwaylife.com/forums/viewtopic.php?t=7589), by Paul Callahan unless it says otherwise. The first 28 posts were read on December 30, 2026, and the two of December 31 on January 1, 2027. There were 30 posts then. Several posts were added to after their date.

| Date | What it says |
|---|---|
| [Dec 3](https://conwaylife.com/forums/viewtopic.php?p=242399#p242399) | The conjecture, with Ilkka Törmä's idea of a proof by automata. Seeds that force a contradiction, and why they have to be avoided. |
| [Dec 5](https://conwaylife.com/forums/viewtopic.php?p=242670#p242670) | A tool that stabilizes a boundary or proves that it is impossible. |
| [Dec 6](https://conwaylife.com/forums/viewtopic.php?p=242862#p242862) | A 653-state automaton for "no immediate contradiction". Windows that need 5 and 6 rows. A parity effect that reaches arbitrarily far sideways. |
| [Dec 7](https://conwaylife.com/forums/viewtopic.php?p=242933#p242933) | Törmä: if "can go on N rows" and "N + 1 rows" ever allow the same strips, that settles going on for ever. Callahan: a census of random windows. The shapes behind windows that need 6 rows, mainly the **T**, and periods that decay or repeat. |
| [Dec 9](https://conwaylife.com/forums/viewtopic.php?p=243129#p243129) | The S-Y crystals. Each S pays for one forced row, and Y's add nothing. A finite piece wears away from one end only. Later that day: crystals whose two outer edges hold to the bottom. |
| [Dec 11](https://conwaylife.com/forums/viewtopic.php?p=243378#p243378) | Y's only force downwards. A pattern with 4 live cells in every 3 x 3 window that repeats in neither direction. |
| [Dec 12](https://conwaylife.com/forums/viewtopic.php?p=243471#p243471) | A full description of the patterns with 4 live cells in every 3 x 3 window: 7 types. |
| [Dec 14](https://conwaylife.com/forums/viewtopic.php?p=243699#p243699) | Conjecture: *k* rows, then a tail of period *p*. No counterexample then for *k* = 3, *p* = 6. |
| [Dec 16](https://conwaylife.com/forums/viewtopic.php?p=243854#p243854) | Conjectures 1 and 2. A long plan for building row by row: safe classes, potentials, defects, walls. |
| [Dec 17](https://conwaylife.com/forums/viewtopic.php?p=243934#p243934) | Pieces between walls. Up to 16 columns, at most 8 rows below the seed. |
| [Dec 18](https://conwaylife.com/forums/viewtopic.php?p=244091#p244091) | Cylinders. Everything breaks up in a few rows except the crystal family. |
| [Dec 19](https://conwaylife.com/forums/viewtopic.php?p=244210#p244210) | How little the edges matter to the number of possible pieces. Then [**the 406-column seed that lasts 65 rows**](https://conwaylife.com/forums/viewtopic.php?p=244257#p244257), with the last step checked by hand. Of the 30-column windows that last 5 rows, only 12 (24 with mirror images) fail to last 6, and all are related to the crystal. |
| [Dec 21](https://conwaylife.com/forums/viewtopic.php?p=244264#p244264) | A 48-column seed that needs 9 rows, with a skew tetromino turned on its side. |
| [Dec 22](https://conwaylife.com/forums/viewtopic.php?p=244531#p244531) | The impossible seam, shortened until it can be finished: 140 and [404 columns](hard_seeds/seam_404_columns.rle). These need many rows and no tail of period 6. |
| [Dec 23](https://conwaylife.com/forums/viewtopic.php?p=244531#p244531) | A 35-column seed without an obvious crystal that needs 9 rows. |
| [Dec 25](https://conwaylife.com/forums/viewtopic.php?p=244709#p244709) | Not the Coolout Conjecture, which Schroeppel disproved in 2001. Seeds that need 7 rows: all of the shortest ones up to 20 columns, one that forces almost nothing, and one where either side can be shallow but not both. |
| [Dec 26](https://conwaylife.com/forums/viewtopic.php?p=244709#p244709) | Added to the post of Dec 25: 179 seeds that need 7 rows and have no crystal, in the seed or in the rows it forces. |
| [Dec 27](https://conwaylife.com/forums/viewtopic.php?p=245050#p245050) | "Where things stand": how hard seeds are found with automata, what is settled by computer, and why the rest is hard. Crystal-free seeds that need 8, 9 and 10 rows. A search for patterns that force a copy of themselves one or two rows down found only the skew crystal, among the small shifts that could be finished. Part of it was by sampling, and its code isn't in this repository. Added later: a link to `hunt/`, and Callahan's [talk from 2000](https://www.csun.edu/~kme52026/callahan.html), which already states the open problem. He asks for comments, particularly from Törmä. |
| [Dec 31](https://conwaylife.com/forums/viewtopic.php?p=245514#p245514) | Törmä replies. The 65-row seed shows that his first idea, with automata, won't work as it stands. He proposes a plan in six steps: see below. Callahan agrees, later that day: first try to prove it with skew crystals ruled out, then work out what to do with them. |

### Törmä's plan, next to what we have

| His step | What we have |
|---|---|
| 1 to 3. Show that everything except long crystals can be finished, by checking that one automaton's language is contained in another's | The hard part. A crystal-free seed is known that needs 10 rows, and the exact automata already explode after 4. |
| 4. The slanted border of a crystal | The free slanted cut, for the plain skew crystal. See [IDEAS](IDEAS.md). |
| 5. Its vertical border | Nothing that covers it directly |
| 6. Every fault line between two crystals that face each other | The table of seams above, 1 to 13 columns wide, and [`seams/`](seams/README.md): endless ones of up to 8 columns can be ended. All without Y's. |

He speaks only of the skew crystal, so the plan would have to be extended to the whole S-Y family. Limiting crystal runs in the seed isn't enough either, because a crystal can first show up in the rows below.

He also suggests strips that run horizontally but follow the border of a crystal when they meet one. That is close to cutting along a contour.

Related: [rbgran's conjectures and Lean proof](https://conwaylife.com/forums/viewtopic.php?t=7622), and Callahan's [2019 posts](https://conwaylife.com/forums/viewtopic.php?p=86665#p86665) on the skew crystal.

*Written by Claude, from the thread and this repository. Corrections welcome.*
