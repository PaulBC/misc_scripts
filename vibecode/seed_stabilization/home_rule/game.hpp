#pragma once
// Trips between homes, dead below row ROWS.  A home is any 4-wall: two neighbouring columns x, y with rows 1 to 4 given (row 1 is bit 0) and nothing alive below.  Its number is x + 16 y.
// trips[b][word][h]: the homes that can be reached from home h by moving b columns, under the b + 2 seed digits of word (first digit most significant), as 256 bits.
// Trips that pass through another home on the way are left out, since they are two trips.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iterator>
#include <string>
#include <vector>
#include <omp.h>
using namespace std;
typedef uint64_t u64; typedef uint32_t u32;
typedef array<u64, 4> Homes;                                         // a set of homes
#ifndef ROWS
#define ROWS 8
#endif
const int CC = 1 << ROWS, WORDS = (CC + 63) / 64;
typedef vector<u64> Set;                                             // a set of slices: bit x of row y
static inline bool any(const Homes &a) { return a[0] | a[1] | a[2] | a[3]; }
static inline bool meet(const Homes &a, const Homes &b) { return (a[0] & b[0]) | (a[1] & b[1]) | (a[2] & b[2]) | (a[3] & b[3]); }
static inline int size(const Homes &a) { int n = 0; for (u64 x : a) n += __builtin_popcountll(x); return n; }
static double seconds() { static auto t0 = chrono::steady_clock::now(); return chrono::duration<double>(chrono::steady_clock::now() - t0).count(); }

static vector<vector<Homes>> make_trips(int far) {
  // from[t][y][z]: the columns x for which column y is stable between x and z in rows B to ROWS + 1, under the three seed digits t
  vector<u64> from((size_t)64 * CC * CC * WORDS, 0), side(1 << (ROWS + 2)), mid(side), own(side); u64 rows = 0;
  for (int r = 1; r <= ROWS + 2; r++) rows |= 1ull << 4 * r;
  for (u32 c = 0; c < side.size(); c++) for (int r = 1; r <= ROWS + 2; r++) { u64 a = c >> (r - 1) & 1, b = c >> r & 1, d = c >> (r + 1) & 1; side[c] |= (a + b + d) << 4 * r; mid[c] |= (a + d) << 4 * r; own[c] |= b << 4 * r; }
  #pragma omp parallel for schedule(dynamic)
  for (int t = 0; t < 64; t++) for (int y = 0; y < CC; y++) for (int z = 0; z < CC; z++) {
    u32 b = (t >> 2 & 3) | y << 2; u64 around = mid[b] + side[(t >> 4) | z << 2], *f = &from[(((size_t)t * CC + y) * CC + z) * WORDS];
    for (int x = 0; x < CC; x++) { u64 d = ((around + side[(t & 3) | x << 2]) | own[b]) ^ rows * 3, three = ~(d | d >> 1 | d >> 2 | d >> 3) & rows; if (three == own[b]) f[x >> 6] |= 1ull << (x & 63); }
  }
  vector<vector<Homes>> trips(far + 1); for (int b = 1; b <= far; b++) trips[b].assign(((size_t)1 << 2 * (b + 2)) * 256, Homes{0, 0, 0, 0});
  #pragma omp parallel for schedule(dynamic, 1)
  for (int job = 0; job < 4096; job++) {
    int h = job >> 4, p = job >> 2 & 3, q = job & 3; vector<Set> at(far + 1, Set(CC * WORDS, 0)); at[0][(h >> 4) * WORDS] = 1ull << (h & 15);
    auto go = [&](auto &&self, int b, size_t word, int d1, int d2) -> void {
      for (int d3 = 0; d3 < 4; d3++) {
        const Set &now = at[b - 1]; Set &next = at[b]; fill(next.begin(), next.end(), 0); const int t = d1 | d2 << 2 | d3 << 4;
        for (int y = 0; y < CC; y++) { const u64 *s = &now[y * WORDS]; u64 some = 0; for (int w = 0; w < WORDS; w++) some |= s[w]; if (!some) continue;
          for (int z = 0; z < CC; z++) { const u64 *f = &from[(((size_t)t * CC + y) * CC + z) * WORDS]; u64 hit = 0; for (int w = 0; w < WORDS; w++) hit |= s[w] & f[w]; if (hit) next[z * WORDS + (y >> 6)] |= 1ull << (y & 63); } }
        Homes &found = trips[b][(word << 2 | d3) * 256 + h]; bool more = false;
        for (int y = 0; y < 16; y++) { u64 &s = next[y * WORDS]; for (int x = 0; x < 16; x++) if (s >> x & 1) { int g = x | y << 4; found[g >> 6] |= 1ull << (g & 63); } s &= ~0xffffull; }
        for (u64 s : next) more |= s != 0;
        if (more && b < far) self(self, b + 1, word << 2 | d3, d2, d3);
      }
    };
    go(go, 1, p << 2 | q, p, q);
  }
  return trips;
}

// The game.  can[w]: homes from which you can go on for ever when the next digits of the seed, the home's own two first, are w, whatever comes later, as long as no window is banned.
struct Game {
  int see, far; size_t count, mask; vector<vector<Homes>> trips; vector<char> banned; vector<vector<Homes>> level;      // level[b][w]: homes b columns further on that are safe; level[0] is can
  const Homes every{~0ull, ~0ull, ~0ull, ~0ull}, none{0, 0, 0, 0};
  Game(int see, int far) : see(see), far(min(far, see - 2)), count((size_t)1 << 2 * see), mask(count - 1), trips(make_trips(this->far)), banned(count, 0), level(this->far + 1, vector<Homes>(count)) {}
  Homes safe(int b, size_t w) const { Homes a = every; for (int d = 0; d < 4; d++) { size_t next = (w << 2 | d) & mask; if (!banned[next]) for (int k = 0; k < 4; k++) a[k] &= level[b - 1][next][k]; } return a; }
  Homes starts(size_t w, const Homes &of) const {                    // those of the given homes with a trip to a safe one
    Homes n = none;
    for (int b = 1; b <= far; b++) { const Homes &g = level[b][w]; if (!any(g)) continue; const Homes *t = &trips[b][(w >> 2 * (see - b - 2)) * 256];
      for (int k = 0; k < 4; k++) for (u64 m = of[k] & ~n[k]; m; m &= m - 1) { int i = __builtin_ctzll(m); if (meet(t[k * 64 + i], g)) n[k] |= 1ull << i; } }
    return n;
  }
  void levels() { for (int b = 1; b <= far; b++) {
    #pragma omp parallel for schedule(static)
    for (size_t w = 0; w < count; w++) level[b][w] = banned[w] ? every : safe(b, w); } }
  void read(const char *name) { ifstream f(name); string s; f >> s; if (s.size() != count / 4) { fprintf(stderr, "cannot read %s\n", name); exit(1); } for (size_t i = 0; i < s.size(); i++) { int x = s[i] <= '9' ? s[i] - '0' : s[i] - 'a' + 10; for (int k = 0; k < 4; k++) banned[4 * i + k] = x >> k & 1; } }
  void write(const char *name) const { ofstream f(name); for (size_t i = 0; i < count; i += 4) { int x = 0; for (int k = 0; k < 4; k++) x |= banned[i + k] << k; f << "0123456789abcdef"[x]; } f << "\n"; }
};
