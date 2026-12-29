// A seed with a trap could keep walls out, if something at its ends forced the filling into the trap.  This tries every pair of short ends.  See README.md.
//
//   g++ -O3 -march=native -fopenmp ends.cpp -o ends
//   ./ends MIDDLE LENGTH         for example  ./ends 320 7
//
// MIDDLE is repeated for at least 24 columns on each side of the centre, with every left end and every right end of up to LENGTH columns, and anything beyond them.
// A pair of ends blocks the walls if the whole seed can be filled, but every filling has more than 19 columns without a wall round the centre.
#include "open_slices.hpp"
#include <algorithm>
#include <map>
#include <omp.h>
// for each slice at the centre: NO = can't be there, FAR = no wall in the last 19 columns, else the fewest columns since the last wall
typedef vector<uint8_t> Near; const int NO = 255, FAR = 254, MOST = 19;
int main(int argc, char **argv) {
  if (argc < 3) { puts("./ends MIDDLE LENGTH"); return 1; }
  string M = argv[1]; const int length = atoi(argv[2]); build_slices();
  if (M.empty() || M.find_first_not_of("0123") != string::npos) { puts("MIDDLE is made of the digits 0 to 3"); return 1; }
  vector<char> wall(NSL); for (u32 u = 0; u < NSL; u++) wall[u] = (u / CC >> (K - 2)) == 0 && (u % CC >> (K - 2)) == 0;
  string mid; while (mid.size() < 24) mid += M;
  string two = (M + M).substr(0, 2);                       // the first two columns after the centre, shared by both halves
  auto read = [&](const string &w, Near &now) {            // left to right along w; false if w can't be filled
    Near nx(NSL, NO); now.assign(NSL, NO); vector<u32> list, more; int c = (w[0] - '0') | (w[1] - '0') << 2;
    for (u32 u = 0; u < NSL; u++) if (usable[c][u]) now[u] = wall[u] ? 0 : 2, list.push_back(u);
    for (size_t i = 2; i < w.size(); i++) {
      int t = c | (w[i] - '0') << 4; more.clear();
      for (u32 u : list) { int d = now[u] > MOST ? FAR : now[u] + 1;
        for (u32 j = head[t][u]; j < head[t][u + 1]; j++) { u32 v = u % CC * CC + succ[t][j]; int x = wall[v] ? 0 : d; if (nx[v] == NO) more.push_back(v), nx[v] = x; else if (x < nx[v]) nx[v] = x; } }
      for (u32 u : list) now[u] = NO;
      now.swap(nx); list.swap(more); c = t >> 2; if (list.empty()) return false;
    }
    return true;
  };
  auto back = [](string s) { reverse(s.begin(), s.end()); return s; };
  vector<string> E{""}; for (size_t i = 0; i < E.size(); i++) if ((int)E[i].size() < length) for (char c = '0'; c < '4'; c++) E.push_back(E[i] + c);
  map<Near, string> left, right;                           // many ends have the same effect on the centre: keep one of each
  #pragma omp parallel for schedule(dynamic, 16)
  for (size_t q = 0; q < E.size(); q++) {
    Near a;
    if (read(E[q] + mid + two, a)) {
      #pragma omp critical(left)
      left.emplace(a, E[q]);
    }
    if (read(E[q] + back(mid), a)) {                       // the right half, read from its far end back to the centre
      Near z(NSL, NO); for (u32 u = 0; u < NSL; u++) z[u % CC * CC + u / CC] = a[u];
      #pragma omp critical(right)
      right.emplace(z, back(E[q]));
    }
  }
  vector<pair<Near, string>> L(left.begin(), left.end()), Q(right.begin(), right.end()); long blocked = 0, possible = 0; string example;
  #pragma omp parallel for schedule(dynamic, 4) reduction(+ : blocked, possible)
  for (size_t i = 0; i < L.size(); i++) for (auto &r : Q) {
    bool any = false, good = false;
    for (u32 u = 0; u < NSL && !good; u++) { int a = L[i].first[u], b = r.first[u]; if (a == NO || b == NO) continue; any = true; good = a != FAR && b != FAR && a + b - 2 <= MOST; }
    possible += any; if (!any || good) continue;
    blocked++;
    #pragma omp critical(example)
    if (example.empty()) example = "  for example " + L[i].second + "(" + M + ")" + r.second;
  }
  printf("%s, ends up to %d columns: %zu kinds of left end, %zu of right end, %ld possible pairs, %ld block the walls%s\n", M.c_str(), length, L.size(), Q.size(), possible, blocked, example.c_str());
}
