/* Fast Life boards for the clock search. Build: gcc -O3 -march=native -shared -fPIC board.c -o board.so */
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
typedef uint64_t U;
typedef unsigned char u8;
#define MH 208              /* most rows */
#define W 3                 /* words per row: up to 192 cells wide */

/* One generation. Columns of words, so the loop over rows vectorizes. Everything outside is dead. */
static inline void gen(U a[W][MH], U b[W][MH], int H) {
  U s0[W][MH], s1[W][MH];
  for (int w = 0; w < W; w++) {
    U *A = a[w], *P = w ? a[w-1] : 0, *N = w < W-1 ? a[w+1] : 0;
    for (int y = 0; y < H; y++) {
      U c = A[y], l = (c << 1) | (P ? P[y] >> 63 : 0), r = (c >> 1) | (N ? N[y] << 63 : 0), x = l ^ r;
      s0[w][y] = x ^ c; s1[w][y] = (l & r) | (c & x);
    }
  }
  for (int w = 0; w < W; w++) {
    U *A = a[w];
    for (int y = 1; y < H-1; y++) {
      /* sum of all nine cells: alive next if 3, or 4 and alive now */
      U c = A[y], p0 = s0[w][y-1], q0 = s0[w][y], r0 = s0[w][y+1], p1 = s1[w][y-1], q1 = s1[w][y], r1 = s1[w][y+1];
      U x = p0 ^ q0, z = x ^ r0, k = (p0 & q0) | (x & r0), y1 = p1 ^ q1, t = y1 ^ r1, m = (p1 & q1) | (y1 & r1);
      U two = t ^ k, f = t & k, four = m ^ f, eight = m & f;
      b[w][y] = ~eight & ((~four & two & z) | (four & ~two & ~z & c));
    }
    b[w][0] = b[w][H-1] = 0;
  }
}
/* g holds H rows of W words */
void packed_run(U *g, int H, int n) {
  static __thread U a[W][MH], b[W][MH];
  for (int w = 0; w < W; w++) for (int y = 0; y < H; y++) a[w][y] = g[y*W+w];
  for (int i = 0; i+1 < n; i += 2) { gen(a, b, H); gen(b, a, H); }
  if (n & 1) { gen(a, b, H); memcpy(a, b, sizeof a); }
  for (int w = 0; w < W; w++) for (int y = 0; y < H; y++) g[y*W+w] = a[w][y];
}
/* Slower, any size, one byte per cell */
void byte_run(u8 *a, int H, int Wd, int n) {
  u8 *s = calloc(H*Wd, 1);
  for (int t = 0; t < n; t++) {
    for (int y = 0; y < H; y++) for (int x = 1; x < Wd-1; x++) s[y*Wd+x] = a[y*Wd+x-1] + a[y*Wd+x] + a[y*Wd+x+1];
    for (int y = 1; y < H-1; y++) {
      u8 *p = s+(y-1)*Wd, *q = p+Wd, *r = q+Wd, *A = a+y*Wd;
      for (int x = 1; x < Wd-1; x++) { u8 k = p[x]+q[x]+r[x]; A[x] = (k == 3) | ((k == 4) & A[x]); }
    }
  }
  free(s);
}
