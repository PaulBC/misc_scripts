// Which repeating seeds have a trap?  See README.md.
//
//   g++ -O3 -march=native -fopenmp traps.cpp -o traps
//   ./traps N [PART PARTS] [FILE]
//
// Looks at every seed that repeats after N columns, one for each rotation and mirror image.  With PART and PARTS it does only a share of them (1 of 4, 2 of 4 ...).
// For one seed, the ways to fill it are the paths in a graph: a point is a slice (two neighbouring columns, K rows) at one of the N places, and an arrow goes to a slice
// that can follow it.  Paths that go on for ever end up going round in one strongly connected part of the graph.  A part with no wall in it is a trap.
#include "open_slices.hpp"
#include <algorithm>
#include <chrono>
#include <cstring>
#include <omp.h>
int main(int argc, char **argv) {
  if (argc < 2) { puts("./traps N [PART PARTS] [FILE]"); return 1; }
  const int N = atoi(argv[1]); int part = argc > 3 ? atoi(argv[2]) : 1, parts = argc > 3 ? atoi(argv[3]) : 1; const char *name = argc == 3 ? argv[2] : argc > 4 ? argv[4] : nullptr;
  if (N < 1 || N > 16 || part < 1 || part > parts) { puts("N must be 1 to 16, and PART 1 to PARTS"); return 1; }
  build_slices();
  vector<char> wall(NSL); for (u32 u = 0; u < NSL; u++) wall[u] = (u / CC >> (K - 2)) == 0 && (u % CC >> (K - 2)) == 0;   // both columns dead in rows K-1 and K
  vector<u32> start[16]; for (int c = 0; c < 16; c++) for (u32 u = 0; u < NSL; u++) if (usable[c][u]) start[c].push_back(u);
  // the seeds: smallest of all rotations of itself and its mirror image, and not a repeat of something shorter
  vector<u32> seeds; const u64 all = 1ull << 2 * N; auto turn = [&](u32 s) { return N == 1 ? s : s >> 2 | (s & 3) << 2 * (N - 1); }; u64 number = 0;
  for (u64 s = 0; s < all; s++) {
    bool ok = true; u32 r = s, m = 0;
    for (int i = 1; i < N && ok; i++) { r = turn(r); ok = r > s; }
    if (!ok) continue;
    for (int i = 0; i < N; i++) m = m << 2 | (s >> 2 * i & 3);
    for (int i = 0; i < N && ok; i++) { ok = m >= s; m = turn(m); }
    if (ok && (number++ % parts) == (u64)part - 1) seeds.push_back(s);
  }
  printf("%d columns, part %d of %d: %zu seeds\n", N, part, parts, seeds.size()); fflush(stdout);
  FILE *f = name ? fopen(name, "a") : nullptr; if (name && !f) { perror(name); return 1; }
  long done = 0, none = 0, found = 0; auto t0 = chrono::steady_clock::now(); double said = 0; auto sec = [&] { return chrono::duration<double>(chrono::steady_clock::now() - t0).count(); };
  #pragma omp parallel
  {
    vector<int> index((size_t)N * NSL, 0), low((size_t)N * NSL, 0); vector<char> on((size_t)N * NSL, 0); vector<u32> used, stack; struct Step { u32 v, j; }; vector<Step> path;
    #pragma omp for schedule(dynamic, 64)
    for (size_t q = 0; q < seeds.size(); q++) {
      u32 s = seeds[q]; auto digit = [&](int i) { return (int)(s >> 2 * (i % N) & 3); }; vector<int> t(N); for (int i = 0; i < N; i++) t[i] = digit(i) | digit(i + 1) << 2 | digit(i + 2) << 4;
      for (u32 v : used) index[v] = 0;
      used.clear(); int count = 0; bool endless = false, trap = false;
      auto enter = [&](u32 v) { index[v] = low[v] = ++count; on[v] = 1; stack.push_back(v); used.push_back(v); path.push_back({v, head[t[v / NSL]][v % NSL]}); };
      for (u32 u0 : start[digit(0) | digit(1) << 2]) {            // anything that goes round passes place 0
        if (index[u0]) continue;
        enter(u0);
        while (path.size()) {
          u32 v = path.back().v; int i = v / NSL; u32 u = v % NSL;
          if (path.back().j < head[t[i]][u + 1]) { u32 x = (u32)((i + 1) % N) * NSL + u % CC * CC + succ[t[i]][path.back().j++]; if (!index[x]) enter(x); else if (on[x]) low[v] = min(low[v], index[x]); continue; }
          path.pop_back(); if (path.size()) low[path.back().v] = min(low[path.back().v], low[v]);
          if (low[v] != index[v]) continue;
          size_t k = stack.size(); bool w = false; do { k--; on[stack[k]] = 0; w |= wall[stack[k] % NSL]; } while (stack[k] != v);
          bool round = stack.size() - k > 1; if (!round && N == 1) for (u32 j = head[t[0]][u]; j < head[t[0]][u + 1]; j++) round |= u % CC * CC + succ[t[0]][j] == u;
          stack.resize(k); if (round) endless = true, trap |= !w;
        }
      }
      #pragma omp critical
      {
        done++; if (!endless) none++;
        if (trap) { found++; string o; for (int i = 0; i < N; i++) o += char('0' + digit(i)); printf("trap: %s\n", o.c_str()); fflush(stdout); if (f) fprintf(f, "trap %s\n", o.c_str()), fflush(f); }
        if (sec() - said > 60) { said = sec(); printf("  %.1f%% after %.0f min\n", 100. * done / seeds.size(), said / 60); fflush(stdout); }
      }
    }
  }
  char line[300]; snprintf(line, sizeof line, "done %d columns, part %d of %d: %ld seeds, %ld with no filling, %ld with a trap, %ld without", N, part, parts, done, none, found, done - none - found);
  printf("%s   (%.0f s)\n", line, sec()); if (f) fprintf(f, "%s\n", line), fclose(f);
}
