"""Today's panchang for a place: tithi, vara, nakshatra, yoga, karana, sunrise/sunset, Rahu kaal, Yamaganda,
Gulika kaal, abhijit and the choghadiya list. Wraps daily.panchang (day limbs at sunrise, the kaal parts and
choghadiya) and daily.limbs (the limbs at the asked moment); nothing is recomputed here.

    today(lat, lon, tz=5.5, when=None) -> {"date", "when", "at_sunrise", "now", "sunrise", "sunset", "rahu_kaal",
        "yamaganda", "gulika_kaal", "abhijit", "choghadiya", "choghadiya_now", "lines", "src"}

Times are local (tz hours) as "HH:MM" strings; `when` is a local datetime (default: now in tz).
"""
from __future__ import annotations

import os
import sys
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (HERE, os.path.join(HERE, "..", "rules")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import daily as D  # noqa: E402
from chart_facts import line  # noqa: E402

YOGA_HI = ["विष्कुंभ", "प्रीति", "आयुष्मान", "सौभाग्य", "शोभन", "अतिगंड", "सुकर्मा", "धृति", "शूल", "गंड", "वृद्धि", "ध्रुव", "व्याघात",
           "हर्षण", "वज्र", "सिद्धि", "व्यतीपात", "वरीयान", "परिघ", "शिव", "सिद्ध", "साध्य", "शुभ", "शुक्ल", "ब्रह्म", "इंद्र", "वैधृति"]
KARANA_HI = {"Bava": "बव", "Balava": "बालव", "Kaulava": "कौलव", "Taitila": "तैतिल", "Gara": "गर", "Vanija": "वणिज", "Vishti": "विष्टि (भद्रा)",
             "Kimstughna": "किंस्तुघ्न", "Shakuni": "शकुनि", "Chatushpada": "चतुष्पद", "Naga": "नाग"}
Q_EN = {"good": "good", "bad": "avoid for new starts", "neutral": "neutral"}
Q_HI = {"good": "शुभ", "bad": "नए काम के लिए टालें", "neutral": "सामान्य"}


def _t(x: datetime) -> str:
    return x.strftime("%H:%M")


def _span(p: dict) -> dict:
    return {"start": _t(p["start"]), "end": _t(p["end"])}


def _limbs(lm: dict) -> dict:
    yi = D.YOGAS.index(lm["yoga"])
    return {"tithi": lm["tithi"], "tithi_hi": lm["tithi_hi"], "tithi_no": lm["tithi_no"], "paksha": lm["paksha"], "paksha_hi": lm["paksha_hi"],
            "nakshatra": lm["nakshatra"], "nakshatra_hi": lm["nakshatra_hi"], "yoga": lm["yoga"], "yoga_hi": YOGA_HI[yi],
            "yoga_bad": lm["yoga_bad"], "karana": lm["karana"], "karana_hi": KARANA_HI.get(lm["karana"], lm["karana"]),
            "bhadra": lm["bhadra"], "moon_sign": lm["moon_sign"]}


def today(lat: float, lon: float, tz: float = 5.5, when: datetime | None = None) -> dict:
    when = when or (datetime.now(timezone.utc).replace(tzinfo=None) + timedelta(hours=tz))
    p = D.panchang(when, lat, lon, tz)
    if when < p["sunrise"]:                      # before sunrise the Hindu day is still the previous one
        p = D.panchang(when - timedelta(days=1), lat, lon, tz)
    at_rise = _limbs(p)
    now = _limbs(D.limbs(D._jd(when, tz)))
    chog = [{"slot": c["slot"], "name": c["name"], "name_hi": c["name_hi"], "quality": c["quality"], **_span(c)} for c in p["choghadiya"]]
    cur = next((c for c, raw in zip(chog, p["choghadiya"]) if raw["start"] <= when < raw["end"]), None)
    out = {"date": p["date"], "when": when.strftime("%Y-%m-%d %H:%M"), "tz": tz, "vara": p["vara"], "vara_hi": p["vara_hi"], "vara_lord": p["vara_lord"],
           "at_sunrise": at_rise, "now": now, "sunrise": _t(p["sunrise"]), "sunset": _t(p["sunset"]),
           "tithi_ends": p["tithi_ends"].strftime("%Y-%m-%d %H:%M"), "nakshatra_ends": p["nakshatra_ends"].strftime("%Y-%m-%d %H:%M"),
           "rahu_kaal": _span(p["rahu_kaal"]), "yamaganda": _span(p["yamaganda"]), "gulika_kaal": _span(p["gulika_kaal"]),
           "abhijit": {**_span(p["abhijit"]), "note": p["abhijit"]["note"]}, "panchaka": p["panchaka"],
           "choghadiya": chog, "choghadiya_now": cur, "src": "daily.panchang + daily.limbs (Lahiri, sunrise-based day)"}
    n = now
    L = []
    L.append(line(f"{p['date']}, {p['vara']}: {n['paksha']} {n['tithi']} tithi (till {out['tithi_ends'][11:]}), {n['nakshatra']} nakshatra "
                  f"(till {out['nakshatra_ends'][11:]}), {n['yoga']} yoga, {n['karana']} karana.",
                  f"{p['date']}, {p['vara_hi']}: {n['paksha_hi']} {n['tithi_hi']} तिथि ({out['tithi_ends'][11:]} तक), {n['nakshatra_hi']} नक्षत्र "
                  f"({out['nakshatra_ends'][11:]} तक), {n['yoga_hi']} योग, {n['karana_hi']} करण।", "daily.panchang / daily.limbs"))
    L.append(line(f"Sunrise {out['sunrise']}, sunset {out['sunset']}.", f"सूर्योदय {out['sunrise']}, सूर्यास्त {out['sunset']}।", "daily.panchang (Swiss Ephemeris rise/set)"))
    L.append(line(f"Rahu kaal {out['rahu_kaal']['start']}-{out['rahu_kaal']['end']}, Yamaganda {out['yamaganda']['start']}-{out['yamaganda']['end']}, "
                  f"Gulika kaal {out['gulika_kaal']['start']}-{out['gulika_kaal']['end']}: avoid new starts in these.",
                  f"राहु काल {out['rahu_kaal']['start']}-{out['rahu_kaal']['end']}, यमगंड {out['yamaganda']['start']}-{out['yamaganda']['end']}, "
                  f"गुलिक काल {out['gulika_kaal']['start']}-{out['gulika_kaal']['end']}: इनमें नया काम शुरू न करें।", "daily.RAHU_KAAL/YAMAGANDA/GULIKA_KAAL (eighths of the day)"))
    ab = out["abhijit"]
    L.append(line(f"Abhijit muhurta {ab['start']}-{ab['end']}" + (" (traditionally not used on Wednesday)." if ab["note"] else "."),
                  f"अभिजीत मुहूर्त {ab['start']}-{ab['end']}" + (" (बुधवार को परंपरा से नहीं लेते)।" if ab["note"] else "।"), "daily.panchang abhijit (8th of 15 day muhurtas)"))
    good = [c for c in chog if c["slot"] == "day" and c["quality"] == "good"]
    if good:
        L.append(line("Good choghadiya today: " + ", ".join(f"{c['name']} {c['start']}-{c['end']}" for c in good) + ".",
                      "आज के शुभ चौघड़िया: " + ", ".join(f"{c['name_hi']} {c['start']}-{c['end']}" for c in good) + "।", "daily.panchang choghadiya"))
    if cur:
        L.append(line(f"Now: {cur['name']} choghadiya ({Q_EN[cur['quality']]}) till {cur['end']}.",
                      f"अभी: {cur['name_hi']} चौघड़िया ({Q_HI[cur['quality']]}) {cur['end']} तक।", "daily.panchang choghadiya"))
    if n["bhadra"]:
        L.append(line("Bhadra (Vishti karana) is running now: avoid new starts till it ends.", "अभी भद्रा (विष्टि करण) है: इसके खत्म होने तक नया काम शुरू न करें।", "daily.limbs karana"))
    out["lines"] = L
    return out


if __name__ == "__main__":
    r = today(28.6139, 77.2090, 5.5, datetime(2026, 12, 15, 10, 30))
    for l_ in r["lines"]:
        print(l_["en"], "|", l_["hi"])
