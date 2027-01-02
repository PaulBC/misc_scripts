# A family of hard seeds without crystals

Some seeds need 8 rows below them and have no crystal. Paul Callahan's hunts on January 1, 2027 found 42 of them at 60 columns. **More than half have the same 17 columns in them**, and for those we can say exactly what makes them hard, for ends up to a certain length.

"Hard" means here that a stretch of a seed can't be finished in 7 rows, whatever is beside it, though nothing contradicts it within 6 rows above or below.

## The family

These are the 17 columns. The two `?` are both dead or both live.

```
...o...o??.oo...o   A
oo...o.o..o......   B
```

They aren't hard by themselves. It depends on what is at each end:

- **Each end is either bad or harmless.** The 17 columns pass on nothing else about what is to the left of them. All 502,519 left ends of 10 columns lead to one of two states.
- **The stretch is hard exactly when both ends are bad.** Any bad left end goes with any bad right end, so the family is a product: bad left ends × 2 middles × bad right ends.
- **8 rows are then always enough** for the stretch.

Only 164 of the left ends of 10 columns are bad. They come from 41 shortest ones. There are 136 shortest bad right ends of up to 9 columns when the `?` are dead, and 138 when they are live. All are in [`ends.txt`](ends.txt). Both lists keep growing with length, and we don't have a rule for them yet.

This was checked for every left end of 10 columns and every right end of up to 9. 15 of the 21 different pieces that the hunts found are explained by these ends. The other 6 have longer left ends.

## How it works

The two ends squeeze the forced cells toward the middle. This is the narrowest member, with 27 columns (`?` is not forced):

```
..oo.o....o...o...oo...oo.o   A
...oo..oo...o.o..o.......oo   B
.o......o.o.oo...o...ooo...   1
?????????.oo......oo..o.???   2
??????????...ooo...oo...???   3
?????????????.o..o...??????   4
?????????????...oo?????????   5
```

The forced part gets narrower with each row and ends at row 5. Three more rows finish it. With the left end alone, the forcing reaches row 3, and with the right end alone, row 1. Nothing in it repeats, so as far as we can see it doesn't get deeper the way a crystal does. [`no_crystal_8_rows_27.rle`](../hard_seeds/no_crystal_8_rows_27.rle) shows it finished.

## How many middles are there?

For the shortest ends, `0013210` and `123`, every possible middle was tried:

| Columns | Hard |
|---|---|
| 2 to 16 | 0 |
| 17 | 2, the two above |
| 18 | 4, but none belongs here: they have a hidden crystal, and stay hard without the outermost column at one end |
| 19 | not enough memory |

So the middle is rigid, and all the variety is in the ends. With three other pairs of ends, changing up to 4 of the 17 columns also gave only these two.

The cut between an end and the middle is a choice. One more piece from the hunts has only the last 15 of the 17 columns, with a longer left end.

## The other shapes

The 39 different pieces are in [`crystal_free_60.txt`](crystal_free_60.txt). Sorted by the biggest patch of cells they force in rows 4 and 5 (mirror images count as the same), there are 8 shapes:

| Rows 4 and 5 | Pieces |
|---|---|
| `o..o` over `..oo` | 23: the 21 above, the one with 15 columns, and one with a different middle |
| `o..o.ooo.o` over `?????...oo` | 5 |
| `o...o.o` over `???o???` | 3 |
| `o.ooo..oo` over `oo...o??.` | 3 |
| `o...o` over `??o?o` | 2 |
| three others | 1 each |

Since 3 of the 42 seeds have a shape that came up only once, there are probably more shapes to find. None of the 42 needs 9 rows.

**Open:** do the other shapes split into ends and middles in the same way? Do they share their bad ends? Is there a rule for the ends?

## Running it

```
./run.sh
```

It repeats the smaller cases in about 2 minutes. It needs `../finish_dfa/build/contra6.txt`, which `../finish_dfa/run.sh` makes.

| File | What it does |
|---|---|
| `ends.cpp` | Finds the bad ends of a middle. |
| `fits.cpp` | Checks that a number of rows is always enough. |
| `middles.cpp` | Finds every middle between two ends. |
| `ends.txt`, `crystal_free_60.txt` | The lists. |

Seeds are written as digits, A + 2 × B for each column.

*Made by Claude.*
