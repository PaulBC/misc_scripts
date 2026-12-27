// ./chain 4:FINISH4 6:SIX 7:SEVEN     Reads seeds (one per line, digits 0-3 or two words of o and .) and asks each automaton in turn.
// Prints the rows of the first one that says yes, which is a guarantee, or "not settled", which is not a proof that the seed is hard.
#include "../finish_dfa/dfa.hpp"
#include <iostream>
#include <sstream>
int main(int argc, char **argv) {
  if (argc < 2) { puts("usage: ./chain ROWS:FILE ... < seeds"); return 1; }
  vector<pair<int, Finish>> f; for (int i = 1; i < argc; i++) { string a = argv[i]; size_t c = a.find(':'); if (c == string::npos) { puts("give each automaton as ROWS:FILE"); return 1; } f.push_back({atoi(a.c_str()), Finish(a.substr(c + 1))}); }
  string line; while (getline(cin, line)) { istringstream in(line); string a, b, w; if (!(in >> a)) continue;
    if (in >> b && a.size() == b.size() && (a + b).find_first_not_of("o.") == string::npos) for (size_t i = 0; i < a.size(); i++) w += char('0' + (a[i] == 'o') + 2 * (b[i] == 'o')); else w = a;
    if (w.find_first_not_of("0123") != string::npos) { printf("%s ?\n", line.c_str()); continue; }
    int k = 0; for (auto &x : f) { int s = x.second.start; for (char c : w) s = x.second.next[s][c - '0']; if (x.second.ok(s)) { k = x.first; break; } }
    if (k) printf("%s %d rows are enough\n", w.c_str(), k); else printf("%s not settled\n", w.c_str()); }
}
