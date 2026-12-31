// The shallowest way to finish a seed, drawn as a finite still life.  No SAT solver: one pass over the seed, then back along the cheapest path.
//   g++ -std=c++17 -O3 -march=native -fopenmp -DK=7 fill.cpp -o fill7
//   ./fill7 [rows|total|wells] [OUT.rle] < seeds
// rows  (default): as few rows as possible, then the smallest total depth
// total: the smallest total depth, whatever the deepest column
// wells: as few columns deeper than 4 rows as possible, then the smallest total depth
// Ties go to fewer live cells.  At most K rows are used.  Prints the rows needed and the depth of each column (. is 0, a is 10), and with OUT writes the seeds one
// above the other as LifeHistory.  The side above each seed is filled in the same way.
#include "../finish_dfa/slices.hpp"
#include <array>
#include <iostream>
#include <map>
#include <set>
#include <sstream>
typedef array<int, 3> Cost; const int PAD = K + 6; const Cost NONE{1 << 28, 0, 0};
static int depth(int z) { return z ? 32 - __builtin_clz(z) : 0; }
struct Path { bool ok = false; Cost cost{}; vector<int> col; };
// w: seed digits with PAD blanks on both sides; most: rows allowed; kind: r, t or w
static Path best(const string &w, int most, char kind) {
  auto price = [&](int z) { int d = depth(z); return Cost{kind == 'w' ? d > 4 : 0, d, __builtin_popcount(z)}; };
  int n = w.size(); vector<Cost> C(NSL, NONE), D(NSL, NONE); vector<vector<uint16_t>> from(n, vector<uint16_t>(NSL)); C[0] = {0, 0, 0}; vector<u32> on{0}, to;
  for (int i = 2; i < n; i++) { int t = w[i - 2] | w[i - 1] << 2 | w[i] << 4; to.clear();
    for (u32 u : on) for (u32 j = head[t][u]; j < head[t][u + 1]; j++) { int z = succ[t][j]; if (depth(z) > most) continue; u32 v = u % CC * CC + z; Cost p = price(z), c{C[u][0] + p[0], C[u][1] + p[1], C[u][2] + p[2]}; if (D[v] == NONE) to.push_back(v); if (c < D[v]) { D[v] = c; from[i][v] = u / CC; } }
    for (u32 u : on) C[u] = NONE; on.swap(to); C.swap(D); }
  Path r; if (C[0] == NONE) return r; r.ok = true; r.cost = C[0]; r.col.assign(n, 0); u32 v = 0; for (int i = n - 1; i >= 2; i--) { r.col[i] = v % CC; r.col[i - 1] = v / CC; v = (u32)from[i][v] * CC + v / CC; } return r;
}
static Path finish(const string &w, char kind, int &rows) { rows = -1; for (int k = 0; k <= K; k++) if (Path p = best(w, k, 'r'); p.ok) { rows = k; return kind == 'r' ? p : best(w, K, kind); } return Path(); }
int main(int argc, char **argv) {
  char kind = argc > 1 ? argv[1][0] : 'r'; if (kind != 'r' && kind != 't' && kind != 'w') { puts("usage: ./fill [rows|total|wells] [OUT.rle] < seeds"); return 1; }
  build_slices(); map<pair<int, int>, char> out; int y = 0, wide = 0; string line;
  while (getline(cin, line)) { istringstream in(line); string a, b, s; if (!(in >> a)) continue;
    if (in >> b && a.size() == b.size() && (a + b).find_first_not_of("o.") == string::npos) for (size_t i = 0; i < a.size(); i++) s += char((a[i] == 'o') + 2 * (b[i] == 'o')); else for (char x : a) s += char(x - '0');
    bool bad = false; string name; for (char x : s) { bad |= x < 0 || x > 3; name += char('0' + x); } if (bad) { printf("%s ?\n", line.c_str()); continue; }
    string w = string(PAD, 0) + s + string(PAD, 0), up = w; for (char &x : up) x = (x & 1) << 1 | x >> 1; int rows, r2; Path p = finish(w, kind, rows), q = finish(up, 'r', r2);
    if (!p.ok) { printf("%s needs more than %d rows, or is impossible\n", name.c_str(), K); continue; }
    int deepest = 0, over = 0; string prof; for (int c : p.col) { int d = depth(c); deepest = max(deepest, d); over += d > 4; prof += d > 9 ? char('a' + d - 10) : d ? char('0' + d) : '.'; }
    printf("%s needs %d rows; this filling: %d rows, total depth %d, %d columns deeper than 4\n%s\n", name.c_str(), rows, deepest, p.cost[1], over, prof.c_str());
    if (!q.ok) { printf("  not drawn: nothing fits above it within %d rows\n", K); continue; }
    set<pair<int, int>> live; int n = w.size(), top = 0; for (int i = 0; i < n; i++) { for (int r = 0; r < K; r++) { if (p.col[i] >> r & 1) live.insert({r + 2, i}); if (q.col[i] >> r & 1) live.insert({-1 - r, i}), top = max(top, r + 1); } for (int r = 0; r < 2; r++) if (w[i] >> r & 1) live.insert({r, i}); }
    for (int r = -K - 3; r < K + 5; r++) for (int c = -1; c <= n; c++) { int k = 0; for (int i = -1; i < 2; i++) for (int j = -1; j < 2; j++) if (i || j) k += live.count({r + i, c + j}); bool l = live.count({r, c}); if ((k == 3 || (k == 2 && l)) != l) { puts("ERROR: not stable"); return 1; } }
    y += top; for (auto &c : live) out[{y + c.first, c.second}] = 'A'; for (size_t i = 0; i < s.size(); i++) for (int r = 0; r < 2; r++) out[{y + r, (int)i + PAD}] = s[i] >> r & 1 ? 'C' : 'D'; for (int c : p.col) deepest = max(deepest, depth(c)); y += deepest + 6; wide = max(wide, n); }
  if (argc > 2 && !out.empty()) { FILE *f = fopen(argv[2], "w"); int H = out.rbegin()->first.first + 1; fprintf(f, "#C Made by Claude\n#C Seeds (red and white), each finished %s.\nx = %d, y = %d, rule = LifeHistory\n", kind == 'r' ? "in as few rows as possible, and then as shallow as possible" : kind == 't' ? "with the smallest total depth" : "with as few columns deeper than 4 rows as possible", wide, H);
    string body, cur; int gap = 0; auto put = [&](int k, char c) { string t = (k > 1 ? to_string(k) : "") + c; if (cur.size() + t.size() > 70) { body += cur + "\n"; cur.clear(); } cur += t; };
    for (int r = 0; r < H; r++) { string l(wide, '.'); for (int c = 0; c < wide; c++) { auto it = out.find({r, c}); if (it != out.end()) l[c] = it->second; } size_t e = l.find_last_not_of('.'); if (e != string::npos) { if (gap) put(gap, '$'); gap = 0; for (size_t i = 0; i <= e;) { size_t j = i; while (j <= e && l[j] == l[i]) j++; put(j - i, l[i]); i = j; } } gap++; }
    put(1, '!'); fprintf(f, "%s%s\n", body.c_str(), cur.c_str()); fclose(f); }
}
