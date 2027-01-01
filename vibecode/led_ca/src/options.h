// What can be changed from the web page. Each one is a piece of text with a name, and is kept in
// the chip's flash memory, so that it's still there after a power cut.
#pragma once
#include <LittleFS.h>
#include <esp_log.h>
#include <string>
#include "settings.h"

#define TEXT_OF(x) TEXT_OF_(x)
#define TEXT_OF_(x) #x

struct Option { const char* name; std::string value; };
static Option options[] = {
  {"show", SHOW}, {"rule", ""}, {"pattern", ""}, {"speed", TEXT_OF(SPEED)},
  {"color1", COLOR1}, {"color2", COLOR2}, {"color3", COLOR3}, {"color4", COLOR4},
  {"day", TEXT_OF(DAY_BRIGHTNESS)}, {"night", TEXT_OF(NIGHT_BRIGHTNESS)},
  {"nightstarts", TEXT_OF(NIGHT_STARTS)}, {"nightends", TEXT_OF(NIGHT_ENDS)}, {"zone", TIME_ZONE},
};

inline std::string& option(const char* name) {
  for (Option& o : options) if (!strcmp(o.name, name)) return o.value;
  static std::string none;
  return none;
}
inline int number(const char* name) { return atoi(option(name).c_str()); }

// If the memory can't be used, everything still works, but isn't remembered.
static bool remembering = false;

inline void loadOptions() {
  // The first time, there is only blank memory, which the library reports in red as corrupted
  esp_log_level_set("esp_littlefs", ESP_LOG_NONE);
  const bool found = LittleFS.begin(false);
  remembering = found || LittleFS.begin(true);    // true: set it up
  Serial.println(found ? "Found the saved settings." : remembering ? "No saved settings yet, so these are the ones it came with."
                                                                  : "Settings can't be saved on this chip, so a restart will lose them.");
  if (!remembering) return;
  for (Option& o : options) {
    const String path = String("/") + o.name;
    if (!LittleFS.exists(path)) continue;
    File f = LittleFS.open(path, "r");
    o.value.resize(f.size());
    if (!o.value.empty()) o.value.resize(f.read((uint8_t*)&o.value[0], o.value.size()));
    f.close();
  }
}
inline void saveOption(const Option& o) {
  if (!remembering) return;
  File f = LittleFS.open(String("/") + o.name, "w");
  if (f) { f.write((const uint8_t*)o.value.data(), o.value.size()); f.close(); }
}
