// Checks on a PC.   g++ -O2 -std=c++17 -o test pc/test.cpp && ./test
#include <stdio.h>
#include <chrono>
#include <random>
#include "../src/clock.h"

static int failed = 0;
static void check(const char* what, bool ok) { printf("%s  %s\n", ok ? "ok  " : "FAIL", what); failed += !ok; }

using Grid = bool[H][W];
static void toGrid(const Cells& c, Grid g) { memset(g, 0, sizeof(Grid)); for (int k = 0; k < c.n; k++) g[c.at[k] / W][c.at[k] % W] = true; }
static void toCells(const Grid g, Cells& c) { c.n = 0; for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) if (g[y][x]) c.add(x, y); }

static Cells a, b, c, first;
static Grid g, h;

int main() {
  std::mt19937 random(1);
  auto soup = [&](int percent) { a.n = 0; for (int i = 0; i < W * H; i++) if (int(random() % 100) < percent) a.at[a.n++] = i; };

  // The list against the plain way, on random tables and random boards, edges included
  bool same = true;
  for (int trial = 0; trial < 3000; trial++) {
    Rule r = lifeLike(trial % 3 ? "B3/S23" : "B36/S23");
    if (trial % 3 == 2) for (int i = 1; i < 512; i++) r.live[i] = random() & 1;
    soup(trial % 101);
    toGrid(a, g);
    for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) {
      int i = 0;
      for (int dx = -1; dx <= 1; dx++) for (int dy = -1; dy <= 1; dy++) i = i << 1 | g[(y + dy + H) % H][(x + dx + W) % W];
      h[y][x] = r.live[i];
    }
    toCells(h, c);
    step(a, b, r);
    same &= b == c;
  }
  check("the cell list agrees with a plain grid for 3,000 boards and 1,000 random tables", same);

  // Critters, with its background flashing, against the inverted list
  const uint8_t plain[16] = {15, 14, 13, 3, 11, 5, 6, 1, 7, 9, 10, 2, 12, 4, 8, 0};
  const BlockRule blocks = critters();
  same = true;
  for (int trial = 0; trial < 50; trial++) {
    soup(trial * 2);
    toGrid(a, g);
    for (int t = 0; t < 40; t++) {
      for (int y = t & 1; y < H + (t & 1); y += 2) for (int x = t & 1; x < W + (t & 1); x += 2) {
        bool* q[4] = {&g[y % H][x % W], &g[y % H][(x + 1) % W], &g[(y + 1) % H][x % W], &g[(y + 1) % H][(x + 1) % W]};
        int i = 0;
        for (int k = 0; k < 4; k++) i |= *q[k] << k;
        for (int k = 0; k < 4; k++) *q[k] = plain[i] >> k & 1;
      }
      for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) h[y][x] = g[y][x] ^ !(t & 1);
      toCells(h, c);
      step(a, b, blocks, t);
      std::swap(a, b);
      same &= a == c;
    }
  }
  check("Critters agrees with a plain grid", same);

  // The clock
  static LifeClock clock;
  first = clock.cells();
  const auto begin = std::chrono::steady_clock::now();
  int early = 0, most = 0;
  for (int t = 1; t <= DAY; t++) {
    clock.tick();
    most = std::max(most, clock.cells().n);
    if (t < DAY && clock.cells() == first) early++;
  }
  const double us = std::chrono::duration<double, std::micro>(std::chrono::steady_clock::now() - begin).count() / DAY;
  check("the clock is back where it started after exactly one day", clock.cells() == first && !early && clock.generation == 0);
  printf("      at most %d live cells, %.1f microseconds a generation on this computer\n", most, us);

  // Keeping time
  auto at = [](int h, int m, int s) { return h * 3600 + m * 60 + s; };
  auto run = [&](int when) { int n = clock.behind(when); for (int i = 0; i < n; i++) clock.tick(); return n; };
  clock.restart();
  check("generation 0 is 11:50:06 AM", clock.behind(at(11, 50, 6)) == 0);
  check("starting at 11:49:00 AM, it runs nearly a day and doesn't wait", clock.behind(at(11, 49, 0), true) == DAY - 66);
  check("4:48:36 PM is generation 17,910", run(at(16, 48, 36)) == 17910);
  check("a second later it runs one generation", run(at(16, 48, 37)) == 1);
  check("five seconds ahead, it waits", clock.behind(at(16, 48, 32)) == 0);
  check("and goes on when the time catches up", clock.behind(at(16, 48, 37)) == 0 && clock.behind(at(16, 48, 38)) == 1);
  check("midnight is not special", run(at(23, 59, 59)) > 0 && run(0) == 1);
  run(at(1, 59, 59));
  check("clocks go forward: 1:59:59 to 3:00:00", run(at(3, 0, 0)) == 3601);
  run(at(1, 59, 59));
  check("clocks go back: 1:59:59 to 1:00:00", run(at(1, 0, 0)) == DAY - 3599);
  printf("%s\n", failed ? "Something is wrong." : "All good.");
  return failed != 0;
}
