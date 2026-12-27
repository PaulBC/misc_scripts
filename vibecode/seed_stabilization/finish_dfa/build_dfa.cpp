// The smallest automaton that accepts a seed exactly when it can be stabilized in K rows (blank to both sides, empty from row K+1 down).
//   g++ -std=c++17 -O3 -march=native -fopenmp -DK=4 build_dfa.cpp -o build_dfa4
//   ./build_dfa4 OUT [LOG2_TABLE] [SLICES N]        LOG2_TABLE: 21 is plenty up to K = 3; K = 4 needs 27 (the default)
// With SLICES and N, only the first N slices of that list may be used (see ../approx_dfa/choose_slices.cpp).  Then a yes is still right, but a no may not be.
// Subset construction: a state is the set of slices the seed so far can reach.  Slices that another slice in the set can replace are dropped
// (simulation), which keeps the sets small.  Then equivalent states are merged.  Sets are told apart by 96-bit fingerprints and, when merging,
// 64-bit hashes, so two different states could in principle be confused, with negligible probability.
// OUT (binary, 32-bit ints): states, start state, dead state; then 4 transitions per state; then one byte per state, 1 = accept.
// Feed the seed's digits from the start state, then 0 0, and look at the accept byte.
#include "slices.hpp"
#include <algorithm>
#include <array>
#include <chrono>
#include <cstring>
#include <omp.h>
int main(int argc, char **argv) {
  if (argc < 2) { puts("usage: build_dfa OUT [LOG2_TABLE] [SLICES N]"); return 1; }
  auto t0 = chrono::steady_clock::now(); auto sec = [&] { return chrono::duration<double>(chrono::steady_clock::now() - t0).count(); };
  const u64 HS = 1ull << (argc > 2 ? atoi(argv[2]) : 27), HM = HS - 1;
  build_slices();
  if (argc > 4) { int N = atoi(argv[4]), c; u32 u; double n; vector<vector<char>> in(16, vector<char>(NSL, 0)); in[0][0] = 1; FILE *f = fopen(argv[3], "r"); if (!f) { puts("cannot read the slices"); return 1; } for (int i = 0; i < N && fscanf(f, "%d %u %lf", &c, &u, &n) == 3; i++) in[c][u] = 1; fclose(f);
    for (int k = 0; k < 16; k++) for (u32 v = 0; v < NSL; v++) usable[k][v] &= in[k][v];
    for (int t = 0; t < 64; t++) { size_t w = 0; vector<u32> h(NSL + 1, 0); for (u32 v = 0; v < NSL; v++) { if (usable[t & 15][v]) for (u32 j = head[t][v]; j < head[t][v + 1]; j++) { int z = succ[t][j]; if (usable[t >> 2][v % CC * CC + z]) succ[t][w++] = z; } h[v + 1] = w; } succ[t].resize(w); head[t].swap(h); } }
  vector<char> ends = can_end();
  // keep only slices from which some seed can still come to an end
  vector<vector<char>> fin(16, vector<char>(NSL, 0)); fin[0][0] = 1;
  for (bool ch = true; ch;) { ch = false; for (int t = 0; t < 64; t++) for (u32 u = 0; u < NSL; u++) if (usable[t & 15][u] && !fin[t & 15][u]) for (u32 j = head[t][u]; j < head[t][u + 1]; j++) if (fin[t >> 2][u % CC * CC + succ[t][j]]) { fin[t & 15][u] = 1; ch = true; break; } }
  vector<vector<int>> ix(16, vector<int>(NSL, -1)); vector<vector<u32>> sl(16); size_t total = 0;
  for (int c = 0; c < 16; c++) { for (u32 u = 0; u < NSL; u++) if (fin[c][u]) { ix[c][u] = sl[c].size(); sl[c].push_back(u); } total += sl[c].size(); }
  vector<vector<vector<int>>> post(64);
  for (int t = 0; t < 64; t++) for (u32 u : sl[t & 15]) { vector<int> v; for (u32 j = head[t][u]; j < head[t][u + 1]; j++) { int z = ix[t >> 2][u % CC * CC + succ[t][j]]; if (z >= 0) v.push_back(z); } post[t].push_back(v); }
  int W[16]; for (int c = 0; c < 16; c++) W[c] = (sl[c].size() + 63) / 64;
  // cover[c][v] = slices u that v can replace: v can do everything u can, now and later
  vector<vector<vector<u64>>> cover(16);
  for (int c = 0; c < 16; c++) cover[c].assign(sl[c].size(), vector<u64>(W[c], ~0ull));
  for (size_t v = 0; v < sl[0].size(); v++) if (!ends[sl[0][v]]) for (size_t u = 0; u < sl[0].size(); u++) if (ends[sl[0][u]]) cover[0][v][u >> 6] &= ~(1ull << (u & 63));
  for (bool ch = true; ch;) { ch = false;
    for (int c = 0; c < 16; c++) { int n = sl[c].size(); vector<char> changed(n, 0);
      #pragma omp parallel for schedule(dynamic, 16)
      for (int v = 0; v < n; v++) for (int a = 0; a < 4; a++) { int t = c | a << 4, k = t >> 2; vector<u64> o(W[k], 0);
        for (int z : post[t][v]) for (int w = 0; w < W[k]; w++) o[w] |= cover[k][z][w];
        for (int w = 0; w < W[c]; w++) { u64 b = cover[c][v][w]; while (b) { int i = __builtin_ctzll(b); b &= b - 1; int u = w * 64 + i;
          if (u >= n) { cover[c][v][w] &= ~(1ull << i); continue; }
          for (int z : post[t][u]) if (!(o[z >> 6] >> (z & 63) & 1)) { cover[c][v][w] &= ~(1ull << i); changed[v] = 1; break; } } } }
      for (char x : changed) ch |= x; } }
  auto bit = [](const vector<u64> &b, int i) { return b[i >> 6] >> (i & 63) & 1; };
  vector<vector<vector<u64>>> drop = cover;            // of two slices that replace each other, keep the lower-numbered one
  for (int c = 0; c < 16; c++) for (int v = 0; v < (int)sl[c].size(); v++) for (int u = 0; u <= v; u++) if (bit(cover[c][v], u) && bit(cover[c][u], v)) drop[c][v][u >> 6] &= ~(1ull << (u & 63));
  auto tidy = [&](vector<int> &s, int c) { static thread_local vector<u64> dead; sort(s.begin(), s.end()); s.erase(unique(s.begin(), s.end()), s.end()); dead.assign(W[c], 0);
    for (int v : s) for (int w = 0; w < W[c]; w++) dead[w] |= drop[c][v][w];
    size_t m = 0; for (int v : s) if (!bit(dead, v)) s[m++] = v; s.resize(m); };
  printf("K = %d: %zu slices, %.0fs\n", K, total, sec()); fflush(stdout);
  // states, one seed length at a time; only the newest layer keeps its sets
  vector<int> s0{ix[0][0]}; for (;;) { vector<int> z = s0; for (int v : s0) for (int q : post[0][v]) z.push_back(q); sort(z.begin(), z.end()); z.erase(unique(z.begin(), z.end()), z.end()); if (z == s0) break; s0 = z; } tidy(s0, 0);
  struct Layer { vector<uint16_t> pool; vector<u64> off{0}; vector<uint8_t> cls; void clear() { pool.clear(); off.assign(1, 0); cls.clear(); } } cur, nxt;
  vector<u64> h1(HS, 0); vector<u32> h2(HS, 0), id(HS, 0); vector<array<int, 4>> T; vector<bool> acc; size_t ns = 0;
  auto print = [&](const vector<int> &v, int c) { u64 a = 0x9E3779B97F4A7C15ull * (c + 1), d = 0xD1B54A32D192ED03ull * (c + 3); for (int x : v) { a ^= x + 1; a *= 0xff51afd7ed558ccdull; a ^= a >> 32; d += (u64)(x + 1) * 0xc4ceb9fe1a85ec53ull; d ^= d >> 29; d *= 0xbf58476d1ce4e5b9ull; d ^= d >> 32; } if (!a) a = 1; return make_pair(a, d); };
  auto add = [&](const vector<int> &v, int c, pair<u64, u64> k) { u64 p = (k.second ^ (k.first >> 7)) & HM; while (h1[p]) { if (h1[p] == k.first && h2[p] == (u32)k.second) return (int)id[p]; p = (p + 1) & HM; }
    if (ns > HS / 10 * 8) { puts("table full: raise LOG2_TABLE"); exit(1); }
    h1[p] = k.first; h2[p] = (u32)k.second; id[p] = ns; for (int x : v) nxt.pool.push_back(x); nxt.off.push_back(nxt.pool.size()); nxt.cls.push_back(c);
    bool f = false; if (c == 0) for (int x : v) f |= ends[sl[0][x]]; acc.push_back(f); return (int)ns++; };
  add(s0, 0, print(s0, 0)); swap(cur, nxt);
  for (int len = 1; cur.cls.size(); len++) { nxt.clear(); size_t n = cur.cls.size(); const size_t BL = 16384; vector<vector<int>> R(BL * 4); vector<pair<u64, u64>> key(BL * 4);
    for (size_t b = 0; b < n; b += BL) { size_t m = min(BL, n - b);
      #pragma omp parallel for schedule(dynamic, 64)
      for (size_t i = 0; i < m; i++) for (int a = 0; a < 4; a++) { size_t s = b + i; int c = cur.cls[s], t = c | a << 4; auto &z = R[i * 4 + a]; z.clear(); for (u64 j = cur.off[s]; j < cur.off[s + 1]; j++) { auto &p = post[t][cur.pool[j]]; z.insert(z.end(), p.begin(), p.end()); } tidy(z, t >> 2); key[i * 4 + a] = print(z, t >> 2); }
      for (size_t i = 0; i < m; i++) { array<int, 4> q; for (int a = 0; a < 4; a++) q[a] = R[i * 4 + a].empty() ? -1 : add(R[i * 4 + a], (cur.cls[b + i] | a << 4) >> 2, key[i * 4 + a]); T.push_back(q); } }
    if (len % 5 == 0) { printf("  length %d: %zu states, %.0fs\n", len, ns, sec()); fflush(stdout); } swap(cur, nxt); }
  printf("%zu states before merging, %.0fs\n", ns, sec()); fflush(stdout);
  cur = Layer(); nxt = Layer(); vector<u64>().swap(h1); vector<u32>().swap(h2); vector<u32>().swap(id);
  size_t n = ns, classes = 0; vector<u32> col(n + 1); for (size_t i = 0; i < n; i++) col[i] = 1 + acc[i]; col[n] = 0;      // state n is the dead state
  static const u64 M[5] = {0x9E3779B97F4A7C15ull, 0xD1B54A32D192ED03ull, 0xc4ceb9fe1a85ec53ull, 0xbf58476d1ce4e5b9ull, 0x94d049bb133111ebull};
  for (;;) { vector<u64> kh(HS, 0); vector<u32> ki(HS, 0), d(n + 1); u32 m = 0;
    for (size_t i = 0; i <= n; i++) { u64 h = (col[i] + 1) * M[0]; h ^= h >> 29; h *= M[3]; for (int a = 0; a < 4; a++) { int q = i == n ? (int)n : T[i][a]; u64 y = (col[q < 0 ? n : q] + 1) * M[a + 1]; y ^= y >> 32; h = (h ^ y) * 0xff51afd7ed558ccdull; h ^= h >> 32; h += M[a]; } if (!h) h = 1;
      u64 p = (h ^ h >> 17) & HM; while (kh[p] && kh[p] != h) p = (p + 1) & HM; if (!kh[p]) { kh[p] = h; ki[p] = m++; } d[i] = ki[p]; }
    col.swap(d); if (m == classes) break; classes = m; }
  printf("%zu states in the smallest automaton, counting the dead state, %.0fs\n", classes, sec());
  vector<array<int, 4>> S(classes); vector<char> A(classes, 0); for (size_t i = 0; i <= n; i++) { for (int a = 0; a < 4; a++) { int q = i == n ? (int)n : T[i][a]; S[col[i]][a] = col[q < 0 ? n : q]; } if (i < n) A[col[i]] = acc[i]; }
  FILE *f = fopen(argv[1], "wb"); if (!f) { puts("cannot write"); return 1; } int hd[3] = {(int)classes, (int)col[0], (int)col[n]}; fwrite(hd, 4, 3, f); fwrite(S.data(), 16, classes, f); fwrite(A.data(), 1, classes, f); fclose(f);
}
