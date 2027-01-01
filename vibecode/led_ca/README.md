# LED CA: a cellular automaton machine

Runs cellular automata on a real 64 × 64 LED panel whose edges wrap round. It shows nothing but the cells. What it runs is called a show:

| Show | What it is |
|---|---|
| `clock` | The [torus clock](../life_clock/README.md#on-a-torus). It gets the time over Wi-Fi, runs Conway's Life forward to the right generation, and then makes one generation a second. |
| `weave` | Critters: two rows crossing two columns, from the [Critters Explorer](../critters-explorer.html). It repeats after 1,768,304 generations, about 31 hours. |
| `square` | Critters: a random 16 × 16 square let loose. |
| `B3/S23`, or any B/S rule without B0 | A random start. Once it only repeats itself, it starts again. |

It is written for the **Apollo Automation M-1**, a 64 × 64 panel with an ESP32-S3 controller. Most of it can be tried on a PC first.

**So far it has only run on a PC.** The firmware has been tested against stand-ins for the chip and the panel, but not yet built with the chip's real compiler, run in the emulator, or loaded onto an M-1.

## 1. On a PC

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

And to run the checks:

```sh
g++ -O2 -std=c++17 -o test pc/test.cpp
./test
```

## 2. In the emulator

[Espressif's emulator](https://github.com/espressif/esp-emulator) runs the real program for the chip, Wi-Fi included. It is for Linux (Windows has it through WSL) and Apple Silicon Macs. This build draws on the console instead of the panel, since the emulator has no such panel.

```sh
# once, in Ubuntu
sudo apt update && sudo apt install -y git curl g++ python3-venv
python3 -m venv ~/esp && ~/esp/bin/pip install -U platformio esptool
curl -fsSL https://raw.githubusercontent.com/espressif/esp-emulator/main/install.sh | sh

# in each new window
export PATH="$HOME/esp/bin:$HOME/.local/bin:$PATH"

# build it, put the pieces in one file, and run that
pio run -e emulator
cd .pio/build/emulator
esptool --chip esp32s3 merge-bin -o clock.bin 0x0 bootloader.bin 0x8000 partitions.bin 0x10000 firmware.bin
esp-emu --chip esp32s3 --firmware clock.bin
```

The first build downloads the compiler, which takes a while. The emulator makes its own Wi-Fi network called `myssid`, which is what the program looks for unless you tell it otherwise, so leave `src/private.h` out for this.

## 3. On the M-1

Check which version you have. **Rev6 and Rev4 use different pins.**

1. Put your Wi-Fi in a new file, `src/private.h`. Git ignores it.

   ```c
   #define WIFI_NAME "your network"
   #define WIFI_PASSWORD "your password"
   ```

   The chip can only use 2.4 GHz networks.
2. In `src/settings.h`, pick the show and set your time zone and the brightness.
3. Plug it in by USB and run `pio run -e m1_rev6 -t upload` (or `m1_rev4`).

This replaces the software that came with it. Apollo has an installer on its website to put that back.

The clock stays dark until it has the time. Then it runs up to a day of Life before it shows anything, which probably takes up to half a minute. The other shows start at once, and use the time only to dim the panel at night.

## New rules and shows

The board is a list of live cells in row-major order, and a rule is a table.

- **Rules with eight neighbors** (`Rule` in `src/cells.h`): 512 entries, one for each way a 3 × 3 square can look. `lifeLike("B36/S23")` fills one in from the usual notation. Any other rule is a loop, or a list, that fills in the same table.
- **Rules on 2 × 2 blocks** (`BlockRule`): 16 entries for even generations and 16 for odd ones. Critters is there, with every other generation inverted so the background stays dark.

Entry 0 has to be 0 in both, so that empty space stays empty and the list stays short.

A show is a rule, a way to start and a speed. Most take one line in `makeShow`, at the end of `src/shows.h`:

```cpp
if (!strcmp(name, "weave")) return new BlockShow(critters(), startWeave, random, speed(16), false);
```

## Files

| File | What it is |
|---|---|
| `src/cells.h` | The cell list, the two kinds of rule, and the RLE reader. It knows nothing about clocks or panels. |
| `src/shows.h` | The shows, and how each one starts. |
| `src/clock.h` | Which generation of the clock shows which time. |
| `src/pattern.h` | The clock and the weave, as RLE. |
| `src/main.cpp` | The program for the chip: Wi-Fi, the time, the panel. |
| `src/settings.h` | The show, time zone, brightness, night hours, color. |
| `src/text.h` | Draws the board as text. |
| `pc/panel.cpp`, `pc/test.cpp` | The panel in a terminal, and the checks. |

The M-1's pins are from [ESPHome](https://github.com/esphome/esphome), and the panel is driven by [ESP32-HUB75-MatrixPanel-DMA](https://github.com/mrcodetastic/ESP32-HUB75-MatrixPanel-DMA).

Paul Callahan and Claude.
