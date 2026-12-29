// Slices: two neighbouring columns, K rows deep, with anything allowed below row K.  Made from the slices.hpp used elsewhere, where the rows below are empty.
//
// A seed column is a digit 0-3: (row A live) + 2 x (row B live).  A filling column is a K-bit number x, bit 0 = row 1.
// A slice under seed columns p,q is the number x*CC + y.  Its class is p + 4q.
// next[p + 4q + 16r] lists, for each slice (x,y), the columns z that may follow under seed column r:
// those that keep the middle column stable in rows B to K-1.  Row K is not checked, because what is below it isn't known.
#pragma once
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <string>
#include <vector>
using namespace std;
typedef uint64_t u64; typedef uint32_t u32;
#ifndef K
#define K 6
#endif
const int CC = 1 << K;                 // filling columns
const u32 NSL = (u32)CC * CC;          // possible slices per class
static vector<u32> head[64];           // successors of slice u for letters t are succ[t][head[t][u] .. head[t][u+1])
static vector<uint16_t> succ[64];
static vector<uint8_t> usable[16];     // slices that some seed can continue forever in both directions

static void build_slices() {
  // counts are packed 4 bits per row
  auto pack = [](u32 col, bool middle) { u64 r = 0; for (int i = 1; i <= K + 2; i++) { int v = (col >> (i - 1) & 1) + (col >> (i + 1) & 1) + (middle ? 0 : col >> i & 1); r |= (u64)v << 4 * i; } return r; };
  auto live = [](u32 col) { u64 r = 0; for (int i = 1; i <= K + 2; i++) r |= (u64)(col >> i & 1) << 4 * i; return r; };
  const u32 N = 1u << (K + 2); vector<u64> side(N), mid(N), own(N); u64 ones = 0;
  for (u32 c = 0; c < N; c++) { side[c] = pack(c, false); mid[c] = pack(c, true); own[c] = live(c); }
  for (int i = 1; i <= K; i++) ones |= 1ull << 4 * i;
  #pragma omp parallel for schedule(dynamic)
  for (int t = 0; t < 64; t++) {
    head[t].assign(NSL + 1, 0); auto &o = succ[t];
    for (int x = 0; x < CC; x++) for (int y = 0; y < CC; y++) {
      u32 a = (t & 3) | x << 2, b = (t >> 2 & 3) | y << 2; u64 s = side[a] + mid[b], q = own[b];
      for (int z = 0; z < CC; z++) {   // stable: (neighbours | self) == 3 exactly where the cell is live
        u64 d = ((s + side[(t >> 4) | z << 2]) | q) ^ ones * 3, three = ~(d | d >> 1 | d >> 2 | d >> 3) & ones;
        if (three == (q & ones)) o.push_back(z);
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
