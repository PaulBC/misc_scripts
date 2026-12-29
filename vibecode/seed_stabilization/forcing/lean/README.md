# Uncountably many crystals, in Lean

A formal proof that **uncountably many different seeds force every row of a still life for ever.** `UncountableCrystals.lean` was written by Claude (Anthropic's AI model), working with Paul Callahan.

**Most of the work is rbgran's.** [rbgran/life2d-conjectures](https://github.com/rbgran/life2d-conjectures) (MIT License) proves that every member of the S-Y family forces every row. It calls the family uncountable in its comments, but doesn't state that as a theorem. This adds that last step and nothing else.

## What is proved

> For any list of rows, even an endless one, there is a still life whose row 0 is not on the list, and whose rows 0 and 1 force every row after them.

**How:** build a strip from the blocks A A B C and A B B C, choosing freely each time. Every choice gives a crystal, and row 0 shows which choices were made. Given a list, make the *n*-th choice so that it disagrees with the *n*-th row on it.

It says nothing about finite patches, so the still life finitization problem is still open.

## The semi-infinite case

rbgran's theorem, and so this one, asks for S blocks for ever in **both** directions. One direction is enough in this sense: if they go on for ever on the side where a finite crystal wears away, every row is still forced for ever, up to the last S block, whatever comes after it.

**That isn't proved in Lean.** It was checked by a separate program, [`semi_infinite.py`](../semi_infinite.py). See [S blocks for ever on one side only](../README.md#s-blocks-for-ever-on-one-side-only).

## Check it

Install [Lean](https://lean-lang.org/install/), then in this folder:

```
lake build
```

This downloads rbgran's proof at a fixed commit, checks it, and then checks this one. It should report that `uncountably_many_forced` depends on `propext`, `Classical.choice` and `Quot.sound`. Those are Lean's standard axioms.
