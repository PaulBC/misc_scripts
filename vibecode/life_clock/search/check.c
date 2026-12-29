/* Checks a clock on its own terms: reads an RLE, runs it, and reports when it first returns to its start
   and how far it ever strays. Shares no code with the search.
   Build: gcc -O3 check.c -o check      Use: ./check clock.rle [generations]   (default 43200) */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
int main(int argc, char **v) {
  if (argc < 2) { fprintf(stderr, "use: check file.rle [generations]\n"); return 2; }
  FILE *f = fopen(v[1], "r"); if (!f) { perror(v[1]); return 2; }
  long n = argc > 2 ? atol(v[2]) : 43200; char line[1<<16]; int w = 0, h = 0, M = 40, W = 0, H = 0;
  unsigned char *a = 0, *b, *o, *e; int x = 0, y = 0, k = 0, done = 0;
  while (!done && fgets(line, sizeof line, f)) {
    if (line[0] == '#') continue;
    if (!a) { if (sscanf(line, " x = %d , y = %d", &w, &h) != 2) { fprintf(stderr, "no size line\n"); return 2; }
      W = w+2*M; H = h+2*M; a = calloc(W*H, 1); continue; }
    for (char *p = line; *p && !done; p++) {
      if (isdigit(*p)) { k = k*10+*p-'0'; continue; }
      if (isspace(*p)) continue;
      int r = k ? k : 1; k = 0;
      if (*p == '!') done = 1;
      else if (*p == '$') { y += r; x = 0; }
      else { for (int i = 0; i < r; i++, x++) if (strchr("oACE", *p)) a[(y+M)*W+x+M] = 1; }
    }
  }
  b = calloc(W*H, 1); o = malloc(W*H); e = malloc(W*H); memcpy(o, a, W*H); memcpy(e, a, W*H);
  long first = 0; int pop = 0; for (int i = 0; i < W*H; i++) pop += a[i];
  for (long t = 1; t <= n; t++) {
    for (int j = 1; j < H-1; j++) for (int i = 1; i < W-1; i++) {
      unsigned char *q = a+j*W+i; int c = q[-W-1]+q[-W]+q[-W+1]+q[-1]+q[1]+q[W-1]+q[W]+q[W+1];
      b[j*W+i] = c == 3 || (c == 2 && *q); }
    unsigned char *s = a; a = b; b = s;
    for (int i = 0; i < W*H; i++) e[i] |= a[i];
    if (!first && !memcmp(a, o, W*H)) first = t;
  }
  int x0 = W, x1 = 0, y0 = H, y1 = 0, X0 = W, X1 = 0, Y0 = H, Y1 = 0;
#define B(m,a0,a1,b0,b1) for (int j = 0; j < H; j++) for (int i = 0; i < W; i++) if (m[j*W+i]) { if (i<a0) a0=i; if (i>a1) a1=i; if (j<b0) b0=j; if (j>b1) b1=j; }
  B(o,x0,x1,y0,y1) B(e,X0,X1,Y0,Y1)
  printf("%s: %d cells in %d x %d; ", v[1], pop, x1-x0+1, y1-y0+1);
  if (first) printf("first returns at generation %ld; ", first); else printf("does not return within %ld generations; ", n);
  printf("everything ever alive fits in %d x %d\n", X1-X0+1, Y1-Y0+1);
  return !first;
}
