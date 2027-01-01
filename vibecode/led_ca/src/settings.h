// How it starts out. Most of this can be changed later from the panel's own web page, and then
// what you chose there is what counts.
#pragma once

// What to run: "clock", "weave", "square", or a rule such as "B3/S23". See shows.h.
#define SHOW "clock"
#define SPEED 0                                   // generations a second, or 0 for its own. The clock ignores it.

// Your Wi-Fi, which only tells it the time. The clock can't start without it. The chip only does
// 2.4 GHz. Don't commit a real password: put these two lines in src/private.h instead, which git ignores.
#if __has_include("private.h") && !defined(EMULATOR)
#include "private.h"
#endif
#ifndef WIFI_NAME
#define WIFI_NAME "myssid"                        // the emulator's own network, which it always uses
#define WIFI_PASSWORD "mypassword"
#endif

// Your time zone, in the POSIX form. This one is US Pacific. For a list, see
// https://github.com/nayarsystems/posix_tz_db/blob/master/zones.csv
#define TIME_ZONE "PST8PDT,M3.2.0,M11.1.0"

// Brightness, 0 to 255, by day and by night
#define DAY_BRIGHTNESS 60
#define NIGHT_BRIGHTNESS 12
#define NIGHT_STARTS 22                           // hours, 0 to 23
#define NIGHT_ENDS 7

// The colors of cells in states 1 to 4. The clock, and most things, only use the first.
#define COLOR1 "#ff0000"
#define COLOR2 "#00ff00"
#define COLOR3 "#ffa000"
#define COLOR4 "#0060ff"

// The web page is at http://led-ca.local, or whatever you call it here
#define PAGE_NAME "led-ca"
