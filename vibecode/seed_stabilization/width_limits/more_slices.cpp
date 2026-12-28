// Adds the slices needed to fill some seeds, as few as possible.
//   g++ -std=c++17 -O3 -march=native -fopenmp -DK=8 more_slices.cpp -o more_slices8        9 rows needs several GB of memory
//   ./more_slices8 MODE SLICES SEEDS OUT N [RANDOM]
// Takes up to N random seeds from SEEDS (the OUT file of halves) and finds for each the filling with the fewest slices not yet in the list.
// Mirror images are added too.  Every slice added can be reached from blank columns and can end in blank columns, for some seed.
#include "slices.hpp"
#include <algorithm>
#include <cstring>
#include <random>
int main(int argc, char **argv) {
  if (argc < 6) { puts("usage: more_slices any|blank|walls SLICES SEEDS OUT N [RANDOM]"); return 1; }
  bool any = !strcmp(argv[1], "any"), blank = !strcmp(argv[1], "blank"); build_slices();
  auto mirror = [](int c, u32 u) { return make_pair((c & 3) << 2 | c >> 2, (u % CC) * CC + u / CC); };
  vector<vector<char>> reach(16, vector<char>(NSL, 0)), ok = reach, in = reach; reach[0][0] = 1; vector<pair<int, u32>> todo{{0, 0}};
  while (!todo.empty()) { auto [c, u] = todo.back(); todo.pop_back(); for (int r = 0; r < 4; r++) { int t = c | r << 4, k = t >> 2; for (u32 j = head[t][u]; j < head[t][u + 1]; j++) { u32 v = u % CC * CC + succ[t][j]; if (!reach[k][v]) { reach[k][v] = 1; todo.push_back({k, v}); } } } }
  for (int c = 0; c < 16; c++) for (u32 u = 0; u < NSL; u++) if (reach[c][u]) { auto m = mirror(c, u); ok[c][u] = reach[m.first][m.second]; }
  size_t have = 0; auto add = [&](int c, u32 u) { for (int z = 0; z < 2; z++) { if (ok[c][u] && !in[c][u]) { in[c][u] = 1; have++; } auto m = mirror(c, u); c = m.first; u = m.second; } };
  { FILE *f = fopen(argv[2], "r"); int c; u32 u; if (!f) { puts("cannot read the slices"); return 1; } while (fscanf(f, "%d %u", &c, &u) == 2) add(c, u); fclose(f); } add(0, 0);
  vector<string> seeds; { FILE *f = fopen(argv[3], "r"); char b[999]; if (!f) { puts("cannot read the seeds"); return 1; } while (fscanf(f, "%998s", b) == 1) seeds.push_back(b); fclose(f); }
  u32 number = argc > 6 ? strtoul(argv[6], 0, 10) : random_device{}(); mt19937 rnd(number); shuffle(seeds.begin(), seeds.end(), rnd); if (seeds.size() > (size_t)atol(argv[5])) seeds.resize(atol(argv[5]));
  size_t before = have, never = 0; vector<vector<uint16_t>> cost; vector<vector<u32>> from; const string pad(blank ? 16 : 0, '0');
  for (auto &seed : seeds) { string s = pad + seed + pad; int L = s.size() - 1, c = (s[0] - 48) | (s[1] - 48) << 2;
    cost.assign(L, vector<uint16_t>(NSL, 65535)); from.assign(L, vector<u32>(NSL, 0));
    if (any) { for (u32 u = 0; u < NSL; u++) if (ok[c][u]) cost[0][u] = !in[c][u]; } else cost[0][0] = 0;
    for (int i = 1; i < L; i++) { int t = c | (s[i + 1] - 48) << 4, k = t >> 2;
      for (u32 u = 0; u < NSL; u++) if (cost[i - 1][u] < 65535) for (u32 j = head[t][u]; j < head[t][u + 1]; j++) { u32 v = u % CC * CC + succ[t][j]; if (!ok[k][v]) continue; int q = cost[i - 1][u] + !in[k][v]; if (q < cost[i][v]) { cost[i][v] = q; from[i][v] = u; } }
      c = k; }
    u32 b = any ? min_element(cost[L - 1].begin(), cost[L - 1].end()) - cost[L - 1].begin() : 0;
    if (cost[L - 1][b] == 65535) { printf("NEEDS MORE ROWS %s\n", any ? seed.c_str() : seed.substr(2, seed.size() - 4).c_str()); never++; continue; }
    for (int i = L - 1; i >= 0; i--) { add((s[i] - 48) | (s[i + 1] - 48) << 2, b); if (i) b = from[i][b]; } }
  FILE *f = fopen(argv[4], "w"); for (int c = 0; c < 16; c++) for (u32 u = 0; u < NSL; u++) if (in[c][u]) fprintf(f, "%d %u\n", c, u); fclose(f);
  printf("%zu seeds: %zu slices -> %zu, %zu seeds cannot be finished in %d rows (random number %u)\n", seeds.size(), before, have, never, K, number);
}
