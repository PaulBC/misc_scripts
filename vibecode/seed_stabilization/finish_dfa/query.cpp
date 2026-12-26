// ./query DFA       Reads seeds (one per line, digits 0-3 or two words of o and .) and prints yes or no: can it be stabilized in that many rows?
#include "dfa.hpp"
#include <iostream>
#include <sstream>
int main(int argc, char **argv) {
  if (argc < 2) { puts("usage: ./query DFA < seeds"); return 1; }
  Finish f(argv[1]); string line;
  while (getline(cin, line)) { istringstream in(line); string a, b, w; if (!(in >> a)) continue;
    if (in >> b && a.size() == b.size() && a.find_first_not_of("o.") == string::npos) for (size_t i = 0; i < a.size(); i++) w += char('0' + (a[i] == 'o') + 2 * (b[i] == 'o')); else w = a;
    if (w.find_first_not_of("0123") != string::npos) { printf("%s ?\n", line.c_str()); continue; }
    int s = f.start; for (char c : w) s = f.next[s][c - '0']; printf("%s %s\n", w.c_str(), f.ok(s) ? "yes" : "no"); }
}
