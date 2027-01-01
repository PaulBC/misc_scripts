// What the panel can run. Each one is a Show, and makeShow finds it by name.
//
// To add one, usually all it takes is a line in makeShow: a rule, which is a table
// (see cells.h), a way to start, and how many generations a second.
#pragma once
#include <string.h>
#include <time.h>
#include "cells.h"
#include "clock.h"
#include "pattern.h"

class Show {
 public:
  virtual ~Show() {}
  // Called again and again. ms is any steady count of milliseconds. now is the time of
  // day, or 0 if it isn't known yet. rest is called during long runs, to let other work
  // happen. Returns true if there is a new picture.
  virtual bool update(uint32_t ms, time_t now, void (*rest)()) = 0;
  virtual const Cells& cells() const = 0;
};

// ---- The Life clock, one generation a second, kept in step with the time ----
class ClockShow : public Show {
 public:
  bool update(uint32_t, time_t now, void (*rest)()) override {
    if (!now || now == last) return false;
    tm t;
    localtime_r(&now, &t);
    const int n = clock.behind(t.tm_hour * 3600 + t.tm_min * 60 + t.tm_sec, !showing);
    for (int i = 1; i <= n; i++) {
      clock.tick();
      if (i % 200 == 0) rest();
    }
    // A long run takes a while, so look at the time again before showing anything
    if (n > 10) return false;
    last = now;
    return showing = true;
  }
  const Cells& cells() const override { return clock.cells(); }

 private:
  LifeClock clock;
  time_t last = 0;
  bool showing = false;
};

// ---- Ways to start ----
using Start = void (*)(Cells&, uint32_t (*random)());

inline void startSoup(Cells& c, uint32_t (*random)()) {
  c.n = 0;
  for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) if (random() % 100 < 30) c.add(x, y);
}
inline void startSquare(Cells& c, uint32_t (*random)()) {
  c.n = 0;
  for (int y = H / 2 - 8; y < H / 2 + 8; y++) for (int x = W / 2 - 8; x < W / 2 + 8; x++) if (random() >> 7 & 1) c.add(x, y);
}
inline void startWeave(Cells& c, uint32_t (*)()) { readRLE(WEAVE_RLE, c); }

// ---- Any rule, from any start, at a steady speed ----
class AutomatonShow : public Show {
 public:
  // again: once it only repeats itself, or after `longest` generations, start over
  AutomatonShow(Start start, uint32_t (*random)(), float perSecond, bool again)
      : start(start), random(random), wait(1000 / perSecond), again(again) { begin(); }

  bool update(uint32_t ms, time_t, void (*)()) override {
    if (!running) { running = true; due = ms; return true; }
    if (int32_t(ms - due) < wait) return false;
    due = int32_t(ms - due) > 1000 ? ms : due + uint32_t(wait);      // don't rush to make up a long pause
    if (settled && ++held * wait > 5000) { begin(); return true; }
    advance(*now, *next, generation++);
    std::swap(now, next);
    if (again && !settled) {
      // Compare with one earlier board, and replace that one less and less often
      settled = *now == marked || generation > longest;
      if ((generation & (generation - 1)) == 0) marked = *now;
    }
    return true;
  }
  const Cells& cells() const override { return *now; }

 protected:
  virtual void advance(const Cells& a, Cells& b, uint32_t generation) = 0;

 private:
  void begin() { start(*now, random); marked.n = -1; generation = held = 0; settled = false; }
  static constexpr uint32_t longest = 50000;
  Start start;
  uint32_t (*random)();
  float wait;
  bool again, settled = false, running = false;
  uint32_t due = 0, generation = 0, held = 0;
  Cells one, two, marked;
  Cells *now = &one, *next = &two;
};

class NeighborShow : public AutomatonShow {
 public:
  NeighborShow(const Rule& rule, Start start, uint32_t (*random)(), float perSecond, bool again)
      : AutomatonShow(start, random, perSecond, again), rule(rule) {}
  void advance(const Cells& a, Cells& b, uint32_t) override { step(a, b, rule); }
 private:
  Rule rule;
};

class BlockShow : public AutomatonShow {
 public:
  BlockShow(const BlockRule& rule, Start start, uint32_t (*random)(), float perSecond, bool again)
      : AutomatonShow(start, random, perSecond, again), rule(rule) {}
  void advance(const Cells& a, Cells& b, uint32_t generation) override { step(a, b, rule, generation); }
 private:
  BlockRule rule;
};

// ---- The list ----
#define SHOW_NAMES "clock, weave, square, or a rule such as B3/S23"

// perSecond is 0 for each one's own speed. Returns nullptr if there is no such show.
inline Show* makeShow(const char* name, uint32_t (*random)(), float perSecond = 0) {
  auto speed = [&](float own) { return perSecond > 0 ? perSecond : own; };
  if (!strcmp(name, "clock")) return new ClockShow;
  if (!strcmp(name, "weave")) return new BlockShow(critters(), startWeave, random, speed(16), false);
  if (!strcmp(name, "square")) return new BlockShow(critters(), startSquare, random, speed(16), false);
  if (*name == 'B' || *name == 'b') return new NeighborShow(lifeLike(name), startSoup, random, speed(10), true);
  return nullptr;
}
