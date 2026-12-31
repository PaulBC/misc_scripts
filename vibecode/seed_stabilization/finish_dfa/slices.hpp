// Slices: two neighbouring columns, K rows deep, with every row below them empty.  Used by the programs in finish_dfa/, hard_seeds/ and resets/.
//
// A seed column is a digit 0-3: (row A live) + 2 x (row B live).  A filling column is a K-bit number x, bit 0 = row 1.
// A slice under seed columns p,q is the number x*CC + y.  Its class is p + 4q.
// next[p + 4q + 16r] lists, for each slice (x,y), the columns z that may follow under seed column r:
// those that keep the middle column stable in row B, rows 1 to K, and the first empty row.
#pragma once
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <string>
#include <type_traits>
#include <vector>
using namespace std;
typedef uint64_t u64; typedef uint32_t u32;
#ifndef K
#define K 6
#endif
const int CC = 1 << K;                 // filling columns
const u32 NSL = (u32)CC * CC;          // possible slices per class
static vector<u32> head[64];           // successors of slice u for letters t are succ[t][head[t][u] .. head[t][u+1])
typedef conditional<(K > 8), uint16_t, uint8_t>::type Column;   // a filling column has K bits
static vector<Column> succ[64];
static vector<uint8_t> usable[16];     // slices that some seed can continue forever in both directions

static void build_slices() {
  // counts are packed 4 bits per row, for rows B, 1..K, K+1
  auto pack = [](u32 col, bool middle) { u64 r = 0; for (int i = 1; i <= K + 2; i++) { int v = (col >> (i - 1) & 1) + (col >> (i + 1) & 1) + (middle ? 0 : col >> i & 1); r |= (u64)v << 4 * i; } return r; };
  auto live = [](u32 col) { u64 r = 0; for (int i = 1; i <= K + 2; i++) r |= (u64)(col >> i & 1) << 4 * i; return r; };
  const u32 N = 1u << (K + 2); vector<u64> side(N), mid(N), own(N); u64 ones = 0;
  for (u32 c = 0; c < N; c++) { side[c] = pack(c, false); mid[c] = pack(c, true); own[c] = live(c); }
  for (int i = 1; i <= K + 2; i++) ones |= 1ull << 4 * i;
  #pragma omp parallel for schedule(dynamic)
  for (int t = 0; t < 64; t++) {
    head[t].assign(NSL + 1, 0); auto &o = succ[t];
    for (int x = 0; x < CC; x++) for (int y = 0; y < CC; y++) {
      u32 a = (t & 3) | x << 2, b = (t >> 2 & 3) | y << 2; u64 s = side[a] + mid[b], q = own[b];
      for (int z = 0; z < CC; z++) {   // stable: (neighbours | self) == 3 exactly where the cell is live
        u64 d = ((s + side[(t >> 4) | z << 2]) | q) ^ ones * 3, three = ~(d | d >> 1 | d >> 2 | d >> 3) & ones;
        if (three == q) o.push_back(z);
      }
      head[t][(u32)x * CC + y + 1] = o.size();
    }
  }
  for (auto &a : usable) a.assign(NSL, 1);
  for (bool change = true; change;) {
    change = false; static vector<uint8_t> in[16]; for (auto &a : in) a.assign(NSL, 0);
    #pragma omp parallel for schedule(dynamic)
    for (int t = 0; t < 64; t++) {
      size_t w = 0; vector<u32> h(NSL + 1, 0);
      for (u32 u = 0; u < NSL; u++) {
        if (usable[t & 15][u]) for (u32 j = head[t][u]; j < head[t][u + 1]; j++) { int z = succ[t][j]; u32 v = u % CC * CC + z; if (usable[t >> 2][v]) { succ[t][w++] = z; in[t >> 2][v] = 1; } }
        h[u + 1] = w;
      }
      succ[t].resize(w); head[t].swap(h);
    }
    for (int c = 0; c < 16; c++) for (u32 u = 0; u < NSL; u++) if (usable[c][u]) {
      bool out = false; for (int r = 0; r < 4; r++) out |= head[c | r << 4][u + 1] > head[c | r << 4][u];
      if (!out || !in[c][u]) { usable[c][u] = 0; change = true; }
    }
  }
}
// slices from which the filling can come to an end under blank seed columns
static vector<char> can_end() {
  vector<char> e(NSL, 0); e[0] = 1;
  for (bool ch = true; ch;) { ch = false; for (u32 u = 0; u < NSL; u++) if (usable[0][u] && !e[u]) for (u32 j = head[0][u]; j < head[0][u + 1]; j++) if (e[u % CC * CC + succ[0][j]]) { e[u] = 1; ch = true; break; } }
  return e;
}
// a set of slices moved along one seed column at a time
struct Sweep {
  vector<char> mark = vector<char>(NSL, 0); vector<u32> set, next_set; int cls = 0;
  void open(int p, int q) { cls = p | q << 2; set.clear(); for (u32 u = 0; u < NSL; u++) if (usable[cls][u]) set.push_back(u); }   // nothing known to the left
  void blank() { cls = 0; set.assign(1, 0); }                                                                                      // nothing but dead cells to the left
  bool step(int r) {
    int t = cls | r << 4; next_set.clear();
    for (u32 u : set) for (u32 j = head[t][u]; j < head[t][u + 1]; j++) { u32 v = u % CC * CC + succ[t][j]; if (!mark[v]) { mark[v] = 1; next_set.push_back(v); } }
    for (u32 v : next_set) mark[v] = 0;
    set.swap(next_set); cls = t >> 2; return !set.empty();
  }
};
