# Critters blocks

Rhombic dodecahedra that run [Critters](https://en.wikipedia.org/wiki/Critters_(cellular_automaton)), a reversible block
cellular automaton, as you stack them. Each layer is one step.

![Four layers of a spaceship, seen from above](spaceship.png)

Seen from above, a block is a square and each of its four top faces is a cell: a dome is live, a flat step is dead. The
dents underneath take the cells from the step before, so only the right block fits. A block sits in the pit between four
others, which gives the half step sideways that the Margolus neighborhood needs.

| Block | Cells before, going round | Cells after |
|---|---|---|
| `0000` | none live | all live |
| `0001` | one live | the other three |
| `0011` | two side by side | the same |
| `0101` | two opposite | the same |
| `0111` | three live | only the one opposite the dead cell |
| `1111` | all live | none live |

The background flips between all live and all dead. Printing `0000` and `1111` in one color and the other four in another
makes patterns stand out, as in the picture.

Single blocks tip over, so join them into clusters of 2x2 or more with short pegs in the holes in their sides. A peg
stops short of the middle of a block, so there is room for one in every side. Set the first layer in the base with
whatever blocks you like. For each pit after that, find the block that fits, peg a cluster together, and lower it
straight in. Clusters that sit across the joints of the layer below hold best.

The blocks print upright with no supports. A brim helps, since they stand on a small foot.

    python make_blocks.py                              the files in stl/, 20 mm blocks and 3 mm pegs
    python make_blocks.py --size-mm 10.6 --peg-mm 1.2  smaller
    python check.py                                    stacks a spaceship and tests the fit

`--base` sets how many pits the base has along each side. `--peg-mm 0` leaves out the holes.

Needs numpy and manifold3d.
