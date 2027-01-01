#!/usr/bin/env python3
"""Show the panel in a browser, as LEDs.

Put the program to run after it, and then open http://localhost:8064

    python3 pc/view.py                      the firmware, in Espressif's emulator
    python3 pc/view.py wires                the same, decoded from the signal on the M-1's wires
    python3 pc/view.py ./panel --lines      the PC version (add a show, such as weave)

Anything else the program prints goes to this window. Ctrl-C stops both.
"""
import http.server
import os
import re
import subprocess
import sys
import threading
import time

PORT = 8064
PAGE_PORT = 8065                                     # the panel's own web page, when the firmware is running
FIRMWARE = {"": "emulator", "wires": "emulator_wires"}

PAGE = rb"""<!DOCTYPE html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>LED CA</title>
<style>
  html, body { height: 100%; margin: 0; background: #0c0a0a; }
  body { display: grid; place-items: center; }
  canvas { width: min(94vw, 94vh); aspect-ratio: 1; border-radius: 6px; }
</style>
<canvas id="c" role="img" aria-label="A 64 by 64 panel of lights"></canvas>
<script>
const N = 64, c = document.getElementById('c'), g = c.getContext('2d');
// What each of the three lights in a dot looks like: its edge, its face, its middle, and its glow.
const LOOKS = [[238,36,16], [255,66,38], [255,138,102], [255,42,20]].map(red => [red, [red[1], red[0], red[1]], [red[2], red[1] + 30, 255]]);
const sprites = new Map();
function sprite(r, g, b) {                           // each is a share of the panel's brightest, 0 to 1
  // a quarter of full power already looks bright, and eyes even out the rest
  const eye = v => Math.min(1, (v * 4) ** 0.45), power = [eye(r), eye(g), eye(b)];
  const key = power.map(v => Math.round(v * 40)).join();
  if (!sprites.has(key)) {
    const most = Math.max(...power), mix = look => [0, 1, 2].map(k => Math.min(255, Math.round(look.reduce((sum, c, i) => sum + c[k] * power[i] / most, 0))));
    const [edge, face, middle, glow] = LOOKS.map(mix), p = document.createElement('canvas'), q = p.getContext('2d');
    p.width = p.height = 128;
    q.globalAlpha = most;
    const halo = q.createRadialGradient(64, 64, 26, 64, 64, 64);
    halo.addColorStop(0, `rgba(${glow},.4)`); halo.addColorStop(1, `rgba(${glow},0)`); q.fillStyle = halo; q.fillRect(0, 0, 128, 128);
    const disk = q.createRadialGradient(64, 64, 0, 64, 64, 26);
    disk.addColorStop(0, `rgb(${middle})`); disk.addColorStop(0.55, `rgb(${face})`); disk.addColorStop(1, `rgb(${edge})`);
    q.fillStyle = disk; q.beginPath(); q.arc(64, 64, 26, 0, 7); q.fill();
    sprites.set(key, p);
  }
  return sprites.get(key);
}
let line = '';
function dots(draw) {                                // a period is dark, and anything else is rrggbb
  for (let i = 0, p = 0; i < N * N && p < line.length; i++) {
    if (line[p] === '.') { p++; continue; }
    draw(i, ...[0, 2, 4].map(k => (parseInt(line.substr(p + k, 2), 16) / 255) ** 2));
    p += 6;
  }
}
function paint() {
  const n = c.width = c.height = Math.round(c.clientWidth * Math.min(devicePixelRatio || 1, 2)), z = n / (N + 2);
  g.fillStyle = '#0a0606'; g.fillRect(0, 0, n, n);
  g.fillStyle = '#211312';
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { g.beginPath(); g.arc((x + 1.5) * z, (y + 1.5) * z, 0.4 * z, 0, 7); g.fill(); }
  dots((i, red, green, blue) => g.drawImage(sprite(red, green, blue), (i % N + 0.5) * z, ((i >> 6) + 0.5) * z, 2 * z, 2 * z));
}
new EventSource('pictures').onmessage = e => { line = e.data; paint(); };
addEventListener('resize', paint); paint();
</script>
</html>
"""

news = threading.Condition()
latest = [0, ""]                                     # how many pictures so far, and the last one


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/pictures":
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            seen = 0
            try:
                while True:
                    with news:
                        news.wait_for(lambda: latest[0] > seen, timeout=10)
                        fresh, (seen, text) = latest[0] > seen, latest
                    self.wfile.write(f"data: {text}\n\n".encode() if fresh else b": still here\n\n")
                    self.wfile.flush()
            except OSError:
                return                               # the page was closed
        elif self.path == "/":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(PAGE)))
            self.end_headers()
            self.wfile.write(PAGE)
        else:
            self.send_error(404)

    def log_message(self, *_):
        pass


def compare(chip, last):
    """Say so when the chip's clock has moved against this computer's. Returns what was last said."""
    off = chip / 1000 - time.time()
    if last is not None and abs(off - last) < 2:
        return last
    how = "right" if abs(off) < 1 else f"{abs(off):.1f} seconds {'ahead' if off > 0 else 'behind'}"
    print(f"{time.strftime('%H:%M:%S')}  The chip's clock is {how}, by this computer's.", flush=True)
    return off


def main():
    command = sys.argv[1:] or [""]
    if command[0] in ("-h", "--help"):
        sys.exit(__doc__)
    if command[0] in FIRMWARE:
        build = FIRMWARE[command[0]]
        firmware = f".pio/build/{build}/firmware.factory.bin"
        if not os.path.exists(firmware):
            sys.exit(f"That firmware isn't here yet. From the led_ca folder, run: pio run -e {build}")
        command = ["esp-emu", "--chip", "esp32s3", "--firmware", firmware,
                   "--net", f"user,hostfwd=tcp:127.0.0.1:{PAGE_PORT}-:80"]
    try:
        # only this computer can see the page
        server = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    except OSError:
        sys.exit(f"Port {PORT} is busy. Is this already running in another window?")
    server.daemon_threads = True
    try:
        program = subprocess.Popen(command, stdout=subprocess.PIPE)
    except FileNotFoundError:
        sys.exit(f"I can't find {command[0]}.")
    threading.Thread(target=server.serve_forever, daemon=True).start()
    print(f"Open http://localhost:{PORT} in a browser. Ctrl-C here stops it.", flush=True)
    if command[0] == "esp-emu":
        print(f"The panel's own page, to change what it shows, is http://localhost:{PAGE_PORT} once it has started.", flush=True)
    off = None
    try:
        for raw in program.stdout:
            text = raw.decode(errors="replace").rstrip("\r\n")
            if re.fullmatch(r"TIME \d{13}", text):
                off = compare(int(text[5:]), off)
                continue
            found = re.search(r"LIGHT ([.0-9a-f]{4096,})$", text)
            if found:
                with news:
                    latest[:] = latest[0] + 1, found[1]
                    news.notify_all()
            else:
                print(text, flush=True)
        print("The program has stopped.")
    except KeyboardInterrupt:
        print()
    finally:
        if program.poll() is None:
            program.terminate()


if __name__ == "__main__":
    main()
