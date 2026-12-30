// Proves the rule.  See README.md.
//
//   g++ -std=c++17 -O3 -march=native -fopenmp check.cpp -o check
//   ./check SEE FAR BANNED         ./check 10 4 banned_10.txt
//
// Starts by assuming that every home can go on from every allowed window, and takes away those with no trip to a home that can go on whatever follows, until nothing changes.
// Then every home left really can go on for ever.  Two more things are needed: blank columns must be among those left, and a home in blank columns must be able to reach the blank home.
#include "game.hpp"
int main(int argc, char **argv) {
  if (argc != 4) { puts("./check SEE FAR BANNED"); return 1; }
  seconds(); Game g(atoi(argv[1]), atoi(argv[2])); g.read(argv[3]); printf("trips made, %.0f s\n", seconds()); auto &can = g.level[0]; size_t allowed = 0; for (size_t w = 0; w < g.count; w++) { can[w] = g.banned[w] ? g.none : g.every; allowed += !g.banned[w]; }
  for (int round = 1;; round++) {
    g.levels(); size_t changed = 0, lost = 0, pairs = 0;
    #pragma omp parallel for schedule(dynamic, 1024) reduction(+ : changed, lost, pairs)
    for (size_t w = 0; w < g.count; w++) if (!g.banned[w]) { Homes n = g.starts(w, can[w]); if (n != can[w]) { changed++; can[w] = n; } lost += !any(n); pairs += size(n); }
    if (changed && round % 10) continue;
    printf("round %d: %zu windows changed, %.0f s\n", round, changed, seconds()); fflush(stdout); if (changed) continue;
    printf("%zu of %zu windows allowed, %.0f homes in each on average, %zu windows with no home\n", allowed, g.count, (double)pairs / allowed, lost);
    Homes ends = {1, 0, 0, 0}; for (bool more = true; more;) { more = false; for (int h = 0; h < 256; h++) if (!(ends[h >> 6] >> (h & 63) & 1)) for (int b = 1; b <= g.far; b++) if (meet(g.trips[b][h], ends)) { ends[h >> 6] |= 1ull << (h & 63); more = true; break; } }
    bool blank = !g.banned[0] && can[0][0] & 1, close = true; for (int k = 0; k < 4; k++) close &= !(can[0][k] & ~ends[k]);
    printf("the blank home can go on: %s.  Every home left in blank columns can reach the blank home: %s\n", blank ? "yes" : "NO", close ? "yes" : "NO");
    puts(blank && close ? "PROVED: every finite seed with no banned window, counting blank columns on both sides, can be finished." : "NOT PROVED"); return !(blank && close);
  }
}
