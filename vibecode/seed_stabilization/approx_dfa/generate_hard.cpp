// A fair sample of seeds that need more than K rows, made by running an approximate automaton in reverse.
//   g++ -std=c++17 -O3 -march=native -fopenmp -DK=6 generate_hard.cpp -o generate_hard6
//   ./generate_hard6 APPROX LANGUAGE ONE_ROW FINISH4|- WIDTH SECONDS OUT
// APPROX never says yes wrongly, so every seed that needs more than its number of rows is among those it refuses.  This combines it with LANGUAGE (a
// contradiction automaton, possibly with some windows banned) and "no contradiction one row above", counts the refused seeds of WIDTH columns, and
// draws from them with equal chances.  FINISH4 throws out many false alarms at once.  The rest are checked exactly with K rows; use the K of APPROX.
// OUT, one line per hard seed (appended): the seed, then its shortest pieces that can't be stabilized in K rows with the sides open.
// Memory: about 1 GB for 40 columns with the 6-row automaton, plus the 4-row one.
#include "../finish_dfa/dfa.hpp"
#include <chrono>
#include <cmath>
#include <ctime>
#include <memory>
#include <omp.h>
#include <unistd.h>
int main(int argc, char **argv) {
  if (argc < 8) { puts("usage: ./generate_hard APPROX LANGUAGE ONE_ROW FINISH4|- WIDTH SECONDS OUT"); return 1; }
  auto t0 = chrono::steady_clock::now(); auto sec = [&] { return chrono::duration<double>(chrono::steady_clock::now() - t0).count(); };
  Finish f(argv[1]); Contradiction c(argv[2]), one(argv[3]); unique_ptr<Finish> f4; if (string(argv[4]) != "-") f4.reset(new Finish(argv[4])); const int L = atoi(argv[5]); const double limit = atof(argv[6]); const int swap_rows[4] = {0, 2, 1, 3};
  struct State { int f, c; uint8_t a; }; vector<State> S; vector<array<int, 4>> T; const u64 HS = 1 << 26, HM = HS - 1; vector<int> H(HS, -1);
  auto get = [&](State p) { u64 h = ((u64)p.f * 0x9E3779B97F4A7C15ull) ^ ((u64)p.c * 0xD1B54A32D192ED03ull) ^ ((u64)p.a * 0xff51afd7ed558ccdull); h ^= h >> 31; h *= 0xbf58476d1ce4e5b9ull; h ^= h >> 29; h &= HM; while (H[h] >= 0) { State &q = S[H[h]]; if (q.f == p.f && q.c == p.c && q.a == p.a) return H[h]; h = (h + 1) & HM; } H[h] = S.size(); S.push_back(p); return (int)S.size() - 1; };
  int cz = c.first[0], az = one.first[0]; for (int i = 0; i < 60; i++) { cz = c.next[cz][0]; az = one.next[az][0]; } const int start = get({f.start, cz, (uint8_t)az});
  for (size_t i = 0; i < S.size(); i++) { array<int, 4> t; for (int x = 0; x < 4; x++) { State p = S[i]; int u = c.next[p.c][x], v = one.next[p.a][swap_rows[x]]; t[x] = u < 0 || v < 0 ? -1 : get({f.next[p.f][x], u, (uint8_t)v}); } T.push_back(t); if (S.size() > 45000000) { puts("the combined automaton is too big"); return 1; } }
  const size_t n = S.size(); vector<int>().swap(H); printf("combined automaton: %zu states\n", n);
  vector<vector<float>> C(L + 1, vector<float>(n)); for (size_t i = 0; i < n; i++) if (!f.ok(S[i].f)) { int q = i; for (int k = 0; k < 12 && q >= 0; k++) q = T[q][0]; C[0][i] = q >= 0; }      // refused seeds that can still follow, scaled by 3.7 a column
  for (int k = 1; k <= L; k++) {
    #pragma omp parallel for
    for (size_t i = 0; i < n; i++) { float s = 0; for (int x : T[i]) if (x >= 0) s += C[k - 1][x]; C[k][i] = s / 3.7f; } }
  printf("refused seeds of %d columns: about %.3g, %.0fs\n", L, C[L][start] * pow(3.7, L), sec()); fflush(stdout); if (C[L][start] <= 0) { puts("none: every seed of this width is settled"); return 0; }
  build_slices(); vector<char> ends = can_end(); FILE *out = fopen(argv[7], "a"); if (!out) { puts("cannot write"); return 1; } long drawn = 0, easy = 0, hard = 0; unsigned seed = time(0) ^ getpid(); printf("random seed %u\n", seed); const double t1 = sec();
  #pragma omp parallel reduction(+ : drawn, easy, hard)
  { mt19937_64 g(seed * 1000003ull + omp_get_thread_num()); Sweep w; const int NEVER = 1 << 20;
    auto finishes = [&](const string &v, size_t keep) { w.blank(); for (char x : v) { if (!w.step(x)) return false; if (keep && w.set.size() > keep) { auto cost = [](u32 u) { u32 a = u / CC, b = u % CC; return ((a | b) << 8) + __builtin_popcount(a) + __builtin_popcount(b); }; nth_element(w.set.begin(), w.set.begin() + keep, w.set.end(), [&](u32 a, u32 b) { return cost(a) < cost(b); }); w.set.resize(keep); } } for (u32 u : w.set) if (ends[u]) return true; return false; };
    auto stuck_at = [&](const string &v, int a) { w.open(v[a], v[a + 1]); for (int i = a + 2; i < (int)v.size(); i++) if (!w.step(v[i])) return i; return NEVER; };
    while (sec() - t1 < limit) { string v(12, 0); int q = start; for (int k = L; k > 0; k--) { double z = 0; for (int x : T[q]) if (x >= 0) z += C[k - 1][x]; z *= uniform_real_distribution<double>(0, 1)(g); int l = -1; for (int x = 0; x < 4; x++) if (T[q][x] >= 0 && C[k - 1][T[q][x]] > 0) { l = x; z -= C[k - 1][T[q][x]]; if (z < 0) break; } v += char(l); q = T[q][l]; }
      drawn++; if (f4) { int s = f4->start; for (int j = 0; j < L; j++) s = f4->next[s][(int)v[12 + j]]; if (f4->ok(s)) { easy++; continue; } } v += string(12, 0); if (finishes(v, 48) || finishes(v, 400) || finishes(v, 0)) continue;
      hard++; int m = v.size() - 2; vector<int> e(v.size() + 1, NEVER); for (int a = 0; a < m; a++) if ((e[a] = stuck_at(v, a)) == NEVER) break; string s; for (int j = 0; j < L; j++) s += char('0' + v[12 + j]); for (int a = 0; a < m && e[a] < NEVER; a++) if (e[a] < e[a + 1]) { s += ' '; for (int j = a; j <= e[a]; j++) s += char('0' + v[j]); }
      #pragma omp critical
      { fprintf(out, "%s\n", s.c_str()); fflush(out); } } }
  printf("%.0fs of drawing: %ld refused seeds drawn, %ld settled by the 4-row automaton, %ld need more than %d rows\n", sec() - t1, drawn, easy, hard, K);
}
