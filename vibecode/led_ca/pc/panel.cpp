// The panel in a terminal window.   g++ -O2 -std=c++17 -o panel pc/panel.cpp && ./panel
//
//   ./panel                        the clock, at this computer's time
//   ./panel weave                  another show: see src/shows.h
//   ./panel B36/S23                a random start with any B/S rule
//   ./panel weave --speed 60       that many generations a second
//   ./panel --rule FILE --pattern FILE     your own. The rule can be a Golly .rule file, or left out
//                                  if the pattern's RLE names an ordinary one
//   ./panel --at 23:59:50          the clock, as if it were that time now
//   ./panel --once                 draw one picture and stop
//   ./panel --lines                write lines for pc/view.py, which shows them in a browser
#include <stdio.h>
#include <stdlib.h>
#include <chrono>
#include <fstream>
#include <iterator>
#include <random>
#include <string>
#include <thread>
#include "../src/shows.h"
#include "../src/text.h"

static uint32_t randomNumber() {
  static std::mt19937 source{std::random_device{}()};
  return source();
}

static std::string contents(const char* file) {
  std::ifstream in(file);
  if (!in) { fprintf(stderr, "I can't open %s.\n", file); exit(1); }
  return {std::istreambuf_iterator<char>(in), {}};
}

int main(int argc, char** argv) {
  std::string name = "clock", rule, pattern;
  const char* at = nullptr;
  bool once = false, lines = false;
  float speed = 0;
  for (int i = 1; i < argc; i++) {
    const std::string a = argv[i];
    const char* value = i + 1 < argc ? argv[i + 1] : nullptr;
    if (a == "--once") once = true;
    else if (a == "--lines") lines = true;
    else if (a == "--at" && value) at = argv[++i];
    else if (a == "--speed" && value) speed = atof(argv[++i]);
    else if (a == "--rule" && value) { rule = contents(argv[++i]); name = "custom"; }
    else if (a == "--pattern" && value) { pattern = contents(argv[++i]); name = "custom"; }
    else if (a[0] != '-') name = argv[i];
    else { fprintf(stderr, "I don't know %s. The choices are --at, --speed, --rule, --pattern, --once and --lines.\n", argv[i]); return 1; }
  }
  std::string wrong;
  Show* show = makeShow(name, rule, pattern, randomNumber, speed, wrong);
  if (!show) { fprintf(stderr, "%s\nThe shows are " SHOW_NAMES ".\n", wrong.c_str()); return 1; }
  const uint32_t palette[4] = {0xff0000, 0x00ff00, 0xffa000, 0x0060ff};

  // For the clock, --at starts at another time, and --speed makes time itself go faster
  const time_t began = time(nullptr);
  time_t from = began;
  if (at) {
    int h = 0, m = 0, s = 0;
    if (sscanf(at, "%d:%d:%d", &h, &m, &s) < 2 || h < 0 || h > 23 || m < 0 || m > 59 || s < 0 || s > 59) { fprintf(stderr, "Give the time as 16:48:36.\n"); return 1; }
    tm t = *localtime(&began);
    t.tm_hour = h; t.tm_min = m; t.tm_sec = s;
    from = mktime(&t);
  }
  const auto start = std::chrono::steady_clock::now();
  if (!lines) printf("\x1b[2J");
  for (;;) {
    const double seconds = std::chrono::duration<double>(std::chrono::steady_clock::now() - start).count();
    const time_t now = speed > 0 ? from + time_t(seconds * speed) : from + (time(nullptr) - began);
    if (show->update(uint32_t(seconds * 1000), now) && (!once || show->cells().n)) {
      if (lines) writeLine(show->cells(), show->colors(), palette, 60, [](const char* s) { fputs(s, stdout); });
      else drawText(show->cells(), show->colors(), palette, [](const char* s) { fputs(s, stdout); });
      if (!lines && name == "clock") { char text[20]; strftime(text, sizeof text, "%I:%M:%S %p", localtime(&now)); puts(text); }
      fflush(stdout);
      if (once) return 0;
    }
    std::this_thread::sleep_for(std::chrono::milliseconds(2));
  }
}
