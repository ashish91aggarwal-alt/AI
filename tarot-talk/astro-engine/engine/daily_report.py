"""Plain bilingual daily guidance for a person (for consultations/reels)."""
import sys
from datetime import datetime
from daily import personal_day, moment
from chart import BirthData, PLANETS_HI

HOUSE_SHORT = {1: "self/health स्वास्थ्य", 2: "money/family धन/परिवार",
               3: "effort/siblings पराक्रम", 4: "home/mother घर/माता",
               5: "children/studies संतान/पढ़ाई", 6: "work/competition प्रतियोगिता",
               7: "partner/marriage साझेदार/विवाह", 8: "sudden matters आकस्मिक",
               9: "luck/father भाग्य/पिता", 10: "career करियर",
               11: "gains/income लाभ", 12: "expenses/rest व्यय/विश्राम"}


def t(x):
    return x.strftime("%H:%M")


def daily_report(b, day, lat, lon, tz=5.5):
    d = personal_day(b, day, lat, lon, tz)
    p = d["panchang"]
    L = []
    w = L.append
    w(f"DAY GUIDE / दैनिक मार्गदर्शन  {p['date']} ({p['vara']} / {p['vara_hi']})")
    w(f"Panchang: {p['paksha']} {p['tithi']} / {p['paksha_hi']} {p['tithi_hi']} till {t(p['tithi_ends'])}; "
      f"nakshatra {p['nakshatra']} / {p['nakshatra_hi']} till {t(p['nakshatra_ends'])}; "
      f"yoga {p['yoga']}; karana {p['karana']}{' (Bhadra)' if p['bhadra'] else ''}")
    w(f"Sunrise {t(p['sunrise'])}, sunset {t(p['sunset'])} IST")
    if d.get("panchang_yogas"):
        w("Day yogas / दिन के योग: " + ", ".join(
            f"{y['yoga']}{' (+)' if y['effect'] > 0 else ' (-)' if y['effect'] < 0 else ''}" for y in d["panchang_yogas"]))
    w("")
    w(f"Your day / आपका दिन: {d['verdict']} / {d['verdict_hi']} (score {d['score']:+.2f})")
    tb, cb = d["tarabala"], d["chandrabala"]
    w(f"  Tarabala: {tb['tara']} / {tb['tara_hi']} -> {'good / शुभ' if tb['good'] else 'weak / कमजोर'}")
    w(f"  Chandrabala: Moon in {cb['house_from_moon']} from your Moon -> {'good / शुभ' if cb['good'] else 'weak / कमजोर'}")
    if d["saturn_phase"]:
        w(f"  Saturn phase: {d['saturn_phase']}")
    ch = " > ".join(f"{c['lord']}" for c in d["dasha_chain"])
    w(f"  Running periods / दशा: {ch}")
    w("  Life areas in focus / ध्यान के क्षेत्र: " +
      ", ".join(HOUSE_SHORT[h] for h in d["focus_houses_from_lagna_and_moon"]))
    w("")
    w("Best windows to start important work / शुभ समय:")
    for c in d["best_windows"]:
        w(f"  {t(c['start'])}-{t(c['end'])} {c['name']} / {c['name_hi']}")
    w("Avoid starting new work / इनसे बचें:")
    for n, a in d["avoid_windows"]:
        w(f"  {t(a['start'])}-{t(a['end'])} {n}")
    w("")
    good = [g["planet"] for g in d["gochara"] if g["good"]]
    w("Transits helping you now / सहायक गोचर: " + (", ".join(good) or "none"))
    w("")
    w("Note: guidance for planning, not a guarantee. Health, money and legal "
      "decisions need the right professional. / यह योजना हेतु मार्गदर्शन है, गारंटी नहीं।")
    return "\n".join(L)


if __name__ == "__main__":
    b = BirthData(2000, 1, 1, 12, 0, 5.5, 28.6139, 77.2090)
    day = datetime.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else datetime(2026, 12, 2)
    print(daily_report(b, day, 28.6139, 77.2090))
