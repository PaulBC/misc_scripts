// Can every seed of up to WIDTH columns be finished in K rows?
//   g++ -std=c++17 -O3 -march=native -fopenmp -DK=8 halves.cpp -o halves8
//   ./halves8 MODE SLICES FILTER WIDTH OUT [DIE_LATER] [MAXBAD]
// MODE    any    anything may stand beside the seed
//         blank  dead cells beside the seed; the new rows may spread out past it
//         walls  nothing may ever be alive outside the seed's columns
// SLICES  the only slices that may be used: "class slice" per line.  A yes is a proof; a no may just mean that more slices are needed.
// FILTER  automaton of the seeds to look at: contra6.txt (any, blank) or walls5.txt (walls)
// OUT     seeds that could not be filled.  Empty = every seed of up to WIDTH columns is finished in K rows.
// DIE_LATER  seeds to leave out although FILTER accepts them (walls only)
//
// A half is the start of a seed.  What matters about it is the set of slices its filling can end with, and the state of FILTER.  If two halves
// are in the same state and the set of one contains the set of the other, the larger set can be dropped: whatever finishes the smaller finishes
// the larger.  Halves are made in order of width, so a dropped half is never narrower than the one that stands in for it.
// Right halves are mirror images of left halves.  Two halves that overlap in two columns fit if their sets have a slice in common.
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>
#include <string>
#include <vector>
using namespace std;
typedef uint64_t u64; typedef uint32_t u32;
#ifndef K
#define K 8
#endif
const int CC = 1 << K;
struct Half { u32 state, parent; u64 set; char digit, cls; };   // cls = last two digits, p + 4q
static const u32 NONE = ~0u;
static vector<int> D; static vector<char> accept_; static int start_[16];

static bool stable(int a, int b, int c) {      // middle column b stable in row B, rows 1 to K and the empty row below
  for (int i = 1; i <= K + 2; i++) {
    int m = __builtin_popcount(a >> (i - 1) & 7) + __builtin_popcount(c >> (i - 1) & 7) + (b >> (i - 1) & 1) + (b >> (i + 1) & 1); bool l = b >> i & 1;
    if (l != (m == 3 || (m == 2 && l))) return false;
  }
  return true;
}
static void bad_file(const char *s) { printf("cannot read %s\n", s); exit(1); }

int main(int argc, char **argv) {
  if (argc < 6) { puts("usage: halves any|blank|walls SLICES FILTER WIDTH OUT [DIE_LATER] [MAXBAD]"); return 1; }
  auto t0 = chrono::steady_clock::now(); auto sec = [&] { return chrono::duration<double>(chrono::steady_clock::now() - t0).count(); };
  string mode = argv[1]; bool any = mode == "any", walls = mode == "walls"; if (!any && !walls && mode != "blank") { puts("MODE is any, blank or walls"); return 1; }
  const int width = atoi(argv[4]), total = any ? width : width + 4, arm = (total + 3) / 2;   // blank and walls: two blank columns at each end
  const size_t maxbad = argc > 7 ? atol(argv[7]) : 40000;

  // the filter
  int n; { FILE *f = fopen(argv[3], "r"); if (!f || fscanf(f, "%d", &n) != 1) bad_file(argv[3]);
    for (int i = 0; i < (walls ? 1 : 16); i++) if (fscanf(f, "%d", &start_[i]) != 1) bad_file(argv[3]);
    D.resize(4 * (size_t)n); accept_.assign(n, 1);
    for (int i = 0; i < n; i++) { for (int a = 0; a < 4; a++) if (fscanf(f, "%d", &D[4 * (size_t)i + a]) != 1) bad_file(argv[3]); int z; if (walls) { if (fscanf(f, "%d", &z) != 1) bad_file(argv[3]); accept_[i] = z; } }
    fclose(f); }
  if (walls && argc > 6 && strcmp(argv[6], "-")) {      // one new state for each beginning of a seed that is left out
    FILE *f = fopen(argv[6], "r"); if (!f) bad_file(argv[6]); char b[999]; map<string, int> id; vector<int> from;
    auto state = [&](const string &p, int old) { auto r = id.emplace(p, (int)accept_.size()); if (r.second) { for (int a = 0; a < 4; a++) { int z = D[4 * (size_t)old + a]; D.push_back(z); } char c = accept_[old]; accept_.push_back(c); } return r.first->second; };
    int old0 = start_[0]; start_[0] = state("00", old0);
    while (fscanf(f, "%998s", b) == 1) { string w = string(b) + "00", p = "00"; int old = old0, now = start_[0];
      for (char ch : w) { old = D[4 * (size_t)old + ch - 48]; if (old < 0) break; p += ch; int z = state(p, old); D[4 * (size_t)now + ch - 48] = z; now = z; }
      if (old >= 0) accept_[now] = 0; }
    fclose(f); n = accept_.size();
  }

  // the slices, numbered within their class, and what can follow each
  vector<vector<int>> sl(16), ix(16, vector<int>(CC * CC, -1));
  { FILE *f = fopen(argv[2], "r"); if (!f) bad_file(argv[2]); int c, u; while (fscanf(f, "%d %d", &c, &u) == 2) if (ix[c][u] < 0) { ix[c][u] = sl[c].size(); sl[c].push_back(u); } fclose(f); }
  if (ix[0][0] < 0) { ix[0][0] = sl[0].size(); sl[0].push_back(0); }
  int W[16]; for (int c = 0; c < 16; c++) W[c] = max<int>(1, (sl[c].size() + 63) / 64);
  vector<vector<vector<int>>> next(64);
  for (int t = 0; t < 64; t++) { int c = t & 15, k = t >> 2; next[t].resize(sl[c].size()); vector<vector<int>> by(CC); for (int v : sl[k]) by[v / CC].push_back(v);
    for (size_t i = 0; i < sl[c].size(); i++) { int u = sl[c][i], x = u / CC, y = u % CC; for (int v : by[y]) if (stable((t & 3) | x << 2, (t >> 2 & 3) | y << 2, (t >> 4) | (v % CC) << 2)) next[t][i].push_back(ix[k][v]); } }

  // left halves
  vector<Half> H; vector<u64> P; vector<vector<u32>> at(n); FILE *out = fopen(argv[5], "w"); if (!out) bad_file(argv[5]);
  auto word = [&](u32 i) { string w; while (H[i].parent != NONE) { w += char(48 + H[i].digit); i = H[i].parent; } int c = H[i].cls; w += char(48 + (c >> 2)); w += char(48 + (c & 3)); reverse(w.begin(), w.end()); return w; };
  if (any) { for (int c = 0; c < 16; c++) if (start_[c] >= 0) { Half h{(u32)start_[c], NONE, P.size(), 0, (char)c}; P.resize(P.size() + W[c], 0); for (size_t i = 0; i < sl[c].size(); i++) P[h.set + i / 64] |= 1ull << (i % 64); at[h.state].push_back(H.size()); H.push_back(h); } }
  else {
    int q = start_[0]; vector<u64> s(W[0], 0); s[ix[0][0] / 64] |= 1ull << (ix[0][0] % 64);
    if (!walls) { for (int i = 0; i < 60; i++) q = D[4 * (size_t)q];
      for (bool ch = true; ch;) { ch = false; for (size_t i = 0; i < sl[0].size(); i++) if (s[i / 64] >> (i % 64) & 1) for (int z : next[0][i]) if (!(s[z / 64] >> (z % 64) & 1)) { s[z / 64] |= 1ull << (z % 64); ch = true; } } }
    P = s; at[q].push_back(0); H.push_back({(u32)q, NONE, 0, 0, 0});
  }
  size_t lo = 0, bad = 0; vector<u64> b(65536);
  for (int len = 3; len <= arm; len++) { size_t hi = H.size();
    for (size_t i = lo; i < hi; i++) for (int a = 0; a < 4; a++) {
      int q = D[4 * (size_t)H[i].state + a]; if (q < 0) continue;
      int c = H[i].cls, t = c | a << 4, k = t >> 2; fill(b.begin(), b.begin() + W[k], 0);
      for (int w = 0; w < W[c]; w++) for (u64 v = P[H[i].set + w]; v; v &= v - 1) for (int z : next[t][w * 64 + __builtin_ctzll(v)]) b[z >> 6] |= 1ull << (z & 63);
      u64 some = 0; for (int w = 0; w < W[k]; w++) some |= b[w];
      if (!some) { bad++; fprintf(out, "%s%d\n", word(i).c_str(), a); continue; }
      bool dropped = false; for (u32 e : at[q]) if (H[e].cls == k) { u64 x = 0; const u64 *p = &P[H[e].set]; for (int w = 0; w < W[k] && !x; w++) x = p[w] & ~b[w]; if (!x) { dropped = true; break; } }
      if (dropped) continue;
      Half h{(u32)q, (u32)i, P.size(), (char)a, (char)k}; P.insert(P.end(), b.begin(), b.begin() + W[k]); at[q].push_back(H.size()); H.push_back(h);
    }
    lo = hi;
  }
  if (bad) { fclose(out); printf("%s, %d columns, %d rows: %zu halves already cannot be filled\n", mode.c_str(), width, K, bad); return 2; }

  // every left half against every right half
  vector<unsigned char> len(H.size()); for (size_t i = 0; i < H.size(); i++) len[i] = H[i].parent == NONE ? 2 : len[H[i].parent] + 1;
  vector<vector<u32>> by(16); for (size_t i = 0; i < H.size(); i++) by[H[i].cls].push_back(i);
  double pairs = 0; bool stop = false;
  for (int c = 0; c < 16 && !stop; c++) { int m = (c & 3) << 2 | c >> 2, w = W[c], nb = sl[c].size(); if (by[c].empty() || by[m].empty()) continue;
    // common slices first, so that most pairs are settled by the first word
    vector<int> mirror(nb), order(nb); vector<double> cl(nb, 0), cr(nb, 0);
    for (int j = 0; j < nb; j++) { int u = sl[c][j]; mirror[j] = ix[m][(u % CC) * CC + u / CC]; order[j] = j; }
    for (size_t z = 0; z < by[c].size(); z += 7) { const u64 *p = &P[H[by[c][z]].set]; for (int j = 0; j < nb; j++) cl[j] += p[j / 64] >> (j % 64) & 1; }
    for (size_t z = 0; z < by[m].size(); z += 7) { const u64 *p = &P[H[by[m][z]].set]; for (int j = 0; j < nb; j++) if (mirror[j] >= 0) cr[j] += p[mirror[j] / 64] >> (mirror[j] % 64) & 1; }
    sort(order.begin(), order.end(), [&](int x, int y) { return cl[x] * cr[x] > cl[y] * cr[y]; });
    size_t A = by[c].size(), B = by[m].size(); vector<u64> L(A * w, 0), R(B * w, 0), L0(A), R0(B); vector<string> rw(B);
    #pragma omp parallel for
    for (size_t i = 0; i < A; i++) { const u64 *p = &P[H[by[c][i]].set]; for (int j = 0; j < nb; j++) if (p[order[j] / 64] >> (order[j] % 64) & 1) L[i * w + j / 64] |= 1ull << (j % 64); L0[i] = L[i * w]; }
    #pragma omp parallel for
    for (size_t i = 0; i < B; i++) { const u64 *p = &P[H[by[m][i]].set]; for (int j = 0; j < nb; j++) { int q = mirror[order[j]]; if (q >= 0 && (p[q / 64] >> (q % 64) & 1)) R[i * w + j / 64] |= 1ull << (j % 64); } R0[i] = R[i * w]; rw[i] = word(by[m][i]); }
    #pragma omp parallel for schedule(dynamic, 1)
    for (size_t i0 = 0; i0 < A; i0 += 256) { if (stop) continue; vector<string> found;
      for (size_t j0 = 0; j0 < B && found.size() <= 5000; j0 += 2048) for (size_t i = i0; i < min(A, i0 + 256); i++) { u64 a = L0[i]; const u64 *p = &L[i * w]; int la = len[by[c][i]];
        for (size_t j = j0; j < min(B, j0 + 2048); j++) if (!(a & R0[j])) {
          if (la + (int)rw[j].size() - 2 > total) continue;
          const u64 *r = &R[j * w]; bool fit = false; for (int k = 1; k < w && !fit; k++) fit = p[k] & r[k]; if (fit) continue;
          int q = H[by[c][i]].state; for (int k = (int)rw[j].size() - 3; k >= 0 && q >= 0; k--) q = D[4 * (size_t)q + rw[j][k] - 48];   // is it a seed we care about?
          if (mode == "blank") for (int k = 0; k < 60 && q >= 0; k++) q = D[4 * (size_t)q];
          if (q < 0 || !accept_[q]) continue;
          string s = word(by[c][i]); for (int k = (int)rw[j].size() - 3; k >= 0; k--) s += rw[j][k]; found.push_back(s);
        } }
      #pragma omp critical
      { pairs += (double)min(A - i0, (size_t)256) * B; bad += found.size(); for (auto &s : found) fprintf(out, "%s\n", s.c_str()); if (bad >= maxbad) stop = true; }
    }
  }
  fclose(out);
  if (bad) printf("%s, %d columns, %d rows: %zu%s seeds not filled, %zu halves, %.0f s\n", mode.c_str(), width, K, bad, stop ? " or more" : "", H.size(), sec());
  else printf("%s: every seed of up to %d columns can be finished in %d rows (%zu halves, %.3g pairs, %.0f s)\n", mode.c_str(), width, K, H.size(), pairs, sec());
  return bad ? 2 : 0;
}
