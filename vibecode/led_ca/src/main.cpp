// Cellular automata on a 64 by 64 LED panel. This is the part for the chip: the panel,
// Wi-Fi and the time. What it shows is made in shows.h, and chosen in settings.h or on the
// web page in web.h.
#include <Arduino.h>
#include <WiFi.h>
#include <time.h>
#include "options.h"
#include "shows.h"
#include "web.h"

static uint32_t palette[4];                       // 0xRRGGBB for cells in states 1 to 4

#ifdef NO_PANEL                                   // write each picture to the console for pc/view.py
#include "text.h"
static int level = 0;
static void panelBegin() { Serial.updateBaudRate(2000000); }
static void panelBrightness(int b) { level = b; }
static void panelShow(const Cells& c, const uint8_t* colors) { writeLine(c, colors, palette, level, [](const char* s) { Serial.print(s); }); }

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
  // As in Apollo's own firmware for the M-1: plain shift registers, and the clock the usual way up.
  // If a panel stays dark or its colors are washed out, try cfg.driver = HUB75_I2S_CFG::FM6126A.
  cfg.clkphase = false;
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
static void panelShow(const Cells& c, const uint8_t* colors) {
  panel->clearScreen();
  for (int k = 0; k < c.n; k++) {
    const uint32_t p = palette[colors ? colors[k] - 1 : 0];
    panel->drawPixelRGB888(c.at[k] % W, c.at[k] / W, p >> 16, p >> 8, p);
  }
  panel->flipDMABuffer();
}
#endif

SET_LOOP_TASK_STACK_SIZE(16 * 1024);             // reading a rule from the web page goes deep

static Show* show;
static Web web;
static bool redraw = false;                       // the picture is the same, but not how it should look
static uint32_t picture = 0;                      // how many pictures there have been
static std::string running;                       // which show this is, so as not to start the same one again
static bool wasClock = false;                     // somebody drew on the clock, so now it's ordinary Life

// Do what the options say. fresh means start the show again even if it's the same one, unless it's
// the clock. Returns what is wrong with the options, or nothing.
static std::string useOptions(bool fresh) {
  for (const char* name : {"day", "night"}) if (number(name) < 0 || number(name) > 255) return "Brightness goes from 0 to 255.";
  for (const char* name : {"nightstarts", "nightends"}) if (number(name) < 0 || number(name) > 23) return "The night's hours go from 0 to 23.";
  const float speed = atof(option("speed").c_str());
  if (!(speed >= 0 && speed <= 60)) return "The speed goes from 0 to 60.";
  if (option("zone").empty()) return "There is no time zone.";
  uint32_t colors[4];
  for (int i = 0; i < 4; i++) {
    const std::string& c = option(i == 0 ? "color1" : i == 1 ? "color2" : i == 2 ? "color3" : "color4");
    if (c.size() != 7 || c[0] != '#' || c.find_first_not_of("0123456789abcdefABCDEF", 1) != std::string::npos) return "A color is # and then six hex digits.";
    colors[i] = strtoul(c.c_str() + 1, nullptr, 16);
  }

  std::string wanted = option("show") + "\n";
  if (option("show") == "custom") wanted += option("rule") + "\n" + option("pattern");
  if (!show || wanted != running || (fresh && show->automaton())) {
    // There may not be room for two. But the clock is small, and slow to start again.
    if (show && show->automaton()) { delete show; show = nullptr; running.clear(); }
    std::string wrong;
    Show* next = makeShow(option("show"), option("rule"), option("pattern"), [] { return esp_random(); }, speed, wrong);
    if (!next) return wrong;
    delete show;
    show = next;
    running = wanted;
    wasClock = redraw = false;
  } else redraw = true;
  if (!wasClock) show->speed(speed);
  memcpy(palette, colors, sizeof palette);
  setenv("TZ", option("zone").c_str(), 1);
  tzset();
  return "";
}

// Something to draw on. The clock turns into ordinary Life, at the same slow pace.
static AutomatonShow* edit() {
  if (show->automaton()) return show->automaton();
  if (!show->cells().n) return nullptr;
  static Board b;
  b.cells = show->cells();
  memset(b.color, 1, b.cells.n);
  auto* life = new AutomatonShow([] { return esp_random(); });
  life->load("B3/S23", writePattern(b, ""), 1);
  delete show;
  show = life;
  wasClock = true;
  return life;
}

static void saveBoard() {
  AutomatonShow* a = show->automaton();
  a->makeEven();
  option("rule") = a->ruleText();
  option("pattern") = writePattern(a->board(), "");
  option("show") = "custom";
  if (wasClock) option("speed") = "1";
  for (Option& o : options) saveOption(o);
  running = option("show") + "\n" + option("rule") + "\n" + option("pattern");
  wasClock = false;
}

void setup() {
  Serial.begin(115200);
  panelBegin();
  loadOptions();
  const std::string wrong = useOptions(true);
  if (!wrong.empty()) {
    Serial.printf("%s So this is the clock.\n", wrong.c_str());
    for (Option& o : options) if (!strcmp(o.name, "show")) o.value = "clock";
    useOptions(true);
  }
  if (!show) show = new ClockShow;
  WiFi.mode(WIFI_STA);
  WiFi.setAutoReconnect(true);
  WiFi.begin(WIFI_NAME, WIFI_PASSWORD);
  // this also asks again every hour or so, and keeps the chip's own clock right
  configTzTime(option("zone").c_str(), "pool.ntp.org", "time.google.com");
  web.begin({useOptions, [] { return show; }, edit, saveBoard, [] { return picture; }});
}

static bool isNight(time_t now) {
  if (!now) return false;
  tm t;
  localtime_r(&now, &t);
  const int starts = number("nightstarts"), ends = number("nightends");
  return starts > ends ? t.tm_hour >= starts || t.tm_hour < ends : t.tm_hour >= starts && t.tm_hour < ends;
}

void loop() {
  web.run();
  time_t now = time(nullptr);
  if (now < 1767225600) now = 0;                  // before 2026 means it hasn't heard yet
  static Show* shown = nullptr;
  if (show->update(millis(), now)) shown = show;
  else if (!redraw || shown != show) { delay(2); return; }
  redraw = false;
  picture++;
  static int brightness = -1;
  const int b = number(isNight(now) ? "night" : "day");
  if (b != brightness) panelBrightness(brightness = b);
  panelShow(show->cells(), show->colors());
}
