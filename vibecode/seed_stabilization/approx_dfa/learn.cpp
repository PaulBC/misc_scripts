// Builds a complete one-sided automaton for K rows by learning from its own mistakes.  A yes is always right.
//   g++ -std=c++17 -O3 -march=native -fopenmp -DK=6 learn.cpp -o learn6
//   ./learn6 OUT ONE_ROW SIX_ROWS [SECONDS KEEP ROUNDS]       the defaults are 300 850000 13
// ONE_ROW and SIX_ROWS are the contradiction automata from ../homes/no_contradiction.cpp.
//
// 1. Run random seeds through the lazy DFA for SECONDS, and keep the KEEP states they met most often.
// 2. Point every step that leaves the kept states at a weaker kept state: one whose slices are all covered by the real ones.  Of the 12 largest that fit,
//    take the one from which a random continuation is most likely to survive.  Some ways to finish may be forgotten, but none is invented.
// 3. Try new random seeds.  For each one refused by mistake, add the states it needed from the first weaker step on.  Repeat for ROUNDS rounds.
//   ./learn6 OUT ONE_ROW SIX_ROWS from SEEDS [NEW]            carries on from OUT.state with the refused seeds in a file, until NEW states are added (default 100000)
// Once mistakes are rare, this is much faster than step 3: draw_refused.cpp draws straight from the seeds that OUT refuses.  improve.sh does both in turn.
// OUT is written after every round, in the format of ../finish_dfa/build_dfa.cpp.  OUT.state is a restart point: with the same OUT, the program carries on from it.
// The defaults need about 6 GB of memory and 2 1/2 hours on 2 cores.
#include "../solver/lazy.hpp"
#include <algorithm>
#include <chrono>
#include <fstream>
#include <omp.h>
#include <random>
#include <unordered_map>
typedef vector<uint8_t> Pack;          // a sorted set as the gaps between its members, one byte each; 255 means "add 255 and go on"
static Pack pack(const Set &v) { Pack p; int a = -1; for (int z : v) { int d = z - a - 1; while (d >= 255) { p.push_back(255); d -= 255; } p.push_back(d); a = z; } p.shrink_to_fit(); return p; }
template <class F> static bool each(const Pack &p, F f) { int a = -1, d = 0; for (uint8_t b : p) { d += b; if (b == 255) continue; a += d + 1; d = 0; if (!f(a)) return false; } return true; }
static Set unpack(const Pack &p) { Set v; each(p, [&](int z) { v.push_back(z); return true; }); return v; }
static bool has(const vector<u64> &d, int z) { return d[z >> 6] >> (z & 63) & 1; }

struct Learner {
  enum { DEAD = -1, OPEN = -3 }; static const int FITS = 12, RARE = 10, RAW = 1200000;
  string out; Contradiction one, six; Sampler s40, s100; Lazy lazy; const Sets &S; chrono::steady_clock::time_point t0 = chrono::steady_clock::now();
  int start = 0; vector<Pack> sets; vector<char> cls, acc; vector<array<int, 4>> next; vector<array<char, 4>> weak; vector<array<u64, 4>> aim;      // weak: this step goes to a weaker state; aim: the fingerprint of the real one
  vector<int> size; vector<float> luck; unordered_multimap<u64, int> at; vector<vector<int>> by; vector<vector<uint16_t>> rare; vector<vector<size_t>> rare_at;

  Learner(const string &out, const char *one_row, const char *six_rows, size_t mb = 4000) : out(out), one(one_row), six(six_rows), s40(one, 40), s100(one, 100), lazy(mb), S(lazy.S), by(16), rare(16), rare_at(16) {}
  double sec() const { return chrono::duration<double>(chrono::steady_clock::now() - t0).count(); }
  static string draw(const Sampler &s, int n, mt19937 &g) { string w; int q = 0; for (int k = n; k > 0; k--) w += char(s.draw(k, q, g())); return w; }
  int find(const Set &v, int c) const { auto r = at.equal_range(Lazy::mix(v, c)); if (r.first == r.second) return -1; Pack p = pack(v); for (auto q = r.first; q != r.second; ++q) if (cls[q->second] == c && sets[q->second] == p) return q->second; return -1; }
  void add(const Set &v, int c) { at.insert({Lazy::mix(v, c), (int)cls.size()}); sets.push_back(pack(v)); cls.push_back(c); acc.push_back(S.accepts(v, c)); next.push_back({OPEN, OPEN, OPEN, OPEN}); weak.push_back({0, 0, 0, 0}); aim.push_back({0, 0, 0, 0}); }

  void load_seeds(double seconds, int keep) {
    lazy.count = true; mt19937 g(random_device{}()); long n = 0; for (; sec() < seconds && !lazy.full; n++) lazy.decide(n % 8 ? draw(s40, 40, g) : draw(s100, 100, g));
    int N = lazy.cls.size(), M = min(N, keep); auto &used = lazy.used; used.resize(N); used[0] = ~0u; vector<int> o(N), to(N, -1); for (int i = 0; i < N; i++) o[i] = i;
    nth_element(o.begin(), o.begin() + M - 1, o.end(), [&](int a, int b) { return used[a] > used[b]; }); o.resize(M); sort(o.begin(), o.end()); for (int i = 0; i < M; i++) to[o[i]] = i;
    for (int x : o) { add(Set(lazy.pool.begin() + lazy.off[x], lazy.pool.begin() + lazy.off[x + 1]), lazy.cls[x]); for (int k = 0; k < 4; k++) { int j = lazy.next[x][k]; next.back()[k] = j == -1 ? DEAD : j < 0 || to[j] < 0 ? OPEN : to[j]; } }
    start = to[0]; printf("%ld seeds met %d states; %d kept, %.0fs\n", n, N, M, sec()); fflush(stdout);
    vector<uint16_t>().swap(lazy.pool); vector<size_t>().swap(lazy.off); vector<array<int, 4>>().swap(lazy.next); vector<int>().swap(lazy.table); vector<u32>().swap(used);
  }
  void measure_luck() {                // the chance that 30 more random columns don't end in the dead state
    int M = cls.size(); luck.assign(M, 1); vector<float> u(M);
    for (int r = 0; r < 30; r++) {
      #pragma omp parallel for
      for (int i = 0; i < M; i++) { float v = 0; for (int k = 0; k < 4; k++) if (next[i][k] >= 0) v += luck[next[i][k]]; u[i] = v / 4; }
      luck.swap(u); }
  }
  void sort_states() {                 // by class, largest first, with each state's rarest slices up front so that a misfit shows at once
    int M = cls.size(), old = size.size(); size.resize(M);
    #pragma omp parallel for schedule(dynamic, 256)
    for (int i = old; i < M; i++) { vector<u64> d; S.down(unpack(sets[i]), cls[i], d); size[i] = Sets::count(d); }
    vector<vector<u32>> f(16); for (int c = 0; c < 16; c++) { by[c].clear(); f[c].assign(S.list[c].size(), 0); }
    for (int i = 0; i < M; i++) { by[cls[i]].push_back(i); each(sets[i], [&](int z) { f[cls[i]][z]++; return true; }); }
    #pragma omp parallel for schedule(dynamic)
    for (int c = 0; c < 16; c++) { sort(by[c].begin(), by[c].end(), [&](int a, int b) { return size[a] > size[b]; }); rare[c].clear(); rare_at[c].assign(1, 0);
      for (int i : by[c]) { Set v = unpack(sets[i]); sort(v.begin(), v.end(), [&](int a, int b) { return f[c][a] < f[c][b]; }); rare[c].insert(rare[c].end(), v.begin(), v.begin() + min<size_t>(v.size(), RARE)); rare_at[c].push_back(rare[c].size()); } }
  }
  int weaker(const Set &o, int c) const {
    vector<u64> d; S.down(o, c, d); int most = Sets::count(d), best = DEAD, fits = 0; const auto &b = by[c];
    for (size_t q = partition_point(b.begin(), b.end(), [&](int a) { return size[a] > most; }) - b.begin(); q < b.size() && fits < FITS; q++) {
      const uint16_t *p = &rare[c][rare_at[c][q]], *e = rare[c].data() + rare_at[c][q + 1]; while (p < e && has(d, *p)) p++; if (p < e) continue;
      int j = b[q]; if (!each(sets[j], [&](int z) { return has(d, z); })) continue;
      fits++; auto l = [&](int i) { return i < (int)luck.size() ? luck[i] : 0; }; if (best < 0 || l(j) > l(best)) best = j; }
    return best;
  }
  void fill_steps() {                  // every open step, and every weak one whose real target has been added since
    long w = 0, x = 0; int M = cls.size();
    #pragma omp parallel for schedule(dynamic, 64) reduction(+ : w, x)
    for (int i = 0; i < M; i++) for (int k = 0; k < 4; k++) {
      bool open = next[i][k] == OPEN; if (!open && !(weak[i][k] && at.count(aim[i][k]))) continue;
      Set o; int t = cls[i] | k << 4, c = t >> 2; S.step(unpack(sets[i]), t, o); weak[i][k] = 0; if (o.empty()) { next[i][k] = DEAD; continue; }
      int e = find(o, c); if (e >= 0) { next[i][k] = e; x++; continue; }
      weak[i][k] = 1; if (open) { w++; aim[i][k] = Lazy::mix(o, c); next[i][k] = weaker(o, c); } }
    printf("  %ld steps now go to a weaker state, %ld to the real one, %.0fs\n", w, x, sec()); fflush(stdout);
  }
  void learn(int round, double seconds) {
    long tried = 0, wrong = 0; double t1 = sec(); int M = cls.size(); vector<pair<Set, int>> todo;
    #pragma omp parallel reduction(+ : tried, wrong)
    { mt19937 g(random_device{}() + omp_get_thread_num());
      for (;;) { bool stop;
        #pragma omp critical
        stop = (int)todo.size() > RAW || sec() - t1 > seconds;
        if (stop) break;
        for (int z = 0; z < 2000; z++) { tried++; string w = (g() % 4 ? draw(s40, 40, g) : draw(s100, 100, g)) + string(2, 0); int i = start, first = -1;
          for (size_t k = 0; k < w.size() && i >= 0; k++) { if (first < 0 && weak[i][(int)w[k]]) first = k; i = next[i][(int)w[k]]; }
          if ((i >= 0 && acc[i]) || first < 0 || six.contradicted(string(4, 0) + w + string(6, 0))) continue;
          vector<pair<Set, int>> path; Set s = S.start, o; int c = 0; for (size_t k = 0; k < w.size() && !s.empty(); k++) { int t = c | w[k] << 4; S.step(s, t, o); c = t >> 2; s.swap(o); if ((int)k >= first) path.push_back({s, c}); }
          if (s.empty() || !S.accepts(s, c)) continue;
          wrong++;
          #pragma omp critical
          todo.insert(todo.end(), path.begin(), path.end()); } } }
    for (auto &x : todo) if (find(x.first, x.second) < 0) add(x.first, x.second);
    printf("round %d: %ld seeds, %ld refused by mistake (%.4f%%); %zu states, %zu new, %.0fs\n", round, tried, wrong, 100. * wrong / tried, cls.size(), cls.size() - M, sec()); fflush(stdout);
  }
  void learn_from(const char *file, long most) {      // as learn(), with seeds of digits from a file
    ifstream in(file); vector<string> seeds; for (string l; getline(in, l);) { for (char &x : l) x -= '0'; seeds.push_back(l + string(2, 0)); } long used = 0, hard = 0; int M = cls.size(); bool stop = false;
    #pragma omp parallel for schedule(dynamic, 64) reduction(+ : used, hard)
    for (size_t n = 0; n < seeds.size(); n++) { bool st;
      #pragma omp atomic read
      st = stop;
      if (st) continue;
      const string &w = seeds[n]; int i = start, first = -1; for (size_t k = 0; k < w.size() && i >= 0; k++) { if (first < 0 && weak[i][(int)w[k]]) first = k; i = next[i][(int)w[k]]; }
      used++; if (i >= 0 && acc[i]) continue;
      if (first < 0) { hard++; continue; }
      vector<pair<Set, int>> path; Set s = S.start, o; int c = 0; for (size_t k = 0; k < w.size() && !s.empty(); k++) { int t = c | w[k] << 4; S.step(s, t, o); c = t >> 2; s.swap(o); if ((int)k >= first) path.push_back({s, c}); }
      if (s.empty() || !S.accepts(s, c)) { hard++; continue; }
      #pragma omp critical
      { for (auto &x : path) if (find(x.first, x.second) < 0) add(x.first, x.second);
        if ((long)cls.size() - M > most) {
          #pragma omp atomic write
          stop = true; } } }
    printf("  %ld seeds read, %ld really need more than %d rows; %zu states, %zu new, %.0fs\n", used, hard, K, cls.size(), cls.size() - M, sec()); fflush(stdout);
  }
  void write() const {                 // merges states that behave alike, and leaves out those that can't be reached
    int M = cls.size(), n = 3; vector<int> c(M + 1, 0), o(M + 1), d(M + 1); vector<array<int, 5>> key(M + 1); for (int i = 0; i < M; i++) c[i] = acc[i] ? 2 : 1;      // M is the dead state
    for (;;) { for (int i = 0; i <= M; i++) { o[i] = i; key[i][0] = c[i]; for (int k = 0; k < 4; k++) key[i][k + 1] = i == M || next[i][k] < 0 ? c[M] : c[next[i][k]]; }
      sort(o.begin(), o.end(), [&](int a, int b) { return key[a] < key[b]; }); int q = 0; for (int i = 0; i <= M; i++) { if (i && key[o[i]] != key[o[i - 1]]) q++; d[o[i]] = q; } c.swap(d); if (q + 1 == n) break; n = q + 1; }
    vector<int> rep(n, -1), id(n, -1), order; for (int i = 0; i <= M; i++) if (rep[c[i]] < 0) rep[c[i]] = i;
    auto go = [&](int a, int k) { int i = rep[a]; return i == M || next[i][k] < 0 ? c[M] : c[next[i][k]]; }; auto visit = [&](int a) { if (id[a] < 0) { id[a] = order.size(); order.push_back(a); } };
    visit(c[start]); visit(c[M]); for (size_t i = 0; i < order.size(); i++) for (int k = 0; k < 4; k++) visit(go(order[i], k));
    FILE *f = open_part(out); int head[3] = {(int)order.size(), 0, id[c[M]]}; fwrite(head, 4, 3, f); for (int a : order) for (int k = 0; k < 4; k++) { int b = id[go(a, k)]; fwrite(&b, 4, 1, f); } for (int a : order) { char y = rep[a] < M && acc[rep[a]]; fwrite(&y, 1, 1, f); }
    close_part(f, out); printf("  %zu states written, %.0fs\n", order.size(), sec()); fflush(stdout);
  }
  static FILE *open_part(const string &n) { FILE *f = fopen((n + ".part").c_str(), "wb"); if (!f) { printf("cannot write %s\n", n.c_str()); exit(1); } return f; }
  static void close_part(FILE *f, const string &n) { bool bad = ferror(f); bad |= fclose(f) != 0; if (bad || (remove(n.c_str()), rename((n + ".part").c_str(), n.c_str()))) { printf("cannot write %s\n", n.c_str()); exit(1); } }
  void save() const { FILE *f = open_part(out + ".state"); int head[2] = {K, start}; fwrite(head, 4, 2, f); Lazy::put(f, cls); Lazy::put(f, acc); Lazy::put(f, next); Lazy::put(f, weak); Lazy::put(f, aim); for (auto &p : sets) Lazy::put(f, p); close_part(f, out + ".state"); }
  bool load() {
    FILE *f = fopen((out + ".state").c_str(), "rb"); if (!f) return false; int head[2]; bool good = fread(head, 4, 2, f) == 2 && head[0] == K; start = head[1];
    good = good && Lazy::take(f, cls) && Lazy::take(f, acc) && Lazy::take(f, next) && Lazy::take(f, weak) && Lazy::take(f, aim); if (good) sets.resize(cls.size()); for (size_t i = 0; good && i < sets.size(); i++) good = Lazy::take(f, sets[i]); fclose(f);
    if (!good) { printf("%s.state is damaged, or made for another number of rows\n", out.c_str()); exit(1); }
    for (size_t i = 0; i < sets.size(); i++) at.insert({Lazy::mix(unpack(sets[i]), cls[i]), (int)i}); printf("carrying on with %zu states\n", cls.size()); fflush(stdout); return true;
  }
  void settle() { sort_states(); fill_steps(); measure_luck(); write(); save(); }
};
int main(int argc, char **argv) {
  if (argc < 4) { puts("usage: learn OUT ONE_ROW SIX_ROWS [SECONDS KEEP ROUNDS]"); return 1; }
  if (argc > 5 && string(argv[4]) == "from") { Learner L(argv[1], argv[2], argv[3], 100); if (!L.load()) { printf("there is no %s.state\n", argv[1]); return 1; } L.measure_luck(); L.learn_from(argv[5], argc > 6 ? atol(argv[6]) : 100000); L.settle(); return 0; }
  auto arg = [&](int i, int d) { return argc > i ? atoi(argv[i]) : d; }; Learner L(argv[1], argv[2], argv[3]);
  if (!L.load()) { L.load_seeds(arg(4, 300), arg(5, 850000)); L.measure_luck(); L.settle(); } else { L.measure_luck(); L.sort_states(); }
  for (int r = 1; r <= arg(6, 13); r++) { L.learn(r, 420); L.settle(); }
}
