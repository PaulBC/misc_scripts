// Looks for a list of banned windows that works.  See README.md.  ./check proves the result, so nothing here has to be trusted.
//
//   g++ -std=c++17 -O3 -march=native -fopenmp search.cpp -o search
//   ./search SEE FAR SHARE LEAST SECONDS OUT [SEEDS]      ./search 10 4 0.5 3 300 banned.txt
//
// First, a window is banned once the homes that can go on from it fall below SHARE of what it started with.  Waiting until none are left lets one bad window drag down many others.
// Then banned windows are allowed again one at a time, if every window keeps at least LEAST homes.  SEEDS is a file of typical seeds, to try the most common windows first.
#include "game.hpp"
#include <random>
int main(int argc, char **argv) {
  if (argc < 7) { puts("./search SEE FAR SHARE LEAST SECONDS OUT [SEEDS]"); return 1; }
  seconds(); Game g(atoi(argv[1]), atoi(argv[2])); const double share = atof(argv[3]), limit = atof(argv[5]); const int least = max(1, atoi(argv[4])); auto &can = g.level[0]; can.assign(g.count, g.every); vector<int> first(g.count); printf("trips made, %.0f s\n", seconds());
  size_t banned = 0;
  for (int round = 1;; round++) {
    g.levels(); size_t changed = 0;
    #pragma omp parallel for schedule(dynamic, 1024) reduction(+ : changed, banned)
    for (size_t w = 0; w < g.count; w++) if (!g.banned[w]) { Homes n = g.starts(w, can[w]); changed += n != can[w]; can[w] = n; int left = size(n); if (round <= 2) first[w] = left; if (!left || (w && round > 2 && left < share * first[w])) { g.banned[w] = 1; can[w] = g.none; banned++; changed++; } }
    if (!changed) { printf("round %d: %zu of %zu banned, %.0f s\n", round, banned, g.count, seconds()); break; }
  }
  g.levels(); g.write(argv[6]); mt19937_64 random(random_device{}()); vector<u32> common(g.count, 0);
  if (argc > 7) { ifstream f(argv[7]); for (string s; f >> s;) { string blank(g.see, '0'); size_t w = 0; for (char d : blank + s + blank) { w = (w << 2 | (d - '0')) & g.mask; common[w]++; } } }
  struct Old { int b; u32 w; Homes homes; };
  for (size_t before = 0; before != banned && seconds() < limit;) {
    before = banned; vector<u32> tries; for (size_t w = 0; w < g.count; w++) if (g.banned[w]) tries.push_back(w); shuffle(tries.begin(), tries.end(), random); stable_sort(tries.begin(), tries.end(), [&](u32 a, u32 b) { return common[a] > common[b]; });
    for (u32 w : tries) {
      if (seconds() > limit) break;
      for (int b = 1; b <= g.far; b++) g.level[b][w] = g.safe(b, w);
      Homes mine = g.starts(w, g.every); if (size(mine) < least) continue;
      g.banned[w] = 0; can[w] = mine; vector<Old> undo; vector<pair<int, u32>> todo; for (int b = 0; b < g.far; b++) todo.push_back({b, w}); bool fail = false;
      for (size_t i = 0; i < todo.size() && !fail; i++) {            // follow the effect on the windows before it
        auto [b, x] = todo[i]; if (b >= g.far) continue;
        for (u32 d = 0; d < 4 && !fail; d++) {
          u32 u = x >> 2 | d << 2 * (g.see - 1); if (g.banned[u]) continue; Homes n = g.safe(b + 1, u); if (n == g.level[b + 1][u]) continue;
          undo.push_back({b + 1, u, g.level[b + 1][u]}); g.level[b + 1][u] = n; todo.push_back({b + 1, u}); Homes c = g.starts(u, can[u]);
          if (c != can[u]) { undo.push_back({0, u, can[u]}); can[u] = c; if (size(c) < least) fail = true; else todo.push_back({0, u}); }
        }
        if (todo.size() > 200000) fail = true;
      }
      if (fail) { for (size_t i = undo.size(); i--;) g.level[undo[i].b][undo[i].w] = undo[i].homes; g.banned[w] = 1; can[w] = g.none; } else banned--;
    }
    printf("%zu banned, %.0f s\n", banned, seconds()); fflush(stdout);
  }
  g.write(argv[6]);
}
