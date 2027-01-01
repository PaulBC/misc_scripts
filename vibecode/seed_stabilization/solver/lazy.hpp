// A lazy DFA: can a seed be stabilized in K rows?  Its states are made only when a seed needs them.  Used by decide.cpp and ../approx_dfa/learn.cpp.
// A state is the set of slices the seed so far can reach, without those that another slice in the set can replace.  Yes and no are both exact.
#pragma once
#include "../approx_dfa/sets.hpp"
struct Lazy {
  Sets S; vector<uint16_t> pool; vector<size_t> off{0}; vector<char> cls, acc; vector<array<int, 4>> next; vector<int> table; size_t mask, most; long made = 0, steps = 0, worked = 0; bool full = false, count = false; vector<u32> used;      // used: how often each state was met, if `count` is set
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
    for (size_t k = 0; k < w.size() + 2; k++) { int x = k < w.size() ? w[k] : 0; steps++; if (count && i >= 0) { if (i >= (int)used.size()) used.resize(i + 1000, 0); used[i]++; }
      if (i >= 0 && next[i][x] != -3) { int j = next[i][x]; if (j == -1) return false; c = (c | x << 4) >> 2; i = j; have = false; continue; }
      if (!have) s.assign(pool.begin() + off[i], pool.begin() + off[i + 1]);
      worked++; S.step(s, c | x << 4, o); c = (c | x << 4) >> 2; int j = find(o, c); if (i >= 0 && j != -2) next[i][x] = j; if (j == -1) return false; i = j; s.swap(o); have = true; }
    return i >= 0 ? acc[i] : S.accepts(s, c); }
};
