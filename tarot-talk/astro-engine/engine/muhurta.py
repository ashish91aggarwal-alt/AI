"""Muhurta finder for common events + remedy start timing.
Nakshatra lists follow the common Muhurta Chintamani tradition (labelled
'traditional'); personal checks use tarabala and chandrabala."""
from __future__ import annotations

from datetime import datetime, timedelta

from daily import panchang, TARA_SCORE, CHANDRA_GOOD, limbs
from chart import BirthData, vedic_chart, NAK_SPAN, SIGNS
from transits import combust_check
from strength import WEEKDAY_LORD

EVENT_NAK = {
    "marriage": {"Rohini", "Mrigashira", "Magha", "Uttara Phalguni", "Hasta", "Swati",
                 "Anuradha", "Mula", "Uttara Ashadha", "Uttara Bhadrapada", "Revati"},
    "griha_pravesh": {"Rohini", "Mrigashira", "Uttara Phalguni", "Chitra", "Anuradha",
                      "Uttara Ashadha", "Uttara Bhadrapada", "Revati"},
    "travel": {"Ashwini", "Mrigashira", "Punarvasu", "Pushya", "Hasta", "Anuradha",
               "Shravana", "Dhanishta", "Revati"},
    "business_start": {"Ashwini", "Rohini", "Pushya", "Hasta", "Chitra", "Anuradha",
                       "Uttara Phalguni", "Uttara Ashadha", "Uttara Bhadrapada", "Revati"},
    "vehicle_purchase": {"Ashwini", "Rohini", "Mrigashira", "Punarvasu", "Pushya", "Hasta",
                         "Chitra", "Swati", "Anuradha", "Shravana", "Dhanishta", "Revati"},
    "study_start": {"Ashwini", "Punarvasu", "Pushya", "Hasta", "Chitra", "Swati",
                    "Shravana", "Dhanishta", "Shatabhisha", "Revati"},
}
EVENT_HI = {"marriage": "विवाह", "griha_pravesh": "गृह प्रवेश", "travel": "यात्रा",
            "business_start": "व्यापार आरंभ", "vehicle_purchase": "वाहन खरीद",
            "study_start": "विद्यारंभ"}
RIKTA = {"Chaturthi", "Navami", "Chaturdashi", "Amavasya"}
AVOID_WEEKDAY = {"marriage": {"Tuesday", "Saturday"}, "griha_pravesh": {"Tuesday", "Sunday"}}


def _personal(b: BirthData, p: dict):
    nm = next(x for x in vedic_chart(b)["planets"] if x["name"] == "Moon")
    tara = (p["nakshatra_no"] - nm["nakshatra_no"]) % 9
    ch = (SIGNS.index(p["moon_sign"]) - int(nm["longitude"] // 30)) % 12 + 1
    return TARA_SCORE[tara] > 0 or tara == 0, ch in CHANDRA_GOOD


def find_muhurta(event: str, people: list, start: datetime, days=60,
                 lat=28.6139, lon=77.2090, tz=5.5, limit=8) -> dict:
    out, rejected, near = [], {}, []
    MINOR = {"yoga", "chandrabala", "weekday"}
    d = start
    for _ in range(days):
        p = panchang(d, lat, lon, tz)
        why = []
        if p["nakshatra"] not in EVENT_NAK[event]:
            why.append("nakshatra")
        if p["tithi"] in RIKTA or p["tithi"] == "Purnima" and event == "travel":
            why.append("tithi")
        if p["yoga_bad"]:
            why.append("yoga")
        if p["bhadra"]:
            why.append("bhadra")
        if p["vara"] in AVOID_WEEKDAY.get(event, set()):
            why.append("weekday")
        if event in ("marriage", "griha_pravesh"):
            c = combust_check(d + timedelta(hours=12))
            if c["jupiter_combust"] or c["venus_combust"]:
                why.append("guru/shukra asta")
        if p["panchaka"] and event in ("griha_pravesh", "travel"):
            why.append("panchaka")
        import notes_layer as NL
        from daily import _sun_moon
        sun_l, moon_l, _ = _sun_moon(p["_rise_jd"] + 3 / 24)
        py = NL.panchang_yogas(p["_wd"], moon_l, sun_l, p["tithi_no"])
        names = {y["yoga"] for y in py}
        if names & {"Yamaghanta", "Jwalamukhi"}:
            why.append("yamaghanta/jwalamukhi")
        special = sorted(names & {"Amrit siddhi", "Ravi yoga"})
        for b in people:
            t_ok, c_ok = _personal(b, p)
            if not t_ok:
                why.append("tarabala")
            if not c_ok:
                why.append("chandrabala")
        if why:
            for w in set(why):
                rejected[w] = rejected.get(w, 0) + 1
            if len(set(why)) == 1 and set(why) <= MINOR and len(near) < limit:
                near.append({"date": p["date"], "vara": p["vara"], "nakshatra": p["nakshatra"],
                             "only_issue": why[0]})
        else:
            rk, yg = p["rahu_kaal"], p["yamaganda"]
            wins = [c for c in p["choghadiya"] if c["slot"] == "day" and c["quality"] == "good"
                    and not any(c["start"] < a["end"] and c["end"] > a["start"] for a in (rk, yg))]
            if wins:
                out.append({"date": p["date"], "vara": p["vara"], "tithi": f"{p['paksha']} {p['tithi']}",
                            "nakshatra": p["nakshatra"], "special_yogas": special,
                            "windows": [f"{w['start']:%H:%M}-{w['end']:%H:%M} {w['name']}" for w in wins]})
                if len(out) >= limit:
                    break
        d += timedelta(days=1)
    return {"event": event, "event_hi": EVENT_HI[event], "dates": out,
            "second_best_dates": near,
            "days_rejected_by_reason": rejected,
            "note": "shortlist only - final muhurta lagna to be fixed by the consultant",
            "source": "Muhurta Chintamani tradition", "status": "traditional lists"}


def remedy_timing(b: BirthData, planet: str, start: datetime, days=30,
                  lat=28.6139, lon=77.2090, tz=5.5) -> dict:
    """Start a planet's remedy on its weekday, in its hora, Shukla paksha,
    good tarabala, outside Rahu kaal."""
    wd = {"Rahu": "Saturn", "Ketu": "Tuesday"}.get(planet)
    lord = planet if planet in WEEKDAY_LORD else ("Saturn" if planet == "Rahu" else "Mars")
    d = start
    for _ in range(days):
        p = panchang(d, lat, lon, tz)
        if p["vara_lord"] == lord and p["paksha"] == "Shukla":
            t_ok, _ = _personal(b, p)
            if t_ok:
                rk = p["rahu_kaal"]
                horas = [h for h in p["horas"][:12] if h["lord"] == lord
                         and not (h["start"] < rk["end"] and h["end"] > rk["start"])]
                if horas:
                    h = horas[0]
                    return {"planet": planet, "date": p["date"], "vara": p["vara"],
                            "time": f"{h['start']:%H:%M}-{h['end']:%H:%M} ({lord} hora)",
                            "why": "planet's weekday, its hora, Shukla paksha, good tarabala"}
        d += timedelta(days=1)
    return {"planet": planet, "date": None, "why": f"no ideal day in {days} days; use the planet's weekday at sunrise"}
