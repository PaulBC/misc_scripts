// Makes src/marks.h.   g++ -O2 -std=c++17 -o marks pc/marks.cpp && ./marks > src/marks.h
#include <stdio.h>
#include <string>
#include "../src/clock.h"

static std::string rle(const Cells& c) {
  std::string s;
  auto put = [&](int n, char what) { if (n > 1) s += std::to_string(n); if (n) s += what; };
  int x = 0, y = 0;
  for (int k = 0, run; k < c.n; k += run) {
    if (c.at[k] / W > y) { put(c.at[k] / W - y, '$'); y = c.at[k] / W; x = 0; }
    for (run = 1; k + run < c.n && c.at[k + run] == c.at[k] + run && c.at[k + run] / W == y; run++) {}
    put(c.at[k] % W - x, 'b');
    put(run, 'o');
    x = c.at[k] % W + run;
  }
  return s + "!";
}

int main() {
  static LifeClock clock;
  static Cells last;
  printf("// Made by pc/marks.cpp. Where the clock is at every %d generations, so that it can start from the\n"
         "// latest one. Each is the cells that are different from the one before, in RLE. There are few,\n"
         "// because much of the clock goes round in step with ten minutes.\n"
         "#pragma once\n\nstatic const char* const CLOCK_MARKS[%d] = {\n", MARK, DAY / MARK);
  for (int k = 0; k < DAY / MARK; k++) {
    Cells change;
    difference(clock.cells(), last, change);
    printf("  \"%s\",\n", rle(change).c_str());
    last = clock.cells();
    for (int i = 0; i < MARK; i++) clock.tick();
  }
  printf("};\n");
}
