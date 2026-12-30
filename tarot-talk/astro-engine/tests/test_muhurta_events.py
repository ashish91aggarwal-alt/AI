"""Wider muhurta events (engine/muhurta.py): every new event gives dates over 120 days for Delhi from 2026-12-16,
each date respects its book bars, and the lagna shuddhi step returns clean lagna windows.
python3 tests/test_muhurta_events.py"""
import os, sys
from datetime import datetime, timedelta
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "engine")); sys.path.insert(0, os.path.join(HERE, "..", "rules"))
import muhurta as MU
from daily import panchang, _sun_moon, _jd
from chart import BirthData, SIGNS

fails = []
def check(name, ok, info=""):
    if not ok: fails.append(f"{name} {info}")

ST, LAT, LON, TZ = datetime(2026, 12, 16), 28.6139, 77.2090, 5.5
NEW = ["property_purchase", "bhoomi_pujan", "naming", "mundan", "annaprashan", "engagement", "gold_purchase",
       "loan_taking", "court_filing", "shop_opening"]
ecl = MU._eclipse_dates(ST, 120, TZ)

# sources and Hindi names
for ev in NEW:
    base = MU.ALIASES.get(ev, ev)
    check(f"{ev} hindi name", ev in MU.EVENT_HI)
    if ev != "shop_opening":
        src = MU.SOURCES.get(ev, {})
        check(f"{ev} sources", all(src.get(k) for k in ("nakshatra", "tithi", "weekday", "lagna")), src)
        check(f"{ev} rules", base in MU.EVENT_RULES and base in MU.AVOID_WEEKDAY)

counts = {}
for ev in NEW:
    r = MU.find_muhurta(ev, [], ST, 120, LAT, LON, TZ, limit=20)
    base = MU.ALIASES.get(ev, ev)
    counts[ev] = len(r["dates"])
    check(f"{ev} gives dates", len(r["dates"]) > 0, r["days_rejected_by_reason"])
    check(f"{ev} event name kept", r["event"] == ev)
    R = MU.EVENT_RULES.get(base, {})
    for x in r["dates"]:
        d = datetime.fromisoformat(x["date"]); p = panchang(d, LAT, LON, TZ); tag = f"{ev} {x['date']}"
        check(f"{tag} nakshatra", p["nakshatra"] in MU.EVENT_NAK[base], p["nakshatra"])
        check(f"{tag} weekday", p["vara"] not in MU.AVOID_WEEKDAY.get(base, set()), p["vara"])
        check(f"{tag} rikta", p["tithi"] not in MU.RIKTA)
        check(f"{tag} tithi", p["tithi_no"] not in R.get("tithi", ()), p["tithi_no"])
        check(f"{tag} karana", p["karana"] not in R.get("karana", ()), p["karana"])
        check(f"{tag} bhadra/yoga", not p["bhadra"] and not p["yoga_bad"])
        check(f"{tag} eclipse", x["date"] not in ecl)
        sun_sign = int(_sun_moon(p["_rise_jd"])[0] // 30)
        if R.get("shukla_only"):
            check(f"{tag} shukla", p["paksha"] == "Shukla")
        if "krishna_upto" in R and p["paksha"] == "Krishna":
            check(f"{tag} krishna limit", p["tithi_no"] - 15 <= R["krishna_upto"], p["tithi_no"])
        if R.get("uttarayana"):
            check(f"{tag} uttarayana", sun_sign in (9, 10, 11, 0, 1, 2), SIGNS[sun_sign])
        if R.get("bad_months"):
            check(f"{tag} month", MU._amanta_month(p["_rise_jd"]) not in R["bad_months"])
        if R.get("panchaka"):
            check(f"{tag} panchaka", not p["panchaka"])
        if R.get("monday_shukla_only") and p["vara"] == "Monday":
            check(f"{tag} monday shukla", p["paksha"] == "Shukla")
        if R.get("sankranti"):
            check(f"{tag} sankranti", MU._sankranti(p["_rise_jd"], p["_rise_jd"] + 1) is None)
        check(f"{tag} bar yoga", p["yoga"] not in R.get("bar_yoga", ()), p["yoga"])
        if base in MU.LASTING_START:
            check(f"{tag} kharmas", sun_sign not in (8, 11))
        if R.get("forenoon"):
            noon = p["sunrise"] + (p["sunset"] - p["sunrise"]) / 2
            check(f"{tag} forenoon", all(datetime.strptime(f"{x['date']} {w[:5]}", "%Y-%m-%d %H:%M") < noon for w in x["windows"]))

# personal bars: engagement janma count, court ghata Moon
b = BirthData(1990, 6, 15, 10, 30, 5.5, 28.6139, 77.2090)          # fictional person
nm = MU._natal_moon(b)
e = MU.find_muhurta("engagement", [b], ST, 120, LAT, LON, TZ, limit=20)
for x in e["dates"]:
    p = panchang(datetime.fromisoformat(x["date"]), LAT, LON, TZ)
    check(f"engagement {x['date']} janma count", (p["nakshatra_no"] - nm["nak_no"]) % 27 not in {0, 2, 4, 6, 18})
c = MU.find_muhurta("court_filing", [b], ST, 120, LAT, LON, TZ, limit=20)
for x in c["dates"]:
    p = panchang(datetime.fromisoformat(x["date"]), LAT, LON, TZ)
    check(f"court {x['date']} ghata moon", (SIGNS.index(p["moon_sign"]) - nm["sign"]) % 12 + 1 != MU.GHATA_MOON[nm["sign"]])

# lagna shuddhi: windows returned, 8th empty (save the book's exceptions), outside Rahu kaal / Yamaganda, barred signs absent
nwin = 0
for ev in ["bhoomi_pujan", "naming", "property_purchase", "engagement", "mundan", "court_filing"]:
    r = MU.find_muhurta(ev, [], ST, 120, LAT, LON, TZ, limit=3, lagna=True)
    base = MU.ALIASES.get(ev, ev); LR = MU.LAGNA_RULES.get(base, {})
    for x in r["dates"]:
        check(f"{ev} {x['date']} lagna key", "lagna_windows" in x)
        p = panchang(datetime.fromisoformat(x["date"]), LAT, LON, TZ)
        for w in x.get("lagna_windows", []):
            nwin += 1
            s = datetime.strptime(f"{x['date']} {w['start']}", "%Y-%m-%d %H:%M")
            t = datetime.strptime(f"{x['date']} {w['end']}", "%Y-%m-%d %H:%M")
            check(f"{ev} {x['date']} window order", s < t, w)
            for a in (p["rahu_kaal"], p["yamaganda"]):
                check(f"{ev} {x['date']} window clear of rahu/yama", not (s < a["end"] - timedelta(minutes=1) and t > a["start"] + timedelta(minutes=1)), w)
            lg, pos, _ = MU._sky(_jd(s + (t - s) / 2, TZ), LAT, LON)
            check(f"{ev} {x['date']} window sign", SIGNS[lg] == w["lagna"], (SIGNS[lg], w))
            in8 = [k for k, v in pos.items() if (v - lg) % 12 + 1 == 8 and k not in LR.get("ok8", set())]
            check(f"{ev} {x['date']} 8th empty", not in8, in8)
            check(f"{ev} {x['date']} lagna not barred", lg not in LR.get("avoid", ()), w)
check("lagna windows returned", nwin > 0, nwin)
one = MU.lagna_windows(datetime(2027, 1, 20), "griha_pravesh", LAT, LON, TZ, top=2)
check("lagna_windows direct", isinstance(one["windows"], list) and one["method"] and len(one["windows"]) <= 2, one)

# backward compatibility: old call shape and old events unchanged in form
o = MU.find_muhurta("travel", [], ST, 30, LAT, LON, TZ, 8, "engine")
check("old signature", set(o) >= {"event", "event_hi", "dates", "second_best_dates", "days_rejected_by_reason"})
check("old dates have no lagna key by default", all("lagna_windows" not in x for x in o["dates"]))

# loan avoid days
la = MU.loan_avoid_days(ST, 30, LAT, LON, TZ)
tues = [(ST + timedelta(days=i)).date().isoformat() for i in range(30) if (ST + timedelta(days=i)).weekday() == 1]
check("loan avoid: every Tuesday listed", set(tues) <= {x["date"] for x in la["avoid_days"]})

# Muhurta Chintamani 2.27: Hasta on a Sunday, and the lender's side
from datetime import datetime as _dt
la = MU.loan_avoid_days(_dt(2027, 5, 17, 12), 31, LAT, LON, TZ)["avoid_days"]      # Hasta on Monday 17 May, Sunday 13 June 2027
check("loan avoid: Hasta on Sunday", {x["date"] for x in la if "Hasta on Sunday" in x["why"]} == {"2027-06-13"})
check("Hasta alone or Sunday alone is not barred by that rule", MU._hasta_sunday({"nakshatra": "Hasta", "vara": "Monday"}) is False and MU._hasta_sunday({"nakshatra": "Swati", "vara": "Sunday"}) is False)
check("event bar", "Hasta on Sunday" in MU._event_bars("loan_taking", MU.EVENT_RULES["loan_taking"], MU.panchang(_dt(2027, 6, 13, 12), LAT, LON, TZ), []))
check("lending bars", [x["why"] for x in MU.lending_bars({"vara": "Wednesday", "nakshatra": "Swati"})] == ["Wednesday"] and [x["why"] for x in MU.lending_bars({"vara": "Friday", "nakshatra": "Mula"})] == ["Mula star"] and MU.lending_bars({"vara": "Friday", "nakshatra": "Pushya"}) == [])

print("muhurta events:", ", ".join(f"{k} {v}" for k, v in counts.items()), f"| lagna windows checked {nwin}")
for f in fails[:40]: print("FAIL", f)
print("muhurta_events:", "PASS" if not fails else f"FAIL ({len(fails)})"); sys.exit(1 if fails else 0)
