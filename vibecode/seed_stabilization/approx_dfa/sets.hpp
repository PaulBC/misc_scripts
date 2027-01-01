// Sets of slices with the redundant ones dropped, as used by learn.cpp and ../solver.  Within a set, slice u is dropped if some slice v in it can do everything u can,
// now and later ("v covers u").  Dropping u never changes which seeds can be finished.
#pragma once
#include "../finish_dfa/dfa.hpp"
#include <cstring>
typedef vector<int> Set;                                     // sorted slice numbers within one class
struct Sets {
  vector<char> ends; vector<vector<u32>> list; vector<vector<int>> num; vector<vector<vector<int>>> post; int W[16];
  vector<vector<vector<u64>>> cover, drop; Set start;        // cover[c][v] = bitset of the slices v covers; drop: the same, but of two that cover each other only the later is dropped
  static bool bit(const vector<u64> &b, int i) { return b[i >> 6] >> (i & 63) & 1; }
  Sets() : list(16), num(16, vector<int>(NSL, -1)), post(64), cover(16) {
    build_slices(); ends = can_end();
    vector<vector<char>> fin(16, vector<char>(NSL, 0)); fin[0][0] = 1;      // slices from which some seed can still come to an end
    for (bool ch = true; ch;) { ch = false; for (int t = 0; t < 64; t++) for (u32 u = 0; u < NSL; u++) if (usable[t & 15][u] && !fin[t & 15][u]) for (u32 j = head[t][u]; j < head[t][u + 1]; j++) if (fin[t >> 2][u % CC * CC + succ[t][j]]) { fin[t & 15][u] = 1; ch = true; break; } }
    for (int c = 0; c < 16; c++) { for (u32 u = 0; u < NSL; u++) if (fin[c][u]) { num[c][u] = list[c].size(); list[c].push_back(u); } W[c] = (list[c].size() + 63) / 64; }
    for (int t = 0; t < 64; t++) for (u32 u : list[t & 15]) { vector<int> v; for (u32 j = head[t][u]; j < head[t][u + 1]; j++) { int z = num[t >> 2][u % CC * CC + succ[t][j]]; if (z >= 0) v.push_back(z); } post[t].push_back(v); }
    for (int c = 0; c < 16; c++) cover[c].assign(list[c].size(), vector<u64>(W[c], ~0ull));
    for (size_t v = 0; v < list[0].size(); v++) if (!ends[list[0][v]]) for (size_t u = 0; u < list[0].size(); u++) if (ends[list[0][u]]) cover[0][v][u >> 6] &= ~(1ull << (u & 63));
    for (bool ch = true; ch;) { ch = false;
      for (int c = 0; c < 16; c++) { int n = list[c].size(); vector<char> changed(n, 0);
        #pragma omp parallel for schedule(dynamic, 16)
        for (int v = 0; v < n; v++) for (int a = 0; a < 4; a++) { int t = c | a << 4, k = t >> 2; vector<u64> o(W[k], 0);
          for (int z : post[t][v]) for (int w = 0; w < W[k]; w++) o[w] |= cover[k][z][w];
          for (int w = 0; w < W[c]; w++) { u64 b = cover[c][v][w]; while (b) { int i = __builtin_ctzll(b); b &= b - 1; int u = w * 64 + i;
            if (u >= n) { cover[c][v][w] &= ~(1ull << i); continue; }
            for (int z : post[t][u]) if (!bit(o, z)) { cover[c][v][w] &= ~(1ull << i); changed[v] = 1; break; } } } }
        for (char x : changed) ch |= x; } }
    drop = cover; for (int c = 0; c < 16; c++) for (int v = 0; v < (int)list[c].size(); v++) for (int u = 0; u <= v; u++) if (bit(cover[c][v], u) && bit(cover[c][u], v)) drop[c][v][u >> 6] &= ~(1ull << (u & 63));
    start = {num[0][0]}; for (;;) { Set z = start; for (int v : start) for (int q : post[0][v]) z.push_back(q); sort(z.begin(), z.end()); z.erase(unique(z.begin(), z.end()), z.end()); if (z == start) break; start = z; } Set o; step(start, 0, o); start = o;
  }
  // s, a set of class t & 15, moved one column on by letters t (the seed's last two columns and the next one)
  void step(const Set &s, int t, Set &o) const {
    static thread_local vector<u64> m, d; int k = t >> 2, w = W[k]; m.assign(w, 0); d.assign(w, 0); o.clear();
    for (int u : s) for (int z : post[t][u]) m[z >> 6] |= 1ull << (z & 63);
    for (int i = 0; i < w; i++) { u64 b = m[i]; while (b) { int z = i * 64 + __builtin_ctzll(b); b &= b - 1; if (bit(d, z)) continue; const u64 *q = drop[k][z].data(); for (int j = 0; j < w; j++) d[j] |= q[j]; o.push_back(z); } }
    size_t n = 0; for (int z : o) if (!bit(d, z)) o[n++] = z; o.resize(n);
  }
  template <class V> void down(const V &s, int c, vector<u64> &d) const { d.assign(W[c], 0); for (int z : s) for (int j = 0; j < W[c]; j++) d[j] |= cover[c][z][j]; }   // everything the set covers
  static int count(const vector<u64> &d) { int n = 0; for (u64 x : d) n += __builtin_popcountll(x); return n; }
  template <class V> bool accepts(const V &s, int c) const { if (c) return false; for (int z : s) if (ends[list[0][z]]) return true; return false; }
  static u64 print(const Set &v, int c) { u64 a = 0x9E3779B97F4A7C15ull * (c + 1); for (int x : v) { a ^= x + 1; a *= 0xff51afd7ed558ccdull; a ^= a >> 32; } return a ? a : 1; }
};
