/* walled.c -- exhaustive stabilization of walled pieces in Conway's Game of Life.

   A walled piece of width n is a pair of rows (A above B), each n cells wide, with dead cells beyond both ends
   that must stay dead.  Rows are added below one at a time: row C may follow the pair (A, B) when every cell of B
   obeys the Life rule (still-life condition) and the dead cells just outside the piece in row B are not born.
   The top row A of the starting pair is not checked, as in the stabilizer census.

   A state is viable if rows can be added forever.  The program finds every viable state, then for each one the
   fewest new rows needed to reach two empty rows (the pair (0,0)), i.e. a finite stabilization.  It reports
   whether every viable state reaches the empty pair, the distribution of the number of rows, and examples.

   Method: no edges are stored.  Legal next rows are generated when needed by a backtracking search across the
   columns.  One byte per state: bit 7 = viable, bits 0..6 = rows to the empty pair (127 = not yet known).
   Viability: repeated passes delete states with no viable next row until nothing changes.
   Distances: pass L assigns L to every viable state with a next state at distance L-1.
   Passes run in parallel with OpenMP; updates only remove viability or assign a fixed level, so the order of
   updates within a pass does not matter.

   With --open the piece has no walls: the cells beyond both ends are free and nothing outside is checked. A
   cell in column 0 or WIDTH-1 only has to obey the rule for some choice of the three outside cells next to it,
   chosen afresh at every step (the outside is not remembered), so the sides cannot immediately contradict.
   With --wrap the piece is a cylinder instead: column n-1 is next to column 0 and there are no dead cells outside.
   A cylinder state that can continue forever but never reaches the empty pair is a horizontally periodic strip
   (period dividing n) that cannot be stabilized by an empty half-plane, e.g. a skew crystal of a fitting period.
   States are not reduced by rotation or reflection: every rotation of a state is counted separately.

   Rows to the empty pair count the new rows below the seed until two empty rows in a row, so the census-style
   depth (stabilizing rows before a single empty row) is that number minus 2.

   Build:  gcc -O3 -march=native -fopenmp -o walled walled.c      (OpenMP is optional: without -fopenmp it runs on one core)
   Usage:  walled WIDTH [options]
     --show K        print K examples of the deepest states with a canonical closing (default 2)
     --dump D FILE   write every viable state needing at least D rows, with its canonical closing, to FILE
     --sample K SEED FILE  write K random viable states and K random non-viable states (for independent checks)
     --open          no walls: the outside cells are free, chosen afresh at each step
     --wrap          cylinder of circumference WIDTH (3..16) instead of a walled piece
     --never FILE    write every viable state that never reaches the empty pair ('A B' per line)
     --quiet         no progress lines
   Canonical closing: from each state, the next state one row closer to the empty pair whose new row has the
   fewest live cells, ties broken by the row read left to right with '.' before 'o'.
   Memory: 4^WIDTH bytes (WIDTH 14: 268 MB, WIDTH 15: 1.07 GB, WIDTH 16: 4.3 GB).
*/
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>
#ifdef _OPENMP
#include <omp.h>
#define PARALLEL(x) _Pragma(x)
#else
#define PARALLEL(x)
#endif

static int n, wrap, open_; static uint64_t N, S;
static uint8_t *st;                       /* per state: bit 7 viable, bits 0..6 distance */
#define VIA 0x80
#define DMASK 0x7f
#define UNK 0x7f

static inline int bit(uint64_t x, int j) {
    if (wrap) j = (j + n) % n; else if (j < 0 || j >= n) return 0;
    return (int)((x >> j) & 1);
}
static inline int ok_col(uint64_t A, uint64_t B, uint64_t C, int j) {
    if (open_ && (j < 0 || j >= n)) return 1;            /* open: cells outside the piece are not checked */
    int c = bit(A, j - 1) + bit(A, j) + bit(A, j + 1) + bit(B, j - 1) + bit(B, j + 1) + bit(C, j - 1) + bit(C, j) + bit(C, j + 1);
    if (open_) {                                         /* the free outside cells may add 0..extra neighbours */
        int extra = 3 * (j == 0) + 3 * (j == n - 1);
        return bit(B, j) ? (c <= 3 && c + extra >= 2) : (c != 3 || extra > 0);
    }
    return bit(B, j) ? (c == 2 || c == 3) : (c != 3);
}

/* Visit the legal next rows C of (A, B), depth-first across the columns.  The callback returns 1 to stop. */
typedef int (*visit_fn)(uint64_t C, void *ctx);
static int gen(uint64_t A, uint64_t B, uint64_t C, int j, visit_fn f, void *ctx) {
    if (j == n) return (ok_col(A, B, C, n - 1) && ok_col(A, B, C, wrap ? 0 : n)) ? f(C, ctx) : 0;
    for (int b = 0; b < 2; b++) {
        uint64_t C2 = C | ((uint64_t)b << j);
        /* column j-1 is fully determined once C[j] is set; on a cylinder column 0 waits for C[n-1] */
        if (!(wrap && j - 1 <= 0) && !ok_col(A, B, C2, j - 1)) continue;
        if (gen(A, B, C2, j + 1, f, ctx)) return 1;
    }
    return 0;
}

struct ctx { uint64_t B; int want; };
static int any_viable(uint64_t C, void *p) { struct ctx *c = p; return (st[c->B * N + C] & VIA) != 0; }
static int any_at_level(uint64_t C, void *p) {
    struct ctx *c = p; uint8_t v = st[c->B * N + C];
    return (v & VIA) && (v & DMASK) == c->want;
}

static double now(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + 1e-9 * t.tv_nsec; }

static void row_str(uint64_t x, char *out) { for (int j = 0; j < n; j++) out[j] = bit(x, j) ? 'o' : '.'; out[n] = 0; }

/* canonical next state one row closer to the empty pair */
struct best { uint64_t B; int want; int found; int pop; uint64_t row; };
static uint64_t rev(uint64_t x) { uint64_t r = 0; for (int j = 0; j < n; j++) r = (r << 1) | ((x >> j) & 1); return r; }
static int pick(uint64_t C, void *p) {
    struct best *b = p; uint8_t v = st[b->B * N + C];
    if (!(v & VIA) || (v & DMASK) != b->want) return 0;
    int pc = __builtin_popcountll(C);
    if (!b->found || pc < b->pop || (pc == b->pop && rev(C) < rev(b->row))) { b->found = 1; b->pop = pc; b->row = C; }
    return 0;
}
static void closing(uint64_t s, FILE *f, const char *sep, const char *pre) {
    char buf[80]; uint64_t cur = s; int d = st[s] & DMASK;
    row_str(s / N, buf); fprintf(f, "%s%s%s", pre, buf, sep);
    row_str(s % N, buf); fprintf(f, "%s%s", pre, buf);
    while (d > 0) {
        struct best b = { cur % N, d - 1, 0, 0, 0 };
        gen(cur / N, cur % N, 0, 0, pick, &b);
        cur = (cur % N) * N + b.row; d--;
        row_str(cur % N, buf); fprintf(f, "%s%s%s", sep, pre, buf);
    }
}

static uint64_t rng_state;
static uint64_t rnd(void) { rng_state ^= rng_state << 13; rng_state ^= rng_state >> 7; rng_state ^= rng_state << 17; return rng_state; }

int main(int argc, char **argv) {
    if (argc < 2) { fprintf(stderr, "usage: walled WIDTH [--open | --wrap] [--show K] [--dump D FILE] [--sample K SEED FILE] [--never FILE] [--quiet]\n"); return 1; }
    n = atoi(argv[1]);
    int show = 2, dumpd = -1, samplek = 0, quiet = 0; const char *dumpf = NULL, *samplef = NULL, *neverf = NULL; uint64_t seed = 0;
    for (int i = 2; i < argc; i++) {
        if (!strcmp(argv[i], "--show") && i + 1 < argc) show = atoi(argv[++i]);
        else if (!strcmp(argv[i], "--dump") && i + 2 < argc) { dumpd = atoi(argv[++i]); dumpf = argv[++i]; }
        else if (!strcmp(argv[i], "--sample") && i + 3 < argc) { samplek = atoi(argv[++i]); seed = strtoull(argv[++i], 0, 10); samplef = argv[++i]; }
        else if (!strcmp(argv[i], "--quiet")) quiet = 1;
        else if (!strcmp(argv[i], "--wrap")) wrap = 1;
        else if (!strcmp(argv[i], "--open")) open_ = 1;
        else if (!strcmp(argv[i], "--never") && i + 1 < argc) neverf = argv[++i];
        else { fprintf(stderr, "unknown option %s\n", argv[i]); return 1; }
    }
    if (wrap && open_) { fprintf(stderr, "--open and --wrap cannot be combined\n"); return 1; }
    if (n < (wrap ? 3 : 2) || n > 16) { fprintf(stderr, "WIDTH must be %d..16\n", wrap ? 3 : 2); return 1; }
    N = 1ULL << n; S = N * N;
    st = malloc(S);
    if (!st) { fprintf(stderr, "cannot allocate %llu bytes\n", (unsigned long long)S); return 1; }
    double t0 = now();
    PARALLEL("omp parallel for schedule(static)")
    for (uint64_t s = 0; s < S; s++) st[s] = VIA | UNK;

    /* viability: delete states with no viable next row until stable */
    for (int pass = 1;; pass++) {
        uint64_t removed = 0, left = 0;
        PARALLEL("omp parallel for schedule(dynamic, 65536) reduction(+:removed, left)")
        for (uint64_t s = 0; s < S; s++) {
            if (!(st[s] & VIA)) continue;
            struct ctx c = { s % N, 0 };
            if (!gen(s / N, s % N, 0, 0, any_viable, &c)) { st[s] &= ~VIA; removed++; } else left++;
        }
        if (!quiet) fprintf(stderr, "  viability pass %d: removed %llu, %llu remain (%.0fs)\n", pass, (unsigned long long)removed, (unsigned long long)left, now() - t0);
        if (!removed) break;
    }
    /* distances to the empty pair */
    if (st[0] & VIA) st[0] = VIA | 0;
    int maxd = 0;
    for (int L = 1; L < UNK; L++) {
        uint64_t got = 0;
        PARALLEL("omp parallel for schedule(dynamic, 65536) reduction(+:got)")
        for (uint64_t s = 0; s < S; s++) {
            if ((st[s] & VIA) && (st[s] & DMASK) == UNK) {
                struct ctx c = { s % N, L - 1 };
                if (gen(s / N, s % N, 0, 0, any_at_level, &c)) { st[s] = VIA | L; got++; }
            }
        }
        if (!quiet) fprintf(stderr, "  distance %d: %llu states (%.0fs)\n", L, (unsigned long long)got, now() - t0);
        if (!got) break;
        maxd = L;
    }
    uint64_t hist[128] = {0}, nv = 0, never = 0;
    for (uint64_t s = 0; s < S; s++) if (st[s] & VIA) { nv++; if ((st[s] & DMASK) == UNK) never++; else hist[st[s] & DMASK]++; }
    printf("%s %d: %llu states, %llu viable; never reach the empty pair: %llu; most rows to the empty pair: %d (%.0fs)\n",
           wrap ? "cylinder" : open_ ? "open width" : "width", n, (unsigned long long)S, (unsigned long long)nv, (unsigned long long)never, maxd, now() - t0);
    printf("  census-style depth (nonempty rows before an empty row) = rows to the empty pair - 2; deepest: %d\n", maxd >= 2 ? maxd - 2 : 0);
    printf("  rows: states");
    for (int d = 0; d <= maxd; d++) printf("  %d: %llu", d, (unsigned long long)hist[d]);
    printf("\n");
    int shown = 0;
    for (uint64_t s = 0; s < S && shown < show; s++) if ((st[s] & VIA) && (st[s] & DMASK) == maxd) {
        printf("  a deepest state (%d rows), canonical closing:\n", maxd); closing(s, stdout, "\n", "    "); printf("\n"); shown++; }
    shown = 0;
    for (uint64_t s = 0; s < S && shown < 3; s++) if ((st[s] & VIA) && (st[s] & DMASK) == UNK) {
        char a[80], b[80]; row_str(s / N, a); row_str(s % N, b); printf("  never empties: %s / %s\n", a, b); shown++; }
    if (dumpf) {
        FILE *f = fopen(dumpf, "w");
        for (uint64_t s = 0; s < S; s++) if ((st[s] & VIA) && (st[s] & DMASK) != UNK && (st[s] & DMASK) >= dumpd) {
            fprintf(f, "%d ", st[s] & DMASK); closing(s, f, " ", ""); fprintf(f, "\n"); }
        fclose(f);
    }
    if (samplef) {
        FILE *f = fopen(samplef, "w"); rng_state = seed * 2654435761ULL + 88172645463325252ULL;
        fprintf(f, "# %s %d seed %llu: lines 'viable D A B' (D = rows to the empty pair) and 'dead A B'\n", wrap ? "cylinder" : open_ ? "open width" : "width", n, (unsigned long long)seed);
        int gv = 0, gd = 0; char a[80], b[80];
        for (long tries = 0; (gv < samplek || gd < samplek) && tries < 100000000L; tries++) {
            uint64_t s = rnd() % S; row_str(s / N, a); row_str(s % N, b);
            if ((st[s] & VIA) && gv < samplek) { fprintf(f, "viable %d %s %s\n", st[s] & DMASK, a, b); gv++; }
            else if (!(st[s] & VIA) && gd < samplek) { fprintf(f, "dead %s %s\n", a, b); gd++; }
        }
        fclose(f);
    }
    if (neverf) {
        FILE *f = fopen(neverf, "w"); char a[80], b[80];
        for (uint64_t s = 0; s < S; s++) if ((st[s] & VIA) && (st[s] & DMASK) == UNK) {
            row_str(s / N, a); row_str(s % N, b); fprintf(f, "%s %s\n", a, b); }
        fclose(f);
    }
    return 0;
}
