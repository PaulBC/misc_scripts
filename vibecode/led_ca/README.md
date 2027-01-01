# LED CA: a cellular automaton machine

Runs cellular automata on a real 64 × 64 LED panel whose edges wrap round. It shows nothing but the cells. What it runs is called a show:

| Show | What it is |
|---|---|
| `clock` | The [torus clock](../life_clock/README.md#on-a-torus). It gets the time over Wi-Fi, runs Conway's Life forward to the right generation, and then makes one generation a second. |
| `weave` | Critters: two rows crossing two columns, from the [Critters Explorer](../critters-explorer.html). It repeats after 1,768,304 generations, about 31 hours. |
| `square` | Critters: a random 16 × 16 square let loose. |
| `B3/S23`, or any B/S rule without B0 | A random start. Once it only repeats itself, it starts again. |
| `custom` | Your own rule and pattern, from the web page. |

It has a **web page** of its own, at `http://led-ca.local` for anybody on the same Wi-Fi. It has a live picture of the panel that you can draw on, in any of five states, with buttons to stop it, go one step at a time, clear it, and save what's there. You can also pick a show, paste in a rule and a pattern, and change the colors, brightness, speed and time zone. It remembers them after a power cut. There is no password, so don't open it to the internet.

It is written for the **Apollo Automation M-1**, a 64 × 64 panel with an ESP32-S3 controller. Most of it can be tried on a PC first.

**It has not been loaded onto an M-1 yet.** It runs in Espressif's emulator, where it gets the time over Wi-Fi and shows the right second.

## On a PC

You need a C++ compiler, such as `g++` in Linux, macOS or Cygwin. From this folder:

```sh
g++ -O2 -std=c++17 -o panel pc/panel.cpp
./panel
```

That draws the clock in a terminal window, at the computer's own time. The window needs at least 64 columns, 34 rows and full color, as most terminals have now. Ctrl-C stops it.

| Try | For |
|---|---|
| `./panel weave` | another show |
| `./panel B36/S23` | a random start with any B/S rule |
| `./panel weave --speed 60` | 60 generations a second |
| `./panel --at 23:59:50` | the clock at another time of day |
| `./panel --speed 60` | the clock, a minute every second |
| `python3 pc/view.py ./panel --lines` | the same in a browser, as LEDs |

And to run the checks:

```sh
g++ -O2 -std=c++17 -o test pc/test.cpp
./test
```

## In the emulator and on the panel

**[HOWTO.md](HOWTO.md) has every step**, from an empty Linux machine to a clock on the wall. In short:

```sh
pio run -e emulator                # build for Espressif's emulator
python3 pc/view.py                 # run it there, and see it at http://localhost:8064

pio run -e emulator_wires          # test the signal on the wires, with the real panel library
python3 pc/view.py wires

pio run -e m1_rev6 -t upload       # build and load onto an M-1 (or m1_rev4, which has other pins)
```

The emulator has no such panel, so the first build writes each picture to the console, and `pc/view.py` shows them in a browser. The second is an end-to-end test. The real panel library turns each picture into the signal for the wires, in memory, and sets up the chip's display hardware to send it. The emulator doesn't pass that signal on, so `src/pretend_panel.h` reads it from the same memory, looks up which pin each part goes to, and works out which lights would be lit, in what color and how brightly. It knows the M-1's wiring and how such panels work, and nothing about the program. It can't show electrical trouble, and its clock may run slow.

Your Wi-Fi goes in `src/private.h`, which git ignores, and the rest of what you might change is on the web page. In the emulator that is at http://localhost:8065, and it forgets your choices each time it stops.

## Your own rules and patterns

The rule and the pattern are separate. A pattern is RLE, up to 64 × 64, or the word `random`. If you leave the rule blank, it uses the one named in the RLE, or else Life. A cell is dark or one of four colors, which are states 1 to 4. These all work as rules:

| Rule | What it is |
|---|---|
| `B3/S23`, `B3/S2-i34q`, `MAP…` | Two states, including Hensel's letters and any table of 512 |
| `B2/S/C3`, `345/2/4` | Generations, up to 5 states |
| `M15,14,13,3,11,5,6,1,7,9,10,2,12,4,8,0` | 2 × 2 blocks. This one is Critters. |
| A whole Golly `.rule` file | `@TABLE` or `@TREE`, up to 5 states and 16,000 characters, with the Moore or von Neumann neighborhood |

A two-state rule can have a pattern in four colors. What lives is the same, and a new cell takes the color most of its parents have. If that's a tie, it takes the one color they lack. With `B3/S23` that is QuadLife.

A rule that lights up empty space isn't allowed, except for block rules that flash the whole background, as Critters does. For those, every other generation is shown inverted.

To try your own on a PC: `./panel --rule FILE --pattern FILE`.

Inside, the board is a list of live cells in row-major order, and a two-state rule is a table. To add a show to the list, give it a line in `makeShow`, at the end of `src/shows.h`.

## Files

| File | What it is |
|---|---|
| `src/cells.h` | The cell list, the two kinds of rule, and the RLE reader. It knows nothing about clocks or panels. |
| `src/rules.h` | Reads rules and patterns from text, and runs the ones with more than two states. |
| `src/shows.h` | The shows, and how each one starts. |
| `src/clock.h` | Which generation of the clock shows which time. |
| `src/marks.h` | Where the clock is at every ten minutes, so that it never has to run further than that to catch up. Made by `pc/marks.cpp`. |
| `src/pattern.h` | The clock and the weave, as RLE. |
| `src/main.cpp` | The program for the chip: Wi-Fi, the time, the panel. |
| `src/pretend_panel.h` | A panel for the emulator, which decodes the signal on the M-1's wires. |
| `src/settings.h` | How it starts out: the show, time zone, brightness, night hours, colors. |
| `src/options.h`, `src/web.h`, `src/page.h` | What can be changed later, the web server, and its page. |
| `src/text.h` | The board as text, for a terminal or for `pc/view.py`. |
| `pc/panel.cpp`, `pc/test.cpp` | The panel in a terminal, and the checks. |
| `pc/view.py` | Shows either program in a browser. |

The M-1's pins are from [ESPHome](https://github.com/esphome/esphome), and the panel is driven by [ESP32-HUB75-MatrixPanel-DMA](https://github.com/mrcodetastic/ESP32-HUB75-MatrixPanel-DMA).

Paul Callahan and Claude.
