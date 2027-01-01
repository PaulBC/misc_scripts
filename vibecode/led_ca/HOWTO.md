# How to build a wall clock that nobody knows is a clock

![The clock as a red LED panel](../life_clock/life-clock-torus-led.png)

This is a 64 × 64 panel of red lights running Conway's Game of Life. To most people it's a pleasant flicker. But the pattern is a 24-hour clock. It counts the time itself, in debris left behind by gliders, and once you know how, you can read the hour and minute off it.

You can see it working before you spend anything. First it runs on your computer, then the real program runs on a simulated chip, and only then do you buy the panel.

> **This is a draft.** Parts 1 and 2 work: on January 1, 2027, the program ran in the emulator on Ubuntu under Windows, and showed the right time to the second. So does the pretend panel. Parts 3 to 5 are from the makers' instructions, and nobody has loaded this onto a real panel yet.

| | What you do | Cost |
|---|---|---|
| [1](#1-see-it-on-your-computer) | See it on your computer | Nothing |
| [2](#2-run-the-real-program-on-a-simulated-chip) | Run the real program on a simulated chip | Nothing |
| [3](#3-buy-the-panel) | Buy the panel | About $65 |
| [4](#4-load-it) | Load it | |
| [5](#5-hang-it) | Hang it | Up to you |

## What you need to start

**Linux**, and being comfortable typing commands. These steps are for Ubuntu or Debian. On other kinds, only the first command is different.

On Windows, you can have Ubuntu inside Windows. Open PowerShell as administrator, run `wsl --install`, restart, and open **Ubuntu** from the Start menu. Everything below goes in that window, except where it says otherwise.

Get the tools and the code:

```sh
sudo apt update && sudo apt install -y git g++ curl python3-venv
git clone https://github.com/PaulBC/misc_scripts
cd misc_scripts/vibecode/led_ca
```

## 1. See it on your computer

```sh
g++ -O2 -std=c++17 -o panel pc/panel.cpp
./panel
```

Make the window at least 64 columns wide and 34 rows tall, or it will scroll in a way that makes you seasick. You should see the clock in red, with the time written below it. The writing is only here, to check your reading. The real one never shows any.

Ctrl-C stops it. To watch it work, run `./panel --speed 60`, which makes a minute pass every second.

### How to read it

![The key: which shapes mean what, and where to look](key.png)

Add up the hours and add up the minutes. An hour of 0 means 12. Nothing in the last box means AM, and a boat means PM.

It runs a little late. After the hour changes, the new one can take four and a half minutes to show up, because the glider carrying it is still on its way.

## 2. Run the real program on a simulated chip

The panel's controller is a small computer called an ESP32-S3. [Its maker's emulator](https://github.com/espressif/esp-emulator) runs the very program you'll load, and gives it simulated Wi-Fi to get the time from. It works on Linux, and on Macs with Apple's own chips.

Install the build tools and the emulator, once:

```sh
python3 -m venv ~/esp && ~/esp/bin/pip install -U platformio
curl -fsSL https://raw.githubusercontent.com/espressif/esp-emulator/main/install.sh | sh
echo 'export PATH="$HOME/esp/bin:$HOME/.local/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc
```

Build it and run it:

```sh
pio run -e emulator
python3 pc/view.py
```

The first build takes a few minutes, since it downloads a compiler. The second command starts the emulator. Then open **http://localhost:8064** in a browser to see the panel. On Windows, your usual Windows browser works.

The panel is dark while the program gets the time and catches up, and then the clock appears. In the shell you'll see what the chip has to say. Ctrl-C there stops it.

The panel also has a web page of its own, for changing what it shows. Here it's at **http://localhost:8065**. Try the buttons, or open **Draw on the panel** and draw, and watch the other page. Drawing on the clock breaks it, but the **Life clock** button brings it back.

If you see that, the program works. What's left is hardware.

### Optional: test the signal on the wires

You don't need this to see the clock working. It's for when you've changed the wiring, the colors or the panel library, or you're curious.

So far the program has handed its picture straight to the browser. On the real thing, a panel library turns the picture into signals for 14 wires, and the panel turns them back into light. This runs the real library, and a pretend panel that decodes what it produces:

```sh
pio run -e emulator_wires
python3 pc/view.py wires
```

It should look the same in the browser. If two wires were swapped or a row were wrong, you would see it. The shell says whether every wire has a signal, and how many times a second the lights would be refreshed. It's a lot of work for the emulator, so **the clock may run slow**, and the shell says by how much. The real chip has hardware for this part.

## 3. Buy the panel

- **[Apollo Automation M-1 LED Matrix](https://apolloautomation.com/products/m-1-led-matrix).** It was $64.99 in January 2027. It's 16 cm (6.3 inches) square and comes in two parts, the panel and a controller that presses onto the back of it.
- **A USB-C power supply** that gives 5 volts at 3 amps, if you don't get one with it.
- **A USB-C cable that carries data**, to load the program. Some only charge.

The controllers sold now are **Rev6**, and the revision is printed on the board. An older one may be Rev4, which has different wiring. Look before you load anything.

## 4. Load it

**Put it together.** Press the controller onto the back of the panel, lining up the power and data connectors. Plug it in, and check that the software it came with lights up the whole panel. Then you know the hardware is good.

**Tell it about your home.** Make a file called `src/private.h` with your Wi-Fi name and password:

```c
#define WIFI_NAME "your network"
#define WIFI_PASSWORD "your password"
```

It has to be a 2.4 GHz network, because this chip can't use 5 GHz. Most home routers have both.

The time zone, brightness and colors can wait, since you can set them from a web page once it's running.

**Put it in loading mode.** Unplug it. Hold down the boot button, the left one, while you plug it into your computer, and then let go.

**Load the program.** In plain Linux:

```sh
pio run -e m1_rev6 -t upload
```

For an older board, use `m1_rev4`. If it says permission denied, run `sudo usermod -aG dialout $USER`, log out and back in, and try again.

On Windows, Ubuntu can't see the USB port without extra setup, so build it there and load it from a browser:

1. Run `pio run -e m1_rev6`, and then `cp .pio/build/m1_rev6/firmware.factory.bin /mnt/c/Users/Public/`
2. In Chrome or Edge, open [Espressif's web loader](https://espressif.github.io/esptool-js/) and connect to the M-1.
3. Choose that file from `C:\Users\Public`, set the flash address to `0x0`, and program it.
4. Delete the copy. **It has your Wi-Fi password in it**, so don't share it, either.

**Start it.** Unplug the panel and plug it in again. It stays dark while it finds the time and catches up, which should only take a few seconds once it's on Wi-Fi. Then the pattern appears, and that's your clock.

**Set it up.** On a phone or computer on the same Wi-Fi, open **http://led-ca.local**. Pick your time zone and the brightness there. If that address doesn't work, look in your router's list of devices for its number, and open that. Anyone on your Wi-Fi can use this page, so never open it to the internet.

### If something is wrong

| What you see | What to try |
|---|---|
| Dark for more than two minutes | Check the Wi-Fi name and password, and that the network is 2.4 GHz. To see whether the panel works at all, choose the Critters weave on the web page. If you can't reach that, set `SHOW` to `"weave"` in `src/settings.h` and load it again. That one doesn't need the time. |
| Half the panel, or a scramble | Check the revision on the board, and that you built for that one. |
| Dark, even with the weave, or washed-out colors | The panel may have a different kind of chip on it. There's a note about that in `src/main.cpp`, next to `cfg.clkphase`. |
| Stray lines | Press the controller firmly onto the panel again. |
| The wrong hour | Check the time zone on the web page. |
| You want the original software back | Apollo's [instructions](https://wiki.apolloautomation.com/products/m1/troubleshooting/m1-reflash/) put it back from a web browser. |

## 5. Hang it

The panel alone looks like electronics. What's in front of it is what makes it look like something else.

- **Frame.** Use a deep shadow box, with room behind for the controller and a way out for the cord. If you have a 3D printer, Apollo has [frames to print](https://www.printables.com/model/1361828-apollo-automation-m-1-led-matrix-wall-panels-hub75).
- **Front.** Try tracing paper, frosted acrylic and smoked acrylic, a few millimeters in front of the lights. That spreads each one into a soft dot.
- **Mat.** Black matboard around the panel hides its edges.
- **Brightness.** These panels are made to be bright. Turn it down on the web page until it looks like an object and not a screen.
- **Air.** Leave openings in the back, and keep the power supply outside the frame.

Print [the key](key.png) as a small card and put it behind the frame. Don't tell anyone it's a clock. When somebody asks, hand them the card.

## It isn't only a clock

Its web page can also run Critters, four-color Life, WireWorld, or any rule and pattern you paste in from Golly. There's a button to go back to the clock. The [README](README.md#your-own-rules-and-patterns) says which rules it knows.

---

By Paul Callahan and Claude. The clock uses a gun by Caleb R. Hilton and glider reflectors by Tanner Jacobi. [More about how it works](../life_clock/README.md).
