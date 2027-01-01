# Life clock for a 64 × 64 LED panel

The [torus clock](../life_clock/README.md#on-a-torus) as a program for a real LED panel. It gets the time over Wi-Fi, runs Conway's Life forward to the right generation, and then makes one generation a second. It shows nothing but the cells.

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
| `./panel --at 23:59:50` | another time of day |
| `./panel --speed 60` | a minute every second |
| `./panel --soup B36/S23` | a random start, with any B/S rule |
| `./panel --critters` | a random square, with the Critters rule |

And to run the checks:

```sh
g++ -O2 -std=c++17 -o test pc/test.cpp
./test
```

## 2. In the emulator

[Espressif's emulator](https://github.com/espressif/esp-emulator) runs the real program for the chip, Wi-Fi included. It is for Linux (Windows has it through WSL) and Apple Silicon Macs. This build draws on the console instead of the panel, since the emulator has no such panel.

```sh
# once
pip install -U platformio esptool
curl -fsSL https://raw.githubusercontent.com/espressif/esp-emulator/main/install.sh | sh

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
2. Set your time zone and the brightness in `src/settings.h`.
3. Plug it in by USB and run `pio run -e m1_rev6 -t upload` (or `m1_rev4`).

This replaces the software that came with it. Apollo has an installer on its website to put that back.

The panel stays dark until it has the time. Then it runs up to a day of Life before it shows anything, which I'd guess takes up to half a minute.

## New rules

The board is a list of live cells in row-major order, and a rule is a table.

- **Rules with eight neighbors** (`Rule` in `src/cells.h`): 512 entries, one for each way a 3 × 3 square can look. `lifeLike("B36/S23")` fills one in from the usual notation. Any other rule is a loop, or a list, that fills in the same table.
- **Rules on 2 × 2 blocks** (`BlockRule`): 16 entries for even generations and 16 for odd ones. Critters is there, with every other generation inverted so the background stays dark.

Entry 0 has to be 0 in both, so that empty space stays empty and the list stays short.

## Files

| File | What it is |
|---|---|
| `src/cells.h` | The cell list, the two kinds of rule, and the RLE reader. It knows nothing about clocks or panels. |
| `src/clock.h`, `src/pattern.h` | The clock: its pattern, and which generation shows which time. |
| `src/main.cpp` | The program for the chip: Wi-Fi, the time, the panel. |
| `src/settings.h` | Time zone, brightness, night hours, color. |
| `src/text.h` | Draws the board as text. |
| `pc/panel.cpp`, `pc/test.cpp` | The panel in a terminal, and the checks. |

The M-1's pins are from [ESPHome](https://github.com/esphome/esphome), and the panel is driven by [ESP32-HUB75-MatrixPanel-DMA](https://github.com/mrcodetastic/ESP32-HUB75-MatrixPanel-DMA).

Paul Callahan and Claude.
