// Checks on a PC.   g++ -O2 -std=c++17 -o test pc/test.cpp && ./test
#include <stdio.h>
#include <chrono>
#include <random>
#include "../src/shows.h"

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
  bool marks = true;
  static LifeClock other;
  for (int t = 1; t <= DAY; t++) {
    if (clock.generation % MARK == 0) {
      other.restart();
      other.skip((CLOCK_START + clock.generation) % DAY);
      marks &= other.cells() == clock.cells() && other.generation == clock.generation;
    }
    clock.tick();
    most = std::max(most, clock.cells().n);
    if (t < DAY && clock.cells() == first) early++;
  }
  const double us = std::chrono::duration<double, std::micro>(std::chrono::steady_clock::now() - begin).count() / DAY;
  check("the clock is back where it started after exactly one day", clock.cells() == first && !early && clock.generation == 0);
  check("the 144 marks are all where the clock really is then", marks);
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

  // The shows
  static Cells start;
  readRLE(WEAVE_RLE, start);
  a = start;
  uint32_t period = 0;
  for (uint32_t t = 0; !period && t < 2000000; t++) {
    step(a, b, blocks, t);
    std::swap(a, b);
    if (t % 2 && a == start) period = t + 1;
  }
  check("the Critters weave repeats after 1,768,304 generations", period == 1768304);
  auto number = []() -> uint32_t { static std::mt19937 r(5); return r(); };
  std::string wrong;
  Show* life = makeShow("B3/S23", "", "", number, 1000, wrong);
  int pictures = 0, starts = 0, before = 0;
  for (uint32_t ms = 0; ms < 600000; ms++) if (life->update(ms, 0)) {
    const int n = life->cells().n;
    pictures++;
    if (n > 1000 && before < 500) starts++;       // a fresh soup is about 1,200 cells, and ash is far fewer
    before = n;
  }
  check("a soup runs at its speed without knowing the time", pictures > 599000);
  check("and starts over when it has settled", starts > 20);
  check("a name that isn't a show is refused", !makeShow("penrose", "", "", number, 0, wrong) && !wrong.empty());
  for (const char* pattern : {"", "random", "bo$2bo$3o!"}) check("no rule means Life", makeShow("custom", "", pattern, number, 0, wrong) != nullptr);

  // Rules and patterns from text
  static Board p, q;
  AnyRule rule;
  auto cells = [&](const char* rle) { return readPattern(rle, rule, p).empty(); };
  auto ends = [&](const char* rle, int generations) {       // does p turn into this?
    static Board want;
    for (int t = 0; t < generations; t++) { rule.step(p, q, t); std::swap(p, q); }
    return readPattern(rle, rule, want).empty() && p == want;
  };
  check("B3/S2-i34q is not Life", readRule("B3/S2-i34q", rule).empty() && rule.two.live[7 << 3 | 0] != lifeLike("B3/S23").live[7 << 3 | 0]);
  check("B3/S23 written other ways is the same", readRule(" b3s23 ", rule).empty() && !memcmp(rule.two.live, lifeLike("B3/S23").live, 512) &&
        readRule("23/3", rule).empty() && !memcmp(rule.two.live, lifeLike("B3/S23").live, 512) && readRule("B3/S23:T64,64", rule).empty());
  check("a blinker of two colors: each end takes the color most of its parents have", cells("x = 3, y = 3\n$ABA!") && ends("x = 3, y = 3\n.A$.B$.A!", 1));
  check("three parents of different colors make the fourth", cells("x = 3, y = 3\n$ABC!") && ends("x = 3, y = 3\n.D$.B$.D!", 1));
  check("Brian's Brain: a cell dies in two steps", readRule("B2/S/C3", rule).empty() && cells("A!") && ends("B!", 1));
  const std::string wires = "@RULE W\n@TABLE\nn_states:4\nneighborhood:Moore\nsymmetries:permute\nvar a={0,1,2,3}\nvar b=a\n";
  check("a broken .rule file is refused", !readRule(wires, rule).empty());
  for (const char* bad : {"", "hello", "B3/S29", "B3/S2-", "B03/S23", "M1,2,3", "MAPabc", "B2/S/C9", "B3/S23:P10,10", "@TREE\nnum_states=2\n", "@TABLE\nn_states:9\n"})
    check((std::string("refused: ") + std::string(bad).substr(0, 20)).c_str(), !readRule(bad, rule).empty());
  readRule("B3/S23", rule);
  for (const char* bad : {"", "65o!", "64$o!", "3?o!", "E!"}) check((std::string("refused as a pattern: ") + bad).c_str(), !readPattern(bad, rule, p).empty());

  // Drawing, and saving what was drawn
  {
    AutomatonShow show(number);
    wrong = show.load("B3/S23", "random 4", 0);
    static uint8_t plain[W * H], back[W * H];
    auto spread = [](const Board& b, uint8_t* to) { memset(to, 0, W * H); for (int k = 0; k < b.cells.n; k++) to[b.cells.at[k]] = b.color[k]; };
    spread(show.board(), plain);
    same = true;
    for (int i = 0; i < 200000; i++) {
      const int at = number() % (W * H), color = number() % STATES;
      show.draw(at, color);
      plain[at] = color;
      if (i % 1000) continue;
      spread(show.board(), back);
      same &= !memcmp(plain, back, sizeof plain) && std::is_sorted(show.board().cells.at, show.board().cells.at + show.board().cells.n);
    }
    check("200,000 random dots leave the right board", same);
    AnyRule life;
    readRule(show.ruleText(), life);
    check("a saved board comes back the same", readPattern(writePattern(show.board(), "B3/S23"), life, p).empty() && p == show.board());
    for (int i = 0; i < W * H; i++) show.draw(i, 1);
    for (int i : {-1, W * H, 99999}) show.draw(i, 1);
    check("it can be filled, and then cleared", show.board().cells.n == W * H && (show.clear(), !show.board().cells.n));
  }
  printf("%s\n", failed ? "Something is wrong." : "All good.");
  return failed != 0;
}
