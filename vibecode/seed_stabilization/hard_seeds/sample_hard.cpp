// A fair sample of seeds that need more than K rows, each cut down to the shortest pieces that already do.
//   g++ -std=c++17 -O3 -march=native -fopenmp -DK=6 sample_hard.cpp -o sample_hard6
//   ./sample_hard6 FINISH4 ONE_ROW SIX_ROWS WIDTH SECONDS OUT
// Seeds of WIDTH columns with blank sides and no contradiction one row above or below are drawn with equal chances.  The 4-row automaton passes
// about 99% of them at once; the rest are checked with the K-row slices (K at least 4).  Seeds contradicted within 6 rows are left out.
// OUT, one line per seed (appended): the seed, then every shortest piece in it that can't be stabilized in K rows with its sides open.
// Zeros at the end of a piece can be blank columns outside the seed.
#include "../finish_dfa/dfa.hpp"
#include <chrono>
#include <ctime>
#include <omp.h>
#include <unistd.h>
int main(int argc, char **argv) {
  if (argc < 7) { puts("usage: ./sample_hard FINISH4 ONE_ROW SIX_ROWS WIDTH SECONDS OUT"); return 1; }
  build_slices(); vector<char> ends = can_end(); Finish f4(argv[1]); Contradiction one(argv[2]), six(argv[3]); const int L = atoi(argv[4]); const double limit = atof(argv[5]); Sampler S(one, L);
  if (L > 120) { puts("at most 120 columns"); return 1; }
  FILE *out = fopen(argv[6], "a"); if (!out) { puts("cannot write"); return 1; }
  unsigned seed = time(0) ^ getpid(); printf("random seed %u\n", seed);
  auto t0 = chrono::steady_clock::now(); auto sec = [&] { return chrono::duration<double>(chrono::steady_clock::now() - t0).count(); };
  long drawn = 0, contradicted = 0, over4 = 0, hard = 0;
  #pragma omp parallel reduction(+ : drawn, contradicted, over4, hard)
  {
    mt19937_64 g(seed * 1000003ull + omp_get_thread_num()); Sweep sw; const int B = 64; vector<array<char, 128>> w(B); int s[B], q[B];
    // keep = 0: exact.  Otherwise only the `keep` shallowest slices are carried along: a success is real, a failure may not be.
    auto finishes = [&](const string &v, size_t keep) { sw.blank(); for (char x : v) { if (!sw.step(x)) return false; if (keep && sw.set.size() > keep) { auto cost = [](u32 u) { u32 a = u / CC, b = u % CC; return ((a | b) << 8) + __builtin_popcount(a) + __builtin_popcount(b); }; nth_element(sw.set.begin(), sw.set.begin() + keep, sw.set.end(), [&](u32 a, u32 b) { return cost(a) < cost(b); }); sw.set.resize(keep); } } for (u32 u : sw.set) if (ends[u]) return true; return false; };
    const int NEVER = 1 << 20;
    auto stuck_at = [&](const string &v, int a) { sw.open(v[a], v[a + 1]); for (int i = a + 2; i < (int)v.size(); i++) if (!sw.step(v[i])) return i; return NEVER; };
    while (sec() < limit) for (int rep = 0; rep < 200; rep++) {
      for (int b = 0; b < B; b++) { s[b] = f4.start; q[b] = 0; }
      for (int k = L; k > 0; k--) for (int b = 0; b < B; b++) { int x = S.draw(k, q[b], (u32)g()); w[b][L - k] = x; s[b] = f4.next[s[b]][x]; __builtin_prefetch(&f4.next[s[b]]); }
      drawn += B;
      for (int b = 0; b < B; b++) { if (f4.ok(s[b])) continue; string v = string(12, 0) + string(w[b].data(), L) + string(12, 0);
        if (six.contradicted(v)) { contradicted++; continue; } over4++; if (finishes(v, 48) || finishes(v, 400) || finishes(v, 0)) continue;
        hard++; vector<int> e(v.size() + 1, NEVER); int m = v.size() - 2; for (int a = 0; a < m; a++) if ((e[a] = stuck_at(v, a)) == NEVER) break;
        string line; for (int j = 0; j < L; j++) line += char('0' + w[b][j]); for (int a = 0; a < m && e[a] < NEVER; a++) if (e[a] < e[a + 1]) { line += ' '; for (int j = a; j <= e[a]; j++) line += char('0' + v[j]); }
        #pragma omp critical
        { fprintf(out, "%s\n", line.c_str()); fflush(out); } }
    }
  }
  printf("%.0fs: %ld seeds drawn, %ld contradicted within 6 rows, %ld need more than 4 rows, %ld need more than %d\n", sec(), drawn, contradicted, over4, hard, K);
}
