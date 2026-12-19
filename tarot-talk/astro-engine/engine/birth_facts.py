"""Birth facts for the coded 'nakshatra' domain (birth star, pada, tithi, vara, yoga, karana, paksha, gana, yoni,
lunar month) and the FullChart the coded natal conditions run on (part 6 of the career audit).

Facts we cannot compute exactly are left out, so a rule that needs them stays Unknown (never True or False):
samvatsara (the sixty-year cycle has two reckonings and a start date that varies by region), the native's sex,
and anything observed (twilight, sankranti, a parent's star).
"""
from __future__ import annotations

from datetime import datetime, timedelta

import swisseph as swe

NAKS = ["Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra", "Punarvasu", "Pushya", "Ashlesha",
        "Magha", "Purva Phalguni", "Uttara Phalguni", "Hasta", "Chitra", "Swati", "Vishakha", "Anuradha",
        "Jyeshtha", "Mula", "Purva Ashadha", "Uttara Ashadha", "Shravana", "Dhanishta", "Shatabhisha",
        "Purva Bhadrapada", "Uttara Bhadrapada", "Revati"]
SPAN = 360 / 27
# Gana and yoni of each birth star (standard kuta tables, e.g. Muhurta Chintamani 6)
GANA = ["Deva", "Manushya", "Rakshasa", "Manushya", "Deva", "Manushya", "Deva", "Deva", "Rakshasa", "Rakshasa",
        "Manushya", "Manushya", "Deva", "Rakshasa", "Deva", "Rakshasa", "Deva", "Rakshasa", "Rakshasa", "Manushya",
        "Manushya", "Deva", "Rakshasa", "Rakshasa", "Manushya", "Manushya", "Deva"]
YONI = ["Ashva", "Gaja", "Aja", "Sarpa", "Sarpa", "Shvana", "Marjara", "Aja", "Marjara", "Mushaka", "Mushaka",
        "Pashu", "Mahisha", "Vyaghra", "Mahisha", "Vyaghra", "Mriga", "Mriga", "Shvana", "Vanara", "Nakula",
        "Vanara", "Simha", "Ashva", "Simha", "Pashu", "Gaja"]
# amanta lunar month: named by the Sun's sidereal sign at the new moon that begins it (Pisces -> Chaitra)
MONTH_BY_SUN = ["Vaishakha", "Jyeshtha", "Ashadha", "Shravana", "Bhadrapada", "Ashvin", "Kartika", "Margashirsha",
                "Pausha", "Magha", "Phalguna", "Chaitra"]
ALIAS = {"dhanishtha": "dhanishta", "variyan": "variyana", "ashvina": "ashvin"}


def norm(x) -> str:
    s = str(x).strip().lower()
    return ALIAS.get(s, s)


def _sid(jd, body):
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    return swe.calc_ut(jd, body, swe.FLG_SIDEREAL)[0][0]


def _jd(b) -> float:
    t = datetime(b.year, b.month, b.day, b.hour, b.minute, int(b.second)) - timedelta(hours=b.tz_hours)
    return swe.julday(t.year, t.month, t.day, t.hour + t.minute / 60 + t.second / 3600)


def facts(b) -> dict:
    import daily
    jd = _jd(b)
    sun, moon = _sid(jd, swe.SUN), _sid(jd, swe.MOON)
    el = (moon - sun) % 360
    t = int(el // 12)
    k = int(el // 6)
    kar = "Kimstughna" if k == 0 else ["Shakuni", "Chatushpada", "Naga"][k - 57] if k >= 57 else daily.KARANA_MOV[(k - 1) % 7]
    nk = int(moon // SPAN)
    # vara runs from sunrise to sunrise
    day = datetime(b.year, b.month, b.day)
    try:            # review 3: no sunrise (polar day/night) -> vara and day/night birth are Unknown, never guessed
        p = daily.panchang(day, b.lat, b.lon, b.tz_hours)
        if jd < p["_rise_jd"]:
            p = daily.panchang(day - timedelta(days=1), b.lat, b.lon, b.tz_hours)
        if not p.get("_rise_jd") or not p.get("_set_jd"):
            raise ValueError("no sunrise")
        day_birth, vara = p["_rise_jd"] <= jd < p["_set_jd"], p["vara"]
    except Exception:
        day_birth, vara = None, None
    # previous new moon: step back to el = 0
    j = jd - el / 12.19
    for _ in range(6):
        e = (_sid(j, swe.MOON) - _sid(j, swe.SUN) + 180) % 360 - 180
        j -= e / 12.19
    month = MONTH_BY_SUN[int(_sid(j, swe.SUN) // 30)]
    # review 3: the amanta name; in the dark half the purnimanta (north Indian) name is the next month, and in an
    # adhika (leap) month the Sun does not change sign between new moons. In those cases the month is Unknown.
    j2 = j + 29.53
    for _ in range(6):
        e = (_sid(j2, swe.MOON) - _sid(j2, swe.SUN) + 180) % 360 - 180
        j2 -= e / 12.19
    adhika = int(_sid(j2, swe.SUN) // 30) == int(_sid(j, swe.SUN) // 30)
    month_any = None if (t >= 15 or adhika) else month
    return {"nakshatra": NAKS[nk], "pada": str(int((moon % SPAN) // (SPAN / 4)) + 1), "tithi": t + 1,
            "paksha": "shukla" if t < 15 else "krishna", "yoga": daily.YOGAS[int(((sun + moon) % 360) // SPAN)],
            "karana": kar, "vara": vara, "gana": GANA[nk], "yoni": YONI[nk], "lunar_month": month_any,
            "month": month_any, "lunar_month_amanta": None if adhika else month,
            "time": None if day_birth is None else "day" if day_birth else "night", "_day_birth": day_birth}


def facts_match(cond: dict, F: dict):
    """coded_eval.facts_match with spelling variants folded (Dhanishtha/Dhanishta, Variyan/Variyana).
    A fact we do not have -> None (Unknown)."""
    if not isinstance(cond, dict):
        return None
    for k, want in cond.items():
        if k == "any":
            rs = [facts_match(x, F) for x in want]
            return True if any(r is True for r in rs) else (None if any(r is None for r in rs) else False)
        if k not in F or k.startswith("_") or F[k] is None:
            return None
        have = norm(F[k])
        ws = {norm(w) for w in (want if isinstance(want, list) else [want])}
        if have not in ws:
            return False
    return True


def full_chart(b):
    """coded_eval.FullChart for this birth, with day/night birth and vara filled in (sex stays unknown)."""
    from chart import vedic_chart
    import coded_eval as CE
    F = facts(b)
    v = vedic_chart(b)
    return CE.FullChart.from_vedic(v, female=None, day_birth=F["_day_birth"], vara=F["vara"]), F
