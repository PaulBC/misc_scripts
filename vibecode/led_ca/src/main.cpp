// Cellular automata on a 64 by 64 LED panel. This is the part for the chip: the panel,
// Wi-Fi and the time. What it shows is chosen in settings.h and made in shows.h.
#include <Arduino.h>
#include <WiFi.h>
#include <time.h>
#include "settings.h"
#include "shows.h"

#ifdef NO_PANEL                                   // write each picture to the console for pc/view.py
#include "text.h"
static int level = 0;
static void panelBegin() { Serial.updateBaudRate(2000000); }
static void panelBrightness(int b) { level = b; }
static void panelShow(const Cells& c) { writeLine(c, level, [](const char* s) { Serial.print(s); }); }

#else
#include <ESP32-HUB75-MatrixPanel-I2S-DMA.h>
#ifdef EMULATOR
#include "pretend_panel.h"
#endif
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
#ifdef EMULATOR
  watchPretendPanel();
#endif
}
static void panelBrightness(int b) { panel->setBrightness8(b); }
static void panelShow(const Cells& c) {
  panel->clearScreen();
  for (int k = 0; k < c.n; k++) panel->drawPixelRGB888(c.at[k] % W, c.at[k] / W, RED, GREEN, BLUE);
  panel->flipDMABuffer();
}
#endif

static Show* show;

void setup() {
  Serial.begin(115200);
  panelBegin();
  show = makeShow(SHOW, [] { return esp_random(); }, SPEED);
  if (!show) {
    Serial.println("There is no show called " SHOW ". The choices are " SHOW_NAMES ".");
    show = makeShow("clock", nullptr);
  }
  WiFi.mode(WIFI_STA);
  WiFi.setAutoReconnect(true);
  WiFi.begin(WIFI_NAME, WIFI_PASSWORD);
  // this also asks again every hour or so, and keeps the chip's own clock right
  configTzTime(TIME_ZONE, "pool.ntp.org", "time.google.com");
}

static bool isNight(time_t now) {
  if (!now) return false;
  tm t;
  localtime_r(&now, &t);
  return NIGHT_STARTS > NIGHT_ENDS ? t.tm_hour >= NIGHT_STARTS || t.tm_hour < NIGHT_ENDS
                                   : t.tm_hour >= NIGHT_STARTS && t.tm_hour < NIGHT_ENDS;
}

void loop() {
  time_t now = time(nullptr);
  if (now < 1767225600) now = 0;                  // before 2026 means it hasn't heard yet
  // Wi-Fi gets a turn during a long run
  if (!show->update(millis(), now, [] { delay(1); })) { delay(2); return; }
  static int brightness = -1;
  const int b = isNight(now) ? NIGHT_BRIGHTNESS : DAY_BRIGHTNESS;
  if (b != brightness) panelBrightness(brightness = b);
  panelShow(show->cells());
}
