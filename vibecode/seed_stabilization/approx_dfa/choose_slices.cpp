// How few slices are enough?  Finds the slices most used in stabilizing seeds in K rows, most used first.
//   g++ -std=c++17 -O3 -march=native -fopenmp -DK=6 choose_slices.cpp -o choose6
//   ./choose6 OUT ONE_ROW SEEDS_PER_ROUND ROUNDS [TRAINING_SEEDS]
// Each round finds the cheapest way through each seed, where a slice costs more the less it was used in the round before, so the seeds come to share slices.
// The seeds are random ones of 40 columns, or the first word of each line of TRAINING_SEEDS.  OUT has a slice per line: class, slice, times used.
// Keeping only some slices can lose ways to finish a seed but can't add any.  ../finish_dfa/build_dfa.cpp makes an automaton from the first N.
#include "../finish_dfa/dfa.hpp"
#include <chrono>
#include <cmath>
#include <ctime>
#include <fstream>
#include <sstream>
int main(int argc, char **argv) {
  if (argc < 5) { puts("usage: ./choose OUT ONE_ROW SEEDS_PER_ROUND ROUNDS [TRAINING_SEEDS]"); return 1; }
  auto t0 = chrono::steady_clock::now(); auto sec = [&] { return chrono::duration<double>(chrono::steady_clock::now() - t0).count(); };
  build_slices(); Contradiction one(argv[2]); const long N = atol(argv[3]); const int rounds = atoi(argv[4]); unsigned seed = time(0); printf("random seed %u\n", seed); Sampler S(one, 40);
  vector<string> train; if (argc > 5) { ifstream f(argv[5]); string l, w; while (getline(f, l)) { istringstream i(l); if (i >> w) { for (char &c : w) c -= '0'; train.push_back(w); } } if (train.empty()) { puts("no training seeds"); return 1; } }
  const float INF = 1e30f; vector<vector<float>> cost(16, vector<float>(NSL, INF)); for (int c = 0; c < 16; c++) for (u32 u = 0; u < NSL; u++) if (usable[c][u]) cost[c][u] = 1 + .05f * __builtin_popcount(u);
  auto cheapest = [&](const string &w, vector<pair<int, u32>> &path) {
    static thread_local vector<float> d, e; static thread_local vector<vector<uint8_t>> from; string v = string(12, 0) + w + string(12, 0); int n = v.size(), c = 0; d.assign(NSL, INF); e.assign(NSL, INF); if ((int)from.size() < n) from.resize(n, vector<uint8_t>(NSL)); vector<u32> act{0}, na; d[0] = 0;
    for (int i = 0; i < n; i++) { int t = c | v[i] << 4; na.clear(); for (u32 u : act) { for (u32 j = head[t][u]; j < head[t][u + 1]; j++) { u32 z = u % CC * CC + succ[t][j]; float r = d[u] + cost[t >> 2][z]; if (r < e[z]) { if (e[z] >= INF) na.push_back(z); e[z] = r; from[i][z] = u / CC; } } d[u] = INF; } c = t >> 2; d.swap(e); act.swap(na); if (act.empty()) return false; }
    if (d[0] >= INF) return false; path.clear(); u32 u = 0; for (int i = n - 1; i >= 0; i--) { path.push_back({(i ? v[i - 1] : 0) | v[i] << 2, u}); u = (u32)from[i][u] * CC + u / CC; } return true; };
  vector<vector<double>> use;
  for (int r = 0; r < rounds; r++) { use.assign(16, vector<double>(NSL, 0)); long done = 0;
    #pragma omp parallel reduction(+ : done)
    { vector<vector<double>> my(16, vector<double>(NSL, 0)); vector<pair<int, u32>> p;
      #pragma omp for schedule(dynamic, 64)
      for (long i = 0; i < N; i++) { string w; if (train.empty()) { mt19937 g(seed + r * 1000003u + (unsigned)i * 2654435761u); int q = 0; for (int k = 40; k > 0; k--) w += char(S.draw(k, q, g())); } else w = train[(r * N + i) % train.size()]; if (cheapest(w, p)) { done++; for (auto &x : p) my[x.first][x.second]++; } }
      #pragma omp critical
      for (int c = 0; c < 16; c++) for (u32 u = 0; u < NSL; u++) use[c][u] += my[c][u]; }
    double total = 0; size_t n = 0; for (auto &v : use) for (double x : v) if (x > 0) { total += x; n++; }
    printf("round %d: %ld of %ld seeds finished, using %zu different slices, %.0fs\n", r + 1, done, N, n, sec()); fflush(stdout);
    for (int c = 0; c < 16; c++) for (u32 u = 0; u < NSL; u++) if (usable[c][u]) cost[c][u] = 1 + (float)log((total + 1) / (use[c][u] + .1)); }
  vector<pair<double, pair<int, u32>>> o; for (int c = 0; c < 16; c++) for (u32 u = 0; u < NSL; u++) if (use[c][u] > 0) o.push_back({use[c][u], {c, u}}); sort(o.rbegin(), o.rend());
  FILE *f = fopen(argv[1], "w"); if (!f) { puts("cannot write"); return 1; } for (auto &x : o) fprintf(f, "%d %u %.0f\n", x.second.first, x.second.second, x.first); fclose(f);
}
