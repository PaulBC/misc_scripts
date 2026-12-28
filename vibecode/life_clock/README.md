# Life clock

A twelve-hour clock made from a single oscillator in Conway's Game of Life. Run it at one generation per second and it repeats after exactly 43,200 generations, which is twelve hours.

![The labeled clock at 11:55:12, with the key to its digits](life-clock-labeled.png)

To see it running without Golly, open [`../life-clock.html`](../life-clock.html), a web page that sets it to the current time and reads the time from the cells.

## Quick start in Golly

1. Open `life-clock-compact-labeled.rle`.
2. Choose **File > Run Script...** and pick `set-life-clock.lua`. Type a time such as `04:12:36`. The box starts out filled with the current time.
3. In **Preferences > Control**, set the minimum delay to 1000 ms. You only need to do this once.
4. With the step exponent at 0, press **Slower** once, then start generating.

The delay is added to the time Golly spends computing and drawing, so the clock may slowly fall behind. Run `set-life-clock.lua` again to correct it, or use `run-life-clock.lua` instead of steps 2 to 4. That script sets the clock to the current time and keeps pace with the computer's clock until you press Escape. It needs Golly 3.3 or later.

## Running the scripts

Golly has Lua built in, so there is nothing to install. A script is just a file that you open from Golly, and it can stay in this folder. Open one of the clock patterns first, then use any of these:

- **From the menu:** choose **File > Run Script...** and pick the `.lua` file. After that it is also listed under **File > Run Recent**.
- **From the file panel:** choose **File > Set Folder...** and pick this folder, then turn on **File > Show Files**. Clicking a pattern opens it, and clicking a script runs it.
- **With a key:** assign a shortcut to the script in **Preferences > Keyboard**.

To stop a running script, press Escape. `set-life-clock.lua` finishes by itself. `run-life-clock.lua` runs until you stop it.

## Reading the time

The labeled version uses the LifeHistory rule. Green cells are the clock. Red cells are labels and don't affect it. Blue marks every cell that is ever alive, so it shows the paths the gliders take.

Each counter has a small shape that stands for a number. Find the shape in the key on the right, then add:

- **Minutes:** `1 MIN` + `3 MIN` + `12 MIN`
- **Hours:** `1 HR` + `4 HR`, where 0 means 12
- **Seconds:** the glider gun repeats every 60 generations, so it is the second hand. It is an animation, not a digit.

A few things to know:

- A counter that is in the middle of a reaction already counts as its next number.
- An empty box is a real value. The `12 MIN` counter shows no extra shape when it means 12.
- The hour changes late, because the carry has to travel down the chain. It is about a minute and a half late, or about three minutes at 12, 4 and 8 o'clock.

## Time by generation

Both compact files start at 11:55:12, a quiet moment when only the gun is moving. For those files:

    generation = seconds since 12:00:00, plus 288

Subtract 43,200 if the result is that large. For 4:12:36 this gives 4 × 3600 + 12 × 60 + 36 + 288 = 15,444.

## How it works

A period-60 glider gun fires one glider a minute into a chain of pulse dividers. Each divider lets every third, fourth or fifth glider through and changes shape as it counts:

    60 × (3 × 4 × 5) × (4 × 3) = 43,200

The dividers do two jobs. They divide the stream, and the debris each one leaves behind is the digit you read.

Reactions take longer to finish on some steps than on others, but the glider that starts each one arrives on schedule. So the path lengths are chosen to make the gliders arrive together, and a digit is taken to change when its glider arrives. Read that way, all the minute digits change within four seconds of the true minute.

The divide-by-five needs gliders at least 72 generations apart, so it can't come first in the chain.

## The versions

| File | Box | Generations per second | Period | Notes |
| --- | --- | --- | --- | --- |
| `life-clock-compact-labeled.rle` | 90 × 70 | 1 | 43,200 | The compact clock with labels and a key (179 × 123 in all). Start here. |
| `life-clock-compact-p43200.rle` | 90 × 70 | 1 | 43,200 | The same clock without labels. |
| `life-clock-smallest-p43200.rle` | 92 × 61 | 1 | 43,200 | A little smaller, but the minute digits don't change in step, so it is harder to read. |
| `life-clock-hms-p5184000.rle` | 206 × 130 | 120 | 5,184,000 | Hours, minutes and seconds are all digits. |
| `life-clock-track-p43200.rle` | 125 × 161 | 1 | 43,200 | The first version. One glider circles a 900-generation track, so each lap is a quarter of an hour. |

The last three start at 12:00:00. The two scripts work with all five files.

**The track clock** came first. Its counters show the quarter and the hour, and the minutes are only a position on the track: 900 × 4 × 4 × 3 = 43,200.

**The hours, minutes and seconds clock** gives every unit its own dividers: 3, 5 and 4 for seconds, the same for minutes, and 3 and 4 for hours. A counter needs time to react, so it can't take a glider every generation. This one runs 120 generations per second to leave room for that. It is too fast for Golly's delay setting, so use `run-life-clock.lua`.

**The compact clock** drops the separate seconds counters and lets the gun be the second hand, which brings the speed back to one generation per second.

Each pattern was simulated for its full period and returns to its starting state exactly. The scripts were tested against a stand-in for Golly's scripting commands.

## Credits

Idea and design direction by Paul Callahan. Patterns, layout search and scripts by Claude (Anthropic).

The components are other people's discoveries, taken from [LifeWiki](https://conwaylife.com/wiki/):

- Period-60 glider gun: Caleb R. Hilton
- Tremi-Snark (divide by 3) and quadri-Snark (divide by 4): Tanner Jacobi
- Stable divide-by-5: from the LifeWiki page on the [quinti-Snark](https://conwaylife.com/wiki/Quinti-Snark)
- Semi-Snark (divide by 2, in the hours, minutes and seconds clock): Guam
- Snark (in the track clock): Mike Playle
- Scorbie Splitter (in the track clock): praosylen and Dongook Lee
