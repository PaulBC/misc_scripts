"""When to load the second color for a two-color print, on a printer with one nozzle and a long filament path.

    python filament_switch.py model.gx 3                     the second color starts 3 mm up
    python filament_switch.py model.gx 3 --lead-cm 40        with 40 cm from the feed to the nozzle
    python filament_switch.py model.gx --loaded 38 --saw 16.5
        what is the lead, if you loaded while it showed 38 and the color came out halfway through layer 16?

New filament comes out only after the printer has used up what is already between the feed and the nozzle. That is
a length, not a time, so this adds up the filament in the file.

The answer is in minutes left, as the printer shows them. On a FlashForge Adventurer 3 Pro 2 the countdown seems to
follow how much of the file has been read, not real time, so that is how it is worked out here. It drops the
fraction: 38 shows from 39 minutes left down to 38, and 0 for the whole last minute. If yours is different, go by
the layers. Reads FlashForge .gx files and plain G-code. Plain Python."""
import argparse
import re
import struct
from bisect import bisect_left
from pathlib import Path


def read(path):
    """The G-code lines, and the slicer's time for the job in minutes if the file has one."""
    data = Path(path).read_bytes()
    if not data.startswith(b"xgcode"):
        return data.decode("latin1").splitlines(True), None
    start, seconds = struct.unpack_from("<2I", data, 24)
    return data[start:].decode("latin1").splitlines(True), seconds/60 or None


def trace(lines):
    """For every line, the filament used so far in mm and the part of the file read. Also where each layer starts."""
    x = y = z = e = used = most = 0.0
    absolute = absolute_e = True
    size, done = sum(map(len, lines)), 0
    curve, read_part, layers, top = [], [], [], None
    for line in lines:
        code, _, rest = line.split(";")[0].strip().partition(" ")
        a = {k: float(v) for k, v in re.findall(r"([XYZE])\s*(-?\d*\.?\d+)", rest)}
        if code in ("G90", "G91"):
            absolute = absolute_e = code == "G90"
        elif code in ("M82", "M83"):
            absolute_e = code == "M82"
        elif code == "G92":
            x, y, z, e = a.get("X", x), a.get("Y", y), a.get("Z", z), a.get("E", e)
        elif code in ("G0", "G1"):
            new = [a.get(k, old) if absolute else old + a.get(k, 0) for k, old in (("X", x), ("Y", y), ("Z", z))]
            push = (a["E"] - e if absolute_e else a["E"]) if "E" in a else 0.0
            if push > 0 and new[:2] != [x, y] and (top is None or new[2] > top + 1e-6):
                top = new[2]
                layers.append((top, most))
            used += push
            most = max(most, used)  # pulling back and pushing the same filament again is not use
            x, y, z = new
            e += push
        done += len(line)
        curve.append(most)
        read_part.append(done/size)
    return curve, read_part, layers


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", help="a sliced job, .gx or G-code")
    ap.add_argument("height", type=float, nargs="?", help="where the second color starts, in mm from the bottom")
    ap.add_argument("--lead-cm", type=float, default=55, help="filament between the feed and the nozzle (default 55)")
    ap.add_argument("--minutes", type=float, help="length of the job, if the file doesn't say or the printer differs")
    ap.add_argument("--loaded", type=float, help="to find the lead: what the printer showed when you loaded")
    ap.add_argument("--saw", type=float, help="and the layer where the color showed, such as 16.5")
    a = ap.parse_args()
    lines, minutes = read(a.file)
    minutes = a.minutes or minutes
    curve, read_part, layers = trace(lines)
    if not layers:
        ap.error("found no printing moves in this file")
    if not minutes:
        ap.error("this file doesn't say how long the job is; give --minutes")
    count, total = len(layers), curve[-1]
    starts = [used for _, used in layers] + [total]

    def used_at(left):  # filament used when the printer shows this many minutes left
        return curve[min(bisect_left(read_part, 1 - left/minutes), len(curve) - 1)]

    def left_at(used):
        return minutes*(1 - read_part[bisect_left(curve, used - 1e-6)])

    def layer_at(used):  # 16.5 is halfway through layer 16
        i = max(i for i in range(count) if starts[i] <= used + 1e-6)
        return i + 1 + (used - starts[i])/(starts[i+1] - starts[i])

    if (a.loaded is None) != (a.saw is None):
        ap.error("--loaded and --saw go together")
    if a.saw is not None:
        if not (0 < a.loaded < minutes and 1 <= a.saw < count + 1):
            ap.error("--loaded has to be within the job, and --saw one of its %d layers" % count)
        i = int(a.saw)
        seen = starts[i-1] + (a.saw - i)*(starts[i] - starts[i-1])
        low, high = (seen - used_at(a.loaded))/10, (seen - used_at(min(a.loaded + 1, minutes)))/10
        print("Your lead is %.0f to %.0f cm: %.0f if you loaded just as it changed to %g, %.0f if just before "
              "it changed to %g." % (low, high, high, a.loaded, low, a.loaded - 1))
        return

    if a.height is None:
        ap.error("give the height where the second color starts, in mm from the bottom")
    tops = [0.0] + [z for z, _ in layers]
    first = next((i for i in range(count) if (tops[i] + tops[i+1])/2 > a.height), count)  # by the middle, as slicers do
    if not 0 < first < count:
        ap.error("the second color has to start above the first layer and below the top, %g mm" % tops[-1])
    lead, target = a.lead_cm*10, starts[first]
    print("%d layers, %.0f cm of filament, %.0f minutes. The second color starts at layer %d, %g mm up.\n" % (
        count, total/10, minutes, first + 1, round(tops[first], 3)))
    if target < lead:
        ap.error("the part below that uses only %.0f cm, less than the lead. Print more copies at once" % (target/10))
    best = int(left_at(target - lead))  # the first whole minute that is not too early
    if best < 1 or used_at(best) + lead >= total:
        ap.error("no whole minute works; load at layer %.1f" % layer_at(target - lead))

    def shows(used):
        out = used + lead
        return "never" if out >= total else "%.1f" % layer_at(out)

    print("Layer   Top, mm   Starts at, min left   Filament used, cm   Load then: color shows at")
    for i in range(count):
        mark = "  <-- second color starts" if i == first else ""
        print("%5d %9.1f %21.1f %19.1f %27s%s" % (
            i + 1, layers[i][0], left_at(starts[i]), starts[i]/10,
            shows(starts[i]), mark))
    print("\nAround the switch, as the display changes:\n\nChanges to   At layer   Load then: color shows at")
    for left in range(min(best + 3, int(minutes)), max(best - 6, 0), -1):
        used = used_at(left)
        note = "  too early" if used + lead < target - 1e-6 else "  <-- load here" if left == best else ""
        print("%10d %10.1f %27s%s" % (left - 1, layer_at(used), shows(used), note))
    print("\nThe decimals say how far through a layer: %d.5 is halfway through layer %d." % (first + 1, first + 1))
    at = layer_at(used_at(best))
    print("\nLOAD WHEN THE DISPLAY CHANGES FROM %d TO %d MINUTES LEFT, about %d%% through layer %d of %d." % (
        best, best - 1, round(100*(at % 1), -1), at, count))
    print("The new color should show at layer %s, as a blend at first." % shows(used_at(best)))


if __name__ == "__main__":
    main()
