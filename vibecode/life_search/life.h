/* What the four search programs share: bitmaps, reading input, and running a pattern until it repeats.
   The Life engine is tile.h. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include "tile.h"

#define BASE 2048            /* tile number of the board's corner */
#define CAP 150              /* give up on anything with more tiles than this */
typedef unsigned __int128 R; /* one row of a 128 x 128 bitmap */
typedef struct {
  R r[128];
} BM;

/* An object: its states one generation apart, and where it fits. Cyclic means it repeats after n. */
typedef struct {
  int cyclic, n;
  BM *s, *d;
  int x0, y0, x1, y1;
  char name[64];
  int orient;
} Obj; /* d = s grown by one cell */

static double now() {
  struct timespec t;
  clock_gettime(CLOCK_MONOTONIC, &t);
  return t.tv_sec + t.tv_nsec * 1e-9;
}
static int gcd(int a, int b) {
  while (b) {
    int t = a % b;
    a = b;
    b = t;
  }
  return a;
}
static R sh(R a, int d) { return d >= 0 ? a << d : a >> -d; }
static R row(const BM *b, int y) { return y < 0 || y > 127 ? 0 : b->r[y]; }
static int count(R a) { return __builtin_popcountll((uint64_t)a) + __builtin_popcountll((uint64_t)(a >> 64)); }

/* grow by one cell in every direction. Two objects can affect each other from TWO cells apart (through the
   cells between them), so a "can these touch?" test needs both grown by one, or one grown by two. */
static void grow(const BM *a, BM *o) {
  R h[130];
  h[0] = h[129] = 0;
  for (int y = 0; y < 128; y++) h[y + 1] = a->r[y] | (a->r[y] << 1) | (a->r[y] >> 1);
  for (int y = 0; y < 128; y++) o->r[y] = h[y] | h[y + 1] | h[y + 2];
}

/* the middle row one generation later */
static R next_row(R a, R b, R c) {
  R al = a << 1, ar = a >> 1, cl = c << 1, cr = c >> 1, bl = b << 1, br = b >> 1;
  R s1 = al ^ a ^ ar, c1 = (al & a) | (al & ar) | (a & ar), s2 = cl ^ c ^ cr, c2 = (cl & c) | (cl & cr) | (c & cr);
  R s3 = bl ^ br, c3 = bl & br, s = s1 ^ s2 ^ s3, k = (s1 & s2) | (s1 & s3) | (s2 & s3);
  R two = c1 ^ c2 ^ c3 ^ k, four = (c1 & c2) | (c1 & c3) | (c1 & k) | (c2 & c3) | (c2 & k) | (c3 & k);
  return two & ~four & (s | b);
}

/* input: "n x,y x,y ..." is one state */
static void read_cells(FILE *f, BM *b) {
  int n, x, y;
  memset(b, 0, sizeof *b);
  if (fscanf(f, "%d", &n) != 1) exit(1);
  while (n--) {
    if (fscanf(f, "%d,%d", &x, &y) != 2 || x < 0 || y < 0 || x > 127 || y > 127) exit(1);
    b->r[y] |= (R)1 << x;
  }
}
static void bounds(Obj *o) {
  o->x0 = o->y0 = 999;
  o->x1 = o->y1 = -1;
  for (int i = 0; i < o->n; i++) {
    grow(&o->s[i], &o->d[i]);
    for (int y = 0; y < 128; y++)
      for (int x = 0; x < 128; x++)
        if (o->s[i].r[y] >> x & 1) {
          if (x < o->x0) o->x0 = x;
          if (x > o->x1) o->x1 = x;
          if (y < o->y0) o->y0 = y;
          if (y > o->y1) o->y1 = y;
        }
  }
}
/* "A name" or "B name orientation", then "cyclic n", then n states. Returns 'A', 'B' or 0 at the end. */
static int read_obj(FILE *f, Obj *o) {
  char k[8];
  if (fscanf(f, "%7s %63s", k, o->name) != 2) return 0;
  o->orient = 0;
  if (k[0] == 'B' && fscanf(f, "%d", &o->orient) != 1) exit(1);
  if (fscanf(f, "%d %d", &o->cyclic, &o->n) != 2) exit(1);
  o->s = malloc(o->n * sizeof(BM));
  o->d = malloc(o->n * sizeof(BM));
  for (int i = 0; i < o->n; i++) read_cells(f, &o->s[i]);
  bounds(o);
  return k[0];
}

/* bitmap to tiles and back; off is 4 while the tile grid is half shifted */
static int to_tiles(const BM *m, Tile *t) {
  int n = 0;
  for (int ty = 0; ty < 16; ty++) {
    R o = 0;
    for (int r = 0; r < 8; r++) o |= m->r[ty * 8 + r];
    for (int tx = 0; o && tx < 16; tx++) {
      if (!((o >> (8 * tx)) & 255)) continue;
      uint64_t v = 0;
      for (int r = 0; r < 8; r++) v |= (uint64_t)((m->r[ty * 8 + r] >> (8 * tx)) & 255) << (8 * r);
      t[n].pos = ((uint32_t)(BASE + ty) << 16) | (BASE + tx);
      t[n++].v = v;
    }
  }
  return n;
}
static void to_bitmap(const Tile *t, int n, int off, BM *b) {
  memset(b, 0, sizeof *b);
  for (int i = 0; i < n; i++) {
    int x = ((int)(t[i].pos & 65535) - BASE) * 8 + off, y = ((int)(t[i].pos >> 16) - BASE) * 8 + off;
    if (x < 0 || x > 120 || y < 0 || y > 120) continue;
    for (int r = 0; r < 8; r++) b->r[y + r] |= (R)((t[i].v >> (8 * r)) & 255) << x;
  }
}
/* g generations, leaving the tile grid where it was. 0 if it died or grew too big. */
static int advance(Tile *a, int n, int g) {
  Tile b[600];
  int f = 0;
  while (g > 0) {
    int k = g >= 4 ? 4 : g;
    n = f ? pass(b, n, a, k, TY + 1) : pass(a, n, b, k, 0);
    f ^= 1;
    g -= k;
    if (n > CAP || !n) return 0;
  }
  return f ? pass(b, n, a, 0, TY + 1) : n;
}
/* single generations: g = 0, 1, 2... alternately fills b (grid shifted) and a. out gets the new state. */
static int one_gen(Tile *a, Tile *b, int n, int g, BM *out) {
  if (g & 1) {
    n = pass(b, n, a, 1, TY + 1);
    to_bitmap(a, n, 0, out);
  } else {
    n = pass(a, n, b, 1, 0);
    to_bitmap(b, n, 4, out);
  }
  return n;
}

/* Separate the cells of a tile list into objects (a gap of one empty cell is allowed), so that a stream of
   gliders isn't taken for one long object. gather() starts it; next_piece() gives the pieces in turn. */
typedef struct {
  int k, i;
  short x[9600], y[9600], t[9600];
  unsigned char bit[9600], used[9600];
  int q[9600], e;
} Pieces;
static void gather(Pieces *p, const Tile *t, int n) {
  p->k = p->i = 0;
  for (int i = 0; i < n; i++)
    for (int b = 0; b < 64; b++)
      if (t[i].v >> b & 1) {
        p->x[p->k] = ((int)(t[i].pos & 65535) - BASE) * 8 + (b & 7);
        p->y[p->k] = ((int)(t[i].pos >> 16) - BASE) * 8 + (b >> 3);
        p->t[p->k] = i;
        p->bit[p->k] = b;
        p->used[p->k++] = 0;
      }
}
static int next_piece(Pieces *p) {
  while (p->i < p->k && p->used[p->i]) p->i++;
  if (p->i >= p->k) return 0;
  int h = 0;
  p->e = 0;
  p->used[p->i] = 1;
  p->q[p->e++] = p->i;
  while (h < p->e) {
    int a = p->q[h++];
    for (int b = 0; b < p->k; b++)
      if (!p->used[b] && abs(p->x[a] - p->x[b]) <= 2 && abs(p->y[a] - p->y[b]) <= 2) {
        p->used[b] = 1;
        p->q[p->e++] = b;
      }
  }
  return p->e;
}
/* remove whole objects that have left the board; returns how many */
static int sweep(Tile *t, int *n) {
  static Pieces p;
  int away = 0, out = 0, m = 0;
  for (int i = 0; i < *n; i++) {
    int x = (int)(t[i].pos & 65535) - BASE, y = (int)(t[i].pos >> 16) - BASE;
    if (x < 0 || x > 15 || y < 0 || y > 15) away = 1;
  }
  if (!away) return 0;
  gather(&p, t, *n);
  while (next_piece(&p)) {
    int in = 0;
    for (int j = 0; j < p.e; j++) {
      int a = p.q[j];
      if (p.x[a] >= 0 && p.x[a] < 128 && p.y[a] >= 0 && p.y[a] < 128) in = 1;
    }
    if (in) continue;
    out++;
    for (int j = 0; j < p.e; j++) t[p.t[p.q[j]]].v &= ~(1ULL << p.bit[p.q[j]]);
  }
  for (int i = 0; i < *n; i++)
    if (t[i].v) t[m++] = t[i];
  *n = m;
  return out;
}

/* results already printed, by a hash that ignores position, orientation and phase */
static uint64_t seen[1 << 22];
static int is_new(uint64_t h) {
  uint32_t i = (h |= 1) >> 42;
  while (seen[i]) {
    if (seen[i] == h) return 0;
    i = (i + 1) & ((1 << 22) - 1);
  }
  seen[i] = h;
  return 1;
}
static uint64_t mix(uint64_t x) {
  x ^= x >> 33;
  x *= 0xff51afd7ed558ccdULL;
  x ^= x >> 33;
  x *= 0xc4ceb9fe1a85ec53ULL;
  return x ^ x >> 33;
}

static long runs, settled, kept, unsettled;
static FILE *out;
static void print_cells(const BM *b) {
  for (int y = 0; y < 128; y++)
    for (int x = 0; x < 128; x++)
      if (b->r[y] >> x & 1) fprintf(out, " %d,%d", x, y);
  fputc('\n', out);
}

/* Run a pattern until it repeats at a multiple of 60 generations, within 1200. Prints
     A B cell-period cells repeat escapes orientation dx dy i j | cells...
   where cell-period is the longest period any single cell has, cells is how many have it, repeat is when the
   whole pattern came back, and escapes counts objects that left in that time. Skips results in which nothing
   has a longer period than pb, the period of B. */
static void classify(const BM *start, const char *an, const char *bn, int pb, int orient, int dx, int dy, int i, int j) {
  enum { CK = 20 };
  static Tile a[600], b[600], ck[CK + 1][CAP + 8];
  static int cn[CK + 1], ce[CK + 1];
  static BM q[60 * CK + 60];
  int n = to_tiles(start, a), c, m = -1;
  runs++;
  memcpy(ck[0], a, n * sizeof(Tile));
  cn[0] = n;
  for (c = 1; c <= CK && m < 0; c++) {
    if (!(n = advance(a, n, 60))) return;
    ce[c] = sweep(a, &n);
    cn[c] = n;
    memcpy(ck[c], a, n * sizeof(Tile));
    for (int k = c - 1; k >= 0 && m < 0; k--)
      if (cn[k] == n && !memcmp(ck[k], a, n * sizeof(Tile))) m = k;
  }
  if (m < 0) {
    unsettled++;
    return;
  }
  c--;
  settled++;
  int L = 60 * (c - m), esc = 0;
  for (int k = m + 1; k <= c; k++) esc += ce[k];
  n = cn[m];
  memcpy(a, ck[m], n * sizeof(Tile));
  to_bitmap(a, n, 0, &q[0]);
  for (int g = 0; g < L; g++) {
    n = one_gen(a, b, n, g, &q[g + 1]);
    if (g % 60 == 59) sweep(a, &n);
    if (g == 1 && !esc && !memcmp(&q[2], &q[0], sizeof(BM))) return;
  }
  BM rem;
  memset(&rem, 0, sizeof rem);
  for (int g = 0; g < L; g++)
    for (int y = 0; y < 128; y++) rem.r[y] |= q[g].r[y];
  int longest = 0, cells = 0;
  for (int d = 1; d <= L; d++)
    if (L % d == 0) {
      int k = 0;
      for (int y = 0; y < 128; y++) {
        if (!rem.r[y]) continue;
        R bad = 0;
        for (int g = 0; g < L && (rem.r[y] & ~bad); g++) bad |= q[g].r[y] ^ q[(g + d) % L].r[y];
        k += count(rem.r[y] & ~bad);
        rem.r[y] &= bad;
      }
      if (k) {
        longest = d;
        cells = k;
      }
    }
  if (!esc && (longest <= 2 || longest == pb)) return;
  uint64_t H = 0;
  for (int g = 0; g < L; g++) {
    uint64_t h = 0;
    int v[5] = {0};
    for (int y = 1; y < 127; y++) {
      R u = q[g].r[y - 1], z = q[g].r[y], w = q[g].r[y + 1];
      if (!(u | z | w)) continue;
      v[0] += count(next_row(u, z, w) & ~z);
      v[1] += count(z & (z >> 1)) + count(z & w);
      v[2] += count(z & (w >> 1)) + count(z & (w << 1));
      v[3] += count(z & (z >> 2)) + (y < 126 ? count(z & q[g].r[y + 2]) : 0);
      v[4] += count(z);
    }
    for (int k = 0; k < 5; k++) h = mix(h * 31 + v[k]);
    H += h;
  }
  if (!is_new(mix(H / (L / 60) + (uint64_t)esc * 60 / L))) return;
  kept++;
  fprintf(out, "%s %s %d %d %d %d %d %d %d %d %d |", an, bn, longest, cells, L, esc, orient, dx, dy, i, j);
  print_cells(&q[0]);
}
