"""Day layer vs published New Delhi panchang (ishvaram.com, kundligpt.com,
Dec 2026). Tolerance 2 minutes for times."""
import os, sys
from datetime import datetime, timedelta
ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "engine")); sys.path.insert(0, os.path.join(ROOT, "rules"))
from daily import panchang, dasha_at, personal_day, moment
from chart import BirthData, vedic_chart

LAT, LON = 28.6139, 77.2090
REF = [  # date, tithi, tithi_end (local), sunrise nakshatra, rahu start, rahu end, yoga
 ("2026-12-01", "Ashtami", "2026-12-01 23:14", "Magha", "14:47", "16:05", "Vaidhriti"),
 ("2026-12-02", "Navami", "2026-12-02 22:53", "Purva Phalguni", "12:10", "13:29", "Vishkumbha"),
 ("2026-12-03", "Dashami", "2026-12-03 23:04", "Uttara Phalguni", "13:29", "14:47", "Priti"),
 ("2026-12-04", "Ekadashi", "2026-12-04 23:45", "Hasta", "10:53", "12:11", None),
 ("2026-12-05", "Dwadashi", "2026-12-06 00:53", "Chitra", "09:35", "10:54", "Saubhagya"),
 ("2026-12-06", "Trayodashi", "2026-12-07 02:23", "Swati", "16:06", "17:24", "Shobhana"),
]
fails = []
def check(n, ok, info=""):
    if not ok: fails.append(f"{n}: {info}")
def near(a, b, mins=2):
    return abs((a - b).total_seconds()) <= mins * 60

for d, t, tend, nak, r0, r1, yg in REF:
    day = datetime.fromisoformat(d)
    p = panchang(day, LAT, LON)
    check(f"{d} tithi", p["tithi"] == t, p["tithi"])
    check(f"{d} tithi end", near(p["tithi_ends"], datetime.fromisoformat(tend)), p["tithi_ends"])
    check(f"{d} nakshatra", p["nakshatra"] == nak, p["nakshatra"])
    rk0 = datetime.fromisoformat(f"{d} {r0}"); rk1 = datetime.fromisoformat(f"{d} {r1}")
    check(f"{d} rahu start", near(p["rahu_kaal"]["start"], rk0), p["rahu_kaal"])
    check(f"{d} rahu end", near(p["rahu_kaal"]["end"], rk1), p["rahu_kaal"])
    if yg: check(f"{d} yoga", p["yoga"] == yg, p["yoga"])
    # structure
    check("16 choghadiya", len(p["choghadiya"]) == 16)
    check("24 horas", len(p["horas"]) == 24)
    check("first hora = weekday lord", p["horas"][0]["lord"] == p["vara_lord"])
    check("day chogs contiguous", all(near(p["choghadiya"][i]["end"], p["choghadiya"][i+1]["start"], 0.02) for i in range(7)))

# dasha chain nests properly and matches the antardasha table
b = BirthData(2000, 1, 1, 12, 0, 5.5, LAT, LON)
v = vedic_chart(b)
moon = next(x for x in v["planets"] if x["name"] == "Moon")["longitude"]
for when in ["2005-03-01", "2026-12-02", "2031-07-15", "2050-01-01"]:
    w = datetime.fromisoformat(when)
    ch = dasha_at(moon, b.utc(), w, 5)
    check("5 levels", len(ch) == 5)
    for i in range(1, 5):
        check("nested", ch[i]["start"] >= ch[i-1]["start"] - timedelta(seconds=1) and ch[i]["end"] <= ch[i-1]["end"] + timedelta(seconds=1), (when, i))
        check("contains date", ch[i]["start"] <= w < ch[i]["end"] + timedelta(seconds=1), (when, i))
    md = next(m for m in v["vimshottari"]["mahadashas"] if m["start"] <= when < m["end"])
    ad = next(a for a in md["sub"] if a["start"] <= when < a["end"])
    check("matches table MD", ch[0]["lord"] == md["lord"], when)
    check("matches table AD", ch[1]["lord"] == ad["lord"], when)

d = personal_day(b, datetime(2026, 12, 2), LAT, LON)
check("best windows avoid rahu", all(not (c["start"] < d["avoid_windows"][0][1]["end"] and c["end"] > d["avoid_windows"][0][1]["start"]) for c in d["best_windows"]))
m = moment(b, datetime(2026, 12, 2, 12, 30), LAT, LON)
check("moment in rahu kaal", m["in_rahu_kaal"] is True, m)
print("FAILURES:" if fails else "ALL CHECKS PASSED")
for f in fails: print(" -", f)
sys.exit(1 if fails else 0)
