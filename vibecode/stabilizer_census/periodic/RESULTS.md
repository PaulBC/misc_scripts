# Periodic tails: what the experiments show

This collects the results behind `tail_survey.py` and states the conjecture they support. The scripts
and options are described in [README.md](README.md).

## The claim

Take an infinite still life and cut it between two rows. Everything below the cut can be replaced by
rows that repeat with period 6 after a few transient rows, without changing anything above the cut:

> Along any two-row strip of an infinite still life, the rows below can be filled so that, after a
> bounded number of transient rows, they repeat with period 6.

On everything tested, 3 transient rows were enough.

Why this form matters:

- **One strip at a time.** Rows above and below a two-row strip do not interact, so the question is only
  about the strip. If every finite piece of a strip has such a tail with the same number of transient rows,
  so does the whole infinite strip (a compactness argument).
- **The half-plane becomes one-dimensional.** Below the transient rows the still life repeats every 6 rows,
  so it is a still life on a cylinder of circumference 6, read sideways. Its columns come from a finite set,
  and extending it left and right is a question about a finite automaton.
- **Decidability.** Whether a finite patch extends to a still life of the whole plane can always be refuted
  by a finite contradiction. If the claim holds, with the period and transient allowed to depend on the
  still life, there is also a finite certificate that it does extend: the tails above and below the patch and
  a repeating path sideways. Searching both ways then always ends.

Only the version where the bound may depend on the still life is needed. A single bound for all strips
probably fails (see below).

## Random strips

Strips drawn uniformly from `wd2.txt` (strips that extend 2 rows above and below), period 6, 3 transient
rows:

| run | strips | columns | genuine failures | junk |
|---|---|---|---|---|
| first test, widths 30, 60, 100 | 6,000 | about 380,000 | 0 | 0 |
| 15 minutes | 127,800 | 8,094,000 | 0 | 4 |
| 1 hour | 485,400 | 30,742,000 | 0 | 13 |

A *genuine* failure would be a strip that extends 8 rows above and below but has no tail. A *junk*
failure cannot be extended 8 rows, so it cannot come from an infinite still life. Junk turns up at about
one per 2 to 5 million columns, in proportion to the columns tested.

## Hard pieces from the stabilizer census

The census finds the minimal pieces that need 6 or 7 rows to close off finitely. All of them were tested
on their own (open ends) and inside the 40 columns of context on each side that the census saves:

| source | pieces | windows in context | genuine failures |
|---|---|---|---|
| laptop survey (`below_dfa.txt`) | 1,079 (211 junk) | 1,529 (417 junk) | 0 |
| census run with `window_dfa.txt`, 5,042 hits | 2,895 (619 junk) | 5,038 (1,507 junk) | 0 |

In the second run the junk pieces are the "fails at 3" and "fails at 4" hits. About 370 of the junk windows
hold a genuine piece, but somewhere in their context they cannot be extended 8 rows. The remaining 3,500 or
so windows put a genuine needs-6 or needs-7 piece in real context, and all of them have a tail.

So every strip that is hard to close off finitely has an easy periodic stabilization.

## Long skew stretches

Strips 120 columns wide, with two 40-column stretches of the skew crystal (one leaning each way) in random
filler, and the same with the width-20 strip below placed between them (140 columns):

| strips | rows to close off finitely | transient rows, period 6 | period 3 | period 9 |
|---|---|---|---|---|
| two skew stretches (6 strips) | 11 to 14 | 0 to 2 | no tail within 8 | 0 to 1 |
| with the width-20 strip (6 strips) | 12 to 14 | 3 in every case | no tail within 8 in 5 of 6; 4 in one | 0 to 1 |

Finite closing gets deeper as the skew stretches get longer: skew material can only recede at a slope. A
periodic tail never has to close it off. Under the stretches the tail is the crystal continuing downward,
which is why period 6 does not mind them.

Period 3 is not enough: the skew crystal cannot be ended sideways within period 3, but it can within period 6.
On a 6-row torus it can be cut into pieces of every length tested (9 to 39 columns), with a wall 5 columns
wide.

## The needs-7 pieces

Most needs-7 pieces contain a stretch of skew crystal. In several of them (for example
`o....oo..o.oo.o.... / .oo...oo....oo..ooo`) the skew stub alone needs 4 rows and the rest alone needs 4 or 5,
but together they need 7: the stub's receding diagonal runs into its neighbour. With period 6 these pieces
need no transient rows at all (one of them needs 1).

## Against a single bound

An exact automaton search found the shortest strips needing more transient rows (each checked to extend at
least 8 rows above and below):

| transient rows allowed | shortest failing width, period 3 | shortest failing width, period 6 |
|---|---|---|
| 0 | 7 | 13 |
| 1 | 10 | 17 |
| 2 | 14 | at most 20 |
| 3 | 20 | not known |

The width-20 strip needs 4 transient rows with period 3, 3 with period 6 and none with period 9:

```
ooo...oo..o....o.o.o
.o..oo...oo.o.o..oo.
```

Every prefix of it up to 16 columns and every suffix up to 18 fits a period-3 tail with no transient rows:
its two ends want different crystals, and joining them costs transient rows. The failing widths grow by a
few columns per extra row, so a single bound on the transient probably fails for periods 3 and 6. None of
these strips ever turned up in random sampling. That is the weak point of the claim, and the reason it is
stated with a bound that may depend on the still life.

## Notes for running the census

- With `--dfa window_dfa.txt`, almost every needs-6 hit is genuine (1,289 of 1,297 distinct pieces in one run);
  with the default `below_dfa.txt` about one in ten is junk. The "fails at 3" hits remain junk either way.
- The census is far from complete. Two independent runs overlapping in 344 of their 1,289 and 2,019 distinct
  pieces suggest around 7,500 distinct genuine needs-6 pieces, and the number seen only once suggests up to
  15,000. Roughly 60 pieces need 7 rows, of which 37 have been found. The widest piece so far is 37 columns.

## Open questions

- **Closing off the tail.** For a finite stabilization, a period-6 tail still has to be ended. Two consecutive
  rows of a period-6 tail form a much more structured strip than an arbitrary one, so this looks easier than
  the original problem: skew material recedes at a slope, so the depth needed should grow at most in proportion
  to the width.
- **Exact search at 3 transient rows.** The exact search could not be run for period 6 with 3 transient rows
  (its automaton is too large), so whether some strip needs 4 is not known.
