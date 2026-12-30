/* Looks for other ways to catch one reaction. Something counts gliders; the last one of the count sets off a reaction.
   This puts an object at every place near that reaction, at every timing, and keeps the ones that make a device:
   the object survives, and the whole thing goes on repeating as more gliders arrive.
       ./react in.txt part parts seconds out.txt
   Each line: object orientation dx dy state | in N out M | direction,lane of each glider out...
   (Direction: 0 is SE, 1 SW, 2 NE, 3 NW. Lane is y-x for SE and NW, y+x for the others, from the glider's corner.)
   Gliders are fired far apart, so check how close together they may come with real streams: stream() in patterns.py.
   The input is made by make_input.py from a pattern with a glider about to arrive. */
#include "life.h"

static signed char glider[512]; /* direction + 1 of each 3 x 3 glider shape */
static void init_gliders() {
  static const int gx[5] = {1, 2, 0, 1, 2}, gy[5] = {0, 1, 2, 2, 2};
  for (int D = 0; D < 4; D++) {
    unsigned char b[14][14] = {{0}}, n[14][14];
    for (int i = 0; i < 5; i++) b[(D & 2 ? 2 - gy[i] : gy[i]) + 5][(D & 1 ? 2 - gx[i] : gx[i]) + 5] = 1;
    for (int t = 0; t < 4; t++) {
      int mx = 99, my = 99, k = 0;
      for (int y = 0; y < 14; y++)
        for (int x = 0; x < 14; x++)
          if (b[y][x]) {
            if (x < mx) mx = x;
            if (y < my) my = y;
          }
      for (int y = 0; y < 3; y++)
        for (int x = 0; x < 3; x++) k |= b[my + y][mx + x] << (y * 3 + x);
      glider[k] = D + 1;
      memset(n, 0, sizeof n);
      for (int y = 1; y < 13; y++)
        for (int x = 1; x < 13; x++) {
          int s = -b[y][x];
          for (int u = -1; u < 2; u++)
            for (int w = -1; w < 2; w++) s += b[y + u][x + w];
          n[y][x] = s == 3 || (s == 2 && b[y][x]);
        }
      memcpy(b, n, sizeof b);
    }
  }
}
typedef struct {
  int d, lane;
} Out;
/* split a pattern into gliders and the rest. Returns the number of gliders, or -1 if something else left the board. */
static int take_gliders(const Tile *t, int n, BM *rest, Out *o) {
  static Pieces p;
  int ng = 0, k;
  memset(rest, 0, sizeof *rest);
  gather(&p, t, n);
  while ((k = next_piece(&p))) {
    int mx = 9999, my = 9999, code = 0;
    for (int j = 0; j < k; j++) {
      int a = p.q[j];
      if (p.x[a] < mx) mx = p.x[a];
      if (p.y[a] < my) my = p.y[a];
    }
    for (int j = 0; j < k && k == 5 && code >= 0; j++) {
      int a = p.x[p.q[j]] - mx, b = p.y[p.q[j]] - my;
      code = a > 2 || b > 2 ? -1 : code | 1 << (b * 3 + a);
    }
    if (k == 5 && code > 0 && glider[code]) {
      int d = glider[code] - 1;
      if (ng < 8) {
        o[ng].d = d;
        o[ng].lane = d == 0 || d == 3 ? my - mx : my + mx;
      }
      ng++;
      continue;
    }
    for (int j = 0; j < k; j++) {
      int x = p.x[p.q[j]], y = p.y[p.q[j]];
      if (x < 0 || y < 0 || x > 127 || y > 127) return -1;
      rest->r[y] |= (R)1 << x;
    }
  }
  return ng;
}
int main(int c, char **v) {
  if (c < 6) return fprintf(stderr, "react in.txt part parts seconds out.txt\n"), 1;
  FILE *f = fopen(v[1], "r");
  int part = atoi(v[2]), parts = atoi(v[3]), gap, from, until, reach;
  double limit = atof(v[4]), t0 = now();
  out = fopen(v[5], "w");
  init_gliders();
  if (!f || !out) return perror("open"), 1;
  /* spacing used here, generations in which the reaction runs, how far from the device to look, then three states:
     the device, the device just before the last glider of the count, and that glider */
  BM dev, before, g0, E, E2, solid, u;
  Obj box = {1, 1, &dev, &u, 0, 0, 0, 0, "", 0}, B;
  if (fscanf(f, "%d %d %d %d", &gap, &from, &until, &reach) != 4) return 1;
  read_cells(f, &dev);
  read_cells(f, &before);
  read_cells(f, &g0);
  bounds(&box);
  static Tile a[600], b[600];
  int n, id = 0;
  long tries = 0, intact = 0;
  /* everywhere the bare reaction goes */
  for (int y = 0; y < 128; y++) u.r[y] = before.r[y] | g0.r[y];
  n = to_tiles(&u, a);
  memset(&E, 0, sizeof E);
  for (int g = 0; g < until && n && n < CAP; g++) {
    n = one_gen(a, b, n, g, &u);
    for (int y = 0; y < 128; y++) {
      if (g < from || y < box.y0 - reach || y > box.y1 + reach) continue;
      R in = 0;
      for (int x = box.x0 - reach; x <= box.x1 + reach; x++)
        if (x >= 0 && x < 128) in |= (R)1 << x;
      E.r[y] |= u.r[y] & ~before.r[y] & in;
    }
  }
  grow(&E, &E2);
  grow(&E2, &E); /* two cells: see grow() */
  for (int y = 0; y < 128; y++) u.r[y] = dev.r[y] | before.r[y];
  grow(&u, &solid);
  while (read_obj(f, &B)) {
    if (id++ % parts != part) {
      free(B.s);
      free(B.d);
      continue;
    }
    if (now() - t0 > limit) {
      fprintf(stderr, "%d SKIPPED %s o%d\n", part, B.name, B.orient);
      continue;
    }
    if (gap % B.n) {
      fprintf(stderr, "%s: period %d doesn't divide the spacing %d\n", B.name, B.n, gap);
      continue;
    }
    BM w;
    memset(&w, 0, sizeof w);
    for (int j = 0; j < B.n; j++)
      for (int y = 0; y < 128; y++) w.r[y] |= B.s[j].r[y];
    for (int dy = 4 - B.y0; dy <= 123 - B.y1; dy++)
      for (int dx = 4 - B.x0; dx <= 123 - B.x1; dx++) {
        int near = 0, bad = 0;
        for (int y = B.y0; y <= B.y1 && !bad; y++) {
          R s = sh(w.r[y], dx);
          if (s & E.r[y + dy]) near = 1;
          if (s & solid.r[y + dy]) bad = 1;
        }
        if (!near || bad) continue;
        for (int j = 0; j < B.n; j++) {
          static BM st[16];
          Out og[16][8];
          int ng[16], hit = -1, k, ok = 1, lost = 0;
          for (int y = 0; y < 128; y++) u.r[y] = before.r[y] | g0.r[y] | sh(row(&B.s[j], y - dy), dx);
          tries++;
          if (!(n = advance(a, to_tiles(&u, a), gap)) || (ng[0] = take_gliders(a, n, &st[0], og[0])) < 0 || ng[0] > 7) continue;
          for (int y = 0; y < 128; y++) {
            R s = sh(row(&B.s[j], y - dy), dx);
            if ((st[0].r[y] & s) != s) ok = 0;
            lost += count(dev.r[y] & before.r[y] & ~st[0].r[y]);
          }
          if (!ok || lost > 8) continue;
          intact++;
          for (k = 1; k < 16; k++) { /* keep feeding it until it repeats */
            for (int y = 0; y < 128; y++) u.r[y] = st[k - 1].r[y] | g0.r[y];
            if (!(n = advance(a, to_tiles(&u, a), gap)) || (ng[k] = take_gliders(a, n, &st[k], og[k])) < 0 || ng[k] > 7) break;
            for (int m = 0; m < k && hit < 0; m++)
              if (!memcmp(&st[m], &st[k], sizeof(BM))) hit = m;
            if (hit >= 0) break;
          }
          if (hit < 0) continue;
          int total = 0;
          for (int m = hit + 1; m <= k; m++) total += ng[m];
          if (!total || k - hit < 2) continue;
          kept++;
          fprintf(out, "%s %d %d %d %d | in %d out %d |", B.name, B.orient, dx, dy, j, k - hit, total);
          for (int m = hit + 1; m <= k; m++)
            for (int i = 0; i < ng[m]; i++) fprintf(out, " %d,%d", og[m][i].d, og[m][i].lane);
          fputc('\n', out);
        }
      }
    free(B.s);
    free(B.d);
  }
  fprintf(stderr, "part %d: %ld placements, %ld leave the object whole, %ld devices, %.0f s\n", part, tries, intact, kept,
          now() - t0);
}
