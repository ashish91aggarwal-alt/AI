"""
REEL MODE - weekly Tarot Talk scripts from real sky data.

Everything is framed as tradition and reflection, never as a forecast.
Inputs: week start date. Output: one weekly reel script (Hindi + English)
+ 12 rashi lines + day-by-day panchang notes.
"""
from __future__ import annotations

import sys, os
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "rules"))
import swisseph as swe
from chart import _planet_longitudes
from daily import panchang
from transits import ingress_and_stations, vrat_days

DISCLAIMER_EN = "Traditional guidance for reflection, not a prediction."
DISCLAIMER_HI = "यह पारंपरिक मार्गदर्शन है, भविष्यवाणी नहीं।"

RASHI = [("Aries", "मेष"), ("Taurus", "वृषभ"), ("Gemini", "मिथुन"), ("Cancer", "कर्क"), ("Leo", "सिंह"),
         ("Virgo", "कन्या"), ("Libra", "तुला"), ("Scorpio", "वृश्चिक"), ("Sagittarius", "धनु"),
         ("Capricorn", "मकर"), ("Aquarius", "कुंभ"), ("Pisces", "मीन")]
PL_HI = {"Sun": "सूर्य", "Moon": "चंद्र", "Mars": "मंगल", "Mercury": "बुध", "Jupiter": "गुरु",
         "Venus": "शुक्र", "Saturn": "शनि", "Rahu": "राहु", "Ketu": "केतु"}

# what each planet's movement is traditionally about (themes, not outcomes)
THEME = {"Sun": ("confidence, father, authority", "आत्मविश्वास, पिता, मान-सम्मान"),
         "Moon": ("mind, mother, emotions", "मन, माता, भावनाएँ"),
         "Mars": ("energy, courage, property", "ऊर्जा, साहस, भूमि"),
         "Mercury": ("speech, trade, learning", "वाणी, व्यापार, पढ़ाई"),
         "Jupiter": ("wisdom, children, blessings", "ज्ञान, संतान, आशीर्वाद"),
         "Venus": ("love, comfort, art", "प्रेम, सुख-सुविधा, कला"),
         "Saturn": ("discipline, karma, patience", "अनुशासन, कर्म, धैर्य"),
         "Rahu": ("desire, ambition, confusion", "इच्छा, महत्वाकांक्षा, भ्रम"),
         "Ketu": ("detachment, spirituality", "वैराग्य, आध्यात्म")}
EVENT_HI = {"turns retrograde": "वक्री हो रहे हैं", "turns direct": "मार्गी हो रहे हैं", "enters": "राशि बदल रहे हैं"}
REFLECT = {"turns retrograde": ("a time to review, not to rush", "समीक्षा का समय, जल्दबाज़ी नहीं"),
           "turns direct": ("stuck matters traditionally start moving", "अटके काम आगे बढ़ने का पारंपरिक संकेत"),
           "enters": ("a new chapter in this theme", "इस विषय में नया अध्याय")}
# house from rashi -> reflection theme (traditional house meanings)
HOUSE_THEME = {1: ("self and health", "स्वयं और स्वास्थ्य"), 2: ("family and savings", "परिवार और बचत"),
               3: ("courage and siblings", "साहस और भाई-बहन"), 4: ("home and mother", "घर और माता"),
               5: ("children and learning", "संतान और विद्या"), 6: ("work, debts, health habits", "काम, कर्ज़, दिनचर्या"),
               7: ("partner and business", "जीवनसाथी और साझेदारी"), 8: ("change and hidden matters", "बदलाव और गुप्त बातें"),
               9: ("luck, father, faith", "भाग्य, पिता, धर्म"), 10: ("career and reputation", "करियर और प्रतिष्ठा"),
               11: ("income and friends", "आय और मित्र"), 12: ("expenses and rest", "खर्च और विश्राम")}
DAY_PRACTICE = {"Sunday": ("offer water to the Sun at sunrise", "सूर्योदय पर सूर्य को जल अर्पित करें"),
                "Monday": ("Om Namah Shivaya, 108 times", "ॐ नमः शिवाय का 108 बार जप"),
                "Tuesday": ("Hanuman Chalisa", "हनुमान चालीसा"),
                "Wednesday": ("feed green grass to a cow", "गाय को हरी घास"),
                "Thursday": ("respect a teacher or elder, yellow daan", "गुरु/बड़ों का सम्मान, पीली वस्तु का दान"),
                "Friday": ("Sri Suktam or Lakshmi aarti", "श्री सूक्त या लक्ष्मी आरती"),
                "Saturday": ("help a worker or needy person", "किसी श्रमिक या ज़रूरतमंद की सहायता")}
VRAT_NOTE = {"Ekadashi": ("Vishnu worship, light food", "विष्णु पूजा, सात्विक भोजन"),
             "Pradosh": ("Shiva worship at dusk", "संध्या में शिव पूजा"),
             "Masik Shivratri": ("Shiva jaap at night", "रात्रि में शिव जप"),
             "Amavasya": ("remember ancestors, daan", "पितरों का स्मरण, दान"),
             "Purnima": ("Satyanarayan katha, charity", "सत्यनारायण कथा, दान"),
             "Sankashti Chaturthi": ("Ganesh worship, moonrise", "गणेश पूजा, चंद्रोदय")}


def sky(when: datetime):
    T = _planet_longitudes(swe.julday(when.year, when.month, when.day, 6.5), swe.SIDM_LAHIRI, False)
    return {p: int(T[p][0] // 30) for p in T}


def weekly(start: datetime, lat=28.6139, lon=77.2090) -> dict:
    end = start + timedelta(days=7)
    moves = [m for m in ingress_and_stations(start, days=7) if m["when"] < end.date().isoformat()]
    vr = [v for y, mo in {(start.year, start.month), (end.year, end.month)} for v in vrat_days(y, mo, lat, lon)
          if start.date().isoformat() <= v["date"] < end.date().isoformat()]
    days = []
    for k in range(7):
        d = start + timedelta(days=k)
        p = panchang(d, lat, lon)
        days.append({"date": d.date().isoformat(), "vara": p["vara"], "vara_hi": p["vara_hi"],
                     "tithi": f'{p["paksha"]} {p["tithi"]}', "tithi_hi": f'{p["paksha_hi"]} {p["tithi_hi"]}',
                     "nakshatra": p["nakshatra"], "practice": DAY_PRACTICE.get(p["vara"], ("", ""))})
    S = sky(start + timedelta(days=3))
    rashi = []
    for i, (en, hi) in enumerate(RASHI):
        hj = (S["Jupiter"] - i) % 12 + 1
        hs = (S["Saturn"] - i) % 12 + 1
        rashi.append({"rashi": en, "rashi_hi": hi,
                      "en": f"Jupiter lights up {HOUSE_THEME[hj][0]}; Saturn asks patience in {HOUSE_THEME[hs][0]}.",
                      "hi": f"गुरु {HOUSE_THEME[hj][1]} पर कृपा दृष्टि; शनि {HOUSE_THEME[hs][1]} में धैर्य मांगते हैं।"})
    return {"week": f"{start.date()} to {(end - timedelta(days=1)).date()}", "moves": moves, "vrat": vr,
            "days": days, "rashi": rashi}


def script(w: dict) -> str:
    L = [f"WEEKLY REEL SCRIPT / साप्ताहिक रील  ({w['week']})", ""]
    if w["moves"]:
        m = w["moves"][0]
        th = THEME.get(m["planet"], ("", ""))
        ev = m["event"].split()[0] if m["event"].startswith("enters") else m["event"]
        ev_key = "enters" if m["event"].startswith("enters") else m["event"]
        L += ["HOOK (0-3s)",
              f"  EN: This week {m['planet']} {m['event']} on {m['when']}. Here's what the tradition says.",
              f"  HI: इस हफ़्ते {m['when']} को {PL_HI.get(m['planet'], m['planet'])} {EVENT_HI.get(ev_key, '')}। परंपरा क्या कहती है, जानिए।", ""]
        L += ["BEAT 1 - THE SKY"]
        for m in w["moves"]:
            th = THEME.get(m["planet"], ("", "")); k = "enters" if m["event"].startswith("enters") else m["event"]
            r = REFLECT.get(k, ("", ""))
            L += [f"  EN: {m['when']}: {m['planet']} {m['event']} - theme: {th[0]}; {r[0]}.",
                  f"  HI: {m['when']}: {PL_HI.get(m['planet'], m['planet'])} {EVENT_HI.get(k, '')} - विषय: {th[1]}; {r[1]}।"]
    else:
        L += ["HOOK (0-3s)", "  EN: A calm sky this week - the perfect time to build habits.",
              "  HI: इस हफ़्ते आकाश शांत है - अच्छी आदतें बनाने का समय।"]
    L += ["", "BEAT 2 - SACRED DAYS"]
    for v in w["vrat"] or [{"date": "-", "vrat": "none"}]:
        n = VRAT_NOTE.get(v["vrat"], ("", ""))
        L += [f"  {v['date']} {v['vrat']}: {n[0]} / {n[1]}"]
    L += ["", "BEAT 3 - ONE SMALL PRACTICE A DAY"]
    for d in w["days"]:
        L += [f"  {d['vara']} ({d['date']}): {d['practice'][0]} / {d['vara_hi']}: {d['practice'][1]}"]
    L += ["", "CTA",
          "  EN: Comment your rashi and I'll send you this week's reflection.",
          "  HI: अपनी राशि कमेंट करें, इस हफ़्ते का संदेश आपको भेजेंगे।",
          f"  On-screen: {DISCLAIMER_EN} / {DISCLAIMER_HI}", "",
          "RASHI LINES (for carousel / DM replies)"]
    for r in w["rashi"]:
        L += [f"  {r['rashi']} / {r['rashi_hi']}: {r['en']} | {r['hi']}"]
    return "\n".join(L)


if __name__ == "__main__":
    s = datetime.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else datetime.now()
    print(script(weekly(s)))
