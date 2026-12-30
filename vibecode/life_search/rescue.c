/* Pairs of queen bee shuttles that nearly work, plus an oscillator that saves them.
       ./rescue in.txt part parts seconds out.txt [corners | list]
   Each shuttle has a block at its outer end only. They collide at every offset, angle and timing. A pair counts as
   nearly working if at least one bee gets back to its block on time after the collision, but the pair doesn't last.
   Then every object B in the input is tried beside each one, everywhere the reaction goes.
   With "corners" it first looks for pairs that would run for ever if one leftover object (a block, say) were deleted
   on every pass, and tries B only around that object, which is far quicker. "list" just prints those.
   The first two A objects in the input must be the one-ended shuttle and the whole one, as make_input.py writes them.
   The A name in the output says which pair: rotation, dx, dy, and the starting states. The rest is as in life.h. */
#include "life.h"

typedef struct {
  Tile t[600];
  int n, g;
} Sim;
typedef struct {
  short r, dx, dy, i, j, both;
} Pair;
typedef struct {
  Pair p;
  BM kill;
  int cells, window;
  uint64_t hash;
} Corner;
static Obj H, Whole, Q[4], *B;
static BM want[4], mask[4];
static int home; /* home: when a bee is back at its block */

static int go_to(Sim *s, int g) {
  if (g > s->g) {
    s->n = advance(s->t, s->n, g - s->g);
    s->g = g;
  }
  return s->n > 0;
}
static int at_home(const Sim *s, int r, int dx, int dy) {
  BM t;
  to_bitmap(s->t, s->n, 0, &t);
  for (int y = 0; y < 128; y++)
    if ((t.r[y] & sh(row(&mask[r], y - dy), dx)) != sh(row(&want[r], y - dy), dx)) return 0;
  return 1;
}
/* are both bees home on their visits near generation G? bit 0 for the first, bit 1 for the second, -1 if it blew up */
static int visits(Sim *s, int G, const Pair *p) {
  int ga = G - p->i, gb = G - p->j, m = 0;
  for (int k = 0; k < 2; k++) {
    int first = (k == 0) == (ga <= gb);
    if (!go_to(s, first ? ga : gb)) return -1;
    m |= first ? at_home(s, 0, 0, 0) : 2 * at_home(s, p->r, p->dx, p->dy);
  }
  return m;
}
static void turn(const BM *a, BM *b) {
  memset(b, 0, sizeof *b);
  for (int y = 1; y < 128; y++)
    for (int x = 0; x < 128; x++)
      if (a->r[y] >> x & 1) b->r[x] |= (R)1 << (128 - y);
}
static void start(const Pair *p, BM *s) {
  for (int y = 0; y < 128; y++) s->r[y] = H.s[p->i].r[y] | sh(row(&Q[p->r].s[p->j], y - p->dy), p->dx);
}
static int apart(int i, const Obj *q, int j, int dx, int dy) {
  R any = 0;
  for (int y = 0; y < 128; y++) any |= row(&H.d[i], y) & sh(row(&q->d[j], y - dy), dx);
  if (!any) return 1;
  for (int y = 0; y < 128; y++) {
    R a0 = row(&H.s[i], y - 1), a1 = row(&H.s[i], y), a2 = row(&H.s[i], y + 1);
    R b0 = sh(row(&q->s[j], y - 1 - dy), dx), b1 = sh(row(&q->s[j], y - dy), dx), b2 = sh(row(&q->s[j], y + 1 - dy), dx);
    if (a1 & b1 || next_row(a0 | b0, a1 | b1, a2 | b2) != (next_row(a0, a1, a2) | next_row(b0, b1, b2))) return 0;
  }
  return 1;
}
/* the leftover with the widest choice of when to delete it, if deleting one makes the pair run for ever */
static int find_corner(const Pair *p, Corner *C) {
  static BM kill[64];
  int first[64], last[64], nk = 0;
  BM s0;
  start(p, &s0);
  Sim s;
  s.n = to_tiles(&s0, s.t);
  s.g = 0;
  for (int g = home + 26; g < home + 62; g++) {
    if (!go_to(&s, g)) break;
    BM t, done;
    to_bitmap(s.t, s.n, 0, &t);
    memset(&done, 0, sizeof done);
    for (int y = 2; y < 126; y++)
      for (int x = 2; x < 126; x++) {
        if (!((t.r[y] & ~done.r[y]) >> x & 1)) continue;
        int qx[400], qy[400], h = 0, e = 0;
        BM k, u, w;
        memset(&k, 0, sizeof k);
        qx[e] = x;
        qy[e++] = y;
        done.r[y] |= (R)1 << x;
        k.r[y] |= (R)1 << x;
        while (h < e && e < 390) {
          int X = qx[h], Y = qy[h++];
          for (int b = Y - 1; b <= Y + 1; b++)
            for (int a = X - 1; a <= X + 1; a++)
              if (a >= 0 && b >= 0 && a < 128 && b < 128 && (t.r[b] & ~done.r[b]) >> a & 1) {
                done.r[b] |= (R)1 << a;
                k.r[b] |= (R)1 << a;
                qx[e] = a;
                qy[e++] = b;
              }
        }
        if (e < 3 || e > 12 || e == 6) continue; /* 6 cells is nearly always the beehive at a shuttle's own open end */
        for (int z = 0; z < 128; z++) u.r[z] = t.r[z] & ~k.r[z];
        Sim q;
        q.n = to_tiles(&u, q.t);
        q.g = g;
        if (!go_to(&q, g + 30)) continue;
        int ok = 1, f = -1;
        to_bitmap(q.t, q.n, 0, &w);
        for (int z = 0; z < 128; z++)
          if ((w.r[z] & k.r[z]) != k.r[z] || (w.r[z] & ~k.r[z]) != u.r[z]) ok = 0;
        if (!ok) continue;
        for (int a = 0; a < nk; a++)
          if (!memcmp(&kill[a], &k, sizeof k)) f = a;
        if (f >= 0)
          last[f] = g;
        else if (nk < 64) {
          kill[nk] = k;
          first[nk] = last[nk] = g;
          nk++;
        }
      }
  }
  int best = -1;
  for (int a = 0; a < nk; a++)
    if (best < 0 || last[a] - first[a] > last[best] - first[best]) best = a;
  if (best < 0) return 0;
  /* both bees must really be running once it is gone */
  Sim q;
  BM w;
  q.n = to_tiles(&s0, q.t);
  q.g = 0;
  go_to(&q, last[best]);
  to_bitmap(q.t, q.n, 0, &w);
  for (int y = 0; y < 128; y++) w.r[y] &= ~kill[best].r[y];
  q.n = to_tiles(&w, q.t);
  int G = home + 60 + 30;
  Sim q2 = q;
  while (G - p->i < q.g || G - p->j < q.g) G += 30;
  if (G - p->i >= last[best] + 30) {
    if (visits(&q2, G - 30, p) != 3) return 0;
  } else if (visits(&q2, G, p) != 3)
    return 0;
  C->p = *p;
  C->kill = kill[best];
  C->window = last[best] - first[best] + 1;
  C->cells = 0;
  C->hash = 0;
  for (int y = 0; y < 128; y++) C->cells += count(kill[best].r[y]);
  for (int g = 0; g < 30; g++) {
    uint64_t h = 0;
    int v[4] = {0};
    to_bitmap(q.t, q.n, 0, &w);
    for (int y = 1; y < 127; y++) {
      v[0] += count(w.r[y]);
      v[1] += count(next_row(w.r[y - 1], w.r[y], w.r[y + 1]));
      v[2] += count(w.r[y] & (w.r[y] >> 1)) + count(w.r[y] & w.r[y + 1]);
      v[3] += count(w.r[y] & (w.r[y] >> 9)) + (y < 119 ? count(w.r[y] & w.r[y + 9]) : 0);
    }
    for (int k = 0; k < 4; k++) h = mix(h * 31 + v[k]);
    C->hash += h;
    if (g < 29 && !go_to(&q, q.g + 1)) break;
  }
  return 1;
}
int main(int c, char **v) {
  if (c < 6) return fprintf(stderr, "rescue in.txt part parts seconds out.txt [corners | list]\n"), 1;
  FILE *f = fopen(v[1], "r");
  int part = atoi(v[2]), parts = atoi(v[3]), list = c > 6 && v[6][0] == 'l', corners = c > 6;
  double limit = atof(v[4]);
  out = fopen(v[5], "w");
  B = malloc(6000 * sizeof(Obj));
  int nB = 0, got_h = 0;
  if (!f || !out) return perror("open"), 1;
  for (int k; nB < 6000 && (k = read_obj(f, &B[nB]));) {
    if (k == 'A') {
      if (got_h++)
        Whole = B[nB];
      else
        H = B[nB];
    } else
      nB++;
  }
  if (got_h < 2) return fprintf(stderr, "the input needs the one-ended shuttle, then the whole one\n"), 1;
  /* what "home" looks like: the whole shuttle when its bee is nearest the left block */
  int sx = H.x0 - Whole.x0, sy = H.y0 - Whole.y0, best = 999;
  for (int i = 0; i < Whole.n; i++) {
    int m = 0;
    for (int y = 0; y < 128; y++)
      for (int x = 0; x < Whole.x0 + 20; x++)
        if (Whole.s[i].r[y] >> x & 1 && x > m) m = x;
    if (m < best) {
      best = m;
      home = i;
    }
  }
  for (int y = H.y0; y <= H.y1; y++) {
    R m = (((R)1 << (best + sx + 1)) - 1) & ~(((R)1 << H.x0) - 1);
    mask[0].r[y] = m;
    want[0].r[y] = sh(row(&Whole.s[home], y - sy), sx) & m;
  }
  Q[0] = H;
  for (int r = 1; r < 4; r++) {
    Q[r] = H;
    Q[r].s = malloc(H.n * sizeof(BM));
    Q[r].d = malloc(H.n * sizeof(BM));
    for (int i = 0; i < H.n; i++) turn(&Q[r - 1].s[i], &Q[r].s[i]);
    bounds(&Q[r]);
    turn(&want[r - 1], &want[r]);
    turn(&mask[r - 1], &mask[r]);
  }
  /* every way for the two to meet */
  static Pair pr[400000];
  long np = 0, stable = 0, met = 0;
  for (int r = 0; r < 4; r++)
    for (int dy = H.y0 - Q[r].y1 - 2; dy <= H.y1 - Q[r].y0 + 2; dy++)
      for (int dx = H.x0 - Q[r].x1 - 2; dx <= H.x1 - Q[r].x0 + 2; dx++) {
        if (Q[r].x1 + dx > 120 || Q[r].x0 + dx < 7 || Q[r].y1 + dy > 120 || Q[r].y0 + dy < 7) continue;
        unsigned char ok[60][60];
        for (int i = 0; i < H.n; i++)
          for (int j = 0; j < H.n; j++) ok[i][j] = apart(i, &Q[r], j, dx, dy);
        for (int i = 0; i < H.n; i++)
          for (int j = 0; j < H.n; j++) {
            if (!ok[i][j] || (i && j && ok[i - 1][j - 1])) continue;
            Pair p = {r, dx, dy, i, j, 0};
            BM b;
            Sim s;
            start(&p, &b);
            s.n = to_tiles(&b, s.t);
            s.g = 0;
            met++;
            int m = visits(&s, home + 60, &p);
            if (m <= 0) continue;
            if (m == 3 && visits(&s, home + 90, &p) == 3 && visits(&s, home + 120, &p) == 3 && visits(&s, home + 180, &p) == 3) {
              stable++;
              continue;
            }
            p.both = m == 3;
            if (np < 400000) pr[np++] = p;
          }
      }
  if (!part) fprintf(stderr, "%ld ways to meet, %ld run by themselves, %ld nearly work\n", met, stable, np);
  Corner *C = malloc(4000 * sizeof(Corner));
  long nc = 0;
  if (corners)
    for (long z = 0; z < np && nc < 3999; z++) {
      int dup = -1;
      if (!find_corner(&pr[z], &C[nc])) continue;
      for (long k = 0; k < nc; k++)
        if (C[k].hash == C[nc].hash) dup = k;
      if (dup < 0)
        nc++;
      else if (C[nc].window > C[dup].window)
        C[dup] = C[nc];
    }
  if (corners && !part)
    for (long k = 0; k < nc; k++)
      fprintf(stderr, "corner %ld: turned %d, dx %d, dy %d, states %d %d: delete %d cells, any time in %d generations\n", k,
              C[k].p.r * 90, C[k].p.dx, C[k].p.dy, C[k].p.i, C[k].p.j, C[k].cells, C[k].window);
  if (list) return 0;
  uint32_t rs = 77;
  if (!corners)
    for (long i = np - 1; i > 0; i--) {
      rs ^= rs << 13;
      rs ^= rs >> 17;
      rs ^= rs << 5;
      long k = rs % (i + 1);
      Pair t = pr[i];
      pr[i] = pr[k];
      pr[k] = t;
    }
  double t0 = now();
  long done = 0, tries = 0, ok1 = 0, ok2 = 0, total = corners ? nc : np;
  for (long z = corners ? 0 : part; z < total && now() - t0 < limit; z += corners ? 1 : parts, done++) {
    Pair p = corners ? C[z].p : pr[z];
    BM s, e, s1, near;
    start(&p, &s);
    grow(&s, &s1);
    if (corners) {
      grow(&C[z].kill, &e);
      grow(&e, &near);
    } else { /* everywhere the reaction goes in the first 60 generations */
      static Tile a[600], b[600];
      BM t;
      int n = to_tiles(&s, a);
      near = s;
      for (int g = 0; g < 60 && n && n < 250; g++) {
        n = one_gen(a, b, n, g, &t);
        for (int y = 0; y < 128; y++) near.r[y] |= t.r[y];
      }
      grow(&near, &e);
      grow(&e, &near);
    }
    char name[64];
    snprintf(name, 64, "%s%d,%d,%d,%d,%d", corners ? "corner:" : "pair:", p.r, p.dx, p.dy, p.i, p.j);
    for (int b = corners ? part : 0; b < nB && now() - t0 < limit; b += corners ? parts : 1) {
      Obj *q = &B[b];
      int classes = gcd(30, q->n);
      for (int dy = 2 - q->y0; dy <= 125 - q->y1; dy++)
        for (int dx = 2 - q->x0; dx <= 125 - q->x1; dx++) {
          int touch = 0;
          for (int y = q->y0; y <= q->y1 && !touch; y++) {
            if (!near.r[y + dy]) continue;
            R u = 0;
            for (int j = 0; j < q->n; j++) u |= q->s[j].r[y];
            touch = (sh(u, dx) & near.r[y + dy]) != 0;
          }
          if (!touch) continue;
          for (int k = 0; k < classes; k++) {
            int bad = 0;
            BM u = s;
            Sim S;
            for (int y = q->y0; y <= q->y1 && !bad; y++) {
              R w = sh(q->s[k].r[y], dx);
              bad = (w & s1.r[y + dy]) != 0;
              u.r[y + dy] |= w;
            }
            if (bad) continue;
            S.n = to_tiles(&u, S.t);
            S.g = 0;
            tries++;
            if (visits(&S, home + 60, &p) != 3) continue;
            ok1++;
            if (visits(&S, home + 120, &p) != 3) continue;
            ok2++;
            classify(&u, name, q->name, q->cyclic ? q->n : 0, q->orient, dx, dy, 0, k);
          }
        }
    }
  }
  fprintf(stderr, "part %d: %ld of %ld done, %ld placements, %ld pass once, %ld twice, %ld kept, %.0f s\n", part, done,
          corners ? nc : (total + parts - 1) / parts, tries, ok1, ok2, kept, now() - t0);
}
