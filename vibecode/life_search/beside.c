/* Puts B beside A at every offset, orientation and timing, and keeps whatever settles into something with a longer
   period, or that throws gliders. No board edge.
       ./beside in.txt part parts seconds out.txt [changed]
   With "changed", skips placements where both are back to normal after 60 generations, which leaves out sparks that
   merely meet. Input comes from make_input.py. Results are explained in life.h (classify). */
#include "life.h"

/* 1 if A in state i and B in state j don't affect each other in the coming generation */
static int apart(const Obj *A, const Obj *B, int i, int j, int dx, int dy) {
  int lo = B->y0 + dy - 1, hi = B->y1 + dy + 1;
  R any = 0;
  for (int y = lo; y <= hi; y++) any |= row(&A->d[i], y) & sh(row(&B->d[j], y - dy), dx);
  if (!any) return 1;
  const BM *a = &A->s[i], *b = &B->s[j];
  for (int y = lo; y <= hi; y++) {
    R a0 = row(a, y - 1), a1 = row(a, y), a2 = row(a, y + 1);
    R b0 = sh(row(b, y - 1 - dy), dx), b1 = sh(row(b, y - dy), dx), b2 = sh(row(b, y + 1 - dy), dx);
    if (a1 & b1 || next_row(a0 | b0, a1 | b1, a2 | b2) != (next_row(a0, a1, a2) | next_row(b0, b1, b2))) return 0;
  }
  return 1;
}
/* after 60 generations, are both exactly as they would have been alone? */
static int unchanged(const BM *s, const Obj *A, const Obj *B, int i, int j, int dx, int dy) {
  if (!A->cyclic || !B->cyclic) return 0;
  Tile a[600];
  BM t;
  int n = advance(a, to_tiles(s, a), 60);
  if (!n) return 0;
  to_bitmap(a, n, 0, &t);
  const BM *p = &A->s[(i + 60) % A->n], *q = &B->s[(j + 60) % B->n];
  R mid = (((R)1 << 104) - 1) & ~(((R)1 << 24) - 1);
  for (int y = 24; y < 104; y++)
    if ((t.r[y] ^ (p->r[y] | sh(row(q, y - dy), dx))) & mid) return 0;
  return 1;
}
int main(int c, char **v) {
  if (c < 6) return fprintf(stderr, "beside in.txt part parts seconds out.txt [changed]\n"), 1;
  FILE *f = fopen(v[1], "r");
  int part = atoi(v[2]), parts = atoi(v[3]), changed = c > 6;
  double limit = atof(v[4]), t0 = now();
  static Obj A[200], B;
  int na = 0, k;
  out = fopen(v[5], "w");
  if (!f || !out) return perror("open"), 1;
  while (na < 199 && (k = read_obj(f, &A[na]))) {
    if (k == 'A') {
      na++;
      continue;
    }
    B = A[na];
    long r0 = runs, k0 = kept;
    if (now() - t0 > limit) {
      fprintf(stderr, "%d SKIPPED %s o%d\n", part, B.name, B.orient);
      free(B.s);
      free(B.d);
      continue;
    }
    int cut = 0;
    for (int q = 0; q < na && !cut; q++)
      for (int dy = A[q].y0 - B.y1 - 2; dy <= A[q].y1 - B.y0 + 2 && !cut; dy++) {
        const Obj *a = &A[q];
        if ((dy % parts + parts) % parts != part) continue;
        if (now() - t0 > limit) cut = 1;
        for (int dx = a->x0 - B.x1 - 2; dx <= a->x1 - B.x0 + 2 && !cut; dx++) {
          if (B.y0 + dy < 1 || B.y1 + dy > 126 || B.x0 + dx < 1 || B.x1 + dx > 126) continue;
          static unsigned char ok[260][260];
          int any = 0, all = 1;
          for (int i = 0; i < a->n; i++)
            for (int j = 0; j < B.n; j++) {
              ok[i][j] = apart(a, &B, i, j, dx, dy);
              any |= ok[i][j];
              all &= ok[i][j];
            }
          if (all || !any) continue; /* they never meet, or always overlap */
          /* start only where they are apart now but were not a generation ago: every other start leads to one of these */
          for (int i = 0; i < a->n; i++)
            for (int j = 0; j < B.n; j++) {
              int pi = i ? i - 1 : a->cyclic ? a->n - 1 : -1, pj = j ? j - 1 : B.cyclic ? B.n - 1 : -1;
              if (!ok[i][j] || (pi >= 0 && pj >= 0 && ok[pi][pj])) continue;
              BM s;
              for (int y = 0; y < 128; y++) s.r[y] = a->s[i].r[y] | sh(row(&B.s[j], y - dy), dx);
              if (changed && unchanged(&s, a, &B, i, j, dx, dy)) continue;
              classify(&s, a->name, B.name, B.cyclic ? B.n : 0, B.orient, dx, dy, i, j);
            }
        }
      }
    fprintf(stderr, "%d %s o%d: %ld runs, %ld kept%s\n", part, B.name, B.orient, runs - r0, kept - k0, cut ? " CUT SHORT" : "");
    free(B.s);
    free(B.d);
  }
  fprintf(stderr, "part %d: %ld runs, %ld settled, %ld unsettled after 1200, %ld kept, %.0f s\n", part, runs, settled, unsettled,
          kept, now() - t0);
}
