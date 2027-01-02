// Every middle of MIN to MAX columns that is hard between two given ends (see ends.cpp for "hard").
//   g++ -std=c++17 -O3 -march=native -fopenmp -DK=7 middles.cpp -o middles7
//   ./middles7 CONTRA6 LEFT RIGHT MIN MAX OUT              for example ./middles7 contra6.txt 0013210 123 2 18 middles.txt
// Goes through the halves of the middle from both ends.  A middle is hard if the two sets of slices share none where they meet.
// 18 columns take 12 minutes on 2 cores and about 4 GB of memory; 19 did not fit in 8 GB.
#include "../approx_dfa/sets.hpp"
#include <chrono>
int main(int argc, char **v) { auto t0 = chrono::steady_clock::now(); auto sec = [&] { return chrono::duration<double>(chrono::steady_clock::now() - t0).count(); };
  Sets S; Contradiction C(v[1]); string L = v[2], R = v[3]; reverse(R.begin(), R.end()); const int sw[4] = {0, 2, 1, 3}; for (char &x : L) x -= '0'; for (char &x : R) x -= '0'; fprintf(stderr, "ready %.0fs\n", sec());
  struct W { string m; int c, a, b; Set s; vector<uint16_t> p; vector<u64> q; void shut(bool sparse, int w) { if (sparse) p.assign(s.begin(), s.end()); else { q.assign(w, 0); for (int z : s) q[z >> 6] |= 1ull << (z & 63); } Set().swap(s); }
    void open(Set &o) const { o.assign(p.begin(), p.end()); for (size_t i = 0; i < q.size(); i++) for (u64 b = q[i]; b; b &= b - 1) o.push_back(i * 64 + __builtin_ctzll(b)); } };                     // m: what follows the end, reading inwards
  auto all_step = [&](const Set &s, int t, Set &o) { static thread_local vector<u64> m; m.assign(S.W[t >> 2], 0); o.clear(); for (int u : s) for (int z : S.post[t][u]) m[z >> 6] |= 1ull << (z & 63); for (size_t i = 0; i < m.size(); i++) for (u64 b = m[i]; b; b &= b - 1) o.push_back(i * 64 + __builtin_ctzll(b)); };
  auto grow = [&](const vector<W> &now, const string *fixed, int at, bool prune) { vector<W> nx;
    #pragma omp parallel for schedule(dynamic, 64)
    for (size_t i = 0; i < now.size(); i++) { Set cur; now[i].open(cur); for (int x = 0; x < 4; x++) { if (fixed && x != (*fixed)[at]) continue; W o; o.a = C.next[now[i].a][x]; o.b = C.next[now[i].b][sw[x]]; if (o.a < 0 || o.b < 0) continue; int t = now[i].c | x << 4; if (prune) S.step(cur, t, o.s); else all_step(cur, t, o.s); if (o.s.empty()) continue; o.c = t >> 2; o.m = now[i].m; if (!fixed) o.m += char(x); o.shut(prune, S.W[o.c]);
      #pragma omp critical
      nx.push_back(std::move(o)); } } return nx; };
  auto begin = [&](const string &e, bool prune) { W w; w.c = e[0] | e[1] << 2; w.a = C.first[w.c]; w.b = C.first[sw[(int)e[0]] | sw[(int)e[1]] << 2]; for (size_t z = 0; z < S.list[w.c].size(); z++) w.s.push_back(z); w.shut(prune, S.W[w.c]); vector<W> x{w}; for (size_t i = 2; i < e.size(); i++) x = grow(x, &e, i, prune); return x; };
  auto A = begin(L, true), B = begin(R, false); int la = 0, lb = 0; FILE *out = fopen(v[6], "w");
  vector<vector<vector<int>>> flip(16); for (int c = 0; c < 16; c++) for (u32 u : S.list[c]) { int k = (c >> 2) | (c & 3) << 2; flip[c].push_back({S.num[k][u % CC * CC + u / CC]}); }
  for (int n = atoi(v[4]); n <= atoi(v[5]); n++) { int i = (n + 2 + 1) / 2, j = n + 2 - i; while (la < i) { A = grow(A, nullptr, 0, true); la++; } while (lb < j) { B = grow(B, nullptr, 0, false); lb++; }
    fprintf(stderr, "%d: %zu x %zu, %.0fs\n", n, A.size(), B.size(), sec());
    vector<vector<int>> bc(16); for (size_t q = 0; q < B.size(); q++) bc[(B[q].c >> 2) | (B[q].c & 3) << 2].push_back(q);      // class as seen from the left
    long hits = 0, pairs = 0;
    for (int c = 0; c < 16; c++) { int w = S.W[c], kb = (c >> 2) | (c & 3) << 2; vector<u64> bits((size_t)bc[c].size() * w, 0); for (size_t q = 0; q < bc[c].size(); q++) { Set cur; B[bc[c][q]].open(cur); for (int z : cur) { int f = flip[kb][z][0]; if (f >= 0) bits[q * w + (f >> 6)] |= 1ull << (f & 63); } }
      #pragma omp parallel for schedule(dynamic, 16) reduction(+ : hits, pairs)
      for (size_t p = 0; p < A.size(); p++) if (A[p].c == c) for (size_t q = 0; q < bc[c].size(); q++) { pairs++; const u64 *b = &bits[q * w]; bool meet = false; for (int z : A[p].p) if (b[z >> 6] >> (z & 63) & 1) { meet = true; break; } if (meet) continue;
        const W &r = B[bc[c][q]]; int a = A[p].a, d = A[p].b; for (int k = (int)r.m.size() - 3; k >= 0 && a >= 0 && d >= 0; k--) { a = C.next[a][(int)r.m[k]]; d = C.next[d][sw[(int)r.m[k]]]; } for (int k = (int)R.size() - 1; k >= 0 && a >= 0 && d >= 0; k--) { a = C.next[a][(int)R[k]]; d = C.next[d][sw[(int)R[k]]]; } if (a < 0 || d < 0) continue;
        hits++; string m = A[p].m; for (int k = (int)r.m.size() - 3; k >= 0; k--) m += r.m[k]; for (char &x : m) x += '0';
        #pragma omp critical
        fprintf(out, "%d %s\n", n, m.c_str()); } }
    fflush(out); printf("middles of %d columns: %ld hard, of %ld pairs, %.0fs\n", n, hits, pairs, sec()); fflush(stdout); } }
