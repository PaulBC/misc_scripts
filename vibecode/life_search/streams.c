/* Fires a steady stream of gliders at each pattern, on every lane, from every direction and at every timing, and
   keeps the ones that settle into a cycle.
       ./streams in.txt part parts seconds out.txt [spacing ...]        (default spacings: 30 60)
   Each line: pattern spacing timing direction lane x y | gliders-in gliders-out unchanged | cells...
   where x y is the middle of the glider as it is added, the cells are the state just before a glider is added, and
   unchanged is 1 if the pattern is still as it was. (Direction: 0 is SE, 1 SW, 2 NE, 3 NW.)
   Gliders are added close to the pattern, so one that is sent straight back may look fine here and still hit the
   stream further out. Check anything good with real streams: see stream() in patterns.py. */
#include "life.h"

static int occupied(const BM *b, int x, int y) { return x >= 0 && y >= 0 && x < 128 && y < 128 && (b->r[y] >> x & 1); }
static int add_cell(Tile *t, int n, int x, int y) {
  uint32_t p = ((uint32_t)(BASE + (y >> 3)) << 16) | (uint32_t)(BASE + (x >> 3));
  uint64_t b = 1ULL << (((y & 7) << 3) | (x & 7));
  int i = n;
  while (i > 0 && t[i - 1].pos > p) i--;
  if (i > 0 && t[i - 1].pos == p) {
    t[i - 1].v |= b;
    return n;
  }
  memmove(t + i + 1, t + i, (n - i) * sizeof(Tile));
  t[i].pos = p;
  t[i].v = b;
  return n + 1;
}
int main(int c, char **v) {
  if (c < 6) return fprintf(stderr, "streams in.txt part parts seconds out.txt [spacing ...]\n"), 1;
  FILE *f = fopen(v[1], "r");
  int part = atoi(v[2]), parts = atoi(v[3]);
  double limit = atof(v[4]), t0 = now();
  static Obj A;
  out = fopen(v[5], "w");
  if (!f || !out) return perror("open"), 1;
  int sp[20], ns = 0;
  for (int i = 6; i < c && ns < 20; i++) sp[ns++] = atoi(v[i]);
  if (!ns) {
    sp[ns++] = 30;
    sp[ns++] = 60;
  }
  static const int gx[5] = {1, 2, 0, 1, 2}, gy[5] = {0, 1, 2, 2, 2};
  while (read_obj(f, &A)) {
    if (now() - t0 > limit) {
      fprintf(stderr, "%d SKIPPED %s\n", part, A.name);
      continue;
    }
    BM env, e2, e3;
    long shots = 0, touch = 0, cycles = 0;
    memset(&env, 0, sizeof env);
    for (int i = 0; i < A.n; i++)
      for (int y = 0; y < 128; y++) env.r[y] |= A.s[i].r[y];
    grow(&env, &e2);
    grow(&e2, &e3);
    for (int D = 0; D < 4; D++)
      for (int lane = -90; lane <= 90; lane++) {
        if ((lane + 100 * parts) % parts != part) continue;
        int sx = D & 1 ? -1 : 1, sy = D & 2 ? -1 : 1, b0 = -999, X[5], Y[5];
        for (int b = 90; b >= -90 && b0 == -999; b--)
          for (int i = 0; i < 5; i++)
            if (occupied(&e3, 64 + lane - sx * b + sx * (gx[i] - 1), 64 - sy * b + sy * (gy[i] - 1))) b0 = b;
        if (b0 == -999) continue;
        int px = 64 + lane - sx * (b0 + 9), py = 64 - sy * (b0 + 9);
        if (px < 3 || py < 3 || px > 124 || py > 124) continue;
        for (int i = 0; i < 5; i++) {
          X[i] = px + sx * (gx[i] - 1);
          Y[i] = py + sy * (gy[i] - 1);
        }
        for (int s = 0; s < ns; s++)
          for (int o = 0, P = sp[s]; o < gcd(P, A.n); o++) {
            static Tile a[600], g1[600];
            static Tile ck[21][CAP + 8];
            int cn[21], ce[21];
            BM z;
            shots++;
            /* one glider first: if it sails past and nothing changes, there is nothing to see */
            int T = 4 * 60, n = to_tiles(&A.s[o], a);
            while (T % A.n) T += 4 * 60;
            for (int i = 0; i < 5; i++) n = add_cell(a, n, X[i], Y[i]);
            n = advance(a, n, T);
            int m = to_tiles(&A.s[o], g1);
            for (int i = 0; i < 5; i++) m = add_cell(g1, m, X[i] + sx * T / 4, Y[i] + sy * T / 4);
            if (m == n && !memcmp(a, g1, n * sizeof(Tile))) continue;
            touch++;
            int M = A.n / gcd(A.n, P), esc = 0, hit = -1, ci = 0; /* compare every M gliders, when the pattern is in step again */
            n = to_tiles(&A.s[o], a);
            memcpy(ck[0], a, n * sizeof(Tile));
            cn[0] = n;
            ce[0] = 0;
            for (int k = 1; k <= 20 * M && k * P <= 3000 && hit < 0; k++) {
              int blocked = 0;
              to_bitmap(a, n, 0, &z);
              for (int i = 0; i < 5; i++)
                for (int u = -1; u < 2; u++)
                  for (int w = -1; w < 2; w++) blocked |= occupied(&z, X[i] + u, Y[i] + w);
              if (blocked) break;
              for (int i = 0; i < 5; i++) n = add_cell(a, n, X[i], Y[i]);
              if (!(n = advance(a, n, P))) break;
              esc += sweep(a, &n);
              if (k % M) continue;
              memcpy(ck[++ci], a, n * sizeof(Tile));
              cn[ci] = n;
              ce[ci] = esc;
              for (int q = ci - 1; q >= 0 && hit < 0; q--)
                if (cn[q] == n && !memcmp(ck[q], a, n * sizeof(Tile))) hit = q;
            }
            if (hit < 0) continue;
            cycles++;
            int same = 1;
            to_bitmap(a, n, 0, &z);
            for (int y = 0; y < 128; y++)
              if ((z.r[y] & env.r[y]) != A.s[o].r[y]) same = 0;
            fprintf(out, "%s %d %d %d %d %d %d | %d %d %d |", A.name, P, o, D, lane, px, py, (ci - hit) * M, ce[ci] - ce[hit],
                    same);
            print_cells(&z);
          }
      }
    fprintf(stderr, "%d %s: %ld shots, %ld touch it, %ld settle into a cycle, %.0f s\n", part, A.name, shots, touch, cycles,
            now() - t0);
    free(A.s);
    free(A.d);
  }
}
