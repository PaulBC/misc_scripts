// The Life clock: which generation shows which time, and how to get there.
#pragma once
#include "cells.h"
#include "hours.h"
#include "pattern.h"

constexpr int DAY = 86400;                        // the pattern's period, in generations and in seconds

class LifeClock {
 public:
  LifeClock() : rule(lifeLike("B3/S23")) { restart(); }
  void restart() { readRLE(CLOCK_RLE, *now); generation = 0; }

  static int generationAt(int secondOfDay) { return (secondOfDay + DAY - CLOCK_START) % DAY; }

  // How many generations to run to show this time. If the clock is ahead by up to
  // two minutes, as when a slow correction arrives, it is 0: wait for the time to
  // catch up. Otherwise go the long way round, since Life can't run backward.
  // The first time, before anything is showing, there is nothing to wait for.
  int behind(int secondOfDay, bool first = false) const {
    const int d = (generationAt(secondOfDay) + DAY - generation) % DAY;
    return d > DAY - 120 && !first ? 0 : d;
  }
  // Before a long run: start from the last hour mark before this time, if that's nearer
  void skip(int secondOfDay) {
    const int there = generationAt(secondOfDay);
    if (behind(secondOfDay, true) <= there % 3600) return;
    readRLE(CLOCK_HOURS[there / 3600], *now);
    generation = there / 3600 * 3600;
  }
  void tick() {
    step(*now, *next, rule);
    std::swap(now, next);
    generation = (generation + 1) % DAY;
  }
  const Cells& cells() const { return *now; }
  int generation = 0;

 private:
  Rule rule;
  Cells one, two;
  Cells *now = &one, *next = &two;
};
