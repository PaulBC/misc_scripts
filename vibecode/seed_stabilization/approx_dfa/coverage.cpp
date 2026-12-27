// ./coverage ONE_ROW SIX_ROWS SECONDS FILE ...     Share of random seeds each automaton accepts, by width, and the share accepted by at least one.
// The seeds have blank sides, no contradiction one row above or below, and none within 6 rows below.  All the automata see the same seeds.
#include "../finish_dfa/dfa.hpp"
#include <chrono>
#include <ctime>
int main(int argc, char **argv) {
  if (argc < 5) { puts("usage: ./coverage ONE_ROW SIX_ROWS SECONDS_PER_WIDTH FILE ..."); return 1; }
  Contradiction one(argv[1]), six(argv[2]); const double limit = atof(argv[3]); vector<Finish> f; for (int i = 4; i < argc; i++) f.emplace_back(argv[i]); const int M = f.size(), B = 64; unsigned seed = time(0); printf("random seed %u\n", seed);
  for (int i = 0; i < M; i++) printf("automaton %d: %s, %d states\n", i + 1, argv[i + 4], f[i].n);
  for (int L : {10, 20, 40, 60, 100, 200}) { Sampler S(one, L); long n = 0; vector<long> no(M + 1, 0); auto t0 = chrono::steady_clock::now();
    #pragma omp parallel
    { vector<long> q(M + 1, 0); long c = 0; vector<string> w(B); int s[B]; vector<vector<char>> ok(M, vector<char>(B));
      #pragma omp for schedule(dynamic, 16)
      for (long b = 0; b < 60000; b++) { if (chrono::duration<double>(chrono::steady_clock::now() - t0).count() > limit) continue; mt19937 g(seed + L * 7919u + (unsigned)b * 2654435761u);
        for (auto &x : w) { x.assign(L, 0); int t = 0; for (int k = L; k > 0; k--) x[L - k] = S.draw(k, t, g()); }
        for (int m = 0; m < M; m++) { for (int i = 0; i < B; i++) s[i] = f[m].start; for (int k = 0; k < L; k++) for (int i = 0; i < B; i++) { s[i] = f[m].next[s[i]][(int)w[i][k]]; __builtin_prefetch(&f[m].next[s[i]]); } for (int i = 0; i < B; i++) ok[m][i] = f[m].ok(s[i]); }
        for (int i = 0; i < B; i++) { bool any = false; for (int m = 0; m < M; m++) any |= ok[m][i]; if (!any && six.contradicted(string(12, 0) + w[i] + string(12, 0))) continue; c++; for (int m = 0; m < M; m++) q[m] += !ok[m][i]; q[M] += !any; } }
      #pragma omp critical
      { n += c; for (int m = 0; m <= M; m++) no[m] += q[m]; } }
    printf("%4d columns, %8ld seeds:", L, n); for (int m = 0; m < M; m++) printf("  (%d) %.4f%%", m + 1, 100. * (n - no[m]) / n); printf("  any %.5f%% (%ld refused)\n", 100. * (n - no[M]) / n, no[M]); fflush(stdout); }
}
