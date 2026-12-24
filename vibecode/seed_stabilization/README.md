# Stabilizing two-row seeds of still lifes

Two experiments on one question about Conway's Game of Life. Take two consecutive rows of a still life. Can they always be stabilized from below within a bounded number of rows?

- [`six_rows/`](six_rows/README.md): **a simple set of seeds that always stabilize in 6 rows, at any length.** Avoiding 336 small windows is enough. Checked for all lengths.
- [`homes/`](homes/README.md): **slices where the past can be forgotten.** With 141 of them and crystals left out, no seed of up to 24 columns gets stuck. Not known for longer seeds.

## Terms used in both

- **Seed:** the two given rows, A above B. Nothing is assumed above A, so row A is not checked. A filling makes row B and everything below it stable.
- **Rows** are counted below the seed: row 1 is the first new row. "Stabilized in 6 rows" means rows 1 to 6 may have live cells and everything from row 7 down is dead.
- **Window:** a few adjacent columns of a seed.
- **Contradiction:** a seed is contradicted within *n* rows if no choice of rows 1 to *n* keeps row B and rows 1 to *n* − 1 stable. Such a seed is in no still life.
- **Crystal:** a run of the skew pattern below. It forces the rows under it, sometimes for a long way down.

```
oo...oo..oo...oo
..oo..oo...oo..o
```

In the text files a column of a seed is often one digit: 0 for both cells dead, 1 for A live, 2 for B live, 3 for both.

The questions and several of the main ideas are Paul Callahan's, including looking for a simple language of seeds that needs a constant number of rows. Claude (Anthropic's AI model) wrote the code, ran the searches and drafted these notes. The results are computer checks, not peer-reviewed proofs.

*Made by Claude.*
