// A cellular automaton on a small torus, kept as a list of live cells in row-major
// order. Nothing here knows about the display, the clock or the chip, so the same
// file runs on the panel and on a PC.
//
// A rule is a table. To add one, fill in a table.
#pragma once
#include <algorithm>
#include <stdint.h>
#include <string.h>

constexpr int W = 64, H = 64;                     // both even, and W at most 250

struct Cells {
  int n = 0;
  uint16_t at[W * H];                             // y * W + x, in increasing order
  void add(int x, int y) { at[n++] = y * W + x; }
  void sort() { std::sort(at, at + n); }
  bool operator==(const Cells& b) const { return n == b.n && !memcmp(at, b.at, n * sizeof at[0]); }
};

// ---- Rules that look at a cell and its eight neighbors ----
//
// The table has one entry for each of the 512 ways the 3 by 3 square can look. The
// index holds the left column in bits 8 to 6, the middle column in 5 to 3 and the
// right column in 2 to 0, with the top cell of each column in its high bit. So the
// cell itself is bit 4. Entry 0 must be 0, or empty space would fill up.
struct Rule {
  bool live[512];
};

// For example "B3/S23". Any other table can be filled in by hand or by a loop.
inline Rule lifeLike(const char* text) {
  Rule r{};
  bool survive = false;
  for (; *text; text++) {
    if (*text == 'B' || *text == 'b') survive = false;
    if (*text == 'S' || *text == 's') survive = true;
    if (*text < '0' || *text > '8') continue;
    for (int i = 0; i < 512; i++)
      if (__builtin_popcount(i & ~16) == *text - '0' && bool(i & 16) == survive) r.live[i] = true;
  }
  r.live[0] = false;
  return r;
}

// One row of the list, moved one column right, with a copy of each end cell past the
// other end so that the edges join up. It finishes with a column that is never reached.
struct RowReader {
  uint8_t x[W + 3];
  int i = 0;
  void load(const Cells& c, int from, int to) {
    int n = 0;
    i = 0;
    if (to > from && c.at[to - 1] % W == W - 1) x[n++] = 0;
    for (int k = from; k < to; k++) x[n++] = c.at[k] % W + 1;
    if (to > from && c.at[from] % W == 0) x[n++] = W + 1;
    x[n] = 255;
  }
  int next() const { return x[i]; }
  int take(int column) { return x[i] == column ? (i++, 1) : 0; }
};

// Slide a 3 by 3 window along three rows at a time, skipping the empty stretches.
inline void step(const Cells& a, Cells& b, const Rule& rule) {
  static int start[H + 1];
  for (int y = 0, k = 0; y <= H; y++) {
    while (k < a.n && a.at[k] < y * W) k++;
    start[y] = k;
  }
  b.n = 0;
  for (int y = 0; y < H; y++) {
    const int up = (y + H - 1) % H, down = (y + 1) % H;
    if (start[y] == start[y + 1] && start[up] == start[up + 1] && start[down] == start[down + 1]) continue;
    static RowReader top, mid, low;
    top.load(a, start[up], start[up + 1]);
    mid.load(a, start[y], start[y + 1]);
    low.load(a, start[down], start[down + 1]);
    int window = 0;
    for (int x = 0; x <= W + 1; x++) {            // x is the column coming into the window
      if (!window) x = std::min({top.next(), mid.next(), low.next()});
      if (x > W + 1) break;
      const int t = top.take(x), m = mid.take(x), l = low.take(x);
      window = (window << 3 | t << 2 | m << 1 | l) & 511;
      if (rule.live[window] && x >= 2) b.add(x - 2, y);      // the middle of the window
    }
  }
}

// ---- Rules that change 2 by 2 blocks ----
//
// The blocks start on even cells in even generations and on odd cells in odd ones.
// Bits of the index: 1 top left, 2 top right, 4 bottom left, 8 bottom right.
// Two tables, for even and odd generations, each with 0 at entry 0.
struct BlockRule {
  uint8_t to[2][16];
};

// Critters turns empty space on and off every generation. Here every other
// generation is inverted, so empty space stays empty and the list stays short.
inline BlockRule critters() {
  const uint8_t plain[16] = {15, 14, 13, 3, 11, 5, 6, 1, 7, 9, 10, 2, 12, 4, 8, 0};
  BlockRule r;
  for (int i = 0; i < 16; i++) {
    r.to[0][i] = 15 - plain[i];
    r.to[1][i] = plain[15 - i];
  }
  return r;
}

inline void step(const Cells& a, Cells& b, const BlockRule& rule, uint32_t generation) {
  const int odd = generation & 1;
  static uint8_t block[H / 2][W / 2];
  memset(block, 0, sizeof block);
  for (int k = 0; k < a.n; k++) {
    const int x = (a.at[k] % W + W - odd) % W, y = (a.at[k] / W + H - odd) % H;
    block[y / 2][x / 2] |= 1 << (x % 2 + 2 * (y % 2));
  }
  b.n = 0;
  for (int y = 0; y < H; y += 2)
    for (int x = 0; x < W; x += 2) {
      const int to = rule.to[odd][block[y / 2][x / 2]];
      for (int i = 0; i < 4; i++)
        if (to >> i & 1) b.add((x + odd + i % 2) % W, (y + odd + i / 2) % H);
    }
  b.sort();
}

// ---- Patterns ----

inline void readRLE(const char* text, Cells& c) {
  int x = 0, y = 0, n = 0;
  c.n = 0;
  for (; *text && *text != '!'; text++) {
    if (*text >= '0' && *text <= '9') { n = n * 10 + *text - '0'; continue; }
    const int m = n ? n : 1;
    if (*text == 'b') x += m;
    else if (*text == 'o') for (int i = 0; i < m; i++) c.add(x++, y);
    else if (*text == '$') { y += m; x = 0; }
    else continue;                                // a line break
    n = 0;
  }
}
