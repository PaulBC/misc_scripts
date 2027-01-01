// The panel in a terminal window.   g++ -O2 -std=c++17 -o panel pc/panel.cpp && ./panel
//
//   ./panel                        the clock, at this computer's time
//   ./panel --at 16:48:36          as if it were that time now
//   ./panel --speed 60             that many generations a second, from now on
//   ./panel --soup B36/S23         a random start with any B/S rule
//   ./panel --critters             a random square with the Critters rule
//   ./panel --once                 draw one picture and stop
#include <stdio.h>
#include <stdlib.h>
#include <time.h>
#include <chrono>
#include <string>
#include <thread>
#include "../src/clock.h"
#include "../src/text.h"

static Cells one, two;
static LifeClock lifeClock;

int main(int argc, char** argv) {
  const char *soup = nullptr, *at = nullptr;
  bool blocks = false, once = false;
  double speed = 0;
  for (int i = 1; i < argc; i++) {
    const std::string a = argv[i];
    const char* value = i + 1 < argc ? argv[i + 1] : nullptr;
    if (a == "--critters") blocks = true;
    else if (a == "--once") once = true;
    else if (a == "--at" && value) at = argv[++i];
    else if (a == "--speed" && value) speed = atof(argv[++i]);
    else if (a == "--soup" && value) soup = argv[++i];
    else { fprintf(stderr, "I don't know %s. The choices are --at, --speed, --soup, --critters and --once.\n", argv[i]); return 1; }
  }
  auto show = [](const Cells& c) { drawText(c, [](const char* s) { fputs(s, stdout); }); fflush(stdout); };
  using Clock = std::chrono::steady_clock;
  printf("\x1b[2J");

  if (soup || blocks) {                           // any other automaton
    srand(time(nullptr));
    for (int y = 0; y < H; y++) for (int x = 0; x < W; x++)
      if (soup ? rand() % 100 < 30 : x >= 24 && x < 40 && y >= 24 && y < 40 && rand() % 2) one.add(x, y);
    const Rule rule = lifeLike(soup ? soup : "");
    const BlockRule blockRule = critters();
    Cells *now = &one, *next = &two;
    if (speed <= 0) speed = 15;
    auto due = Clock::now();
    for (uint32_t t = 0;; t++) {
      show(*now);
      if (once) return 0;
      if (soup) step(*now, *next, rule); else step(*now, *next, blockRule, t);
      std::swap(now, next);
      std::this_thread::sleep_until(due += std::chrono::duration_cast<Clock::duration>(std::chrono::duration<double>(1 / speed)));
    }
  }

  int offset = 0;                                 // from this computer's time to the one asked for
  auto secondOfDay = [] { const time_t t = time(nullptr); const tm* l = localtime(&t); return l->tm_hour * 3600 + l->tm_min * 60 + l->tm_sec; };
  if (at) {
    int h = 0, m = 0, s = 0;
    if (sscanf(at, "%d:%d:%d", &h, &m, &s) < 2 || h < 0 || h > 23 || m < 0 || m > 59 || s < 0 || s > 59) { fprintf(stderr, "Give the time as 16:48:36.\n"); return 1; }
    offset = h * 3600 + m * 60 + s - secondOfDay() + DAY;
  }
  for (bool first = true;; first = false) {
    const int s = speed > 0 && !first ? 0 : (secondOfDay() + offset) % DAY;
    const int n = speed > 0 && !first ? 1 : lifeClock.behind(s, first);
    for (int i = 0; i < n; i++) lifeClock.tick();
    if (n || first) {
      show(lifeClock.cells());
      const int t = (lifeClock.generation + CLOCK_START) % DAY;
      printf("%d:%02d:%02d %s   generation %d    \n", (t / 3600 + 11) % 12 + 1, t / 60 % 60, t % 60, t < DAY / 2 ? "AM" : "PM", lifeClock.generation);
      fflush(stdout);
    }
    if (once) return 0;
    std::this_thread::sleep_for(std::chrono::duration<double>(speed > 0 ? 1 / speed : 0.02));
  }
}
