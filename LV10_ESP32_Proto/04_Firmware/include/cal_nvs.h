#pragma once
#include "config.h"
#include "dac_math.h"
#include <Preferences.h>

namespace lv10 {

class CalStorage {
public:
  bool load(CalTable& tbl) {
    Preferences prefs;
    if (!prefs.begin("lv10cal", true)) {
      init_default_cal(tbl);
      return false;
    }
    size_t len = prefs.getBytesLength("table");
    if (len != sizeof(CalTable)) {
      prefs.end();
      init_default_cal(tbl);
      return false;
    }
    CalTable tmp{};
    prefs.getBytes("table", &tmp, sizeof(CalTable));
    prefs.end();
    if (!validate_cal(tmp)) {
      init_default_cal(tbl);
      return false;
    }
    tbl = tmp;
    return true;
  }

  bool save(CalTable& tbl) {
    tbl.magic = 0x4C563130u;
    tbl.version = 1u;
    tbl.crc32 = crc32_compute(reinterpret_cast<const uint8_t*>(&tbl), sizeof(CalTable) - sizeof(uint32_t));
    Preferences prefs;
    if (!prefs.begin("lv10cal", false)) return false;
    size_t written = prefs.putBytes("table", &tbl, sizeof(CalTable));
    prefs.end();
    return written == sizeof(CalTable);
  }
};

} // namespace lv10
