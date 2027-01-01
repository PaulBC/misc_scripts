// What the panel can run. Each one is a Show, and makeShow finds it by name.
//
// Apart from the clock, a show is a rule, a pattern to start from and a speed, and the first
// two are text (see rules.h). To add one, give it a line in the list at the end.
#pragma once
#include <string.h>
#include <time.h>
#include "cells.h"
#include "clock.h"
#include "pattern.h"
#include "rules.h"

class AutomatonShow;
class Show {
 public:
  virtual ~Show() {}
  // Called again and again. ms is any steady count of milliseconds. now is the time of
  // day, or 0 if it isn't known yet. Returns true if there is a new picture.
  virtual bool update(uint32_t ms, time_t now) = 0;
  virtual AutomatonShow* automaton() { return nullptr; }             // itself, if it can be drawn on
  virtual void speed(float) {}                    // generations a second, or 0 for its own
  virtual const Cells& cells() const = 0;
  virtual const uint8_t* colors() const { return nullptr; }          // 1 to 4 for each cell, or null if they're all 1
};

// ---- The Life clock, one generation a second, kept in step with the time ----
class ClockShow : public Show {
 public:
  bool update(uint32_t, time_t now) override {
    if (!now || now == last) return false;
    tm t;
    localtime_r(&now, &t);
    const int second = t.tm_hour * 3600 + t.tm_min * 60 + t.tm_sec;
    int n = clock.behind(second, !started);
    if (n > 10) {                                 // a long run. Do some of it, in the dark.
      clock.skip(second);
      n = clock.behind(second, true);
      for (int i = 0; i < 200 && i < n; i++) clock.tick();
      return !dark && (dark = true);
    }
    for (int i = 0; i < n; i++) clock.tick();
    last = now;
    dark = false;
    return started = true;
  }
  const Cells& cells() const override { return dark ? none : clock.cells(); }

 private:
  LifeClock clock;
  Cells none;
  time_t last = 0;
  bool started = false, dark = false;
};

// ---- Any rule, from any start, at a steady speed ----
class AutomatonShow : public Show {
 public:
  AutomatonShow(uint32_t (*random)()) : random(random) {}

  // The pattern is RLE, or "square", or "random", or "random 4" for that many colors. A random one
  // starts again once it only repeats itself. If there is no rule, it's the one in the RLE, or else
  // Life. Returns what is wrong, or nothing.
  std::string load(const std::string& ruleText, const std::string& pattern, float perSecond) {
    std::string chosen = ruleText;
    if (chosen.find_first_not_of(" \t\r\n") == std::string::npos) chosen = ruleInside(pattern);
    if (chosen.empty()) chosen = "B3/S23";
    std::string wrong = readRule(chosen, rule);
    ruleText_ = chosen;
    if (!wrong.empty()) return wrong;
    speed(perSecond);
    std::string word = reading::squeeze(pattern);
    square = word == "square";
    again = word.empty() || !word.compare(0, 6, "random");
    if (again || square) {
      const int digit = word.empty() ? 0 : word.back() - '0';
      colors_ = rule.kind == AnyRule::MANY ? rule.states - 1 : rule.kind == AnyRule::TWO && digit >= 1 && digit < STATES ? digit : 1;
      scatter();
    } else {
      wrong = readPattern(pattern, rule, *now);
    }
    return wrong;
  }

  bool update(uint32_t ms, time_t) override {
    if (!running) { running = true; due = ms; drawn = false; return true; }
    if (drawn) { drawn = false; return true; }
    if (stopped || int32_t(ms - due) < wait) return false;
    due = int32_t(ms - due) > 1000 ? ms : due + uint32_t(wait);      // don't rush to make up a long pause
    if (settled && ++held * wait > 5000) { scatter(); return true; }
    advance();
    if (again && !settled) {
      // Compare with one earlier board, and replace that one less and less often
      settled = *now == marked || generation > longest;
      if ((generation & (generation - 1)) == 0) marked = *now;
    }
    return true;
  }

  // For the web page: stop and go, one step at a time, and drawing
  AutomatonShow* automaton() override { return this; }
  void stop(bool yes) { stopped = yes; }
  bool isStopped() const { return stopped; }
  void stepOnce() { stopped = true; advance(); changed(); }
  void clear() { now->clear(); generation = 0; changed(); }
  int mostColors() const { return rule.kind == AnyRule::MANY ? rule.states - 1 : rule.kind == AnyRule::TWO ? STATES - 1 : 1; }
  void draw(int at, int color) {                  // 0 is dark
    Cells& c = now->cells;
    if (at < 0 || at >= W * H || color < 0 || color > mostColors()) return;
    const int k = std::lower_bound(c.at, c.at + c.n, at) - c.at;
    const bool there = k < c.n && c.at[k] == at;
    const int after = c.n - k - (there && !color);
    if (!color && !there) return;
    if (!color || !there) {                       // close up the gap, or make one
      const int from = color ? k : k + 1, to = color ? k + 1 : k;
      memmove(c.at + to, c.at + from, after * sizeof c.at[0]);
      memmove(now->color + to, now->color + from, after);
      c.n += color ? 1 : -1;
    }
    if (color) { c.at[k] = at; now->color[k] = color; }
    changed();
  }
  const Board& board() const { return *now; }
  const std::string& ruleText() const { return ruleText_; }
  // A block rule's blocks are in a different place in odd generations, so only an even one can be saved
  void makeEven() { if (rule.kind == AnyRule::BLOCKS && generation & 1) { advance(); changed(); } }

  void speed(float perSecond) override { wait = 1000 / (perSecond > 0 ? perSecond : rule.kind == AnyRule::BLOCKS ? 16 : 10); }
  const Cells& cells() const override { return now->cells; }
  const uint8_t* colors() const override { return now->color; }

 private:
  void advance() { rule.step(*now, *next, generation++); std::swap(now, next); }
  void changed() { drawn = true; again = settled = false; }
  void scatter() {
    const int edge = square ? W / 2 - 8 : 0, percent = square ? 50 : 30;
    now->clear();
    for (int y = edge; y < H - edge; y++) for (int x = edge; x < W - edge; x++)
      if (random() % 100 < uint32_t(percent)) now->add(x, y, 1 + random() % colors_);
    marked.cells.n = -1;
    generation = held = 0;
    settled = false;
  }
  static constexpr uint32_t longest = 50000;
  uint32_t (*random)();
  AnyRule rule;
  float wait = 100;
  int colors_ = 1;
  bool again = false, square = false, settled = false, running = false, stopped = false, drawn = false;
  std::string ruleText_;
  uint32_t due = 0, generation = 0, held = 0;
  Board one, two, marked;
  Board *now = &one, *next = &two;
};

// ---- The list ----
#define CRITTERS "M15,14,13,3,11,5,6,1,7,9,10,2,12,4,8,0"
#define SHOW_NAMES "clock, weave, square, custom, or a rule such as B3/S23"

// perSecond is 0 for each one's own speed. rule and pattern are only for "custom". If something is
// wrong, this returns nullptr and says what it is.
inline Show* makeShow(const std::string& name, const std::string& rule, const std::string& pattern,
                      uint32_t (*random)(), float perSecond, std::string& wrong) {
  wrong.clear();
  if (name == "clock") return new ClockShow;
  auto* show = new AutomatonShow(random);
  if (name == "weave") wrong = show->load(CRITTERS, WEAVE_RLE, perSecond);
  else if (name == "square") wrong = show->load(CRITTERS, "square", perSecond);
  else if (name == "custom") wrong = show->load(rule, pattern, perSecond);
  else wrong = show->load(name, "random", perSecond);
  if (wrong.empty()) return show;
  delete show;
  return nullptr;
}
