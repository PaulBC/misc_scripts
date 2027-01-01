// Rules and patterns read from text, in the forms that Golly uses, with up to four colors.
//
//   B3/S23   B36/S23   B3/S2-i34q       two states, with Hensel's letters if you like
//   MAP...                              two states, any table of 512 at all
//   B2/S/C3  345/2/4                    Generations, to 5 states
//   M15,14,13,3,11,5,6,1,7,9,10,2,12,4,8,0     2 by 2 blocks, which is Critters
//   a whole .rule file, with its @TABLE or @TREE section, to 5 states
//
// A cell is dark (state 0) or one of four colors (1 to 4). With a two-state rule the colors
// change nothing about what lives: a new cell takes the color most of its parents have, and if
// that's a tie, the one color they lack. That makes B3/S23 into QuadLife.
#pragma once
#include <ctype.h>
#include <memory>
#include <string>
#include <vector>
#include "cells.h"

constexpr int STATES = 5;

struct Board {
  Cells cells;
  uint8_t color[W * H];                           // for each cell in the list, 1 to 4
  void clear() { cells.n = 0; }
  void add(int x, int y, int c) { color[cells.n] = c; cells.add(x, y); }
  bool operator==(const Board& b) const { return cells == b.cells && !memcmp(color, b.color, cells.n); }
};

// ---- Rules with more than two states ----

// The square is given as the cell and then its neighbors: N NE E SE S SW W NW
struct StatesRule {
  virtual ~StatesRule() {}
  virtual int next(const uint8_t* n) = 0;
};

inline int tableIndex(const uint8_t* n, bool (*live)(int)) {
  static const uint8_t bit[9] = {4, 5, 2, 1, 0, 3, 6, 7, 8};      // see Rule in cells.h
  int i = 0;
  for (int k = 0; k < 9; k++) i |= live(n[k]) << bit[k];
  return i;
}

struct InheritRule : StatesRule {
  Rule rule;
  int next(const uint8_t* n) override {
    if (!rule.live[tableIndex(n, [](int s) { return s > 0; })]) return 0;
    if (n[0]) return n[0];
    int count[STATES] = {}, most = 0, winner = 0, tied = 0, kinds = 0, lacking = 0;
    for (int k = 1; k < 9; k++) count[n[k]]++;
    for (int c = 1; c < STATES; c++) {
      if (count[c]) kinds++; else lacking = c;
      if (count[c] > most) { most = count[c]; winner = c; tied = 1; }
      else if (count[c] == most) tied++;
    }
    return tied > 1 && kinds == STATES - 2 ? lacking : winner;
  }
};

struct GenerationsRule : StatesRule {
  Rule rule;
  int states;
  int next(const uint8_t* n) override {
    if (n[0] > 1) return (n[0] + 1) % states;
    if (rule.live[tableIndex(n, [](int s) { return s == 1; })]) return 1;
    return n[0] && states > 2 ? 2 : 0;
  }
};

struct TreeRule : StatesRule {
  int states = 0, neighbors = 0;
  std::vector<uint16_t> child;                    // `states` of them for each node. The last node is the root.
  int next(const uint8_t* n) override {
    static const uint8_t eight[] = {8, 2, 6, 4, 1, 7, 3, 5, 0}, four[] = {1, 7, 3, 5, 0};
    int at = child.size() / states - 1;
    for (int k = 0; k <= neighbors; k++) at = child[at * states + n[neighbors == 8 ? eight[k] : four[k]]];
    return at;
  }
};

struct TableRule : StatesRule {
  struct Line { uint8_t may[10]; int8_t same[10]; };   // the states allowed, and which must be equal
  int neighbors = 8;
  bool anyOrder = false;
  std::vector<Line> lines;
  std::vector<std::vector<uint8_t>> turns;        // the ways the symmetry can rearrange the neighbors
  std::vector<uint32_t> memory = std::vector<uint32_t>(4096, 0);   // recent answers

  int next(const uint8_t* n) override {
    uint8_t in[9] = {n[0]};
    for (int k = 1; k <= neighbors; k++) in[k] = n[neighbors == 8 ? k : 2 * k - 1];
    if (anyOrder) std::sort(in + 1, in + 1 + neighbors);
    uint32_t key = 1;
    for (int k = 0; k <= neighbors; k++) key = key * STATES + in[k];
    uint32_t& slot = memory[(key * 2654435761u) >> 20];
    if (slot >> 3 != key) slot = key << 3 | find(in);
    return slot & 7;
  }

 private:
  int find(const uint8_t* in) const {
    for (const Line& l : lines) {
      if (!(l.may[0] >> in[0] & 1)) continue;
      int8_t bound[10];
      if (anyOrder) {
        memset(bound, -1, sizeof bound);
        if (l.same[0] >= 0) bound[l.same[0]] = in[0];
        if (arrange(l, in, bound, 1, 0)) return output(l, bound);
        continue;
      }
      for (const auto& turn : turns) {
        memset(bound, -1, sizeof bound);
        int k = 0;
        for (; k <= neighbors; k++) if (!fits(l, k, in[turn[k]], bound)) break;
        if (k > neighbors) return output(l, bound);
      }
    }
    return in[0];                                 // a square that isn't listed stays as it is
  }
  static bool fits(const Line& l, int k, int state, int8_t* bound) {
    if (!(l.may[k] >> state & 1)) return false;
    if (l.same[k] < 0) return true;
    int8_t& b = bound[l.same[k]];
    if (b < 0) b = state;
    return b == state;
  }
  // Is there some order of the neighbors that fits? They are sorted, so equal ones are only tried once.
  bool arrange(const Line& l, const uint8_t* in, int8_t* bound, int k, int used) const {
    if (k > neighbors) return true;
    int last = -1;
    for (int i = 1; i <= neighbors; i++) {
      if (used >> i & 1 || in[i] == last) continue;
      last = in[i];
      int8_t trial[10];
      memcpy(trial, bound, sizeof trial);
      if (fits(l, k, in[i], trial) && arrange(l, in, trial, k + 1, used | 1 << i)) { memcpy(bound, trial, sizeof trial); return true; }
    }
    return false;
  }
  int output(const Line& l, const int8_t* bound) const {
    if (l.same[9] >= 0) return bound[l.same[9]];
    return __builtin_ctz(l.may[9]);
  }
};

// ---- Any rule ----

struct AnyRule {
  enum Kind { TWO, BLOCKS, MANY } kind = TWO;
  Rule two;
  BlockRule blocks;
  std::unique_ptr<StatesRule> many;
  int states = 2;

  void step(const Board& a, Board& b, uint32_t generation) {
    bool plain = true;
    for (int k = 0; k < a.cells.n; k++) plain &= a.color[k] == 1;
    if (kind == BLOCKS || (kind == TWO && plain)) {
      if (kind == TWO) ::step(a.cells, b.cells, two);
      else ::step(a.cells, b.cells, blocks, generation);
      memset(b.color, 1, b.cells.n);
      return;
    }
    static uint8_t g[H + 2][W + 2];               // with a copy of each edge past the opposite one
    memset(g, 0, sizeof g);
    for (int k = 0; k < a.cells.n; k++) g[a.cells.at[k] / W + 1][a.cells.at[k] % W + 1] = a.color[k];
    memcpy(g[0], g[H], W + 2);
    memcpy(g[H + 1], g[1], W + 2);
    for (auto& row : g) { row[0] = row[W]; row[W + 1] = row[1]; }
    InheritRule inherit;
    if (kind == TWO) inherit.rule = two;
    StatesRule& rule = kind == TWO ? inherit : *many;
    b.clear();
    for (int y = 1; y <= H; y++) {
      const uint8_t *u = g[y - 1], *m = g[y], *d = g[y + 1];
      for (int x = 1; x <= W; x++) {
        const uint8_t n[9] = {m[x], u[x], u[x + 1], m[x + 1], d[x + 1], d[x], d[x - 1], m[x - 1], u[x - 1]};
        if (!(n[0] | n[1] | n[2] | n[3] | n[4] | n[5] | n[6] | n[7] | n[8])) continue;
        if (const int c = rule.next(n)) b.add(x - 1, y - 1, c);
      }
    }
  }
};

namespace reading {

struct Lines {                                    // one at a time, without comments or outside spaces
  const char* at;
  bool next(std::string& line) {
    while (*at) {
      const char* end = at + strcspn(at, "\r\n");
      line.assign(at, strcspn(at, "#\r\n"));
      at = *end ? end + 1 : end;
      while (!line.empty() && isspace((unsigned char)line.back())) line.pop_back();
      line.erase(0, line.find_first_not_of(" \t"));
      if (!line.empty()) return true;
    }
    return false;
  }
};

inline std::string squeeze(const std::string& s) {
  std::string r;
  for (char c : s) if (!isspace((unsigned char)c)) r += c;
  return r;
}

// Counts such as 23 or 2-i34q, until something else comes along
inline bool counts(const char*& p, bool survive, Rule& r) {
  static const char letters[] = "ceaiknjqrytwz";
  static const uint16_t shape[4][13] = {{1, 2}, {5, 10, 3, 40, 33, 68}, {69, 42, 11, 7, 98, 13, 14, 70, 41, 97},
                                        {325, 170, 15, 45, 99, 71, 106, 102, 43, 101, 105, 78, 108}};
  static const uint8_t many[4] = {2, 6, 10, 13};
  while (*p >= '0' && *p <= '8') {
    const int count = *p++ - '0';
    const bool except = *p == '-';
    if (except) p++;
    int named = 0;
    while (*p && strchr(letters, *p)) named |= 1 << (strchr(letters, *p++) - letters);
    if (except && !named) return false;
    bool in[512] = {};
    if (named) {
      if (count == 0 || count == 8) return false;
      const int row = count > 4 ? 7 - count : count - 1;
      if (named >> many[row]) return false;
      for (int k = 0; k < many[row]; k++) {
        if (!(named >> k & 1)) continue;
        int i = shape[row][k] ^ (count > 4 ? 0x1ef : 0);
        for (int flip = 0; flip < 2; flip++) {
          for (int turn = 0; turn < 4; turn++) {
            in[i] = true;
            i = (i & 4) << 6 | (i & 32) << 2 | (i & 256) >> 2 | (i & 2) << 4 | (i & 128) >> 4 | (i & 1) << 2 | (i & 8) >> 2 | (i & 64) >> 6;
          }
          i = (i & 7) << 6 | i >> 6 | (i & 56);
        }
      }
    }
    for (int i = 0; i < 512; i++)
      if (!(i & 16) && __builtin_popcount(i) == count && (!named || in[i] != except)) r.live[survive ? i | 16 : i] = true;
  }
  return true;
}

inline std::string birthAndSurvival(const std::string& text, AnyRule& out) {
  const char* p = text.c_str();
  const std::string bad = "I can't read \"" + text.substr(0, 40) + "\" as a rule.";
  Rule r{};
  int states = 2;
  const bool named = strpbrk(p, "BbSs");
  if (named) {
    bool any = false;
    while (*p == 'B' || *p == 'b' || *p == 'S' || *p == 's') {
      const bool survive = *p == 'S' || *p == 's';
      if (!counts(++p, survive, r)) return bad;
      if (*p == '/') p++;
      any = true;
    }
    if (!any) return bad;
    if (*p == 'C' || *p == 'c') p++;
  } else {                                        // the old way round: survival / birth / states
    if (!strchr(p, '/')) return bad;
    if (!counts(p, true, r) || *p++ != '/' || !counts(p, false, r)) return bad;
    if (*p == '/') p++;
  }
  if (*p) {
    if (!strchr("/Cc", p[-1])) return bad;        // such as the 9 in S29
    char* end;
    states = strtol(p, &end, 10);
    if (end == p || *end) return bad;
    if (states < 2) return bad;
  }
  if (states > STATES) return "That rule has " + std::to_string(states) + " states. The most is 5: dark and four colors.";
  if (r.live[0]) return "With B0 the empty background would flash on and off, so I can't run that one.";
  if (states == 2) { out.kind = AnyRule::TWO; out.two = r; return ""; }
  auto* g = new GenerationsRule;
  out.many.reset(g);
  g->rule = r;
  g->states = out.states = states;
  out.kind = AnyRule::MANY;
  return "";
}

inline std::string map512(const char* p, AnyRule& out) {
  static const char digits[] = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
  size_t n = strlen(p);
  while (n && p[n - 1] == '=') n--;
  if (n != 86) return "A MAP rule for the eight neighbors needs 86 characters after MAP, and this has " + std::to_string(n) + ".";
  for (int i = 0; i < 512; i++) {
    const char* d = strchr(digits, p[i / 6]);
    if (!d) return "That MAP rule has a character in it that doesn't belong.";
    // theirs goes along the rows, and ours down the columns
    int j = 0;
    for (int k = 0; k < 9; k++) if (i >> (8 - k) & 1) j |= 1 << (8 - (k % 3 * 3 + k / 3));
    out.two.live[j] = (d - digits) >> (5 - i % 6) & 1;
  }
  if (out.two.live[0]) return "In that rule the empty background lights up, so I can't run it.";
  out.kind = AnyRule::TWO;
  return "";
}

inline std::string blocks(const char* p, AnyRule& out) {
  int to[16], n = 0;
  for (; n < 16; n++) {
    char* end;
    to[n] = strtol(p, &end, 10);
    if (end == p || to[n] < 0 || to[n] > 15 || *end != (n < 15 ? ',' : 0)) break;
    p = end + 1;
  }
  if (n < 16) return "A block rule is M and then 16 numbers from 0 to 15, with commas.";
  out.kind = AnyRule::BLOCKS;
  if (to[0] == 0) {
    for (int i = 0; i < 16; i++) out.blocks.to[0][i] = out.blocks.to[1][i] = to[i];
  } else if (to[0] == 15 && to[15] == 0) {        // the background flashes, so turn every other one inside out
    for (int i = 0; i < 16; i++) { out.blocks.to[0][i] = 15 - to[i]; out.blocks.to[1][i] = to[15 - i]; }
  } else return "In that block rule the empty background doesn't stay empty, so I can't run it.";
  return "";
}

inline bool header(const std::string& line, const char* name, int& value) {
  const size_t n = strlen(name);
  if (line.compare(0, n, name)) return false;
  value = atoi(line.c_str() + n + 1);
  return true;
}
inline std::string tooMany(int states) { return "That rule has " + std::to_string(states) + " states. The most is 5: dark and four colors."; }

inline std::string tree(const char* text, AnyRule& out) {
  auto* t = new TreeRule;
  out.many.reset(t);
  Lines lines{text};
  std::string line;
  int nodes = 0, promised = -1;
  std::vector<uint8_t> level;
  while (lines.next(line) && line[0] != '@') {
    if (header(line, "num_states", t->states)) { if (t->states > STATES) return tooMany(t->states); continue; }
    if (header(line, "num_neighbors", t->neighbors) || header(line, "num_nodes", promised)) continue;
    if (t->states < 2 || (t->neighbors != 4 && t->neighbors != 8)) return "The @TREE has to begin with num_states and num_neighbors, which is 4 or 8.";
    const char* p = line.c_str();
    char* end;
    const int height = strtol(p, &end, 10);
    for (int i = 0; i < t->states; i++) {
      p = end;
      const long c = strtol(p, &end, 10);
      if (end == p || c < 0 || (height == 1 ? c >= t->states : c >= nodes || level[c] != height - 1))
        return "Line " + std::to_string(nodes + 1) + " of the @TREE doesn't make sense: " + line.substr(0, 40);
      t->child.push_back(c);
    }
    level.push_back(height);
    if (++nodes * t->states > 12000) return "That rule's @TREE is too big for this little computer. Its @TABLE might fit.";
  }
  if (!nodes || nodes != promised || level.back() != t->neighbors + 1) return "That rule's @TREE isn't complete.";
  out.states = t->states;
  return "";
}

inline std::string table(const char* text, AnyRule& out) {
  auto* t = new TableRule;
  out.many.reset(t);
  Lines lines{text};
  std::string line, symmetry = "rotate4";
  int states = 0;
  std::vector<std::pair<std::string, int>> sets;  // the variables
  auto lookUp = [&](const std::string& s) {       // the states that a word stands for, one bit each
    if (!s.empty() && s.find_first_not_of("0123456789") == std::string::npos) { const int v = atoi(s.c_str()); return v < states ? 1 << v : 0; }
    for (auto& v : sets) if (v.first == s) return v.second;
    return 0;
  };
  auto split = [](const std::string& s) {
    std::vector<std::string> words(1);
    for (char c : s) { if (c == ',') words.emplace_back(); else words.back() += c; }
    return words;
  };
  while (lines.next(line) && line[0] != '@') {
    const bool variable = !line.compare(0, 4, "var ");
    line = squeeze(line);
    const std::string bad = "I can't read this line of the @TABLE: " + line.substr(0, 60);
    if (!line.compare(0, 9, "n_states:")) { states = atoi(line.c_str() + 9); if (states > STATES) return tooMany(states); continue; }
    if (!line.compare(0, 13, "neighborhood:")) {
      if (line == "neighborhood:Moore") t->neighbors = 8;
      else if (line == "neighborhood:vonNeumann") t->neighbors = 4;
      else return "I can only do the Moore and vonNeumann neighborhoods.";
      continue;
    }
    if (!line.compare(0, 11, "symmetries:")) { symmetry = line.substr(11); continue; }
    if (states < 2) return "The @TABLE has to begin with n_states.";
    if (variable) {
      const size_t open = line.find("={");
      if (open == std::string::npos || line.back() != '}') return bad;
      int mask = 0;
      for (const auto& w : split(line.substr(open + 2, line.size() - open - 3))) { const int m = lookUp(w); if (!m) return bad; mask |= m; }
      sets.insert(sets.begin(), {line.substr(3, open - 3), mask});
      continue;
    }
    std::vector<std::string> words;
    if (line.find(',') == std::string::npos) for (char c : line) words.emplace_back(1, c);
    else words = split(line);
    if ((int)words.size() != t->neighbors + 2) return bad;
    TableRule::Line l;
    memset(&l, -1, sizeof l);
    for (int k = 0; k < (int)words.size(); k++) {
      const int slot = k <= t->neighbors ? k : 9;
      if (!(l.may[slot] = lookUp(words[k]))) return bad;
      if (isdigit((unsigned char)words[k][0])) continue;
      for (int j = 0; j < k; j++) if (words[j] == words[k]) { l.same[slot] = l.same[j] = l.same[j] < 0 ? j : l.same[j]; break; }
      if (slot == 9 && l.same[9] < 0 && (l.may[9] & (l.may[9] - 1))) return bad;
    }
    t->lines.push_back(l);
    if (t->lines.size() > 1500) return "That rule's @TABLE is too long for this little computer.";
  }
  const int n = t->neighbors;
  int turnBy = 0;
  bool mirror = false;
  if (symmetry == "permute") t->anyOrder = true;
  else if (symmetry == "none") turnBy = n;
  else if (symmetry == "reflect_horizontal") turnBy = n, mirror = true;
  else if (symmetry == "rotate4" || symmetry == "rotate4reflect") turnBy = n / 4, mirror = symmetry.size() > 7;
  else if (n == 8 && (symmetry == "rotate8" || symmetry == "rotate8reflect")) turnBy = 1, mirror = symmetry.size() > 7;
  else return "I don't know the symmetry \"" + symmetry + "\".";
  if (turnBy) for (int flip = 0; flip <= mirror; flip++) for (int by = 0; by < n; by += turnBy) {
    std::vector<uint8_t> turn{0};
    for (int k = 0; k < n; k++) turn.push_back(1 + (flip ? 2 * n - k - by : k + by) % n);
    t->turns.push_back(turn);
  }
  if (states < 2 || t->lines.empty()) return "That rule's @TABLE isn't complete.";
  out.states = states;
  return "";
}

}  // namespace reading

// Returns what is wrong, or nothing.
inline std::string readRule(const std::string& text, AnyRule& out) {
  using namespace reading;
  const size_t aTree = text.find("@TREE"), aTable = text.find("@TABLE");
  if (aTree != std::string::npos || aTable != std::string::npos) {
    const bool useTree = aTree < aTable;
    const size_t at = useTree ? aTree + 5 : aTable + 6;
    const std::string wrong = useTree ? tree(text.c_str() + at, out) : table(text.c_str() + at, out);
    if (!wrong.empty()) return wrong;
    out.kind = AnyRule::MANY;
    const uint8_t nothing[9] = {};
    if (out.many->next(nothing)) return "In that rule the empty background lights up, so I can't run it.";
    return "";
  }
  std::string s = squeeze(text);
  const size_t colon = s.find(':');
  if (colon != std::string::npos) {
    if (s.substr(colon) != ":T64,64" && s.substr(colon) != ":T64") return "The panel is a torus 64 by 64, so the only ending I can use is :T64,64.";
    s.resize(colon);
  }
  if (s.empty()) return "There is no rule.";
  if (s == "Life") s = "B3/S23";
  if (!s.compare(0, 3, "MAP")) return map512(s.c_str() + 3, out);
  if (s[0] == 'M') return blocks(s.c_str() + 1, out);
  return birthAndSurvival(s, out);
}

// ---- Patterns ----

// The rule named in an RLE's header, or nothing
inline std::string ruleInside(const std::string& pattern) {
  reading::Lines lines{pattern.c_str()};
  std::string line;
  while (lines.next(line)) {
    if (line[0] != 'x') return "";
    const size_t at = line.find("rule");
    if (at == std::string::npos) return "";
    const size_t equals = line.find('=', at);
    return equals == std::string::npos ? "" : reading::squeeze(line.substr(equals + 1));
  }
  return "";
}

// RLE, put in the middle. Returns what is wrong, or nothing.
inline std::string readPattern(const std::string& text, const AnyRule& rule, Board& out) {
  const int most = rule.kind == AnyRule::MANY ? rule.states - 1 : rule.kind == AnyRule::TWO ? STATES - 1 : 1;
  int wide = 0, high = 0;
  std::string body, line;
  reading::Lines lines{text.c_str()};
  bool first = true;
  while (lines.next(line)) {
    if (first && line[0] == 'x') {
      const size_t w = line.find('='), h = w == std::string::npos ? w : line.find('=', w + 1);
      if (h != std::string::npos) { wide = atoi(line.c_str() + w + 1); high = atoi(line.c_str() + h + 1); }
    } else body += line;
    first = false;
  }
  for (int pass = 0; pass < 2; pass++) {          // measure it, and then place it
    const int even = ~int(rule.kind == AnyRule::BLOCKS);    // keep the blocks where they were
    const int left = (W - wide) / 2 & even, top = (H - high) / 2 & even;
    int x = 0, y = 0, n = 0;
    out.clear();
    for (char c : body) {
      if (c == '!') break;
      if (isspace((unsigned char)c)) continue;
      if (isdigit((unsigned char)c)) { n = std::min(n * 10 + c - '0', 10000); continue; }
      const int m = n ? n : 1;
      n = 0;
      if (c == '$') { y += m; x = 0; continue; }
      if (c == 'b' || c == '.') { x += m; continue; }
      const int state = c == 'o' ? 1 : c >= 'A' && c <= 'X' ? c - 'A' + 1 : 0;
      if (!state) return std::string("I don't know what ") + c + " means in the pattern. It should be RLE, as Golly copies it.";
      if (state > most) return std::string("The pattern has ") + c + " in it, which is state " + std::to_string(state) + ", and this rule " + (most > 1 ? "only goes up to " + std::to_string(most) : "has just one") + ".";
      if (pass) for (int i = 0; i < m; i++) out.add(left + x + i, top + y, state);
      x += m;
      wide = std::max(wide, x);
      high = std::max(high, y + 1);
      if (wide > W || high > H) break;
    }
    if (wide > W || high > H) return "That pattern doesn't fit. The panel is 64 by 64.";
  }
  if (!out.cells.n) return "The pattern is empty.";
  return "";
}

// The other way: a whole board as RLE, which readPattern puts back exactly where it was
inline std::string writePattern(const Board& b, const std::string& ruleName) {
  std::string s = "x = " + std::to_string(W) + ", y = " + std::to_string(H) + (ruleName.empty() ? "" : ", rule = " + ruleName) + "\n";
  auto put = [&](int n, char what) { if (n > 1) s += std::to_string(n); if (n > 0) s += what; };
  int x = 0, y = 0;
  for (int k = 0, run; k < b.cells.n; k += run) {
    const int at = b.cells.at[k];
    if (at / W > y) { put(at / W - y, '$'); y = at / W; x = 0; }
    for (run = 1; k + run < b.cells.n && b.cells.at[k + run] == at + run && (at + run) / W == y && b.color[k + run] == b.color[k]; run++) {}
    put(at % W - x, '.');
    put(run, 'A' + b.color[k] - 1);
    x = at % W + run;
  }
  return s + "!";
}
