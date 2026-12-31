# Life clock

Clocks made from a single oscillator in Conway's Game of Life. Run one at one generation per second and it keeps time. The five main clocks have an AM/PM box and repeat after exactly 86,400 generations, which is 24 hours. The earlier ones repeat after twelve hours.

![The horseshoe clock at 11:50:11 AM, with the key to its digits](life-clock-horseshoe-labeled.png)

There are five to start with:

- **The horseshoe** (`life-clock-horseshoe-labeled.rle`, above) is 70 × 75. The digits curl round the glider gun: up the right side through the minutes, then across the top through the hours to AM/PM. Like a clock face, it counts single minutes, then fives, then quarter hours.
- **The torus clock** (`life-clock-torus-p86400.rle`) fits a 64 × 64 board whose edges wrap round, so it would fill a 64 × 64 LED panel exactly. See [On a torus](#on-a-torus).
- **The bowtie** (`life-clock-bowtie-labeled.rle`) is 100 × 43. It reads the same way, though its shapes are different. The hours are on the left and the minutes on the right, with a narrow waist between them. It used to be called the legible clock.
- **The minimal clock** (`life-clock-minimal-labeled.rle`) is 54 × 79, or 4,266 cells, the smallest found so far whose digits can be read. The bowtie is close behind, at 4,300.
- **The six-box clock** (`life-clock-six-boxes-labeled.rle`) is 114 × 46. It divides by 4 where the others divide by 2 twice, so there are six boxes to read instead of eight, and one of them gives the quarter hour. Left to right the digits go from biggest to smallest, like a written number, except that AM/PM sits up above the hours. The hour also changes sooner: 113 seconds late at worst, against 143 on the horseshoe and 197 on the bowtie. The catch is that some of its shapes are harder to tell apart.

Each also comes without labels, as `...-p86400.rle`. The torus clock comes only that way, with a labeled picture. Everything made along the way is kept too, and [described below](#all-the-versions).

To see any of them running without Golly, open [`../life-clock.html`](../life-clock.html), a web page that sets it to the current time and reads the time from the cells. The page allows for carries that are still on their way, so its reading is right every second of the day.

The page can also show any of them as a red LED panel.

## Quick start in Golly

1. Open `life-clock-horseshoe-labeled.rle`.
2. Choose **File > Run Script...** and pick `set-life-clock.lua`. Type a time such as `4:12:36 PM` or `16:12:36`. The box starts out filled with the current time.
3. In **Preferences > Control**, set the minimum delay to 1000 ms. You only need to do this once.
4. With the step exponent at 0, press **Slower** once, then start generating.

The delay is added to the time Golly spends computing and drawing, so the clock may slowly fall behind. Run `set-life-clock.lua` again to correct it, or use `run-life-clock.lua` instead of steps 2 to 4. That script sets the clock to the current time and keeps pace with the computer's clock until you press Escape. It needs Golly 3.3 or later.

The scripts read a clock's speed and starting time from its comments, so they work with any file here that is set to a time of day, including the faster ones.

## Running the scripts

Golly has Lua built in, so there is nothing to install. A script is just a file that you open from Golly, and it can stay in this folder. Open one of the clock patterns first, then use any of these:

- **From the menu:** choose **File > Run Script...** and pick the `.lua` file. After that it is also listed under **File > Run Recent**.
- **From the file panel:** choose **File > Set Folder...** and pick this folder, then turn on **File > Show Files**. Clicking a pattern opens it, and clicking a script runs it.
- **With a key:** assign a shortcut to the script in **Preferences > Keyboard**.

To stop a running script, press Escape. `set-life-clock.lua` finishes by itself. `run-life-clock.lua` runs until you stop it.

## Reading the time

The labeled files use the LifeHistory rule, which Golly and LifeViewer both know. Green cells are the clock. Red cells are markers and don't affect it. Blue marks every cell that is ever alive, so it shows the paths the gliders take.

Each red box on the clock holds one digit: a scrap of debris whose shape and position stand for a number. The same boxes are in the key, and dots say which is which. Hour boxes have dots above and minute boxes have dots below, starting from no dots for the smallest.

| Dots | Horseshoe and bowtie: hours | Horseshoe and bowtie: minutes | Minimal: hours | Minimal: minutes |
| --- | --- | --- | --- | --- |
| none | 0, 1, 2 | 0 to 4 | 0, 1 | 0 to 4 |
| one | 0, 3 | 0, 5, 10 | 0, 2, 4 | 0, 5 |
| two | 0, 6 | 0, 15 | 0, 6 | 0, 10 |
| three | AM or PM | 0, 30 | AM or PM | 0, 20, 40 |

| Dots | Six boxes: hours | Six boxes: minutes |
| --- | --- | --- |
| none | 0, 1, 2 | 0 to 4 |
| one | 0, 3, 6, 9 | 0, 5, 10 |
| two | AM or PM | 0, 15, 30, 45 |

Find each shape in the key, then add. An hour of 0 means 12. The glider gun repeats every 60 generations, so it is the second hand.

**The boxes with two values are the easy ones: a boat is 0, and a blinker means count it.** The AM/PM box is empty for AM and has a boat for PM. On the horseshoe and the bowtie, the 15 and 30 minute boxes give the quarter hour on their own.

In the picture, the hours are 6 + 3 + 2 = 11 and the minutes are 30 + 15 + 5 + 0 = 50, and the AM/PM box is empty, so it is 11:50 AM.

A few things to know:

- A box that is in the middle of a reaction already counts as its next number.
- The key draws each blinker one way, but on the clock it flips back and forth.
- **Carries are slow.** They travel as gliders, so the bigger digits change late. In the first few minutes of an hour, the hour may still be one behind; if you watch, you can see the carry on its way. The horseshoe reads correctly at 85% of all seconds. Its half-hour box can be 58 seconds late, the hours up to 222 seconds, and AM/PM just over five minutes. The bowtie is right 82% of the time and the minimal clock 79%. The compact clock, listed below, is bigger, but its minute digits change nearly together.

## Time by generation

Every file with a starting time has it in its comments, as "Generation 0 is ...". For the main clocks:

| Clock | Starts at | Generation |
| --- | --- | --- |
| Horseshoe | 11:50:11 AM | seconds since midnight, plus 43,789 |
| Torus | 11:50:06 AM | seconds since midnight, plus 43,794 |
| Bowtie | 11:51:11 AM | seconds since midnight, plus 43,729 |
| Minimal | 11:57:45 AM | seconds since midnight, plus 43,335 |
| Six boxes | 11:50:49 AM | seconds since midnight, plus 43,751 |

Subtract 86,400 if the result is that large. For 4:12:36 PM on the horseshoe this gives 16 × 3600 + 12 × 60 + 36 + 43,789 = 102,145, and then 15,745.

## How it works

A period-60 glider gun fires one glider a minute into a chain of pulse dividers. Each divider passes on every second, third, fourth or fifth glider and changes shape as it counts:

    horseshoe: 60 × (5 × 3 × 2 × 2) × (3 × 2 × 2) × 2 = 86,400      (the bowtie too)
    minimal:   60 × (5 × 2 × 2 × 3) × (2 × 3 × 2) × 2 = 86,400

So the dividers do two jobs. They divide the stream, and the debris each one leaves behind is the digit you read. The state is always there to see, not hidden in the timing of an oscillator.

**AM and PM** come almost free. The last divider sends out one glider every twelve hours, and something has to absorb it. In the older clocks that is an eater. Here it is a boat-bit: a snake, where one glider leaves a boat and the next one removes it, so both are absorbed and the period doubles. It takes little or no extra room. This was Paul's idea.

The divide by 2 turned up while making these clocks. A glider turns a boat into a blinker, and the next one turns it back and sends a glider out. It was found beside a queen bee shuttle, while colliding pairs of shuttles to look for sparks, and [posted on the ConwayLife forums](https://conwaylife.com/forums/viewtopic.php?p=245217#p245217). KtT then used the same reaction with a blocker in place of the shuttle, in a [smaller period-128 gun](https://conwaylife.com/forums/viewtopic.php?t=1657&start=1550). That is the version these clocks use. It fits in 10 × 14.

## Moving the parts closer

The program for this is `search/squeeze.py`.

The first bowtie and minimal clocks were laid out from stock parts, each with its usual eaters and other still lifes. The current ones started from those layouts. The search slid the moving parts a few cells at a time and ignored the old still lifes. For each arrangement, a SAT solver looked for new still lifes that hold everything up, in the smallest box it could manage.

- With the moving parts left where they were, the solver showed that no smaller box was possible for either clock, or for the six-box clock.
- Sliding them took the bowtie from 106 × 46 to 100 × 43, and the minimal clock from 55 × 80 to 54 × 79.
- Sliding any one or two parts of either clock by up to two cells gave nothing smaller, but a different arrangement still could. For the minimal clock, that check did not allow two parts to share a still life.

In the bowtie and minimal clocks, only one still life supports two parts: the one beside the AM/PM box on the bowtie.

### A better shape

A small bounding box doesn't make a good shape. The bowtie has two lobes with a thin neck between them, because the search was told to keep the hours and minutes on opposite sides of a straight gap. The horseshoe came from asking for something else: a small convex hull around every cell that is ever alive, no big holes, not too long and thin, and each group of digits clustered together. The divider order stayed the same.

| | Bowtie | Horseshoe |
| --- | --- | --- |
| Box | 100 × 43 | 70 × 75 |
| Longest distance across | 103 | 86 |
| Largest empty circle inside, radius | 8.0 | 7.0 |
| Area of the hull | 4,051 | 4,032 |
| Part of the hull ever used | 37% | 38% |

So it is much rounder, but not really any fuller. The 0 to 4 minute box is still away from the other minutes, because the divide by 5 sits next to the gun. Several searches from different starting layouts ended up with this same arrangement. The program with this scoring is not included.

## On a torus

![The torus clock as it would look on a 64 by 64 LED panel](life-clock-torus-led.png)

LED panels often come as 64 × 64, and none of the clocks above fit one. This one does, because the board wraps round: whatever leaves one edge comes back on the opposite edge. Its rule is `B3/S23:T64,64`, plain Life on a 64 × 64 torus. Golly and LifeViewer both know that notation.

Gliders, sparkers and still lifes may cross the edges. The gun, the digits and the AM/PM box may not, so everything you read is in one piece. The minutes divide by 5, 3, 2 and 2, as on the horseshoe, and the hours by 2, 3 and 2:

![The torus clock at 11:50:06 AM, with its digits boxed and a key](life-clock-torus-labeled.png)

The hours are 6 + 4 + 1 = 11 and the minutes are 30 + 15 + 5 + 0 = 50. In the boxes with two values a boat is 0 and a blinker means count it, as before.

It reads correctly 82% of the time, against 85% for the horseshoe. The half-hour box can be 66 seconds late, the hours up to 272 seconds, and AM/PM 327 seconds.

The rule matters. On an ordinary unbounded board, the gliders that should wrap round fly away and the clock breaks. The program that found this layout is not included.

## Running it faster

The hour changes late because its carry has to cross the clock as gliders. That takes a fixed number of generations, so running the clock faster makes it shorter in seconds. The gun still has to send one glider a minute, so a clock at 16 generations per second needs a period-960 gun.

`more/life-clock-16x-labeled.rle` does this. It has the same dividers as the horseshoe and the bowtie and reads the same way, though some shapes in its key are different.

| | Horseshoe | Bowtie | 16 generations per second |
| --- | --- | --- | --- |
| Box | 70 × 75 | 100 × 43 | 79 × 68 |
| Reads correctly | 85% of the time | 82% | 96% |
| Hour late, at worst | 143 seconds | 197 seconds | 21 seconds |
| AM/PM late, at worst | 306 seconds | 318 seconds | 31 seconds |

Its gun is 49 × 27. A period-30 stream passes a period-64 oscillator, and one glider in 32 gets through. That makes it small, but it also means the seconds are only in how the two parts line up, which can't be read by eye. The minutes, hours and AM/PM are debris as usual.

There is another way to get there: put divide-by-2s after the period-60 gun. Each one doubles the speed, adds about nine columns to a strip 28 rows tall, and is a boat or a blinker, so the seconds could be read in binary. These are the smallest found in a few minutes of searching, each with an eater to stop its output. None of them is in a clock yet.

| Generations per second | Period | Gun and divide-by-2s | Smallest gun we know of |
| --- | --- | --- | --- |
| 4 | 240 | 29 × 46 | 35 × 33 |
| 8 | 480 | 60 × 28 | 1,680 cells |
| 16 | 960 | 69 × 28 | 49 × 27 (`reactions/gun-p960.rle`) |
| 32 | 1920 | 78 × 28 | 55 × 27 (`reactions/gun-p1920.rle`) |
| 64 | 3840 | 87 × 28 | |

The last column has two guns from Catagolue, sent by Paul Callahan. The ones for periods 240 and 480 are from a May 2019 copy of the [glider gun collection](https://conwaylife.com/wiki/Dieter_and_Peter%27s_glider_gun_collection) that Dietrich Leithner and Peter Rott started. There may be smaller ones by now.

### Would faster signals help?

Not at this size. In the bowtie, gliders spend only about 125 generations flying between dividers along the whole chain. Most of the delay is the dividers reacting.

- **Lightweight spaceships** move at c/2, but only across or up and down. There they take 2 generations per cell, against 4 for a zigzagging glider. Along a diagonal it's a tie. The longest hop after the divide by 5 is about 17 cells, so the most to be saved is 34 generations, before counting a converter at each end. The [smallest stable glider-to-LWSS converter](https://conwaylife.com/wiki/G-to-LWSS_(2023)) is 39 × 30. The bottom device in `reactions/queen-bee-devices.rle` does the same job in 24 × 30.
- **[Wires](https://conwaylife.com/wiki/Wire)** carry signals at 2c/3, but getting a signal back out takes far more machinery than a clock has.
- **Lightspeed signals** along a chain of beehives exist too. The [original telegraph](https://conwaylife.com/wiki/Telegraph) is 9,108 × 3,469.

Splitting a signal in two looks more useful than speeding it up. If the hours had their own divide by 60, set to run slightly ahead, the hour could change on time. Nobody has built that here.

## What counts as a clock

Any oscillator with period 86,400 comes back to the same state once a day, but that doesn't make it a clock you can read. Nor would a set of small oscillators whose periods multiply to 86,400, where you would need the phase of every one, and the Chinese remainder theorem, to work out the time. These clocks aim for two things:

1. **Separate.** The second, minute, hour and AM/PM can each be read from its own part of the pattern, and no two parts share a cell.
2. **Persistent.** A part goes on showing the same thing for as long as its value holds, apart from brief reactions and small flickers. A boat or a blinker just sits there.

For the horseshoe, bowtie and minimal clocks, the first was checked at every second of the day. Every cell that is ever alive was assigned to exactly one of four regions. A region passes if its cells alone, with no memory, always give the right value, up to a fixed delay:

| Region | Horseshoe | Bowtie | Minimal |
| --- | --- | --- | --- |
| Second (the gun) | exact | exact | exact |
| Minute | exact | exact | exact |
| Hour | exact, 101 seconds late | exact, 171 seconds late | exact, 149 seconds late |
| AM/PM | exact, 286 seconds late | exact, 317 seconds late | exact, 311 seconds late |

The delays can't be read away. When the hour turns, the carry is still among the minutes, so nothing in the hour region can know about it yet. The second hand is the gun's phase, which is fair, since its value really does change every generation. All of this uses whole regions, including gliders on their way. The boxes alone are enough when nothing is reacting.

The second condition is needed too. Oscillators with periods 64, 27 and 25 repeat together every 43,200 generations, so those three would determine the hour from a region of their own, but nobody could call it a readable hour. The filters clock below fails for a similar reason: part of its time is only in the phase of an oscillator.

## All the versions

"Box" is the size of the clock itself, without labels. All run at one generation per second and repeat after twelve hours unless noted.

**In this folder**

| File | Box | Notes |
| --- | --- | --- |
| `life-clock-horseshoe-labeled.rle`, `life-clock-horseshoe-p86400.rle` | 70 × 75 | The horseshoe, 24 hours. Start here. |
| `life-clock-torus-p86400.rle` | 64 × 64 | The torus clock, 24 hours, on a board that wraps round. Pictures: `life-clock-torus-labeled.png` and `life-clock-torus-led.png`. |
| `life-clock-bowtie-labeled.rle`, `life-clock-bowtie-p86400.rle` | 100 × 43 | The bowtie, 24 hours. Its picture is `life-clock-bowtie-labeled.png`. |
| `life-clock-six-boxes-labeled.rle`, `life-clock-six-boxes-p86400.rle` | 114 × 46 | The six-box clock, 24 hours. `search/layout.py --order 5,3,4,3,4 --ampm --longest 130 --seed 1` finds it in under a minute, and `search/examples/six-boxes.json` is the layout to label with `--mirror`. |
| `life-clock-minimal-labeled.rle`, `life-clock-minimal-p86400.rle` | 54 × 79 | The minimal clock, 24 hours. |
| `life-clock-compact-labeled.rle`, `life-clock-compact-p43200.rle` | 90 × 70 | The previous best, dividing by 3, 4, 5, then 4, 3, with only still parts apart from the gun. The minute digits change within four seconds of the true minute, because the path lengths were chosen to line them up. Its picture is `life-clock-labeled.png`. |
| `life-clock-smallest-p43200.rle` | 92 × 61 | The smallest found with only still parts apart from the gun. The digits don't change in step, so it is harder to read. |
| `life-clock-hms-p5184000.rle` | 206 × 130 | Hours, minutes and seconds are all digits. 120 generations per second, period 5,184,000. Use `run-life-clock.lua`, since it is too fast for Golly's delay setting. |
| `life-clock-track-p43200.rle` | 125 × 161 | The first version. One glider circles a 900-generation track, so each lap is a quarter of an hour, and the minutes are only a position on the track. |

**In [`more/`](more/): other clocks**

| File | Box | Notes |
| --- | --- | --- |
| `life-clock-16x-labeled.rle`, `life-clock-16x-p1382400.rle` | 79 × 68 | Runs at 16 generations per second, 24 hours, period 1,382,400. See [Running it faster](#running-it-faster). In Golly, use `run-life-clock.lua`. Its picture is `life-clock-16x-labeled.png`. |
| `life-clock-bowtie-106x46-labeled.rle`, `life-clock-bowtie-106x46-p86400.rle` | 106 × 46 | The bowtie before its parts were moved closer together, 24 hours. All its still lifes are the usual ones. It is a little more punctual: right 84% of the time, with the hour 157 seconds late at worst. |
| `life-clock-minimal-55x80-labeled.rle`, `life-clock-minimal-55x80-p86400.rle` | 55 × 80 | The minimal clock before its parts were moved closer together, 24 hours. |
| `life-clock-minimal-flipped-labeled.rle`, `life-clock-minimal-flipped-p86400.rle` | 84 × 54 | Work in progress, 24 hours. The minimal clock's dividers with the divide by 5 mirrored, which lets it sit much closer to the gun. At 4,536 cells it is still bigger than the minimal clock, but it was still shrinking when the search stopped. The slack is mostly between the gun and the hours. |
| `life-clock-six-boxes-mold-labeled.rle`, `life-clock-six-boxes-mold-p86400.rle` | 111 × 46 | The six-box clock with a smaller divide by 4, 24 hours. It is three columns narrower and the hour changes slightly sooner (109 seconds late at worst). In return, each divide by 4 has a mold that flickers all the time, right beside the digit box. |
| `life-clock-bowtie-12h-labeled.rle`, `life-clock-bowtie-12h-p43200.rle` | 105 × 46 | The 106 × 46 bowtie without AM/PM. |
| `life-clock-minimal-12h-labeled.rle`, `life-clock-minimal-12h-p43200.rle` | 55 × 80 | The 55 × 80 minimal clock without AM/PM. |
| `life-clock-ring-labeled.rle`, `life-clock-ring-p86400.rle` | 72 × 78 | 24 hours, with AM/PM. The 106 × 46 bowtie with one buckaroo added, which bends the chain into a ring: from the 5-minute box at the top right it runs clockwise through the minutes, the hours and AM/PM. It is nearly square, like the horseshoe, but a little bigger, and the hour changes later (198 seconds late at worst, against 143). |
| `life-clock-divide-by-3-first-labeled.rle`, `life-clock-divide-by-3-first-p86400.rle` | 101 × 49 | 24 hours, with AM/PM. Divides by 3 and then 5, using a divide by 5 that turns the glider 90°. The hour changes sooner than on the horseshoe (77 seconds late at worst, against 143), and the hours and minutes are neatly on separate sides. The minutes are harder to read, though: 0 to 2 in one box, then a multiple of 3 up to 12, then 15 and 30. |
| `life-clock-52x88-labeled.rle`, `life-clock-52x88-p43200.rle` | 52 × 88 | Dividers 3, 4, 5, then 4, 3. The first to use the smaller divide by 5, which has an oscillator in it. |
| `life-clock-shuttle-p43200.rle` | 62 × 100 | Each divide by 4 is two queen bee shuttles with a boat or a blinker beside each. The most to watch. Not set to a time of day. |
| `life-clock-filters-labeled.rle`, `life-clock-filters-p43200.rle` | 72 × 59 | The smallest of all, but not really readable. Two of its halvers are oscillators that delete every other glider, so part of the time is only in their phase. The unlabeled file is not set to a time of day. |
| `life-clock-hms-p2592000.rle` | 171 × 142 | Hours, minutes and seconds at 60 generations per second, period 2,592,000. |
| `life-clock-draft-80x73.rle`, `life-clock-draft-65x103.rle`, `life-clock-draft-65x104.rle` | as named | Drafts from the search that led to the compact clock. |

**In [`more/`](more/): the twelve-hour bowtie and minimal clocks, labeled other ways**

| File | Notes |
| --- | --- |
| `life-clock-bowtie-unflipped-words.rle`, `life-clock-bowtie-unflipped-p43200.rle` | The bowtie as it was found, with the hours on the right. |
| `life-clock-bowtie-words.rle`, `life-clock-minimal-words.rle` | Large boxes around whole dividers, labeled with words. |
| `life-clock-bowtie-gray.rle` | The same labels in LifeHistory's gray state 6. That state kills live cells next to it, so the labels keep clear of every cell that is ever alive. |
| `life-clock-bowtie-solid.rle` | Everything on a solid background that never changes. |
| `life-clock-bowtie-boxes.rle` | The first version with small boxes and dots, with the key on the right. |
| `life-clock-bowtie-color.rle`, `LifeClock.rule` | Hours in amber and minutes in teal. It needs the rule: copy the contents of `LifeClock.rule` and choose **File > Open Clipboard** in Golly. |

**In [`reactions/`](reactions/)**

| File | Notes |
| --- | --- |
| `divide-by-2-blocker.rle` | The boat/blinker divide by 2 with a blocker, 10 × 14. |
| `divide-by-4-blocker.rle` | Two of them in a row, 28 × 16. |
| `divide-by-4-mold.rle` | A quadri-Snark with a mold in place of one catalyst, 25 × 19 instead of 25 × 22. Used in the 111 × 46 six-box clock. |
| `gun-to-divide-by-5-join.rle` | The gun and the divide by 5, two cells closer than in the minimal clock. Where two eaters stood back to back, a pair of still lifes found by a solver holds up both parts. At three cells closer, the solver found nothing that works. No clock uses it yet, because the minimal clock's first divide by 2 is in the way. |
| `divide-by-5-90-degrees.rle` | A divide by 5 that turns the glider 90°, 29 × 36, with a stream of gliders to run through it. It is the quinti-Snark's base and sparker with a period-25 oscillator in place of the two catalysts above them. The gliders must be at least 90 generations apart, so it can't come straight after the period-60 gun. |
| `gun-p960.rle`, `gun-p1920.rle` | Glider guns of period 960 (49 × 27) and 1920 (55 × 27), from Catagolue. |
| `queen-bee-devices.rle` | Three period-30 devices: the divide by 2 as it was first found, beside a queen bee shuttle (10 × 26); two colliding shuttles that turn a glider 90°; and two that turn a glider into a lightweight spaceship. |
| `divide-by-4-shuttles.rle` | The shuttle version of the divide by 2, twice, which makes a two-digit binary counter. |

Every clock was simulated for its full period and returns to its starting state exactly. All those that run at one generation per second were also run through `search/check.c`, which shares no code with the search. The torus clock is the exception, since that program has no torus. It was run for a day in Golly's own engine instead, using the command-line version, `bgolly`. The Golly scripts were tested against a stand-in for Golly's scripting commands.

## The search software

[`search/`](search/) has the programs that lay out the clocks, set them to a time and label them. It has its own [README](search/README.md). In short:

    python layout.py --order 5,2,2,3,2,3,2 --ampm --seconds 300 --seed 2 --out my-clock
    python label.py my-clock.json --out my-clock

`search/collisions/` has the searches that found the divide by 2. `search/squeeze.py` makes a finished clock smaller by moving its parts closer, and `search/layout960.py` lays out clocks that run at 16 generations per second.

## Credits

Idea and design direction by Paul Callahan. Patterns, layout search and scripts by Claude (Anthropic).

The components are mostly other people's discoveries, taken from [LifeWiki](https://conwaylife.com/wiki/) and the [ConwayLife forums](https://conwaylife.com/forums/):

- Boat/blinker divide by 2: Paul Callahan and Claude, December 2026
- Using a blocker as its sparker: KtT
- Blocker: Robert Wainwright
- Quinti-Snark (divide by 5, in the newer clocks): Tanner Jacobi
- Quadri-Snark with a mold (in the 111 × 46 six-box clock): from a period-300 gun on [Catagolue](https://catagolue.hatsya.com/), sent by Paul Callahan. Who first put the mold there isn't known here.
- Fitting the clock to a 64 × 64 LED panel, and letting sparkers cross the edges: Paul Callahan's idea
- The join between the gun and the divide by 5: spotted by Paul Callahan
- 90° version of the quinti-Snark (in the divide-by-3-first clock): found with Claude from Paul Callahan's idea of replacing the two catalysts above the base, December 2026
- 30P25, the period-25 oscillator in it: Charity Engine, May 2022 (from Golly's oscillator collection)
- Rich's p16 (in the filters clock): Rich Holmes
- Queen bee shuttle (in the shuttle clock and the ring clock): Bill Gosper
- Buckaroo, a shuttle that turns gliders (in the ring clock): Dave Buckingham
- Adding a part just to change a glider's path: Paul Callahan's idea
- Period-60 glider gun: Caleb R. Hilton
- Period-960 and period-1920 glider guns: from [Catagolue](https://catagolue.hatsya.com/), sent by Paul Callahan, with no discoverer given
- Running the clock faster to shorten the delays: Paul Callahan's idea
- Tremi-Snark (divide by 3) and quadri-Snark (divide by 4): Tanner Jacobi
- Stable divide-by-5: from the LifeWiki page on the [quinti-Snark](https://conwaylife.com/wiki/Quinti-Snark)
- Semi-Snark (divide by 2, in the hours, minutes and seconds clock): Guam
- Snark (in the track clock): Mike Playle
- Scorbie Splitter (in the track clock): praosylen and Dongook Lee
