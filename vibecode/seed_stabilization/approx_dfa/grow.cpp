// An approximate automaton for "can be stabilized in K rows" that keeps only the situations random seeds actually meet.  It never says yes wrongly.
//   g++ -std=c++17 -O3 -march=native -fopenmp -DK=6 grow.cpp -o grow6
//   ./grow6 OUT ONE_ROW SIX_ROWS FINISH4 MINUTES [SEEDS_TRACED] [SETS_FILE]
// A state of the exact automaton is the set of slices the seed so far can reach.
//  1. Follow SEEDS_TRACED (default 60000) random seeds of 100 columns and keep every state they meet.
//  2. A step that leaves the kept states is redirected to the largest kept state whose slices are all covered by the real ones.  Some ways to finish may be
//     forgotten, but none is invented.  If there is no such state, the seed is refused.
//  3. In rounds, test fresh random seeds.  Whenever one is refused that can really be finished, keep the states it goes through.  Seeds the exact 4-row
//     automaton FINISH4 accepts don't count as mistakes, since it is meant to be used first.  Use - for FINISH4 to do without it.
// Then equivalent states are merged and OUT is written in the format of ../finish_dfa/build_dfa.cpp.
// SETS_FILE keeps the states with their sets, so that a later run can go on from there.  It gets big: about 1.6 KB a state.
// Memory: about 3 GB for 1.3 million states.  States are told apart by 64-bit fingerprints, so two could be confused, with negligible probability.
#include "sets.hpp"
#include <chrono>
#include <ctime>
#include <memory>
#include <omp.h>
#include <unordered_map>
typedef vector<uint16_t> Small; typedef unordered_map<u64, pair<char, Small>> Found;
int main(int argc, char **argv) {
  if (argc < 6) { puts("usage: ./grow OUT ONE_ROW SIX_ROWS FINISH4|- MINUTES [SEEDS_TRACED] [SETS_FILE]"); return 1; }
  auto t0 = chrono::steady_clock::now(); auto sec = [&] { return chrono::duration<double>(chrono::steady_clock::now() - t0).count(); };
  Sets S; Contradiction one(argv[2]), six(argv[3]); unique_ptr<Finish> f4; if (string(argv[4]) != "-") f4.reset(new Finish(argv[4]));
  const double limit = atof(argv[5]) * 60; const long traced = argc > 6 ? atol(argv[6]) : 60000; const char *keep = argc > 7 ? argv[7] : nullptr;
  const int L1 = 40, L2 = 100, TH = omp_get_max_threads(); Sampler s1(one, L1), s2(one, L2); unsigned seed = time(0); printf("random seed %u\n", seed);
  unordered_map<u64, int> number; vector<Small> sets; vector<char> cls, acc; vector<int> size; vector<array<int, 4>> next; vector<array<char, 4>> exact;   // exact: this step needs no redirect
  auto absorb = [&](vector<Found> &found) {
    size_t a = sets.size(); for (auto &p : found) { for (auto &e : p) if (number.emplace(e.first, (int)sets.size()).second) { cls.push_back(e.second.first); sets.push_back(move(e.second.second)); } Found().swap(p); }
    size_t n = sets.size(); acc.resize(n, 0); size.resize(n); next.resize(n, {-1, -1, -1, -1}); exact.resize(n, {0, 0, 0, 0});
    #pragma omp parallel for schedule(dynamic, 256)
    for (size_t i = a; i < n; i++) { vector<u64> d; S.down(sets[i], cls[i], d); size[i] = Sets::count(d); acc[i] = S.accepts(sets[i], cls[i]); }
    vector<vector<int>> all(16), fresh(16); for (size_t i = 0; i < n; i++) { all[(int)cls[i]].push_back(i); if (i >= a) fresh[(int)cls[i]].push_back(i); }
    for (auto *v : {&all, &fresh}) for (auto &o : *v) stable_sort(o.begin(), o.end(), [&](int x, int y) { return size[x] > size[y]; });
    #pragma omp parallel for schedule(dynamic, 256)
    for (size_t i = 0; i < n; i++) { Set s, o; vector<u64> d; for (int x = 0; x < 4; x++) { if (exact[i][x]) continue; if (s.empty()) s.assign(sets[i].begin(), sets[i].end());
      int t = cls[i] | x << 4, c = t >> 2; S.step(s, t, o); if (o.empty()) { exact[i][x] = 1; next[i][x] = -1; continue; }
      auto it = number.find(Sets::print(o, c)); if (it != number.end()) { next[i][x] = it->second; exact[i][x] = 1; continue; }
      S.down(o, c, d); int most = Sets::count(d), now = next[i][x] < 0 ? 0 : size[next[i][x]];
      for (int e : (i < a ? fresh : all)[c]) { if (size[e] > most) continue; if (size[e] <= now) break; bool ok = true; for (int z : sets[e]) if (!Sets::bit(d, z)) { ok = false; break; } if (ok) { next[i][x] = e; break; } } } }
    long r = 0; for (auto &e : exact) for (char x : e) r += !x; printf("  %zu states kept (%zu new), %.1f%% of steps redirected, %.0fs\n", n, n - a, 25. * r / n, sec()); fflush(stdout); };
  bool loaded = false; { vector<Found> F(TH);
    if (keep) if (FILE *f = fopen(keep, "rb")) { int h[2]; while (fread(h, 4, 2, f) == 2) { Small v(h[1]); if (fread(v.data(), 2, h[1], f) != (size_t)h[1]) break; F[0][Sets::print(Set(v.begin(), v.end()), h[0])] = {(char)h[0], v}; } fclose(f); loaded = true; }
    if (!loaded) {
      #pragma omp parallel for schedule(dynamic, 64)
      for (long i = 0; i < traced; i++) { auto &p = F[omp_get_thread_num()]; mt19937 g(seed * 7919u + i); int q = 0, c = 0; Set s = S.start, o; auto put = [&] { u64 h = Sets::print(s, c); if (!p.count(h)) p[h] = {(char)c, Small(s.begin(), s.end())}; }; put();
        for (int k = L2 + 4; k > 0 && !s.empty(); k--) { int x = k > 4 ? s2.draw(k - 4, q, g()) : 0; S.step(s, c | x << 4, o); c = (c | x << 4) >> 2; s.swap(o); if (!s.empty()) put(); } } }
    F[0][Sets::print(S.start, 0)] = {0, Small(S.start.begin(), S.start.end())}; absorb(F); }
  const int start = number[Sets::print(S.start, 0)];
  auto save = [&] { int n = sets.size(); vector<u32> col(n + 1); for (int i = 0; i < n; i++) col[i] = 1 + acc[i]; col[n] = 0; size_t classes = 0;       // merge equivalent states
    for (;;) { unordered_map<string, u32> M; vector<u32> d(n + 1); for (int i = 0; i <= n; i++) { u32 k[5] = {col[i]}; for (int a = 0; a < 4; a++) { int q = i == n ? n : next[i][a]; k[a + 1] = col[q < 0 ? n : q]; } d[i] = M.emplace(string((char *)k, 20), (u32)M.size()).first->second; } col.swap(d); if (M.size() == classes) break; classes = M.size(); }
    vector<array<int, 4>> T(classes); vector<char> A(classes, 0); for (int i = 0; i <= n; i++) { for (int a = 0; a < 4; a++) { int q = i == n ? n : next[i][a]; T[col[i]][a] = col[q < 0 ? n : q]; } if (i < n) A[col[i]] = acc[i]; }
    FILE *f = fopen(argv[1], "wb"); if (!f) { puts("cannot write"); exit(1); } int h[3] = {(int)classes, (int)col[start], (int)col[n]}; fwrite(h, 4, 3, f); fwrite(T.data(), 16, classes, f); fwrite(A.data(), 1, classes, f); fclose(f); printf("  wrote %s: %zu states after merging, %.0fs\n", argv[1], classes, sec()); fflush(stdout); };
  long tests = 1000000; for (int round = 1;; round++) { if (round > 2) tests = min(40000000l, tests * 2); long seen[2], refused[2], hard = 0; vector<Found> F(TH);
    for (int w = 0; w < 2; w++) { const Sampler &R = w ? s2 : s1; const int L = w ? L2 : L1; long N = w ? tests / 3 : tests, a = 0, r = 0, h = 0;
      #pragma omp parallel for schedule(dynamic, 4096) reduction(+ : a, r, h)
      for (long i = 0; i < N; i++) { mt19937 g(seed + 1000003u * (round * 2 + w) + (unsigned)i * 2654435761u); char d[128]; int q = 0, u = start; for (int k = L; k > 0; k--) { int x = R.draw(k, q, g()); d[L - k] = x; if (u >= 0) u = next[u][x]; }
        for (int k = 0; k < 4 && u >= 0; k++) u = next[u][0];
        if (u >= 0 && acc[u]) { a++; continue; } if (f4) { int z = f4->start; for (int k = 0; k < L; k++) z = f4->next[z][(int)d[k]]; if (f4->ok(z)) { a++; continue; } }
        if (six.contradicted(string(12, 0) + string(d, L) + string(12, 0))) continue; a++; r++;
        vector<pair<u64, pair<char, Small>>> path; Set s = S.start, o; int c = 0; for (int k = 0; k < L + 4 && !s.empty(); k++) { int x = k < L ? d[k] : 0; S.step(s, c | x << 4, o); c = (c | x << 4) >> 2; s.swap(o); u64 p = Sets::print(s, c); if (!s.empty() && !number.count(p)) path.push_back({p, {(char)c, Small(s.begin(), s.end())}}); }
        if (s.empty() || !S.accepts(s, c)) { h++; continue; } auto &p = F[omp_get_thread_num()]; if (p.size() < 400000) for (auto &e : path) p.emplace(e.first, move(e.second)); }
      seen[w] = a; refused[w] = r; hard += h; }
    printf("round %d: refused %.5f%% of %ld seeds of 40 columns, %.5f%% of %ld of 100; %ld of those refused really need more than %d rows; %.0fs\n", round, 100. * refused[0] / seen[0], seen[0], 100. * refused[1] / seen[1], seen[1], hard, K, sec()); fflush(stdout);
    save(); if (sec() > limit) break; absorb(F); }
  if (keep) { FILE *f = fopen(keep, "wb"); for (size_t i = 0; i < sets.size(); i++) { int h[2] = {cls[i], (int)sets[i].size()}; fwrite(h, 4, 2, f); fwrite(sets[i].data(), 2, sets[i].size(), f); } fclose(f); }
}
