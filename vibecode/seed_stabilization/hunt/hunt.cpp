// Looks for seeds without a crystal that need 8 or more rows.
//   g++ -std=c++17 -O3 -march=native -fopenmp hunt.cpp -o hunt
//   ./hunt SIX SLICES LANGUAGE ONE_ROW WIDTH HOURS OUT [THREADS]
// Draws, with equal chances, from the seeds of WIDTH columns that the 6-row automaton SIX refuses, that LANGUAGE allows (not contradicted within 6 rows
// below, and no crystal) and that are not contradicted one row above.  No seed that needs more than 6 rows is ever left out.  A list of useful SLICES
// settles nearly all of them quickly; the rest are tested exactly.  Every seed that cannot be finished in 7 rows with blank sides goes to OUT straight away.
// OUT: a line "# run ..." for each start (with the number of seeds refused, and of all seeds LANGUAGE allows), "# total ..." every few minutes, and one line per find:  seed  shortest piece that needs 8 rows whatever is beside it
#define K 7
#include "../finish_dfa/dfa.hpp"
#include <chrono>
#include <cmath>
#include <csignal>
#include <omp.h>
#include <random>
static volatile sig_atomic_t quit = 0;
int main(int argc, char **argv) {
  if (argc < 8) { puts("usage: ./hunt SIX SLICES LANGUAGE ONE_ROW WIDTH HOURS OUT [THREADS]"); return 1; }
  if (argc > 8) omp_set_num_threads(atoi(argv[8]));
  signal(SIGINT, [](int) { quit = 1; }); signal(SIGTERM, [](int) { quit = 1; });
  auto t0 = chrono::steady_clock::now(); auto sec = [&] { return chrono::duration<double>(chrono::steady_clock::now() - t0).count(); };
  Finish f(argv[1]); Contradiction c(argv[3]), one(argv[4]);
  const int L = atoi(argv[5]); const double limit = atof(argv[6]) * 3600; const int swap_rows[4] = {0, 2, 1, 3};
  // the combined automaton
  struct State { int f, c; uint8_t a; }; vector<State> S; vector<array<int, 4>> T; const u64 HS = 1 << 25, HM = HS - 1; vector<int> H(HS, -1);
  auto get = [&](State p) { u64 h = ((u64)p.f * 0x9E3779B97F4A7C15ull) ^ ((u64)p.c * 0xD1B54A32D192ED03ull) ^ ((u64)p.a * 0xff51afd7ed558ccdull); h ^= h >> 31; h *= 0xbf58476d1ce4e5b9ull; h ^= h >> 29; h &= HM; while (H[h] >= 0) { State &q = S[H[h]]; if (q.f == p.f && q.c == p.c && q.a == p.a) return H[h]; h = (h + 1) & HM; } H[h] = S.size(); S.push_back(p); return (int)S.size() - 1; };
  int cz = c.first[0], az = one.first[0]; for (int i = 0; i < 60; i++) { cz = c.next[cz][0]; az = one.next[az][0]; } const int start = get({f.start, cz, (uint8_t)az});
  for (size_t i = 0; i < S.size(); i++) { array<int, 4> t; for (int x = 0; x < 4; x++) { State p = S[i]; int u = c.next[p.c][x], v = one.next[p.a][swap_rows[x]]; t[x] = u < 0 || v < 0 ? -1 : get({f.next[p.f][x], u, (uint8_t)v}); } T.push_back(t); if (S.size() > HS / 4 * 3) { puts("the combined automaton is too big"); return 1; } }
  const size_t n = S.size(); vector<int>().swap(H);
  // Q[k][i]: chances of digit 0, of 0 or 1, and of 0 to 2, for state i with k columns to go, in 65536ths.  65535 means certain; r stays below it
  vector<float> now(n), nxt(n); for (size_t i = 0; i < n; i++) if (!f.ok(S[i].f)) { int q = i; for (int k = 0; k < 12 && q >= 0; k++) q = T[q][0]; now[i] = q >= 0; } vector<State>().swap(S);
  // states are numbered in the order they are reached, so only the first upto[d] of them can come up after d columns; the rest are left out
  vector<size_t> upto(L + 1, 1); for (int d = 1; d <= L; d++) { upto[d] = upto[d - 1]; for (size_t i = d > 1 ? upto[d - 2] : 0; i < upto[d - 1]; i++) for (int z : T[i]) upto[d] = max(upto[d], (size_t)(z + 1)); }
  vector<vector<array<uint16_t, 3>>> Q(L + 1); double scale = 0, all = 0; { vector<double> x(n), y(n); for (size_t i = 0; i < n; i++) { int q = i; for (int k = 0; k < 12 && q >= 0; k++) q = T[q][0]; x[i] = q >= 0; } for (int k = 0; k < L; k++) { for (size_t i = 0; i < n; i++) { y[i] = 0; for (int z : T[i]) if (z >= 0) y[i] += x[z]; } x.swap(y); } all = x[start]; }
  for (int k = 1; k <= L; k++) { const size_t m = upto[L - k]; Q[k].resize(m);
    #pragma omp parallel for
    for (size_t i = 0; i < m; i++) { float w[4], s = 0; for (int x = 0; x < 4; x++) s += w[x] = T[i][x] >= 0 ? now[T[i][x]] : 0; nxt[i] = s / 3.7f; float a = 0; for (int x = 0; x < 3; x++) { a += w[x]; Q[k][i][x] = s > 0 ? (uint16_t)min(65535.f, ceilf(a / s * 65535)) : 0; } if (s > 0) { int last = 3; while (w[last] <= 0) last--; for (int x = last; x < 3; x++) Q[k][i][x] = 65535; } }
    now.swap(nxt); }
  scale = now[start] * pow(3.7, L); vector<float>().swap(nxt); if (scale <= 0) { puts("no such seeds"); return 0; }
  build_slices(); vector<char> ends = can_end();
  // the useful slices as bit sets: one word list per class, and what each slice can be followed by
  vector<vector<u32>> sl(16); vector<vector<int>> ix(16, vector<int>(NSL, -1)); { FILE *g = fopen(argv[2], "r"); int k; u32 u; if (!g) { printf("cannot read %s\n", argv[2]); return 1; } while (fscanf(g, "%d %u", &k, &u) == 2) if (usable[k][u] && ix[k][u] < 0) { ix[k][u] = sl[k].size(); sl[k].push_back(u); } fclose(g); }
  if (ix[0][0] < 0) { puts("the blank slice is missing"); return 1; }
  int W = 1; for (auto &x : sl) W = max<int>(W, (x.size() + 63) / 64); vector<vector<u64>> after(64); vector<u64> last(W, 0); for (size_t i = 0; i < sl[0].size(); i++) if (ends[sl[0][i]]) last[i / 64] |= 1ull << (i % 64);
  for (int t = 0; t < 64; t++) { after[t].assign(sl[t & 15].size() * W, 0); for (size_t i = 0; i < sl[t & 15].size(); i++) { u32 u = sl[t & 15][i]; for (u32 j = head[t][u]; j < head[t][u + 1]; j++) { int z = ix[t >> 2][u % CC * CC + succ[t][j]]; if (z >= 0) after[t][i * W + z / 64] |= 1ull << (z % 64); } } } random_device rd; u64 seed = (u64)rd() << 32 | rd();
  FILE *out = fopen(argv[7], "a"); if (!out) { printf("cannot write %s\n", argv[7]); return 1; } fprintf(out, "# run width %d random %llu refused %.6g of %.6g\n", L, (unsigned long long)seed, scale, all); fflush(out);
  printf("%d columns: %.3g seeds to draw from, 1 in %.0f of all; ready after %.0f s, %d threads.  Ctrl-C stops it safely.\n", L, scale, all / scale, sec(), omp_get_max_threads()); fflush(stdout);
  long drawn = 0, tested = 0, found = 0; double t1 = sec(), saved = t1, said = t1; auto total = [&] { fprintf(out, "# total width %d random %llu drawn %ld tested %ld found %ld hours %.3f threads %d\n", L, (unsigned long long)seed, drawn, tested, found, (sec() - t1) / 3600, omp_get_max_threads()); fflush(out); };
  #pragma omp parallel
  { seed_seq sq{(u32)seed, (u32)(seed >> 32), (u32)omp_get_thread_num()}; mt19937_64 g(sq); vector<u32> mark(NSL, 0), a, b; u32 stamp = 0; const int NEVER = 1 << 20; int cls = 0;
    auto step = [&](int r) { int t = cls | r << 4; b.clear(); if (!++stamp) { fill(mark.begin(), mark.end(), 0); stamp = 1; } for (u32 u : a) for (u32 j = head[t][u]; j < head[t][u + 1]; j++) { u32 v = u % CC * CC + succ[t][j]; if (mark[v] != stamp) { mark[v] = stamp; b.push_back(v); } } a.swap(b); cls = t >> 2; return !a.empty(); };
    auto cost = [](u32 u) { u32 p = u / CC, q = u % CC; return ((p | q) << 8) + __builtin_popcount(p) + __builtin_popcount(q); };
    auto finishes = [&](const string &v, size_t keep) { cls = 0; a.assign(1, 0); for (char x : v) { if (!step(x)) return false; if (keep && a.size() > keep) { nth_element(a.begin(), a.begin() + keep, a.end(), [&](u32 x, u32 y) { return cost(x) < cost(y); }); a.resize(keep); } } for (u32 u : a) if (ends[u]) return true; return false; };
    auto stuck_at = [&](const string &v, int s) { cls = v[s] | v[s + 1] << 2; a.clear(); for (u32 u = 0; u < NSL; u++) if (usable[cls][u]) a.push_back(u); for (int i = s + 2; i < (int)v.size(); i++) if (!step(v[i])) return i; return NEVER; };
    long d = 0, m = 0; string v; vector<u64> p(W), o(W);
    auto quick = [&](const string &v) { int c = 0; fill(p.begin(), p.end(), 0); p[ix[0][0] / 64] = 1ull << (ix[0][0] % 64); for (char x : v) { int t = c | x << 4; fill(o.begin(), o.end(), 0); const u64 *A = after[t].data(); u64 some = 0; for (int w = 0; w < W; w++) for (u64 y = p[w]; y; y &= y - 1) { const u64 *q = A + (size_t)(w * 64 + __builtin_ctzll(y)) * W; for (int k = 0; k < W; k++) o[k] |= q[k]; } for (int k = 0; k < W; k++) some |= o[k]; if (!some) return false; p.swap(o); c = t >> 2; } for (int k = 0; k < W; k++) if (p[k] & last[k]) return true; return false; };
    while (!quit) {
      v.assign(8, 0); int q = start; for (int k = L; k > 0; k--) { u32 r = g() % 65535; auto &w = Q[k][q]; int x = (r >= w[0]) + (r >= w[1]) + (r >= w[2]); v += char(x); q = T[q][x]; } d++;
      v.append(12, 0);
      if (!quick(v)) { m++; if (!finishes(v, 16) && !finishes(v, 150) && !finishes(v, 0)) {
          string s, best; for (int j = 0; j < L; j++) s += char('0' + v[8 + j]); int z = v.size() - 2; vector<int> e(v.size() + 1, NEVER); for (int i = 0; i < z; i++) if ((e[i] = stuck_at(v, i)) == NEVER) break;
          for (int i = 0; i < z && e[i] < NEVER; i++) if (e[i] < e[i + 1] && (best.empty() || e[i] - i + 1 < (int)best.size())) { best.clear(); for (int j = i; j <= e[i]; j++) best += char('0' + v[j]); }
          #pragma omp critical
          { found++; fprintf(out, "%s %s\n", s.c_str(), best.empty() ? "-" : best.c_str()); fflush(out); printf("found %s  (%s)\n", s.c_str(), best.empty() ? "only with blank sides" : best.c_str()); fflush(stdout); } } }
      if ((d & 1023) == 0) {
        #pragma omp critical
        { drawn += d; tested += m; d = m = 0; double t = sec(); if (t - t1 > limit) quit = 1; if (t - saved > 300) { saved = t; total(); } if (t - said > 60) { said = t; printf("%.2f h: %.4g drawn, %ld found\n", (t - t1) / 3600, (double)drawn, found); fflush(stdout); } }
      }
    }
    #pragma omp critical
    { drawn += d; tested += m; }
  }
  total(); fclose(out); printf("stopped: %ld drawn, %ld tested exactly, %ld found, in %.2f hours\n", drawn, tested, found, (sec() - t1) / 3600);
}
