// Which windows of a seed guarantee a wall, whatever is beside them?  See README.md.
//
//   ./windows test                                 reads windows (digits 0-3) and says if each guarantees a wall; if not, prints a filling that can't have one
//   ./windows random LANGUAGE SEEDS STARTS SECONDS  shortest such window from each of STARTS columns of random seeds; LANGUAGE is contra6.txt
//   ./windows grow KEEP CRYSTAL REPEAT ROWS SECONDS builds long windows that don't guarantee one, keeping up to KEEP at a time.  Not allowed: CRYSTAL columns of an
//                                                  S-Y crystal, or REPEAT columns that repeat every 1 to 4, in two neighbouring rows.  ROWS is "all", or "seed" for A and B only
//
// A slice is two neighbouring columns, K rows deep.  A window's edges are the slices at its two ends.  It guarantees a wall if any two edges that some filling
// joins are also joined by a filling with a wall: two neighbouring columns dead in rows K-1 and K.  Nothing outside the window has to change for that.
#include "../traps/open_slices.hpp"
#include <algorithm>
#include <array>
#include <chrono>
#include <cstring>
#include <iostream>
#include <random>
#include <unordered_set>
#include <omp.h>
#include <unistd.h>
static_assert(CC == 64, "written for 6 rows");
typedef array<u64, 64> Set;                                          // a set of slices: bit x of word y is slice (x,y)
struct Pair { Set any, wall; bool operator==(const Pair &o) const { return any == o.any && wall == o.wall; } };      // reachable from one edge; and with a wall on the way
struct Hash { size_t operator()(const Pair &t) const { const u64 *p = (const u64 *)&t; u64 h = 1469598103934665603ull; for (int i = 0; i < 128; i++) { h ^= p[i]; h *= 0x9E3779B97F4A7C15ull; h ^= h >> 29; } return h; } };
static u64 (*from)[64][64]; static Set walls;                        // from[t][y][z] bit x: slice (x,y) can be followed by column z
static void setup() {
  build_slices(); from = (u64(*)[64][64])calloc(64, sizeof(*from));
  for (int t = 0; t < 64; t++) for (u32 u = 0; u < NSL; u++) for (u32 j = head[t][u]; j < head[t][u + 1]; j++) from[t][u % CC][succ[t][j]] |= 1ull << (u / CC);
  for (int y = 0; y < 64; y++) { walls[y] = 0; if (y >> (K - 2) == 0) for (int x = 0; x < 64; x++) if (x >> (K - 2) == 0) walls[y] |= 1ull << x; }
}
static void advance(const Set &a, int t, Set &o) { o.fill(0); for (int y = 0; y < 64; y++) if (a[y]) for (int z = 0; z < 64; z++) if (a[y] & from[t][y][z]) o[z] |= 1ull << y; }
static bool empty(const Set &a) { for (u64 x : a) if (x) return false; return true; }
static Pair start(u32 u) { Pair p; p.any.fill(0); p.any[u % CC] = 1ull << (u / CC); for (int y = 0; y < 64; y++) p.wall[y] = p.any[y] & walls[y]; return p; }
static void advance(const Pair &a, int t, Pair &b) { advance(a.any, t, b.any); advance(a.wall, t, b.wall); for (int y = 0; y < 64; y++) b.wall[y] |= b.any[y] & walls[y]; }
static double seconds() { static auto t0 = chrono::steady_clock::now(); return chrono::duration<double>(chrono::steady_clock::now() - t0).count(); }

// rows 1 to 6 of a column as two octal digits: rows 4 to 6, then rows 1 to 3.  Row 1, or row 4, counts 1
static string octal(int x) { return {char('0' + (x >> 3)), char('0' + (x & 7))}; }

static void test() {
  for (string w; cin >> w;) {
    if (w.size() < 3 || w.find_first_not_of("0123") != string::npos) { cout << w << " is not a window of 3 or more digits 0-3" << endl; continue; }
    bool possible = false, found = false; vector<Set> F(w.size()), W(w.size()); auto cls = [&](size_t i) { return (w[i] - '0') | (w[i + 1] - '0') << 2; };
    for (u32 u = 0; u < NSL && !found; u++) if (usable[cls(0)][u]) {
      Pair p = start(u), q; F[1] = p.any; W[1] = p.wall; for (size_t i = 2; i < w.size(); i++) { advance(p, cls(i - 2) | (w[i] - '0') << 4, q); p = q; F[i] = p.any; W[i] = p.wall; }
      possible |= !empty(p.any);
      for (int y = 0; y < 64 && !found; y++) if (u64 d = p.any[y] & ~p.wall[y]) {         // edges that can't have a wall: walk back to a filling
        found = true; vector<int> c(w.size()); c.back() = y; c[w.size() - 2] = __builtin_ctzll(d);
        for (size_t i = w.size() - 1; i-- > 1;) c[i - 1] = __builtin_ctzll(F[i][c[i]] & from[cls(i - 1) | (w[i + 1] - '0') << 4][c[i]][c[i + 1]]);
        cout << w << " no "; for (int x : c) cout << octal(x); cout << endl;
      }
    }
    if (!found) cout << w << (possible ? " guaranteed" : " impossible") << endl;
  }
}

struct Language { int first[16]; vector<array<int, 4>> next;         // from ../homes/no_contradiction.cpp: seeds not contradicted within 6 rows
  explicit Language(const char *name) { FILE *f = fopen(name, "r"); int n; bool ok = f && fscanf(f, "%d", &n) == 1; if (ok) { for (int &x : first) ok &= fscanf(f, "%d", &x) == 1; next.resize(n); for (auto &a : next) for (int &x : a) ok &= fscanf(f, "%d", &x) == 1; } if (!ok) { fprintf(stderr, "cannot read %s\n", name); exit(1); } } };
static void show(const char *name, vector<int> a) { sort(a.begin(), a.end()); printf("%-16s", name); for (double f : {0., .5, .9, .99, .999, 1.}) printf("  %g%%: %d", 100 * f, a[(size_t)(f * (a.size() - 1))]); puts(" columns"); }
static void random_windows(const Language &L, int N, int starts, double limit) {
  const int LONGEST = 100, M = 60, len = starts + LONGEST + M; size_t n = L.next.size(); unsigned seed = time(0) ^ getpid(); printf("random seed %u\n", seed); mt19937_64 g(seed);
  vector<vector<double>> C(M + 1, vector<double>(n, 1)); for (int k = 1; k <= M; k++) for (size_t q = 0; q < n; q++) { double s = 0; for (int x : L.next[q]) if (x >= 0) s += C[k - 1][x]; C[k][q] = s; }
  auto unit = [&] { return uniform_real_distribution<double>(0, 1)(g); }; vector<string> seeds(N);
  for (auto &s : seeds) {
    double t = 0; for (int q : L.first) if (q >= 0) t += C[M][q];
    double r = unit() * t; int e = -1; for (int i = 0; i < 16 && r >= 0; i++) if (L.first[i] >= 0) { e = i; r -= C[M][L.first[i]]; } int q = L.first[e]; s = {char('0' + (e & 3)), char('0' + (e >> 2))};
    while ((int)s.size() < len) { r = unit() * C[M][q]; int x = -1; for (int i = 0; i < 4 && r >= 0; i++) if (L.next[q][i] >= 0) { x = i; r -= C[M - 1][L.next[q][i]]; } s += char('0' + x); q = L.next[q][x]; }
  }
  vector<int> wall, reset; int none = 0; string longest; seconds();
  #pragma omp parallel for schedule(dynamic, 4)
  for (int job = 0; job < N * starts; job++) {
    if (seconds() > limit) continue;
    const string &s = seeds[job % N]; int p = job / N, c = (s[p] - '0') | (s[p + 1] - '0') << 2, w = 0, r = 0; unordered_set<Pair, Hash> now, then; for (u32 u = 0; u < NSL; u++) if (usable[c][u]) now.insert(start(u));
    for (int i = p + 2; i < p + LONGEST && (!w || !r) && now.size(); i++) {
      int t = c | (s[i] - '0') << 4; then.clear(); for (auto &a : now) { Pair b; advance(a, t, b); if (!empty(b.any)) then.insert(b); } now.swap(then); c = t >> 2;
      bool W = now.size(), R = W; for (auto &a : now) { W &= a.any == a.wall; R &= a.any == now.begin()->any; } if (W && !w) w = i - p + 1; if (R && !r) r = i - p + 1;
    }
    #pragma omp critical
    { if (w) { wall.push_back(w); if (w > (int)longest.size()) longest = s.substr(p, w); } else none++; if (r) reset.push_back(r); }
  }
  if (wall.empty()) { puts("none found"); return; }
  printf("%zu windows, and %d with no guaranteed wall within %d columns\n", wall.size(), none, LONGEST); show("guaranteed wall", wall); if (reset.size()) show("reset", reset); printf("longest needed: %s\n", longest.c_str());
}

// every S-Y crystal strip of L columns, also mirrored and upside down, as numbers in base 4
static vector<char> crystals(int L) {
  static const char *S[3][3] = {{"...", ".oo", "oo."}, {"oo.", "...", ".oo"}, {".oo", "oo.", "..."}}, *Y[3][3] = {{"..o", ".o.", "oo."}, {"oo.", "..o", ".o."}, {".o.", "oo.", "..o"}};
  vector<char> ban(1u << 2 * L, 0); vector<pair<string, int>> now, then;
  for (int r = 0; r < 3; r++) { now.clear(); for (int m = 0; m < 3; m++) now.push_back({"", m});
    for (int k = 0; k < L / 3 + 2; k++) { then.clear(); for (auto &[s, m] : now) for (int y = 0; y < 2; y++) { auto &b = y ? Y[m] : S[m]; string t = s; for (int c = 0; c < 3; c++) t += char((b[r][c] == 'o') + 2 * (b[(r + 1) % 3][c] == 'o')); then.push_back({t, y ? m : (m + 1) % 3}); } now.swap(then); }
    for (auto &[s, m] : now) for (int i = 0; i < 3; i++) for (int f = 0; f < 4; f++) { u32 h = 0; for (int j = 0; j < L; j++) { int d = s[i + (f & 1 ? L - 1 - j : j)]; if (f & 2) d = d >> 1 | (d & 1) << 1; h = h << 2 | d; } ban[h] = 1; } }
  return ban;
}
struct Filling { basic_string<unsigned char> col; Pair p; u32 recent[K + 1]; float score; };           // col: seed digit, then rows 1 to 6 above it; recent: the last columns of each two rows
static void grow(size_t keep, int crystal, int repeat, bool all_rows, double limit) {
  if ((crystal && (crystal < 3 || crystal > 12)) || (repeat && (repeat < 5 || repeat > 16))) { puts("CRYSTAL must be 3 to 12 and REPEAT 5 to 16, or 0 for no rule"); return; }
  vector<char> ban = crystal ? crystals(crystal) : vector<char>(); unsigned seed = time(0) ^ getpid(); printf("random seed %u\n", seed); mt19937_64 g(seed); seconds(); const int pairs = all_rows ? K + 1 : 1;
  auto bad = [&](u32 h, int len) { if (crystal && len >= crystal && ban[h & ((1u << 2 * crystal) - 1)]) return true;
    if (repeat && len >= repeat) for (int p = 1; p <= 4; p++) if (((h ^ h >> 2 * p) & ((1u << 2 * (repeat - p)) - 1)) == 0) return true; return false; };
  vector<Filling> pool; for (int c = 0; c < 16; c++) for (u32 u = 0; u < NSL; u++) if (usable[c][u]) { Filling s; s.p = start(u); if (!empty(s.p.wall)) continue;
    unsigned char a = (c & 3) | (u / CC) << 2, b = (c >> 2) | (u % CC) << 2; s.col = {a, b}; for (int k = 0; k <= K; k++) s.recent[k] = (a >> k & 3) << 2 | (b >> k & 3); s.score = 0; pool.push_back(s); }
  bool complete = true; auto digits = [](const Filling &f) { string w; for (auto c : f.col) w += char('0' + (c & 3)); return w; };
  string longest; auto finish = [&] { printf("longest, with its filling:\n%s\n", longest.c_str()); };
  for (int len = 3; seconds() < limit; len++) {
    vector<vector<Filling>> made(omp_get_max_threads()); vector<size_t> count(made.size(), 0); const size_t cap = 2 * keep / made.size() + 1;
    #pragma omp parallel
    {
      auto &mine = made[omp_get_thread_num()]; auto &n = count[omp_get_thread_num()]; mt19937_64 pick(seed + len * 977u + omp_get_thread_num());
      #pragma omp for schedule(dynamic, 64)
      for (size_t k = 0; k < pool.size(); k++) {
        auto &f = pool[k]; int c = (f.col[len - 3] & 3) | (f.col[len - 2] & 3) << 2, x = f.col[len - 3] >> 2, y = f.col[len - 2] >> 2;
        for (int r = 0; r < 4; r++) {
          int t = c | r << 4; Pair b; bool ready = false; float score = 0;
          for (u32 j = head[t][x * CC + y]; j < head[t][x * CC + y + 1]; j++) {
            int z = succ[t][j]; unsigned char col = r | z << 2; u32 h[K + 1]; bool no = false; for (int e = 0; e <= K; e++) { h[e] = f.recent[e] << 2 | (col >> e & 3); if (e < pairs) no |= bad(h[e], len); } if (no) continue;
            if (!ready) { advance(f.p, t, b); for (int i = 0; i < 64; i++) score += __builtin_popcountll(b.any[i] & ~b.wall[i]); ready = true; }
            if (b.wall[z] >> y & 1) continue;                        // the same edges can have a wall
            n++; size_t place = mine.size() < cap ? mine.size() : pick() % n; if (place >= cap) continue; if (place == mine.size()) mine.emplace_back();
            Filling &s = mine[place]; s.col = f.col; s.col += col; s.p = b; s.score = score; memcpy(s.recent, h, sizeof h);
          }
        }
      }
    }
    size_t found = 0; for (size_t n : count) found += n; vector<Filling>().swap(pool); for (auto &m : made) { for (auto &s : m) pool.push_back(move(s)); vector<Filling>().swap(m); }
    if (found > pool.size() || pool.size() > keep) complete = false;
    if (pool.size() > keep) {                                        // keep the half with most choices left, and a random half of the rest
      shuffle(pool.begin(), pool.end(), g); nth_element(pool.begin(), pool.begin() + keep / 2, pool.end(), [](const Filling &a, const Filling &b) { return a.score > b.score; }); shuffle(pool.begin() + keep / 2, pool.end(), g); pool.resize(keep);
    }
    if (pool.empty()) { printf("none of %d columns%s\n", len, complete ? ".  Nothing was dropped, so this is a proof" : ", among those kept"); finish(); return; }
    printf("%d columns: %zu fillings, %.0f s, such as %s\n", len, found, seconds(), digits(pool[0]).c_str()); fflush(stdout);
    longest = digits(pool[0]) + " no "; for (auto c : pool[0].col) longest += octal(c >> 2);
  }
  puts("stopped: out of time"); finish();
}

int main(int argc, char **argv) {
  string mode = argc > 1 ? argv[1] : "";
  if (mode == "test") { setup(); test(); }
  else if (mode == "random" && argc == 6) { setup(); random_windows(Language(argv[2]), atoi(argv[3]), atoi(argv[4]), atof(argv[5])); }
  else if (mode == "grow" && argc == 7) { setup(); grow(atol(argv[2]), atoi(argv[3]), atoi(argv[4]), string(argv[5]) != "seed", atof(argv[6])); }
  else { puts("./windows test | random LANGUAGE SEEDS STARTS SECONDS | grow KEEP CRYSTAL REPEAT all|seed SECONDS"); return 1; }
}
