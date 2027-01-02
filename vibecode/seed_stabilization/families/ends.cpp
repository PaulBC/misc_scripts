// Which ends make a middle hard?  Hard: it can't be finished in K rows, whatever is beside it, though it isn't contradicted within 6 rows above or below.
//   g++ -std=c++17 -O3 -march=native -fopenmp -DK=7 ends.cpp -o ends7
//   ./ends7 CONTRA6 MIDDLE LEFT RIGHT SECONDS > OUT        for example ./ends7 contra6.txt 22010203002110001 10 9 300
// Reads every left end of LEFT columns and then the middle.  Ends that leave the same state are of one kind: "L kind end".
// Then, for each kind, every right end of up to RIGHT columns that makes it hard, where no shorter part of it from the left does: "R kind end".
// Digits are A + 2 B.  Columns are counted on stderr.  It stops after the right-end length during which SECONDS have passed.
#include "../approx_dfa/sets.hpp"
#include <unordered_map>
#include <map>
#include <chrono>
struct Key { Set s; int c, a, b; bool operator==(const Key &o) const { return c == o.c && a == o.a && b == o.b && s == o.s; } };
struct HK { size_t operator()(const Key &k) const { return Sets::print(k.s, k.c) ^ (u64)k.a * 0x9E3779B97F4A7C15ull ^ (u64)k.b * 0xD1B54A32D192ED03ull; } };
int main(int argc, char **argv) {
  auto t0 = chrono::steady_clock::now(); auto sec = [&] { return chrono::duration<double>(chrono::steady_clock::now() - t0).count(); };
  Sets S; Contradiction C(argv[1]); string core = argv[2]; int NL = atoi(argv[3]), NR = atoi(argv[4]); const int sw[4] = {0, 2, 1, 3};
  fprintf(stderr, "ready %.0fs\n", sec());
  vector<Key> K0; vector<vector<string>> names;            // words of length NL from open, merged by key
  for (int c = 0; c < 16; c++) { Set all, o; vector<u64> d(S.W[c], 0); for (int z = 0; z < (int)S.list[c].size(); z++) { if (Sets::bit(d, z)) continue; for (int j = 0; j < S.W[c]; j++) d[j] |= S.drop[c][z][j]; all.push_back(z); } for (int z : all) if (!Sets::bit(d, z)) o.push_back(z); K0.push_back({o, c, C.first[c], C.first[sw[c & 3] | sw[c >> 2] << 2]}); names.push_back({string() + char('0' + (c & 3)) + char('0' + (c >> 2))}); }
  auto advance = [&](const Key &k, int x, Key &o) { o.a = C.next[k.a][x]; o.b = C.next[k.b][sw[x]]; if (o.a < 0 || o.b < 0) return false; int t = k.c | x << 4; S.step(k.s, t, o.s); o.c = t >> 2; return true; };
  auto layer = [&](const string &letters) { vector<array<Key, 4>> out(K0.size()); vector<array<char, 4>> ok(K0.size(), {0, 0, 0, 0});
    #pragma omp parallel for schedule(dynamic, 8)
    for (size_t i = 0; i < K0.size(); i++) for (char x : letters) ok[i][x - '0'] = advance(K0[i], x - '0', out[i][x - '0']);
    unordered_map<Key, int, HK> at; vector<Key> K1; vector<vector<string>> n1; for (size_t i = 0; i < K0.size(); i++) for (char x : letters) if (ok[i][x - '0']) { auto p = at.emplace(out[i][x - '0'], K1.size()); if (p.second) { K1.push_back(out[i][x - '0']); n1.emplace_back(); } for (auto &w : names[i]) n1[p.first->second].push_back(w + x); } K0.swap(K1); names.swap(n1); };
  for (int k = 2; k < NL; k++) { layer("0123"); fprintf(stderr, "%d columns: %zu keys %.0fs\n", k + 1, K0.size(), sec()); }
  for (char x : core) layer(string(1, x)); fprintf(stderr, "after the core: %zu keys, %.0fs\n", K0.size(), sec());
  for (size_t i = 0; i < K0.size(); i++) { size_t n = 0; for (auto &w : names[i]) { printf("L %zu %s\n", i, w.substr(0, NL).c_str()); n++; } fprintf(stderr, "key %zu: %zu left words, %zu slices\n", i, n, K0[i].s.size()); }
  fflush(stdout); vector<Key> first = K0;
  for (size_t f = 0; f < first.size(); f++) { K0 = {first[f]}; names = {{""}}; fprintf(stderr, "from key %zu\n", f);
    for (int k = 1; k <= NR; k++) { layer("0123"); vector<Key> a; vector<vector<string>> b; size_t n = 0; for (size_t i = 0; i < K0.size(); i++) if (K0[i].s.empty()) { for (auto &w : names[i]) { printf("R %zu %s\n", f, w.c_str()); n++; } } else { a.push_back(K0[i]); b.push_back(names[i]); } K0.swap(a); names.swap(b); fprintf(stderr, " %d: %zu keys go on, %zu minimal right ends, %.0fs\n", k, K0.size(), n, sec()); fflush(stdout); if (sec() > atof(argv[5])) break; } }
}
