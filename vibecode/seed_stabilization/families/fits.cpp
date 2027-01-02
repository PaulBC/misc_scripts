// Can LEFT MIDDLE RIGHT always be filled with K rows, for every listed left end, and every right end of up to N columns that starts with a listed one?
//   g++ -std=c++17 -O3 -march=native -fopenmp -DK=8 fits.cpp -o fits8
//   ./fits8 CONTRA6 MIDDLE LEFTS RIGHTS N SECONDS          LEFTS and RIGHTS are files with one end per line
// Prints each one that can't ("stuck").  Ends that are contradicted within 6 rows above or below are left out.
#include "../finish_dfa/dfa.hpp"
#include <unordered_map>
#include <unordered_set>
#include <chrono>
typedef vector<u32> V; struct Key { V s; int c, a, b; bool operator==(const Key &o) const { return c == o.c && a == o.a && b == o.b && s == o.s; } };
struct HK { size_t operator()(const Key &k) const { u64 a = k.c * 7 + 1; for (u32 x : k.s) { a ^= x + 1; a *= 0xff51afd7ed558ccdull; a ^= a >> 32; } return a ^ (u64)k.a * 0x9E3779B97F4A7C15ull ^ (u64)k.b * 0xD1B54A32D192ED03ull; } };
int main(int, char **v) { auto t0 = chrono::steady_clock::now(); auto sec = [&] { return chrono::duration<double>(chrono::steady_clock::now() - t0).count(); }; build_slices(); Contradiction C(v[1]); string core = v[2]; const int sw[4] = {0, 2, 1, 3}; int NR = atoi(v[5]);
  auto words = [](const char *f) { vector<string> w; FILE *g = fopen(f, "r"); char b[99]; while (fscanf(g, "%98s", b) == 1) w.push_back(b); fclose(g); return w; }; auto L = words(v[3]), Rr = words(v[4]);
  auto adv = [&](const Key &k, int x, Key &o) { static thread_local vector<u64> m; o.a = C.next[k.a][x]; o.b = C.next[k.b][sw[x]]; if (o.a < 0 || o.b < 0) return false; int t = k.c | x << 4; m.assign(NSL / 64 + 1, 0); for (u32 u : k.s) for (u32 j = head[t][u]; j < head[t][u + 1]; j++) { u32 z = u % CC * CC + succ[t][j]; m[z >> 6] |= 1ull << (z & 63); } o.s.clear(); for (size_t i = 0; i < m.size(); i++) for (u64 b = m[i]; b; b &= b - 1) o.s.push_back(i * 64 + __builtin_ctzll(b)); o.c = t >> 2; return true; };
  unordered_map<Key, int, HK> at; 
  #pragma omp parallel for schedule(dynamic, 1)
  for (size_t i = 0; i < L.size(); i++) { string w = L[i] + core; Key k, o; k.c = (w[0] - '0') | (w[1] - '0') << 2; k.a = C.first[k.c]; k.b = C.first[sw[k.c & 3] | sw[k.c >> 2] << 2]; for (u32 u = 0; u < NSL; u++) if (usable[k.c][u]) k.s.push_back(u); bool ok = true; for (size_t j = 2; j < w.size() && ok; j++) { ok = adv(k, w[j] - '0', o); swap(k, o); }
    #pragma omp critical
    if (ok) at[k]++; }
  printf("K=%d: %zu left ends become %zu kinds, %.0fs\n", K, L.size(), at.size(), sec()); for (auto &p : at) printf("  %d left ends, %zu slices\n", p.second, p.first.s.size()); fflush(stdout);
  unordered_set<string> full(Rr.begin(), Rr.end()), pre; for (auto &r : Rr) for (size_t k = 0; k < r.size(); k++) pre.insert(r.substr(0, k));
  // layers of (key, inside?) : inside = a listed right end has been completed; before that, the word itself is kept
  struct N { Key k; bool in; string w; }; vector<N> now; for (auto &p : at) now.push_back({p.first, false, ""}); long stuck = 0;
  for (int d = 1; d <= NR; d++) { vector<N> nx; unordered_set<Key, HK> seen; size_t ins = 0;
    #pragma omp parallel for schedule(dynamic, 1)
    for (size_t i = 0; i < now.size(); i++) for (int x = 0; x < 4; x++) { N o; if (!adv(now[i].k, x, o.k)) continue; o.in = now[i].in; o.w = now[i].w + char('0' + x); if (!o.in) { if (full.count(o.w)) o.in = true; else if (!pre.count(o.w)) continue; }
      #pragma omp critical
      { if (o.k.s.empty()) { stuck++; printf("  needs more than %d: ...%s\n", K, o.w.c_str()); } else if (!o.in || seen.insert(o.k).second) { ins += o.in; nx.push_back(std::move(o)); } } }
    now.swap(nx); printf(" %d columns: %zu kinds with a complete right end, %zu others, %.0fs\n", d, ins, now.size() - ins, sec()); fflush(stdout); if (sec() > atof(v[6])) break; }
  printf("stuck: %ld\n", stuck); }
