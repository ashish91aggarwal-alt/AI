"""panchang_today.today: same limbs and kaal times as daily.panchang, shapes, Hindi, choghadiya, before-sunrise day, deterministic."""
import os, re, sys
from datetime import datetime
ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "engine")); sys.path.insert(0, os.path.join(ROOT, "rules"))
import daily as D
from panchang_today import today

fails = []
def check(n, ok, info=""):
    if not ok: fails.append(f"{n}: {info}")

DEV = re.compile(r"[\u0900-\u097F]")
BAD_EN = re.compile(r"\b(gem|death|die|disease|illness|homa|havan|gold)\b", re.I)
HHMM = re.compile(r"^\d\d:\d\d$")
LAT, LON = 28.6139, 77.2090
# published New Delhi values (same refs as test_daily): tithi at sunrise, Rahu kaal
REF = [("2026-12-01", "Ashtami", "14:47", "16:05"), ("2026-12-02", "Navami", "12:10", "13:29"), ("2026-12-06", "Trayodashi", "16:06", "17:24")]
for d, t, r0, r1 in REF:
    r = today(LAT, LON, 5.5, datetime.fromisoformat(d + "T10:00"))
    check("tithi at sunrise", r["at_sunrise"]["tithi"] == t, (d, r["at_sunrise"]["tithi"]))
    to_m = lambda s: int(s[:2]) * 60 + int(s[3:])
    check("rahu kaal start", abs(to_m(r["rahu_kaal"]["start"]) - to_m(r0)) <= 2, (d, r["rahu_kaal"]))
    check("rahu kaal end", abs(to_m(r["rahu_kaal"]["end"]) - to_m(r1)) <= 2, (d, r["rahu_kaal"]))

for when in [datetime(2026, 12, 15, 10, 30), datetime(2026, 12, 15, 20, 0), datetime(2026, 6, 21, 13, 0), datetime(2027, 3, 3, 5, 0)]:
    for (lat, lon, tz) in [(LAT, LON, 5.5), (19.076, 72.8777, 5.5), (51.5072, -0.1276, 0.0)]:
        r = today(lat, lon, tz, when)
        p = D.panchang(datetime.fromisoformat(r["date"]), lat, lon, tz)
        check("same day as daily", r["at_sunrise"]["tithi"] == p["tithi"] and r["vara"] == p["vara"], (when, r["date"]))
        for k in ("tithi", "tithi_hi", "paksha", "nakshatra", "nakshatra_hi", "yoga", "yoga_hi", "karana", "karana_hi"):
            check(f"now {k}", k in r["now"] and r["now"][k], (when, k))
        check("now limbs = daily.limbs", r["now"]["nakshatra"] == D.limbs(D._jd(when, tz))["nakshatra"])
        for k in ("sunrise", "sunset"):
            check(k, HHMM.match(r[k]), r[k])
        for k in ("rahu_kaal", "yamaganda", "gulika_kaal", "abhijit"):
            check(k, HHMM.match(r[k]["start"]) and HHMM.match(r[k]["end"]), r[k])
        check("16 choghadiya", len(r["choghadiya"]) == 16 and {c["slot"] for c in r["choghadiya"]} == {"day", "night"}, len(r["choghadiya"]))
        check("choghadiya hindi", all(DEV.search(c["name_hi"]) for c in r["choghadiya"]))
        check("choghadiya now", r["choghadiya_now"] is not None, when)
        if when.hour < 6 and tz == 5.5:
            check("before sunrise = previous day", r["date"] < when.date().isoformat(), (when, r["date"]))
        check("lines", len(r["lines"]) >= 5)
        for l in r["lines"]:
            check("line keys", set(l) == {"en", "hi", "src"}, l)
            check("hindi", bool(DEV.search(l["hi"])), l["hi"])
            check("no unsafe en", not BAD_EN.search(l["en"]), l["en"])
        check("deterministic", r == today(lat, lon, tz, when))

print("FAILURES:" if fails else "ALL CHECKS PASSED")
for f in fails[:25]: print(" -", f)
sys.exit(1 if fails else 0)
