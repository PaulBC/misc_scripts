// How many columns of a random seed it takes to forget what was to the left.
//   g++ -std=c++17 -O3 -march=native -fopenmp -DK=6 resets.cpp -o resets
//   ./resets seed DIGITS                     shortest reset from each column of one seed
//   ./resets random LANGUAGE SEEDS SECONDS    statistics on random seeds; LANGUAGE is a contradiction automaton (contra6.txt)
//   ./resets loops LANGUAGE PERIOD            which repeating seeds never reset, up to this period
// A stretch is a reset if every single slice that can stand at its first two columns, and doesn't get stuck, reaches exactly the same slices at its end.
// Then nothing to the left can matter, whatever it is.  The test is strict: a stretch that fails it may still forget every real left side.
#include "../finish_dfa/dfa.hpp"
#include <chrono>
#include <cmath>
#include <ctime>
#include <map>
#include <set>
#include <omp.h>
typedef vector<u64> Bits;
static vector<vector<u32>> list_(16); static vector<vector<int>> num(16); static vector<vector<vector<int>>> post(64); static int W;
static void setup() { build_slices(); for (int c = 0; c < 16; c++) { num[c].assign(NSL, -1); for (u32 u = 0; u < NSL; u++) if (usable[c][u]) { num[c][u] = list_[c].size(); list_[c].push_back(u); } W = max<int>(W, (list_[c].size() + 63) / 64); }
  for (int t = 0; t < 64; t++) for (u32 u : list_[t & 15]) { vector<int> v; for (u32 j = head[t][u]; j < head[t][u + 1]; j++) v.push_back(num[t >> 2][u % CC * CC + succ[t][j]]); post[t].push_back(v); } }
struct Outcomes { int cls; vector<Bits> sets;            // the different non-empty sets reached, each from a single starting slice
  Outcomes(int p, int q) : cls(p | q << 2) { for (size_t i = 0; i < list_[cls].size(); i++) { Bits b(W, 0); b[i >> 6] |= 1ull << (i & 63); sets.push_back(b); } }
  void step(int r) { int t = cls | r << 4; set<Bits> n; Bits o(W); for (auto &b : sets) { fill(o.begin(), o.end(), 0); bool any = false; for (int w = 0; w < W; w++) { u64 v = b[w]; while (v) { int i = w * 64 + __builtin_ctzll(v); v &= v - 1; for (int z : post[t][i]) { o[z >> 6] |= 1ull << (z & 63); any = true; } } } if (any) n.insert(o); } sets.assign(n.begin(), n.end()); cls = t >> 2; } };
// columns from p to the end of the shortest reset starting there; -1 if every slice gets stuck first, 0 if there is none before the end
static int reset_length(const string &w, size_t p) { Outcomes o(w[p] - '0', w[p + 1] - '0'); for (size_t i = p + 2; i < w.size(); i++) { o.step(w[i] - '0'); if (o.sets.empty()) return -1; if (o.sets.size() == 1) return i - p + 1; } return 0; }
int main(int argc, char **argv) {
  string mode = argc > 1 ? argv[1] : ""; if ((mode != "seed" || argc < 3) && (mode != "random" || argc < 5) && (mode != "loops" || argc < 4)) { puts("usage: ./resets seed DIGITS | random LANGUAGE SEEDS SECONDS | loops LANGUAGE PERIOD"); return 1; }
  setup(); auto t0 = chrono::steady_clock::now(); auto sec = [&] { return chrono::duration<double>(chrono::steady_clock::now() - t0).count(); };
  if (mode == "seed") { string w = argv[2]; for (size_t p = 0; p + 2 < w.size(); p++) { int r = reset_length(w, p); printf("from column %zu: ", p + 1); if (r > 0) printf("reset, %d columns: %s\n", r, w.substr(p, r).c_str()); else puts(r ? "stuck" : "none"); } return 0; }
  Contradiction L(argv[2]);
  if (mode == "loops") { int P = atoi(argv[3]); for (int n = 1; n <= P; n++) { vector<string> v; for (long x = 0; x < 1L << 2 * n; x++) { string p; for (int k = 0; k < n; k++) p += char('0' + (x >> 2 * k & 3)); bool least = true; for (int d = 1; d < n; d++) least &= p < p.substr(d) + p.substr(0, d); if (!least) continue; string w; while (w.size() < 300) w += p; for (char &c : w) c -= '0'; if (!L.contradicted(w)) v.push_back(p); }
      vector<int> r(v.size()); // 1 resets, 2 never, 3 stuck, 0 undecided
      #pragma omp parallel for schedule(dynamic, 1)
      for (size_t i = 0; i < v.size(); i++) { Outcomes o(v[i][0] - '0', v[i][1 % n] - '0'); set<vector<Bits>> seen; for (int k = 2; k < 3000 && !r[i]; k++) { o.step(v[i][k % n] - '0'); if (o.sets.empty()) r[i] = 3; else if (o.sets.size() == 1) r[i] = 1; else if ((k + 1) % n == 0 && o.sets.size() < 200 && !seen.insert(o.sets).second) r[i] = 2; } }
      int c[4] = {0}; for (int x : r) c[x]++; printf("period %d: %zu repeating seeds, %d reset, %d never do, %d get stuck, %d undecided:", n, v.size(), c[1], c[2], c[3], c[0]); for (size_t i = 0; i < v.size(); i++) if (r[i] == 2) printf(" %s", v[i].c_str()); puts(""); fflush(stdout); } return 0; }
  const int N = atoi(argv[3]), LEN = 720, TAIL = 120, M = 60; double limit = atof(argv[4]); unsigned seed = time(0); printf("random seed %u\n", seed); mt19937_64 g(seed); size_t n = L.next.size();
  vector<vector<double>> C(M + 1, vector<double>(n, 1)); for (int k = 1; k <= M; k++) for (size_t q = 0; q < n; q++) { double s = 0; for (int x : L.next[q]) if (x >= 0) s += C[k - 1][x]; C[k][q] = s; }
  auto unit = [&] { return uniform_real_distribution<double>(0, 1)(g); }; vector<string> w(N);
  for (auto &s : w) { double t = 0; for (int q : L.first) if (q >= 0) t += C[M][q]; double v = unit() * t; int c = -1; for (int i = 0; i < 16 && v >= 0; i++) if (L.first[i] >= 0) { c = i; v -= C[M][L.first[i]]; } int q = L.first[c]; s = {char('0' + (c & 3)), char('0' + (c >> 2))};
    while ((int)s.size() < LEN) { v = unit() * C[M][q]; int x = -1; for (int i = 0; i < 4 && v >= 0; i++) if (L.next[q][i] >= 0) { x = i; v -= C[M - 1][L.next[q][i]]; } s += char('0' + x); q = L.next[q][x]; } }
  vector<vector<int>> R(N, vector<int>(LEN - TAIL, -2));
  #pragma omp parallel for collapse(2) schedule(dynamic, 8)
  for (int i = 0; i < N; i++) for (int p = 0; p < LEN - TAIL; p++) if (sec() < limit) R[i][p] = reset_length(w[i], p);
  vector<int> v; long stuck = 0, none = 0; for (auto &r : R) for (int x : r) { if (x > 0) v.push_back(x); stuck += x == -1; none += x == 0; } sort(v.begin(), v.end()); if (v.empty()) return 1;
  printf("%zu starting columns reached a reset, %ld got stuck, %ld did neither\ncolumns to a reset:", v.size(), stuck, none); for (double f : {.1, .5, .9, .99, .999}) printf("  %g%%: %d", 100 * f, v[(size_t)(f * (v.size() - 1))]); printf("  longest: %d\n", v.back());
  puts("G      seeds of 40, 100, 200 columns in which every stretch of G columns is a reset");
  for (int G : {24, 28, 32, 36, 40, 44}) { printf("%d  ", G); for (int T : {40, 100, 200}) { long a = 0, b = 0; for (auto &r : R) for (int s = 0; s + T <= LEN - TAIL; s++) { bool known = true, good = true; for (int u = s; u + G <= s + T && known; u++) { known = r[u] != -2; bool any = false; for (int p = u; p < u + G && !any; p++) any = r[p] > 0 && p + r[p] <= u + G; good &= any; } if (known) { b++; a += good; } } if (T >= G && b) printf("  %6.1f%%", 100. * a / b); else printf("        -"); } puts(""); }
}
