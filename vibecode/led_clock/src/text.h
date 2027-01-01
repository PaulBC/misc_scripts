// Draw the board as text, for a terminal on a PC or for the emulator's console.
// Each character is two cells, one above the other.
#pragma once
#include "cells.h"

// out is called with pieces of text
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
