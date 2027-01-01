// One automaton that decides exactly whether a seed can be stabilized in K rows, for seeds of any length.  Its states are made only when a seed needs them.
//   g++ -std=c++17 -O3 -march=native -fopenmp -DK=6 decide.cpp -o decide6
//   ./decide6 < seeds                          one seed per line, as digits A + 2 B, or as two words of o and .
//   ./decide6 STATES < seeds                   the same, but starts with the states in that file, if there is one, and saves them all at the end
//   ./decide6 random ONE_ROW COLUMNS SEEDS     random seeds with no contradiction one row above or below: shows how the number of states grows
// A state is the set of slices the seed so far can reach, without those that another slice in the set can replace.  Yes and no are both exact.
// MAX_MB (environment, default 3000) limits the memory for remembered states.  Beyond that, new ones are worked out each time and not kept.
#include "lazy.hpp"
#include <chrono>
#include <iostream>
#include <sstream>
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
