// The panel's own web page, on port 80. It's for people on the same Wi-Fi, and has no password, so
// don't open it to the internet.
//
//   GET  /          the page, which is in page.h
//   GET  /options   every option, as JSON
//   POST /options   any of them, as a form. If something is wrong it says what, and changes nothing.
#pragma once
#include <ESPmDNS.h>
#include <iterator>
#include <WebServer.h>
#include "options.h"
#include "page.h"

class Web {
 public:
  // change is given the new options, and returns what is wrong, or nothing
  void begin(std::string (*change)()) {
    this->change = change;
    static const char* headers[] = {"X-Panel"};
    server.collectHeaders(headers, 1);
    server.on("/", HTTP_GET, [this] { server.send(200, "text/html; charset=utf-8", PAGE); });
    server.on("/options", HTTP_GET, [this] { send(); });
    server.on("/options", HTTP_POST, [this] { take(); });
    server.onNotFound([this] { server.send(404, "text/plain", "There is nothing here. Try /"); });
  }
  void run() {
    if (WiFi.status() != WL_CONNECTED) return;
    if (!listening) {
      listening = true;
      server.begin();
      if (MDNS.begin(PAGE_NAME)) MDNS.addService("http", "tcp", 80);
      Serial.printf("The web page is at http://%s or http://%s.local\n", WiFi.localIP().toString().c_str(), PAGE_NAME);
    }
    server.handleClient();
  }

 private:
  WebServer server{80};
  std::string (*change)();
  bool listening = false;

  void send() {
    std::string s = "{";
    for (const Option& o : options) {
      if (s.size() > 1) s += ',';
      s += std::string("\"") + o.name + "\":\"";
      for (const char c : o.value) {
        if (c == '"' || c == '\\') (s += '\\') += c;
        else if ((unsigned char)c >= ' ') s += c;
        else { char text[8]; snprintf(text, sizeof text, "\\u%04x", c); s += text; }
      }
      s += '"';
    }
    server.send(200, "application/json", (s + "}").c_str());
  }

  void take() {
    // Another site's page can make your browser post a form here, but can't add a header to it
    if (server.header("X-Panel").length() == 0) { server.send(403, "text/plain", "Please use this panel's own page."); return; }
    std::string wrong, before[std::size(options)];
    bool changed[std::size(options)] = {};
    for (size_t i = 0; i < std::size(options); i++) {
      if (!server.hasArg(options[i].name)) continue;
      const String value = server.arg(options[i].name);
      if (value.length() > 16000) wrong = std::string("The ") + options[i].name + " is too long for this little computer. The most is 16,000 characters.";
      if (value == options[i].value.c_str()) continue;
      changed[i] = true;
      before[i] = options[i].value;
      options[i].value = value.c_str();
    }
    if (wrong.empty()) wrong = change();
    for (size_t i = 0; i < std::size(options); i++) {
      if (!changed[i]) continue;
      if (wrong.empty()) saveOption(options[i]); else options[i].value.swap(before[i]);
    }
    if (wrong.empty()) { send(); return; }
    change();                                     // go back to how it was
    server.send(400, "text/plain; charset=utf-8", wrong.c_str());
  }
};
