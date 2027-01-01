A place for keeping (mostly) throwaway experiments made using AI. The code is not the interesting part to me, but the results, usually mathematically based images.

## Math Toys (web pages)

Single-file pages served by GitHub Pages. `index.html` is the landing page that lists them.

| File | What it is |
|---|---|
| `index.html` | The "Math Toys" index. |
| `life-clock.html` | Life Clock: the five main 24-hour clocks from [`life_clock/`](life_clock/README.md), horseshoe, torus, bowtie, minimal and six boxes, on a Game of Life board drawn as a red LED panel, kept in step with the system clock. `#horseshoe`, `#torus`, `#bowtie`, `#minimal` or `#six` at the end of the address picks one. The torus clock's board is 64 × 64 and wraps round. The time is read from the cells, so an edit that breaks a counter breaks the clock. Set the time, change the speed (up to an hour a second), draw, undo, and paste or copy RLE (B3/S23, or B3/S23:T64,64). Generates from a sorted list of live cells in row-major order. |
| `penrose-roof.html` | A Penrose rhomb tiling lifted into a 3D Wieringa roof and lit by a movable lamp. Saves PNG, SVG and an animated GIF. |
| `critters-explorer.html` | Critters Explorer: the reversible Critters block automaton on a 64 × 64 torus, forward and backward in time, with negative generations. Patterns from Paul Callahan's forum posts plus rows and columns that cross, drawing and undo, and LED, squares or paper looks. Odd generations are drawn inverted, so the background doesn't flash. `#row`, `#rows`, `#weave`, `#loose`, `#tunnel`, `#rebound`, `#loop` or `#soup` at the end of the address picks a pattern. |
| `hex-connect.html` | Hex Connect, a puzzle game: flip hex Truchet tiles until the arcs form a single loop, in as few flips as possible. Includes a walkthrough. Loads `hex-connect-r4.bin` and the puzzle library (`hex-connect-levels-rated.txt` if present, else `hex-connect-levels.txt`). **Colors** gives each loop its own color; **Walls** draws them in one color, with red walls marking where a flip would join two loops. With ratings in the library, a **+** button deals only *enhanced* puzzles, ones a trained model rarely solves in the fewest flips. A small box shows the current board's code (16 hex digits), with a copy button; pasting a code there loads that board. Address options: `?walls` starts on Walls; `?modelhint` loads `hexnet.bin` and makes Hint the trained model's choice (Solution stays exact); `?enhanced` starts with **+** on; `?board=` deals a given board (its code, or 61 characters of 0 and 1); `?gap=` sets the width of the white seams between tiles (0 removes them). |
| `hex-truchet.html` | Hex Truchet Loops, the older explorer for single-loop hex Truchet patterns (kept alongside Hex Connect). Its Color choice includes Walls: one color for every loop, with red walls where a flip would join two loops (a red Y is a merge, two red walls a push, none a split). Maze draws every tile's walls. |
| `gray-scott-explorer.html` | Interactive Gray-Scott reaction-diffusion explorer. |
| `madachy.html` | Madachy's flexagon recipe: a short illustrated write-up of the 1966 method for turning a triangulated polygon into a flexagon strip, which the strip generator implements. |
| `flexagon.html` | Interactive Flexagon: flex a paper hexaflexagon on screen, with a map of its faces; where a pinch won't open, unfold a new face, or flip a diagonal to change the structure. Uses Scott Sherman's pat notation for the paper. |
| `flexagon-format.html` | The flexagon string format: how the interactive flexagon's strings of numbers and brackets describe a triangulated polygon, with pictures. |
| `flexagon-strip.html` | Flexagon strip generator: turns an RPN tree string into a printable hexaflexagon strip, laid out on Letter or A4 pages. A port of the 1990 C programs in [`../flexagon.shar`](../flexagon.shar). |

Shared files: `favicon.svg`, `favicon-32.png` and `apple-touch-icon.png` are the site's tab icon (a five-fold pit of the Penrose roof).

## Data files

| File | What it is |
|---|---|
| `hex-connect-r4.bin` | Every single-loop hex Truchet board at radius 4 (61 hexagons), packed. Hex Connect uses it to score boards exactly. Built by `hextable.py`. |
| `hex-connect-levels.txt` | Hex Connect's puzzle library: one board per line (61 characters of 0 and 1) and its best score. Mined by `hexlevels.py`. |
| `hex-connect-levels-rated.txt` | The same library with two more columns from the trained model: flips beyond the best when it plays its top choice, and how many of 20 sampled games it solves optimally. Made by `hexlearn/rate_levels.py`. Hex Connect uses it when present. |
| `hexnet.bin` | The trained hint model's weights (about 60,500 numbers), loaded by Hex Connect only with `?modelhint`. Made by `hexlearn/`. |
| `spheres_heightmap.png` | A 3000 × 3000 grayscale heightmap of domed Voronoi cells, the kind of image `voronoi_spheres.py` makes. |

## Python scripts

### Hex Truchet loops (Hex Connect)

| File | What it is |
|---|---|
| `hex_truchet.py` | Generates single-loop Truchet curves on a hexagonal board and exports SVG with exact circular arcs; can also write heightmaps. |
| `hextable.py` | Enumerates every single-loop tiling at radius 4 (1,848,868 of them) and packs the table that Hex Connect loads. |
| `hexlevels.py` | Mines hard Hex Connect puzzles, especially ones where greedy play is a trap, and scores them against the table. |

### Penrose roof

| File | What it is |
|---|---|
| `wieringa_tiles.py` | Writes STL files for the four physical Wieringa roof tiles (fat and thin rhombi, each in a low and a high version) for 3D printing. |

### Reaction-diffusion

| File | What it is |
|---|---|
| `gray_scott.py` | Simulates Gray-Scott reaction-diffusion (with Pearson's named presets: mitosis, coral, solitons, maze) and renders images, or sweeps feed and kill values into a contact sheet. |
| `gray_scott_examples.py` | Builds a labeled thumbnail grid from Gray-Scott PNGs, reading the parameters from each file's metadata. |
| `bz_hex_tileset.py` | Makes a set of hexagonal Belousov-Zhabotinsky (BZ) pattern tiles with matching edges and different interiors, by branching one warmed-up master tile. An earlier approach, kept for comparison. |
| `bz_hex_pinned_tileset.py` | The replacement for `bz_hex_tileset.py`: pins every tile's border to a closed-form fit of the BZ oscillation, so edges match exactly and permanently. (Both refer to `bz_hex.py`, which isn't in this folder.) |

### Voronoi surfaces and caustics

| File | What it is |
|---|---|
| `voronoi_spheres.py` | Domed Voronoi tiles: the upper envelope of equal spheres on a set of points, trimmed by a plane, written as a heightmap. |
| `voronoi_cluster_surface3.py` | An earlier Voronoi surface heightmap: per-cell clipping with quarter-circle fillets. Its default points are a fivefold, Penrose-like cluster. |
| `caustic_heightmap.py` | Simulates the caustic a heightmap would cast if cast in clear resin and held in sunlight (exact refraction), and can rescale each cell's relief so all cells focus at the same distance. |

### Game of Life still lifes

| File | What it is |
|---|---|
| `friezes.py` | Generates still lifes for Conway's Game of Life with a bounding box of exactly k × n (default 10 × 20), like a paint roller for still-life trim. Builds every locally consistent k × 3 window, joins windows that share two columns into a graph, and walks it from the empty state back to the empty state. It never backtracks: a small table says which exact widths each state can still finish in, and past a few columns (7 at k = 10, 8 at k = 12) every state can finish at any width. Writes RLE, one pattern per block or a sheet of "postage stamps". Caches the graph as `friezes_k<k>_<boundary>.npz` (about 375 MB and under 20 minutes to build at k = 12; seconds at k = 10). `--boundary` picks dead cells above and below (the default), one or both edges unchecked, or `periodic`, which joins the top and bottom rows into a cylinder and writes torus RLE (`B3/S23:T<w>,<k>`). Needs numpy and numba; `python friezes.py --help` lists the options. |
| `certify.py` | Readable certificates for two-row boundaries of still lifes. Give it two rows of `o`, `.` and `?`: nothing is assumed above them, and the sides are open. If the rows can be stabilized below, it prints a stabilization with as few added rows as possible. Otherwise it proves they are part of no still life. It fills in rows downward, one cell at a time, each step justified by a single neighbour's rule. When those steps alone stall, it splits into cases until every branch ends in a cell whose rule fails. The output is a picture of the forced cells with the failing cell marked X; with case splits there is one picture per branch, deepest first. `--verbose` adds the numbered steps, and `--phpbb` formats everything for a forum post. For bulk tests, `--quick` prints only the verdict (the depth of the contradiction, or how many rows a stabilization needs), and `--batch FILE` does that for one `TOP BOTTOM` pair per line. Pure Python with no dependencies; `--sat` does the searches with a SAT solver instead (`pip install python-sat`), with the same verdicts; it makes little difference on small boundaries but is far faster on wide ones (seconds rather than many minutes at width 40). Example: `python certify.py "ooo...oo.o.o..ooo" ".o..oo...oo.oo.o."` is a boundary whose contradiction only appears 4 rows down. |
| `exact4_torus.py` | Makes toroidal exactly-4 still lifes (every 3 × 3 window holds exactly 4 live cells, so live cells have 3 neighbours and dead cells 4) row by row, and records every choice. The first two rows are drawn uniformly from the strips that can start such a torus, using the fact that a two-row strip works exactly when its column sums fit a count pattern repeating every 3 columns (1, 1, 2 or 0, 2, 2 or 0, 1, 3 in some order and phase), each column holding the count or one less. Each further row is the count pattern minus the two rows above; from the fourth row on it is fixed by its first three cells, so there are at most 3 choices, its phase shifts. Width and height must be multiples of 3, and the vertical wrap then always closes. A uniform start almost always gives a pattern that repeats every 3 rows; `--min-fit 2` starts from strips that fit several count patterns, and `--family K` from the top two rows of a random pattern of one of the 7 recipes (1–7), which gives tori that repeat every 3 cells in neither direction. Writes torus RLE (`B3/S23:T<w>,<h>`) with the choices as `#C` comments, after checking every window and the still-life rule. Standard library only. Example: `python exact4_torus.py --family 4 --width 27 --height 27 --seed 27`. |

### 3D printing

| File | What it is |
|---|---|
| `filament_switch.py` | Says when to load the second color for a two-color print on a printer with one nozzle and a long filament path. New filament only comes out once what is already in the path is used up, which is a length, not a time, so this adds up the filament in the sliced job. Give it the file and the height where the color changes (`python filament_switch.py model.gx 3`), and it prints a table and the minutes left and layer to load at. It can also work out the length of the path from a print you've done. Made for a FlashForge Adventurer 3 Pro 2 (`.gx` files, 55 cm path, and its countdown), and it also reads plain G-code. Uses only the standard library. |

## `hexlearn/`

A small neural network that learned Hex Connect from the exact table: hex convolutions in PyTorch, trained on positions labelled with every flip that brings the board closer to one loop, then on its own games. Played move by move, it solves 90% of the puzzle library in the fewest flips. It made `hexnet.bin` and the ratings in `hex-connect-levels-rated.txt`. It has its own [README](hexlearn/README.md). In short: `run_all.sh` mines trap boards, generates and trains, plays its own games, trains again, and tests on the library; `rate_levels.py` rates puzzle files; `export_js.py` writes `hexnet.bin`. Needs numpy and torch; runs on a laptop CPU.

## `hex_convolution/`

Winding, coral-like path patterns on a hexagonal grid, joined into one continuous path and rendered, including heightmaps for casting a coaster. It has its own detailed [README](hex_convolution/README.md). In short: `hex_walksat.py` solves a pattern, `hex_connect.py` joins its loops, `hex_render.py` draws it, `hex_regen.py` reruns a result from the history stored in its PNG, and `example_sequence.py` runs the whole pipeline from Python.

## `seed_stabilization/`

**The main project on still lifes.** `zigzag_still_life/`, `stabilizer_census/` and `wall_census/` below are earlier work that led to it.

Experiments on whether two consecutive rows of a Game of Life still life (a seed) can always be stabilized from below, and how many rows it takes. It has its own [README](seed_stabilization/README.md), with a summary of what is known so far and next steps. In short: [`six_rows/`](seed_stabilization/six_rows/README.md) shows that any finite seed, of any length, stabilizes in 6 rows if it avoids 336 small windows; `check.cpp` verifies this in 2 minutes, and `stabilize.py` does it for a seed you type in. [`homes/`](seed_stabilization/homes/README.md) covers seeds with a fixed list of 141 two-column slices that let the past be forgotten; none of up to 24 columns gets stuck when crystals are left out. [`finish_dfa/`](seed_stabilization/finish_dfa/README.md) builds the exact automaton for seeds that stabilize in 4 rows, with 21,367,148 states. [`approx_dfa/`](seed_stabilization/approx_dfa/README.md) has smaller one-sided automata for 6 and 7 rows that together settle 99.999% of random 40-column seeds. [`hard_seeds/`](seed_stabilization/hard_seeds/README.md) samples the seeds that need more, and finds that forced live cells, and at 6 rows mostly crystals, are behind nearly all of them; `forcing.py` shows what a seed forces. [`width_limits/`](seed_stabilization/width_limits/README.md) checks that every seed of up to 25 columns stabilizes in at most 9 rows, leaving out those that can't occur in a still life. [`forcing/`](seed_stabilization/forcing/README.md) proves that only one family of crystals can keep directly forcing whole rows for ever, among patterns that repeat sideways. [`traps/`](seed_stabilization/traps/README.md) looks for repeating patterns other than crystals that can keep walls of dead cells out for ever, and finds none up to 13 columns. [`hunt/`](seed_stabilization/hunt/README.md) is a long-running search for hard seeds without crystals, which anyone can run. [`resets/`](seed_stabilization/resets/README.md) finds the places where a seed can be split into two separate problems. There is also a [glossary](seed_stabilization/GLOSSARY.md) and a page on [prior work](seed_stabilization/PRIOR_WORK.md). C++ and Python; `forcing.py`, `width_limits/check.py` and `hunt/combine.py` need python-sat.

## `zigzag_still_life/`

*Earlier work, before `seed_stabilization/`.*

Stabilizing "zigzag" boundaries of Game of Life still lifes: two rows with exactly one live cell per column. If every run has length at least 2, two added rows on each side always suffice (proved by an automaton check), and there is a run-by-run algorithm that can be drawn as pictures. It has its own [README](zigzag_still_life/README.md), with the write-up in [`zigzag/zigzag.md`](zigzag_still_life/zigzag/zigzag.md). In short: `zigzag/zigstab.py` stabilizes a zigzag and writes RLE, and `zigzag/zig_samples.rle` shows the main cases in Golly.

## `stabilizer_census/`

*Earlier work, before `seed_stabilization/`.*

A census of how many rows it takes to stabilize a two-row strip of a Game of Life still life from below, looking for the rare strips that need many. It has its own [README](stabilizer_census/README.md), covering the definitions, installs (PyPy optional) and every option. In short: `stab_census.py` samples long random strips, scans every column with automata, and saves the pieces needing 6 or more rows to a hits file; it uses only the standard library and runs about 2–3 times faster under PyPy. `make_sheet.py` draws those hits as a LifeHistory RLE sheet of finite still lifes with the fewest added cells, marking the cells forced below each strip; it needs python-sat.

## `wall_census/`

*Earlier work, before `seed_stabilization/`.*

An exhaustive check that every walled piece of a Game of Life still life can be finished. A walled piece is two rows, *w* cells wide, with dead cells beyond both ends that must stay dead; rows are added below, each making the row above obey the still-life rule. For every width from 3 to 16, every piece that can be continued forever can also be brought to an empty row, in at most 8 stabilizing rows. It has its own [README](wall_census/README.md). In short: `walled.c` is the exhaustive search (C, with optional OpenMP; width 14 takes about 9 minutes and 270 MB), `verify_walled.py` checks its answers independently by SAT (it needs python-sat), `run_width.sh` runs one width and keeps all the outputs, optionally checking them (also for open pieces, `--open`, and cylinders, `--wrap`), and `walled_rle.py` draws the deepest pieces as LifeHistory RLE.

## `conway_wang/`

Eleven 7 × 7 Game of Life patterns that tile the plane as a still life, but never periodically. They are a Life version of Jeandel and Rao's 11 aperiodic Wang tiles, following NotLiving's [8 × 8 tiles](https://conwaylife.com/forums/viewtopic.php?t=2189) from 2016, and stability alone forces them into line. Border tiles close off any rectangle as a finite still life. It has its own [README](conway_wang/README.md). In short: `make_patch.py` writes random patches with a border as LifeHistory RLE, `draw_tiles.py` draws the tiles as gumballs, `check_tiles.py` checks them, `find_tiles.py` and `find_border.py` search for them, and `examples/` has patterns ready for Golly. The searches and part of the check need python-sat, and the drawings need Pillow; the rest uses only the standard library.

## `life_clock/`

Clocks, each made from a single Game of Life oscillator. At one generation per second the main ones have period 86,400, with an AM/PM box, and the earlier ones 43,200, or twelve hours. A period-60 glider gun is the second hand, and it drives a chain of pulse dividers whose leftover debris is the digits. It has its own [README](life_clock/README.md), covering how to run the clocks in Golly, how to read them, and how they work. In short: `life-clock-horseshoe-labeled.rle` is the one to start with, a rounded shape with quarter hours and a key; `life-clock-minimal-labeled.rle` is the smallest readable one, 54 × 79. `set-life-clock.lua` asks for a time and advances the pattern to it, and `run-life-clock.lua` keeps it in step with the computer's clock; both run inside Golly and need nothing else installed. `more/` keeps the other versions, `reactions/` has the boat/blinker divide by 2 that came out of the work, and [`search/`](life_clock/search/README.md) has the layout search, labeler and checker (Python with numpy, and C).

## `led_ca/`

A cellular automaton machine: a program for a real 64 × 64 LED panel, the Apollo M-1. It runs the torus clock, kept right over Wi-Fi, and also Critters and any B/S rule. It runs in a terminal window on a PC too. The board is a list of live cells with the rule in a table, so other rules are easy to add. Not yet tried on the panel. See its [README](led_ca/README.md).

## `life_search/`

Four programs that look for reactions in the Game of Life by brute force: objects side by side, pairs of queen bee shuttles, glider streams fired at a pattern, and other ways to catch a reaction. They use a fast engine based on the sorted-list method in ptbsearch's `gen2x2.c`. A test rediscovers what they have found so far, including a divide by 2 for period-30 gliders and a 90° divide by 5. It has its own [README](life_search/README.md).
