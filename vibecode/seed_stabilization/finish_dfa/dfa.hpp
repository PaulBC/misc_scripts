// Readers for the two kinds of automaton used here, and even sampling of seeds with no immediate contradiction.
#pragma once
#include "slices.hpp"
#include <algorithm>
#include <array>
#include <random>
struct Finish {                        // from build_dfa: accepts seeds that can be stabilized in a fixed number of rows
  int n, start, dead; vector<array<int, 4>> next; vector<char> accept;
  explicit Finish(const string &fn) { FILE *f = fopen(fn.c_str(), "rb"); int h[3]; if (!f || fread(h, 4, 3, f) != 3) { fprintf(stderr, "cannot read %s\n", fn.c_str()); exit(1); } n = h[0]; start = h[1]; dead = h[2]; next.resize(n); accept.resize(n); if (fread(next.data(), 16, n, f) != (size_t)n || fread(accept.data(), 1, n, f) != (size_t)n) { fprintf(stderr, "%s is too short\n", fn.c_str()); exit(1); } fclose(f); }
  bool ok(int s) const { return accept[next[next[s][0]][0]]; }        // s = state after the seed's last column
};
struct Contradiction {                 // from ../homes/no_contradiction.cpp: rejects seeds contradicted within a fixed number of rows
  int first[16]; vector<array<int, 4>> next;
  explicit Contradiction(const string &fn) { FILE *f = fopen(fn.c_str(), "r"); int n; if (!f || fscanf(f, "%d", &n) != 1) { fprintf(stderr, "cannot read %s\n", fn.c_str()); exit(1); } bool good = true; for (int &x : first) good &= fscanf(f, "%d", &x) == 1; next.resize(n); for (auto &e : next) for (int &x : e) good &= fscanf(f, "%d", &x) == 1; fclose(f); if (!good) { fprintf(stderr, "%s is too short\n", fn.c_str()); exit(1); } }
  bool contradicted(const string &w) const { int s = first[w[0] | w[1] << 2]; for (size_t i = 2; i < w.size() && s >= 0; i++) s = next[s][(int)w[i]]; return s < 0; }
};
// Seeds of L columns with blank sides that are not contradicted by one row above or below, all equally likely.  Digits are 0-3, not characters.
struct Sampler {
  struct Cell { u32 cum[3]; uint16_t next[4]; }; int L; vector<vector<Cell>> cell; double count;
  Sampler(const Contradiction &one, int L) : L(L) {
    const int swap_rows[4] = {0, 2, 1, 3}; int n = one.next.size(), N = n * n; vector<array<int, 4>> T(N);
    for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) for (int x = 0; x < 4; x++) { int u = one.next[i][x], v = one.next[j][swap_rows[x]]; T[i * n + j][x] = u < 0 || v < 0 ? -1 : u * n + v; }
    vector<vector<double>> C(L + 1, vector<double>(N)); for (int p = 0; p < N; p++) { int q = p; for (int k = 0; k < 12 && q >= 0; k++) q = T[q][0]; C[0][p] = q >= 0; }
    for (int k = 1; k <= L; k++) for (int p = 0; p < N; p++) for (int x = 0; x < 4; x++) if (T[p][x] >= 0) C[k][p] += C[k - 1][T[p][x]];
    int z = one.first[0] * n + one.first[0]; for (int k = 0; k < 20; k++) z = T[z][0]; count = C[L][z];
    vector<int> num(N, -1), order{z}; num[z] = 0; for (size_t i = 0; i < order.size(); i++) for (int x = 0; x < 4; x++) { int q = T[order[i]][x]; if (q >= 0 && num[q] < 0) { num[q] = order.size(); order.push_back(q); } }
    cell.assign(L + 1, vector<Cell>(order.size())); for (int k = 1; k <= L; k++) for (size_t i = 0; i < order.size(); i++) { int p = order[i]; double a = 0; Cell e; for (int x = 0; x < 4; x++) { int q = T[p][x]; e.next[x] = q < 0 ? 0 : num[q]; if (q >= 0) a += C[k - 1][q]; if (x < 3) e.cum[x] = C[k][p] > 0 ? (u32)min(4294967295.0, a / C[k][p] * 4294967296.0) : 0; } cell[k][i] = e; }
  }
  // the next digit, when `left` columns are still to come and the sampler is in state s
  int draw(int left, int &s, u32 r) const { const Cell &e = cell[left][s]; int x = (r >= e.cum[0]) + (r >= e.cum[1]) + (r >= e.cum[2]); s = e.next[x]; return x; }
};
