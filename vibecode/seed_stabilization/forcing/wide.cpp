// How wide can a stretch be in which whole rows are directly forced, when the pattern does not repeat?  See README.md.
//
//   g++ -O3 -march=native -o wide wide.cpp          5 forced rows
//   g++ -O3 -march=native -DROWS=4 -o wide4 wide.cpp    4 forced rows (3 and 4 are quick)
//   ./wide graph.txt                            about a minute; wide.py reads graph.txt
//
// A strip is H rows: 2 given and ROWS forced, read column by column.  Someone may try to change some cells of one row, keeping the row above it stable.
// All that matters about a change is what it did in the last two columns.  A state is the last two columns of the strip and, for each forced row, which
// changes are still open.  A stretch of columns is forced if no change that touches it can be completed.
//   LEFT    any columns may come before the stretch.  Changes may begin and stop there.
//   INSIDE  a change may begin, but none may stop.
//   RIGHT   any columns may come after it.  Only the changes that are already open matter, and none of them may stop: they must all die out.
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <vector>
using namespace std;
#ifndef ROWS
#define ROWS 5
#endif
typedef uint64_t u64; typedef uint32_t u32;
const int H = ROWS + 2, SHIFT = 2 * H; const u64 COL = (1 << H) - 1;
typedef int Table[8][8][8][8];                      // [above][row][below][open changes] -> open changes one column later, or -1 if not allowed
Table LEFT, INSIDE, RIGHT;
struct Bits { vector<u64> v; Bits() : v(1ull << (SHIFT + 3 * ROWS - 6)) {} bool get(u64 s) const { return v[s >> 6] >> (s & 63) & 1; } void set(u64 s) { v[s >> 6] |= 1ull << (s & 63); } };

bool stable(int up, int mid, int low) { int n = __builtin_popcount(up) + (mid & 1) + (mid >> 2) + __builtin_popcount(low); return mid >> 1 & 1 ? n == 2 || n == 3 : n != 3; }

void tables() {
  for (int u = 0; u < 8; u++) for (int m = 0; m < 8; m++) for (int l = 0; l < 8; l++) for (int k = 0; k < 8; k++) {
    int all = 0, old = 0; bool stop = false;
    for (int d = 0; d < 4; d++) {                   // d: what the change did in the last two columns (0 = no change yet)
      if (d && !(k >> (d - 1) & 1)) continue;
      for (int z = 0; z < 2; z++) {
        if (!d && !z) continue;
        if (!stable(u, m, l ^ (d | z << 2))) continue;
        int e = d >> 1 | z << 1;
        if (!e) stop = true; else { all |= 1 << (e - 1); if (d) old |= 1 << (e - 1); }
      }
    }
    bool ok = stable(u, m, l);
    LEFT[u][m][l][k] = ok ? all : -1; INSIDE[u][m][l][k] = ok && !stop ? all : -1; RIGHT[u][m][l][k] = ok && !stop ? old : -1;
  }
}
// all next states: the new column is built from the top down
void next(u64 s, const Table &T, vector<u64> &out) {
  u32 a = s & COL, b = s >> H & COL, k = s >> SHIFT; out.clear();
  struct Part { u32 c, r, open; } stack[64]; int n = 0;
  auto three = [&](int r, u32 c) { return (a >> r & 1) | (b >> r & 1) << 1 | (c >> r & 1) << 2; };
  for (u32 c = 0; c < 4; c++) stack[n++] = {c, 2, 0};
  while (n) {
    Part p = stack[--n];
    if (p.r == (u32)H) { out.push_back((u64)b | (u64)p.c << H | (u64)p.open << SHIFT); continue; }
    for (u32 x = 0; x < 2; x++) {
      u32 c = p.c | x << p.r; int e = T[three(p.r - 2, c)][three(p.r - 1, c)][three(p.r, c)][k >> 3 * (p.r - 2) & 7];
      if (e >= 0) stack[n++] = {c, p.r + 1, p.open | (u32)e << 3 * (p.r - 2)};
    }
  }
}
int main(int argc, char **argv) {
  tables(); vector<u64> out, S;                     // S: states a forced stretch can start from, then all it can reach
  { Bits seen; u64 open = ((1ull << 3 * ROWS) - 1) << SHIFT;
    for (u64 s = 0; s <= (COL << H | COL); s++) seen.set(s | open), S.push_back(s | open);
    for (size_t i = 0; i < S.size(); i++) { next(S[i], LEFT, out); for (u64 t : out) if (!seen.get(t)) seen.set(t), S.push_back(t); } }
  printf("%d forced rows\nstates on the left      %zu\n", ROWS, S.size()); fflush(stdout);
  Bits start; for (u64 s : S) start.set(s);
  { Bits seen = start; for (size_t i = 0; i < S.size(); i++) { next(S[i], INSIDE, out); for (u64 t : out) if (!seen.get(t)) seen.set(t), S.push_back(t); } }
  printf("states inside           %zu\n", S.size()); fflush(stdout); size_t inside = S.size();
  // which of them can end the stretch: all open changes die out on the right
  Bits dies; { Bits seen; for (u64 s : S) seen.set(s);
    for (size_t i = 0; i < S.size(); i++) { if (S[i] >> SHIFT == 0) { dies.set(S[i]); continue; } next(S[i], RIGHT, out); for (u64 t : out) if (!seen.get(t)) seen.set(t), S.push_back(t); }
    printf("states on the right     %zu\n", S.size()); fflush(stdout);
    for (bool more = true; more;) { more = false; for (size_t i = S.size(); i--;) if (!dies.get(S[i])) { next(S[i], RIGHT, out); for (u64 t : out) if (dies.get(t)) { dies.set(S[i]); more = true; break; } } } }
  S.resize(inside);
  // states inside that can go on to an end
  Bits good; for (u64 s : S) if (dies.get(s)) good.set(s);
  for (bool more = true; more;) { more = false; for (size_t i = inside; i--;) if (!good.get(S[i])) { next(S[i], INSIDE, out); for (u64 t : out) if (good.get(t)) { good.set(S[i]); more = true; break; } } }
  vector<u64> G; for (u64 s : S) if (good.get(s)) G.push_back(s); vector<u64>().swap(S); sort(G.begin(), G.end()); size_t n = G.size();
  printf("in some forced stretch  %zu\n", n); fflush(stdout);
  vector<vector<u32>> to(n); for (size_t i = 0; i < n; i++) { next(G[i], INSIDE, out); for (u64 t : out) if (good.get(t)) to[i].push_back(lower_bound(G.begin(), G.end(), t) - G.begin()); }
  if (argc > 1) { FILE *f = fopen(argv[1], "w"); fprintf(f, "%d\n", H); for (size_t i = 0; i < n; i++) { fprintf(f, "%llu %d", (unsigned long long)G[i], (int)start.get(G[i]) + 2 * (int)dies.get(G[i])); for (u32 t : to[i]) fprintf(f, " %u", t); fputc('\n', f); } fclose(f); }
  // parts of the graph that contain loops (Tarjan)
  vector<u32> index(n, 0), low(n, 0), part(n, ~0u), stack; vector<pair<u32, u32>> work; u32 count = 0, parts = 0; map<size_t, int> sizes; int loops = 0;
  for (size_t r = 0; r < n; r++) if (!index[r]) {
    work.push_back({(u32)r, 0}); index[r] = low[r] = ++count; stack.push_back(r);
    while (work.size()) {
      u32 v = work.back().first;
      if (work.back().second < to[v].size()) { u32 t = to[v][work.back().second++]; if (!index[t]) { index[t] = low[t] = ++count; stack.push_back(t); work.push_back({t, 0}); } else if (part[t] == ~0u) low[v] = min(low[v], index[t]); continue; }
      work.pop_back(); if (work.size()) low[work.back().first] = min(low[work.back().first], low[v]);
      if (low[v] == index[v]) { size_t size = 0; u32 t; do { t = stack.back(); stack.pop_back(); part[t] = parts; size++; } while (t != v); bool loop = size > 1; for (u32 x : to[v]) loop |= x == v; if (loop) sizes[size]++, loops++; parts++; }
    }
  }
  printf("parts with loops        %d  (states: how many)", loops); for (auto &x : sizes) printf("  %zu: %d", x.first, x.second); puts("");
}
