// Starting patterns, all for a 64 by 64 torus
#pragma once

// The Life clock, from ../life_clock/life-clock-torus-p86400.rle
constexpr int CLOCK_START = 11 * 3600 + 50 * 60 + 6;      // generation 0 shows 11:50:06 AM

static const char CLOCK_RLE[] =
    "4$56bob2o$56b2obo3$16b2o$17bo26b2o$16bo19b2o2b2o2b2o2b2o$16b2o18bo3b2o2bo2bobo$14b2o3bo1"
    "4bobo9b3o$2b2o9bo2b4o14b2o10b2o$2bo2bo7b2obo$16bob2o5b2o$2bo2bo10bob2o5b2o24b3o$bo2bo8b2"
    "obo$bobo10bobo$2bo9bo3bobo2bo$12b5ob4o$2b2o5bo7bo$2b2o3b6ob2o3bo6b2o$6bo5bobob4o7bo$6bob"
    "2o2bobo9b3o$5b2obobob2o2bob2o4bo16bo18b3o$8bobo5b3o2bo19bo$4bobo2b2o9b2o19bo$2b5o$bo$2b2"
    "o29b2o28bo$obo26b2obo2bob2o24bo$2bo26bo4bo2b2o2b2o$2b2o29bo8bo$23b2o5bobo7bo19b2o$16bobo"
    "4b2o12bo2b2o18bo$15b3o19b3o3bo14bobo$14b4o13bob2o5b4o14b2o$13bobo15b2obo2b2obo6b2o$4b2o7"
    "bobo18bobobobob2o3b2o$3bo2bo7bo6b2o8b3ob2o3bob2o$3bobo2bo12bobo6bo3bo2bo2bo$4bo18bo6b3ob"
    "3obobo$5b2obo14b2o11b2o2bobo$7bo20b4obo6bob3o$27bo3b4ob4o5bo$27b2o5bobo7b2o4b2o$10bo22b2"
    "obob2o11bo$10b3o23bo2bo8b3o$13bo22b3o9bo$12b2o22bo2$30b2o2b3o14b2o$15b2o13b2o3b2o10b2o4b"
    "4o$14bo2bo18bo2bo7b2o2b2ob3o$15b2o17bobob2o11bo$33bob2o$33bo4b2o$34b3obo$27b2o7bobo4b3o$"
    "27bo9bo$28b3o$30bo!";

// Critters: two rows crossing two columns, from ../critters-explorer.html. Period 1,768,304.
static const char WEAVE_RLE[] =
    "7bo2bo7$24bo2bo28bo$15bo12bobo16bo14bo$15bo12bobo16bo14bo$24bo2bo28bo5$8b2o30b2o8$8b2o$3"
    "9bo2bo3$39bo2bo$40b2o$7bo2bo$40b2o9$21bo7bo21bo$15bo30bo5bo2bo6bo$15bo30bo5bo2bo6bo$21bo"
    "7bo21bo5$40b2o$7bo2bo6$8b2o$40b2o4$7bo2bo$8b2o3$40b2o!";
