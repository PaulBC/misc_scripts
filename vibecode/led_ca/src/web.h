// The panel's own web page, on port 80. It's for people on the same Wi-Fi, and has no password, so
// don't open it to the internet.
//
//   GET  /          the page, which is in page.h
//   GET  /options   every option, as JSON
//   POST /options   any of them, as a form. If something is wrong it says what, and changes nothing.
//   GET  /cells     what is showing. The first line is its number, stop or go or clock, and how many
//                   colors it can have. The second is the cells, row by row: . is dark, A to D are
//                   colors, and a number repeats what follows. With ?seen= and the number that you
//                   already have, it just says "same".
//   POST /cells     do=stop, go, step, clear or save, and draw= pairs of a cell (0 to 4095) and a color
#pragma once
#include <ESPmDNS.h>
#include <iterator>
#include <WebServer.h>
#include "options.h"
#include "page.h"
#include "shows.h"

// A browser may open a spare connection that says nothing yet. The library deals with one at a time
// and would wait five seconds for it, so this only hands over those that have something to say.
class PatientServer : public WebServer {
 public:
  using WebServer::WebServer;
 protected:
  NetworkClient& acceptClient() override {
    if (NetworkClient fresh = _server.accept()) {
      int slot = 0;                               // an empty one, or else the oldest
      for (int i = 0; i < 4; i++) {
        if (!waiting[i]) { slot = i; break; }
        if (int32_t(since[i] - since[slot]) < 0) slot = i;
      }
      waiting[slot] = fresh;
      since[slot] = millis();
    }
    _currentClient = NetworkClient();
    for (int i = 0; i < 4; i++) {
      if (!waiting[i]) continue;
      const bool ready = waiting[i].available();
      if (ready) _currentClient = waiting[i];
      if (ready || !waiting[i].connected() || millis() - since[i] > 20000) waiting[i] = NetworkClient();
      if (ready) break;
    }
    return _currentClient;
  }
 private:
  NetworkClient waiting[4];
  uint32_t since[4] = {};
};

class Web {
 public:
  struct Program {                                // what main.cpp does for this
    std::string (*change)(bool fresh);            // use the options, and return what is wrong. fresh: start the show again
    Show* (*showing)();
    AutomatonShow* (*edit)();                     // something to draw on, or null if it can't be done now
    void (*save)();                               // make the board what it starts from
    uint32_t (*picture)();                        // the number of the picture
  };
  void begin(const Program& p) {
    program = p;
    static const char* headers[] = {"X-Panel"};
    server.collectHeaders(headers, 1);
    server.on("/", HTTP_GET, [this] { server.send(200, "text/html; charset=utf-8", PAGE); });
    server.on("/options", HTTP_GET, [this] { send(); });
    server.on("/options", HTTP_POST, [this] { take(); });
    server.on("/cells", HTTP_GET, [this] { cells(); });
    server.on("/cells", HTTP_POST, [this] { draw(); });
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
  PatientServer server{80};
  Program program;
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

  // Another site's page can make your browser post a form here, but can't add a header to it
  bool trusted() {
    if (server.header("X-Panel").length()) return true;
    server.send(403, "text/plain", "Please use this panel's own page.");
    return false;
  }

  void cells() {
    const uint32_t picture = program.picture();
    if (server.hasArg("seen") && strtoul(server.arg("seen").c_str(), nullptr, 10) == picture) { server.send(200, "text/plain", "same"); return; }
    Show* show = program.showing();
    AutomatonShow* a = show->automaton();
    std::string s = std::to_string(picture) + (!a ? " clock " : a->isStopped() ? " stop " : " go ") + std::to_string(a ? a->mostColors() : STATES - 1) + "\n";
    const Cells& c = show->cells();
    const uint8_t* colors = show->colors();
    int run = 0;
    char last = 0;
    auto put = [&](char what, int n) {
      if (what == last) { run += n; return; }
      if (run > 1) s += std::to_string(run);
      if (run) s += last;
      last = what;
      run = n;
    };
    int at = 0;
    for (int k = 0; k < c.n; k++) {
      if (c.at[k] > at) put('.', c.at[k] - at);
      put(colors ? 'A' + colors[k] - 1 : 'A', 1);
      at = c.at[k] + 1;
    }
    if (at < W * H) put('.', W * H - at);
    put(0, 0);
    server.send(200, "text/plain", s.c_str());
  }

  void draw() {
    if (!trusted()) return;
    AutomatonShow* a = program.edit();
    if (!a) { server.send(400, "text/plain", "The clock is still catching up. Try again in a moment."); return; }
    const String what = server.arg("do"), drawing = server.arg("draw");
    if (what == "stop") a->stop(true);
    if (what == "go") a->stop(false);
    if (what == "step") a->stepOnce();
    if (what == "clear") a->clear();
    if (what == "save") program.save();
    const char* p = drawing.c_str();
    for (;;) {
      char* end;
      const long at = strtol(p, &end, 10);
      if (end == p) break;
      p = end;
      const long color = strtol(p, &end, 10);
      if (end == p) break;
      p = end;
      a->draw(at, color);
    }
    server.send(200, "text/plain", "ok");
  }

  void take() {
    if (!trusted()) return;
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
    if (wrong.empty()) wrong = program.change(server.hasArg("show"));
    for (size_t i = 0; i < std::size(options); i++) {
      if (!changed[i]) continue;
      if (wrong.empty()) saveOption(options[i]); else options[i].value.swap(before[i]);
    }
    if (wrong.empty()) { send(); return; }
    program.change(false);                        // go back to how it was
    server.send(400, "text/plain; charset=utf-8", wrong.c_str());
  }
};
