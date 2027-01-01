// The Life clock on a 64 by 64 LED panel.
//
// It stays dark until it knows the time, then runs Life forward to the right
// generation, and after that makes one generation a second.
#include <Arduino.h>
#include <WiFi.h>
#include <time.h>
#include "clock.h"
#include "settings.h"

#ifdef EMULATOR                                   // no panel: draw on the console
#include "text.h"
static void panelBegin() { Serial.updateBaudRate(2000000); }      // a picture is about 20 KB
static void panelBrightness(int) {}
static void panelShow(const Cells& c) { drawText(c, [](const char* s) { Serial.print(s); }); }

#else
#include <ESP32-HUB75-MatrixPanel-I2S-DMA.h>
static MatrixPanel_I2S_DMA* panel;

static void panelBegin() {
  //                            r1  g1  b1  r2  g2  b2  a   b   c   d   e   lat oe  clk
#if defined(M1_REV6)
  HUB75_I2S_CFG::i2s_pins pins{1,  5,  6,  7,  13, 9,  16, 48, 47, 21, 38, 8,  4,  18};
#elif defined(M1_REV4)
  HUB75_I2S_CFG::i2s_pins pins{42, 41, 40, 38, 39, 37, 45, 36, 48, 35, 21, 47, 14, 2};
#else
#error "Say which board this is, as in platformio.ini"
#endif
  HUB75_I2S_CFG cfg(W, H, 1, pins);
  cfg.driver = HUB75_I2S_CFG::FM6126A;            // the M-1's panel needs this one's wake-up call
  cfg.double_buff = true;
  panel = new MatrixPanel_I2S_DMA(cfg);
  if (!panel->begin()) Serial.println("The panel didn't start. Is there enough memory?");
  panel->setBrightness8(0);
  panel->clearScreen();
}
static void panelBrightness(int b) { panel->setBrightness8(b); }
static void panelShow(const Cells& c) {
  panel->clearScreen();
  for (int k = 0; k < c.n; k++) panel->drawPixelRGB888(c.at[k] % W, c.at[k] / W, RED, GREEN, BLUE);
  panel->flipDMABuffer();
}
#endif

static LifeClock lifeClock;
static bool showing = false;
static time_t last = 0;

void setup() {
  Serial.begin(115200);
  panelBegin();
  WiFi.mode(WIFI_STA);
  WiFi.setAutoReconnect(true);
  WiFi.begin(WIFI_NAME, WIFI_PASSWORD);
  // this also asks again every hour or so, and keeps the chip's own clock right
  configTzTime(TIME_ZONE, "pool.ntp.org", "time.google.com");
}

void loop() {
  const time_t now = time(nullptr);
  if (now < 1767225600 || now == last) {          // before 2026 means it hasn't heard yet
    delay(5);
    return;
  }
  tm t;
  localtime_r(&now, &t);
  const int n = lifeClock.behind(t.tm_hour * 3600 + t.tm_min * 60 + t.tm_sec, !showing);
  for (int i = 1; i <= n; i++) {
    lifeClock.tick();
    if (i % 200 == 0) delay(1);                   // let Wi-Fi have a turn
  }
  // A long run takes a while, so look at the time again before showing anything
  if (n > 10) return;
  last = now;
  const bool night = NIGHT_STARTS > NIGHT_ENDS ? t.tm_hour >= NIGHT_STARTS || t.tm_hour < NIGHT_ENDS
                                               : t.tm_hour >= NIGHT_STARTS && t.tm_hour < NIGHT_ENDS;
  panelShow(lifeClock.cells());
  if (!showing || t.tm_sec == 0) panelBrightness(night ? NIGHT_BRIGHTNESS : DAY_BRIGHTNESS);
  showing = true;
}
