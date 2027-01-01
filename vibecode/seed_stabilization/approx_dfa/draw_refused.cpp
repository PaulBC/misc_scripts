// Draws seeds evenly from those an automaton refuses, without checking them.  learn.cpp learns from them; generate_hard.cpp is for finding truly hard ones.
//   g++ -std=c++17 -O3 -march=native -fopenmp draw_refused.cpp -o draw_refused
//   ./draw_refused APPROX LANGUAGE ONE_ROW WIDTH SEEDS > OUT
// LANGUAGE is a contradiction automaton.  Seeds it rejects, or that are contradicted one row above, are left out.  One seed per line, as digits A + 2 B.
#include "../finish_dfa/dfa.hpp"
#include <cmath>
#include <omp.h>
#include <random>
int main(int argc, char **argv) {
  if (argc < 6) { fputs("usage: ./draw_refused APPROX LANGUAGE ONE_ROW WIDTH SEEDS > OUT\n", stderr); return 1; }
  Finish f(argv[1]); Contradiction c(argv[2]), one(argv[3]); const int L = atoi(argv[4]), swap_rows[4] = {0, 2, 1, 3}; const long N = atol(argv[5]);
  struct State { int f, c; uint8_t a; }; vector<State> S; vector<array<int, 4>> T; size_t HM = (1 << 22) - 1; vector<int> H(HM + 1, -1);
  auto mix = [](const State &p) { u64 h = ((u64)p.f * 0x9E3779B97F4A7C15ull) ^ ((u64)p.c * 0xD1B54A32D192ED03ull) ^ ((u64)p.a * 0xff51afd7ed558ccdull); h ^= h >> 31; h *= 0xbf58476d1ce4e5b9ull; return h ^ h >> 29; };
  auto get = [&](State p) { size_t h = mix(p) & HM; while (H[h] >= 0) { State &q = S[H[h]]; if (q.f == p.f && q.c == p.c && q.a == p.a) return H[h]; h = (h + 1) & HM; } int r = H[h] = S.size(); S.push_back(p);
    if (S.size() * 2 > HM) { HM = HM * 2 + 1; H.assign(HM + 1, -1); for (size_t i = 0; i < S.size(); i++) { size_t q = mix(S[i]) & HM; while (H[q] >= 0) q = (q + 1) & HM; H[q] = i; } } return r; };
  int cz = c.first[0], az = one.first[0]; for (int i = 0; i < 60; i++) { cz = c.next[cz][0]; az = one.next[az][0]; } const int start = get({f.start, cz, (uint8_t)az});
  for (size_t i = 0; i < S.size(); i++) { array<int, 4> t; for (int x = 0; x < 4; x++) { State p = S[i]; int u = c.next[p.c][x], v = one.next[p.a][swap_rows[x]]; t[x] = u < 0 || v < 0 ? -1 : get({f.next[p.f][x], u, (uint8_t)v}); } T.push_back(t); }
  const size_t n = S.size(); vector<int>().swap(H); vector<vector<float>> C(L + 1, vector<float>(n)); for (size_t i = 0; i < n; i++) if (!f.ok(S[i].f)) { int q = i; for (int k = 0; k < 12 && q >= 0; k++) q = T[q][0]; C[0][i] = q >= 0; }      // refused seeds that can still follow, scaled by 3.7 a column
  for (int k = 1; k <= L; k++) {
    #pragma omp parallel for
    for (size_t i = 0; i < n; i++) { float s = 0; for (int x : T[i]) if (x >= 0) s += C[k - 1][x]; C[k][i] = s / 3.7f; } }
  fprintf(stderr, "about %.3g seeds of %d columns are refused\n", C[L][start] * pow(3.7, L), L); if (C[L][start] <= 0) return 0;
  #pragma omp parallel
  { mt19937 g(random_device{}() + omp_get_thread_num());
    #pragma omp for
    for (long j = 0; j < N; j++) { string v; int q = start; for (int k = L; k > 0; k--) { double z = 0; for (int x : T[q]) if (x >= 0) z += C[k - 1][x]; z *= uniform_real_distribution<double>(0, 1)(g); int l = -1; for (int x = 0; x < 4; x++) if (T[q][x] >= 0 && C[k - 1][T[q][x]] > 0) { l = x; z -= C[k - 1][T[q][x]]; if (z < 0) break; } v += char('0' + l); q = T[q][l]; }
      #pragma omp critical
      puts(v.c_str()); } }
}
