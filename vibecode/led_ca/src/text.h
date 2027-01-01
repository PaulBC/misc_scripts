// The board as text, in two forms.
#pragma once
#include <stdio.h>
#include "cells.h"

// A picture for a terminal window. Each character is two cells, one above the other.
// out is called with pieces of text.
template <class Out>
void drawText(const Cells& c, Out out) {
  static const char* LIT = "255;66;38", *DARK = "40;20;18";
  static bool g[H][W];
  memset(g, 0, sizeof g);
  for (int k = 0; k < c.n; k++) g[c.at[k] / W][c.at[k] % W] = true;
  out("\x1b[H");                                  // to the top left, without clearing
  for (int y = 0; y < H; y += 2) {
    int last = -1;
    for (int x = 0; x < W; x++) {
      const int both = g[y][x] << 1 | g[y + 1][x];
      if (both != last) {
        out("\x1b[38;2;"); out(both & 2 ? LIT : DARK);
        out("m\x1b[48;2;"); out(both & 1 ? LIT : DARK); out("m");
        last = both;
      }
      out("\xe2\x96\x80");                        // the upper half block
    }
    out("\x1b[0m\r\n");
  }
}

// One line for pc/view.py to read: the brightness, then a digit in base 16 for every
// four cells.
template <class Out>
void writeLine(const Cells& c, int brightness, Out out) {
  static uint8_t four[W * H / 4];
  static char line[W * H / 4 + 20];
  memset(four, 0, sizeof four);
  for (int k = 0; k < c.n; k++) four[c.at[k] / 4] |= 8 >> c.at[k] % 4;
  int n = snprintf(line, 20, "PANEL %d ", brightness);
  for (uint8_t f : four) line[n++] = "0123456789abcdef"[f];
  line[n++] = '\n';
  line[n] = 0;
  out(line);
}
