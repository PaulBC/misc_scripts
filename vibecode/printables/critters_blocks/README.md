# Critters blocks

Rhombic dodecahedra that run [Critters](https://en.wikipedia.org/wiki/Critters_(cellular_automaton)), a reversible block
cellular automaton, as you stack them. Each layer is one step.

![Four layers of a spaceship, seen from above](spaceship.png)

Seen from above, a block is a square and each of its four top faces is a cell: a cone is live, a level step is dead. The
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

To build, set the first layer in the base with whatever blocks you like. For each pit after that, find the block that
fits. Single blocks tip over, so join them as you go. There are three ways, and they can be mixed:

- **Rods** go through a whole row from the side and hold it firmly. A hole has room for two, one above the other, so
  rods can go both ways through a layer. Notches along the sides of the hole keep each in its own half. Put all of one
  direction in flat side up, in the lower halves, and the others flat side down, in the upper halves.
- **Pegs** are short pieces of rod that join two neighbors. Peg a cluster of 2x2 or more together and lower it straight
  in. They hold by fit alone.
- **Keys** drop into the pocket where four corners meet, and the next block locks them in, like a burr puzzle. They need
  blocks made with `--keys`, 16 mm or bigger.

The blocks print upright with no supports, and nothing in them is flatter than 45 degrees. A brim helps, since they
stand on a small foot.

    python make_blocks.py                 the files in stl/, 20 mm blocks
    python make_blocks.py --size-mm 10.6  smaller
    python make_blocks.py --keys          adds corner holes and a key
    python check.py                       stacks a spaceship and tests the fit

`--rod-room-mm` and `--peg-room-mm` change the fit, so try a few to suit your printer. `--hole-mm` sets the size of the
holes in the sides, and 0 leaves them out. `--base` sets how many pits the base has along each side.

Needs numpy and manifold3d.
