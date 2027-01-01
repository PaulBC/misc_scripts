#!/usr/bin/env python3
"""Show the panel in a browser, as red LEDs.

Put the program to run after it, and then open http://localhost:8064

    python3 pc/view.py                      the firmware, in Espressif's emulator
    python3 pc/view.py ./panel --lines      the PC version (add a show, such as weave)

Anything else the program prints goes to this window. Ctrl-C stops both.
"""
import http.server
import os
import re
import subprocess
import sys
import threading

PORT = 8064
EMULATOR = ["esp-emu", "--chip", "esp32s3", "--firmware", ".pio/build/emulator/firmware.factory.bin"]

PAGE = b"""<!DOCTYPE html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>LED CA</title>
<style>
  html, body { height: 100%; margin: 0; background: #0c0a0a; }
  body { display: grid; place-items: center; }
  canvas { width: min(94vw, 94vh); aspect-ratio: 1; border-radius: 6px; }
</style>
<canvas id="c" role="img" aria-label="A 64 by 64 panel of red lights"></canvas>
<script>
const N = 64, c = document.getElementById('c'), g = c.getContext('2d');
const picture = (n, draw) => { const p = document.createElement('canvas'); p.width = p.height = n; draw(p.getContext('2d')); return p; };
const lit = picture(128, q => {
  const glow = q.createRadialGradient(64, 64, 26, 64, 64, 64);
  glow.addColorStop(0, '#ff2a1466'); glow.addColorStop(1, '#ff2a1400'); q.fillStyle = glow; q.fillRect(0, 0, 128, 128);
  const face = q.createRadialGradient(64, 64, 0, 64, 64, 26);
  face.addColorStop(0, '#ff8a66'); face.addColorStop(0.55, '#ff4226'); face.addColorStop(1, '#ee2410');
  q.fillStyle = face; q.beginPath(); q.arc(64, 64, 26, 0, 7); q.fill();
});
let line = '';
function paint() {
  const n = c.width = c.height = Math.round(c.clientWidth * Math.min(devicePixelRatio || 1, 2)), z = n / (N + 2);
  g.fillStyle = '#0a0606'; g.fillRect(0, 0, n, n);
  g.fillStyle = '#211312';
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { g.beginPath(); g.arc((x + 1.5) * z, (y + 1.5) * z, 0.4 * z, 0, 7); g.fill(); }
  const [level, cells] = line.split(' ');
  if (!cells) return;
  g.globalAlpha = level < 30 ? 0.6 : 1;              // a hint of the night dimming
  for (let i = 0; i < N * N; i++) if (parseInt(cells[i >> 2], 16) & 8 >> i % 4) g.drawImage(lit, (i % N + 0.5) * z, ((i >> 6) + 0.5) * z, 2 * z, 2 * z);
  g.globalAlpha = 1;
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


def main():
    command = sys.argv[1:] or EMULATOR
    if command[0] in ("-h", "--help"):
        sys.exit(__doc__)
    try:
        # only this computer can see the page
        server = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    except OSError:
        sys.exit(f"Port {PORT} is busy. Is this already running in another window?")
    server.daemon_threads = True
    if command is EMULATOR and not os.path.exists(EMULATOR[-1]):
        sys.exit("There is no firmware here yet. From the led_ca folder, run: pio run -e emulator")
    try:
        program = subprocess.Popen(command, stdout=subprocess.PIPE)
    except FileNotFoundError:
        sys.exit(f"I can't find {command[0]}.")
    threading.Thread(target=server.serve_forever, daemon=True).start()
    print(f"Open http://localhost:{PORT} in a browser. Ctrl-C here stops it.", flush=True)
    try:
        for raw in program.stdout:
            text = raw.decode(errors="replace").rstrip("\r\n")
            found = re.search(r"PANEL (\d+ [0-9a-f]{1024})$", text)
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
