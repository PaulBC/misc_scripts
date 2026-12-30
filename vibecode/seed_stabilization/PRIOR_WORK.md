# Prior work

What was known before this folder, and how each claim here relates to it. Written by Claude (Anthropic's AI model) from a search on December 29, 2026.

**"Not found" below means only that this search didn't find it.** It doesn't mean new. The end of this page says where the search looked and where it didn't. Corrections are welcome.

## The question

**Does every finite patch of a still life also occur in a finite still life?** This is open. It is called the still life finitization problem.

| When | What |
|---|---|
| before 1992 | Rich Schroeppel's **Coolout Conjecture**: if every cell of a partial pattern can be made stable on its own, the whole pattern can. It was [disproved in 2001](https://conwaylife.com/wiki/Coolout_Conjecture). |
| 1997 | **Dean Hickerson** conjectures that a border of constant width is enough. The date is from LifeWiki, and the original statement wasn't found. |
| November 2000 | **Paul Callahan**, in [a talk](http://www.csun.edu/~kme52026/callahan.html): completing a partly specified still life is NP-hard. He conjectures that a patch that can be completed at all has a completion of polynomial size, which would make the problem NP-complete. |
| January 2018 | [Callahan's post](https://conwaylife.com/forums/viewtopic.php?p=54665#p54665) states the finitization problem. He says he thinks it already has that name, so the name is older. |
| December 2019 | [Extrementhusiast](https://conwaylife.com/forums/viewtopic.php?p=86644#p86644) (Martin Grant) finds the skew crystal, so **no border of constant width is always enough**. |
| January 2022 | [Callahan](https://conwaylife.com/forums/viewtopic.php?p=139810#p139810): the completed pattern might always be within a constant factor of the patch in diameter. |
| 2025 | Ville Salo and Ilkka Törmä [list the problem as open](https://www.sciencedirect.com/science/article/pii/S0304397525001756), in the form "does the subshift of fixed points have dense finite-support configurations?" |
| November 2026 | [Törmä](https://conwaylife.com/forums/viewtopic.php?p=241797#p241797) suggests a proof by finite automata: show that everything except runs of the crystal can be continued to dead cells within N rows. |
| December 2026 | [rbgran/life2d-conjectures](https://github.com/rbgran/life2d-conjectures) (written with Grok) shows that this can't work with one crystal, because there is a whole family of them. |

## Crystals

- **That the skew crystal forces every row** was [worked out by hand by Callahan](https://conwaylife.com/forums/viewtopic.php?p=86665#p86665) on the day it was posted in 2019. The next day he [pointed out](https://conwaylife.com/forums/viewtopic.php?p=86686#p86686) that every 3 x 3 window in it has exactly 4 live cells. Both facts are used throughout this folder.
- **A finite piece of it can be finished**: [erictom333](https://conwaylife.com/forums/viewtopic.php?p=139821#p139821) posted an example in 2022.
- **The S-Y family** was [posted in the finitization thread](https://conwaylife.com/forums/viewtopic.php?p=243129#p243129) on December 9, 2026. The post also says that each S pays for one forced row, that Y blocks add nothing, and that a finite piece wears away from one end only. That every member forces every row for ever was then proved in Lean by rbgran, dated December 18, 2026. The proof was rerun for this page and passes.

## Methods

- **Reading a still life column by column**, as paths in a graph of overlapping slices, is old. Harold McIntosh did it with de Bruijn diagrams in [Life's Still Lifes](https://delta.cs.cinvestav.mx/~mcintosh/comun/abstracts/abstractstill.html). Work on the densest still life in a square uses similar column-by-column elimination, for example [Larrosa and others, 2005](https://jair.org/index.php/jair/article/download/10408/24944).
- **"Rows that determine the next row"** is studied in symbolic dynamics as a deterministic direction of a subshift, for example in [Subshifts with sparse traces](https://arxiv.org/pdf/1605.09623). No statement about still lifes was found there.
- **"Self-forcing"** has another meaning on the forums: a pattern that must have been there in the generation before. That is about time, and has nothing to do with rows here.

## Claims in this folder

| Claim | Where | Status |
|---|---|---|
| Every S-Y pattern with S blocks for ever in both directions forces every row | `forcing/` | **Known.** Proved in Lean by rbgran, 2026 |
| Among repeats of up to 12 columns, the only ones that can't be finished are 4 crystals | `traps/` | **Known.** Also in rbgran's survey. The method here is different, and also covers 13 and 14 columns and what the ends can do |
| There are uncountably many S-Y patterns that force every row | `forcing/lean/` | **Known**, but not stated as a theorem in rbgran's file. Proved here on top of it |
| S blocks for ever on one side force every row up to the last S | `forcing/` | Not found, but close to what the December 9 post says about finite pieces |
| Nothing else that repeats can directly force 5 whole rows | `forcing/` | Not found |
| What a wide stretch with 5 forced rows can look like when nothing repeats | `forcing/` | Not found |
| Every seed of up to 25 columns can be finished in 9 rows | `width_limits/` | Not found |
| Lists of windows that guarantee 6 rows are enough | `six_rows/` | Not found |
| Exact automata for 1 to 4 rows, and approximate ones for 6 and 7 | `finish_dfa/`, `approx_dfa/` | Not found |
| Crystal-free seeds that need 8, 9 and 10 rows | `hard_seeds/`, `hunt/` | Not found |
| Homes and resets | `homes/`, `resets/` | Not found |

## Where the search looked

- **ConwayLife forums:** all 584 posts of [Unproven conjectures](https://conwaylife.com/forums/viewtopic.php?t=3180) were scanned by keyword and the relevant ones read. The rest of the forum was only searched by keyword.
- **LifeWiki:** the pages on open problems, the Coolout Conjecture and the news archive.
- **Web searches** for papers on still lifes, finite completions and deterministic directions. Of the papers named here, only abstracts or search extracts were read, not the full text.

**Not searched:** Discord, the old LifeList mailing list, McIntosh's papers in full, papers behind paywalls, and anything not in English. Hickerson's own statement from 1997 would be especially good to find.
