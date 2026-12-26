// ./share FINISH3 FINISH4 ONE_ROW SIX_ROWS     What share of seeds with no immediate contradiction can be stabilized in 3 or 4 rows, by width.
#include "dfa.hpp"
#include <ctime>
int main(int argc, char **argv) {
  if (argc < 5) { puts("usage: ./share finish3.bin finish4.bin contra1.txt contra6.txt"); return 1; }
  Finish f3(argv[1]), f4(argv[2]); Contradiction one(argv[3]), six(argv[4]); unsigned seed = time(0); printf("random seed %u\ncolumns  seeds        3 rows    4 rows    contradicted in 6  needs over 4\n", seed);
  for (int L : {4, 6, 8, 10, 12, 15, 20, 25, 30, 40, 60, 100}) { Sampler S(one, L); const long N = 2000000; long a = 0, b = 0, c = 0; mt19937 g(seed + L);
    for (long i = 0; i < N; i++) { int q = 0, s = f3.start, t = f4.start; string w(12, 0); for (int k = L; k > 0; k--) { int x = S.draw(k, q, g()); w += char(x); s = f3.next[s][x]; t = f4.next[t][x]; } w += string(12, 0); a += f3.ok(s); if (f4.ok(t)) b++; else c += six.contradicted(w); }
    printf("%5d    %-10.4g  %7.3f%%  %7.3f%%  %7.3f%%           %7.3f%%\n", L, S.count, 100. * a / N, 100. * b / N, 100. * c / N, 100. * (N - b - c) / N); fflush(stdout); }
}
