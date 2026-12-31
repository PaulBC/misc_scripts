// One automaton that decides exactly whether a seed can be stabilized in K rows, for seeds of any length.  Its states are made only when a seed needs them.
//   g++ -std=c++17 -O3 -march=native -fopenmp -DK=6 decide.cpp -o decide6
//   ./decide6 < seeds                          one seed per line, as digits A + 2 B, or as two words of o and .
//   ./decide6 STATES < seeds                   the same, but starts with the states in that file, if there is one, and saves them all at the end
//   ./decide6 random ONE_ROW COLUMNS SEEDS     random seeds with no contradiction one row above or below: shows how the number of states grows
// A state is the set of slices the seed so far can reach, without those that another slice in the set can replace.  Yes and no are both exact.
// MAX_MB (environment, default 3000) limits the memory for remembered states.  Beyond that, new ones are worked out each time and not kept.
#include "../approx_dfa/sets.hpp"
#include <chrono>
#include <iostream>
#include <sstream>
struct Lazy {
  Sets S; vector<uint16_t> pool; vector<size_t> off{0}; vector<char> cls, acc; vector<array<int, 4>> next; vector<int> table; size_t mask, most; long made = 0, steps = 0, worked = 0; bool full = false;
  static u64 mix(const Set &s, int c) { u64 a = 0x9E3779B97F4A7C15ull * (c + 1); for (int x : s) { a ^= x + 1; a *= 0xff51afd7ed558ccdull; a ^= a >> 32; } return a; }
  explicit Lazy(size_t mb) : table(1 << 20, -1), mask((1 << 20) - 1), most(mb << 20) { find(S.start, 0); }
  bool same(int i, const Set &s, int c) const { size_t n = off[i + 1] - off[i]; return cls[i] == c && n == s.size() && equal(s.begin(), s.end(), pool.begin() + off[i]); }
  // the state with this set, made if it is new; -1 for the empty set, -2 if there is no more room
  int find(const Set &s, int c) {
    if (s.empty()) return -1; size_t h = mix(s, c) & mask; while (table[h] >= 0) { if (same(table[h], s, c)) return table[h]; h = (h + 1) & mask; }
    if (full || pool.size() * 2 + cls.size() * 40 > most) { full = true; return -2; }
    int i = cls.size(); table[h] = i; pool.insert(pool.end(), s.begin(), s.end()); off.push_back(pool.size()); cls.push_back(c); acc.push_back(S.accepts(s, c)); next.push_back({-3, -3, -3, -3}); made++;
    if (cls.size() * 2 > table.size()) { table.assign(table.size() * 2, -1); mask = table.size() - 1; for (size_t j = 0; j < cls.size(); j++) { size_t q = mix(Set(pool.begin() + off[j], pool.begin() + off[j + 1]), cls[j]) & mask; while (table[q] >= 0) q = (q + 1) & mask; table[q] = j; } }
    return i; }
  template <class T> static bool put(FILE *f, const vector<T> &v) { u64 n = v.size(); return fwrite(&n, 8, 1, f) == 1 && fwrite(v.data(), sizeof(T), n, f) == n; }
  template <class T> static bool take(FILE *f, vector<T> &v) { u64 n; if (fread(&n, 8, 1, f) != 1) return false; v.resize(n); return fread(v.data(), sizeof(T), n, f) == n; }
  bool save(const string &name) const { string t = name + ".part"; FILE *f = fopen(t.c_str(), "wb"); if (!f) return false; int k = K; bool ok = fwrite(&k, 4, 1, f) == 1 && put(f, pool) && put(f, off) && put(f, cls) && put(f, acc) && put(f, next); ok &= !fclose(f); return ok && !rename(t.c_str(), name.c_str()); }
  bool load(const string &name) { FILE *f = fopen(name.c_str(), "rb"); if (!f) return false; int k = 0; bool ok = fread(&k, 4, 1, f) == 1 && k == K && take(f, pool) && take(f, off) && take(f, cls) && take(f, acc) && take(f, next); fclose(f); if (!ok) { fprintf(stderr, "%s is damaged, or made for another number of rows\n", name.c_str()); exit(1); }
    size_t n = 1 << 20; while (n < cls.size() * 2) n *= 2; table.assign(n, -1); mask = n - 1; for (size_t j = 0; j < cls.size(); j++) { size_t q = mix(Set(pool.begin() + off[j], pool.begin() + off[j + 1]), cls[j]) & mask; while (table[q] >= 0) q = (q + 1) & mask; table[q] = j; } return true; }
  bool decide(const string &w) {           // w: digits as numbers 0-3
    int i = 0, c = 0; Set s, o; bool have = false;      // have: s holds the set (needed only when a step isn't remembered)
    for (size_t k = 0; k < w.size() + 2; k++) { int x = k < w.size() ? w[k] : 0; steps++;
      if (i >= 0 && next[i][x] != -3) { int j = next[i][x]; if (j == -1) return false; c = (c | x << 4) >> 2; i = j; have = false; continue; }
      if (!have) s.assign(pool.begin() + off[i], pool.begin() + off[i + 1]);
      worked++; S.step(s, c | x << 4, o); c = (c | x << 4) >> 2; int j = find(o, c); if (i >= 0 && j != -2) next[i][x] = j; if (j == -1) return false; i = j; s.swap(o); have = true; }
    return i >= 0 ? acc[i] : S.accepts(s, c); }
};
int main(int argc, char **argv) {
  auto t0 = chrono::steady_clock::now(); auto sec = [&] { return chrono::duration<double>(chrono::steady_clock::now() - t0).count(); };
  Lazy L(getenv("MAX_MB") ? atol(getenv("MAX_MB")) : 3000); fprintf(stderr, "ready after %.0fs\n", sec());
  if (argc > 4 && string(argv[1]) == "random") {
    Contradiction one(argv[2]); const int n = atoi(argv[3]); const long N = atol(argv[4]); Sampler R(one, n); mt19937 g(time(0)); long yes = 0; double t1 = sec(); printf("       seeds      states  steps worked out     yes\n");
    long s0 = 0, w0 = 0, show = 1000; int turn = 0; for (long k = 1; k <= N; k++) { string w; int q = 0; for (int j = n; j > 0; j--) w += char(R.draw(j, q, g())); yes += L.decide(w);
      if (k == show || k == N) { printf("%12ld %11zu  %8.3f%%        %.3f%%   %.0fs%s\n", k, L.cls.size(), 100. * (L.worked - w0) / (L.steps - s0), 100. * yes / k, sec() - t1, L.full ? "  (memory limit reached)" : ""); fflush(stdout); s0 = L.steps; w0 = L.worked; show = turn++ % 2 ? show / 3 * 10 : show * 3; } }
    return 0; }
  string file = argc > 1 ? argv[1] : ""; if (!file.empty() && L.load(file)) fprintf(stderr, "%zu states loaded\n", L.cls.size()); const size_t had = L.cls.size();
  string line; while (getline(cin, line)) { istringstream in(line); string a, b, w; if (!(in >> a)) continue;
    if (in >> b && a.size() == b.size() && (a + b).find_first_not_of("o.") == string::npos) for (size_t i = 0; i < a.size(); i++) w += char((a[i] == 'o') + 2 * (b[i] == 'o')); else for (char x : a) w += char(x - '0');
    bool bad = false; for (char x : w) bad |= x < 0 || x > 3; for (char x : w) putchar(bad ? '?' : '0' + x); puts(bad ? "" : L.decide(w) ? " yes" : " no"); }
  fprintf(stderr, "%zu states, %zu of them new, %.0fs\n", L.cls.size(), L.cls.size() - had, sec());
  if (!file.empty() && !L.save(file)) { fprintf(stderr, "cannot save %s\n", file.c_str()); return 1; }
}
