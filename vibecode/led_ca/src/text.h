// The board as text, in two forms. A color is 0xRRGGBB, and there are four, for cells 1 to 4.
#pragma once
#include <math.h>
#include <stdio.h>
#include "cells.h"

// A picture for a terminal window. Each character is two cells, one above the other.
// out is called with pieces of text.
template <class Out>
void drawText(const Cells& c, const uint8_t* colors, const uint32_t* palette, Out out) {
  static uint8_t g[H][W];
  memset(g, 0, sizeof g);
  for (int k = 0; k < c.n; k++) g[c.at[k] / W][c.at[k] % W] = colors ? colors[k] : 1;
  auto paint = [&](const char* start, int state) {
    char text[30];
    const uint32_t p = !state ? 0x281412 : palette[state - 1] == 0xff0000 ? 0xff4226 : palette[state - 1];
    snprintf(text, sizeof text, "%s%d;%d;%dm", start, int(p >> 16), int(p >> 8 & 255), int(p & 255));
    out(text);
  };
  out("\x1b[H");                                  // to the top left, without clearing
  for (int y = 0; y < H; y += 2) {
    int last = -1;
    for (int x = 0; x < W; x++) {
      const int both = g[y][x] << 4 | g[y + 1][x];
      if (both != last) { paint("\x1b[38;2;", both >> 4); paint("\x1b[48;2;", both & 15); last = both; }
      out("\xe2\x96\x80");                        // the upper half block
    }
    out("\x1b[0m\r\n");
  }
}

// One line for pc/view.py to read: LIGHT, and then for each dot a period if it's dark, or else
// its red, green and blue as two hex digits each, where 255 squared is as bright as a dot can be.
// That is the form src/pretend_panel.h writes. This one works it out from the brightness setting,
// with the curve that the panel library uses.
template <class Out>
void writeLine(const Cells& c, const uint8_t* colors, const uint32_t* palette, int brightness, Out out) {
  static char line[6 + 6 * W * H + 2];
  char lit[4][7];
  for (int i = 0; i < 4; i++) {
    int level[3];
    for (int k = 0; k < 3; k++) {
      const float l = (palette[i] >> (16 - 8 * k) & 255) / 2.55f, share = l <= 8 ? l / 902.3f : powf((l + 16) / 116, 3);
      level[k] = lroundf(255 * sqrtf(share * brightness / 255 * 56 / 64));
    }
    snprintf(lit[i], sizeof lit[i], "%02x%02x%02x", level[0], level[1], level[2]);
  }
  int n = snprintf(line, 7, "LIGHT "), at = 0;
  for (int k = 0; k < c.n; k++) {
    for (; at < c.at[k]; at++) line[n++] = '.';
    memcpy(line + n, lit[colors ? colors[k] - 1 : 0], 6);
    n += 6;
    at++;
  }
  for (; at < W * H; at++) line[n++] = '.';
  line[n++] = '\n';
  line[n] = 0;
  out(line);
}
