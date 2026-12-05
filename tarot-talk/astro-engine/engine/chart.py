"""
Astrology calculation engine (no AI): Vedic (Parashari), KP and Lal Kitab.

Uses Swiss Ephemeris (built-in Moshier ephemeris, ~1 arc-second accuracy,
no data files needed). All maths here is deterministic and testable.

Conventions (documented so every answer is traceable):
- Vedic: sidereal zodiac, Lahiri (Chitrapaksha) ayanamsa, whole-sign houses
  from the lagna sign. Rahu = mean node by default (most Indian software),
  true node optional. Ketu = Rahu + 180.
- KP: KP (Krishnamurti) ayanamsa, Placidus cusps, star/sub/sub-sub lords
  from Vimshottari proportions.
- Lal Kitab: fixed house chart - lagna is always house 1 (Aries position);
  each planet goes to its whole-sign house from lagna; signs are ignored.
- Vimshottari year = 365.25 days (configurable).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, asdict, field
from datetime import datetime, timedelta, timezone

import swisseph as swe

FLAGS = swe.FLG_MOSEPH | swe.FLG_SPEED

SIGNS = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra",
         "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]
SIGNS_HI = ["मेष", "वृषभ", "मिथुन", "कर्क", "सिंह", "कन्या", "तुला",
            "वृश्चिक", "धनु", "मकर", "कुंभ", "मीन"]

PLANETS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn",
           "Rahu", "Ketu"]
PLANETS_HI = {"Sun": "सूर्य", "Moon": "चंद्र", "Mars": "मंगल",
              "Mercury": "बुध", "Jupiter": "गुरु", "Venus": "शुक्र",
              "Saturn": "शनि", "Rahu": "राहु", "Ketu": "केतु",
              "Lagna": "लग्न"}
SWE_ID = {"Sun": swe.SUN, "Moon": swe.MOON, "Mars": swe.MARS,
          "Mercury": swe.MERCURY, "Jupiter": swe.JUPITER,
          "Venus": swe.VENUS, "Saturn": swe.SATURN}

NAKSHATRAS = ["Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira",
              "Ardra", "Punarvasu", "Pushya", "Ashlesha", "Magha",
              "Purva Phalguni", "Uttara Phalguni", "Hasta", "Chitra",
              "Swati", "Vishakha", "Anuradha", "Jyeshtha", "Mula",
              "Purva Ashadha", "Uttara Ashadha", "Shravana", "Dhanishta",
              "Shatabhisha", "Purva Bhadrapada", "Uttara Bhadrapada",
              "Revati"]
NAKSHATRAS_HI = ["अश्विनी", "भरणी", "कृत्तिका", "रोहिणी", "मृगशिरा", "आर्द्रा",
                 "पुनर्वसु", "पुष्य", "आश्लेषा", "मघा", "पूर्वा फाल्गुनी",
                 "उत्तरा फाल्गुनी", "हस्त", "चित्रा", "स्वाती", "विशाखा",
                 "अनुराधा", "ज्येष्ठा", "मूल", "पूर्वाषाढ़ा", "उत्तराषाढ़ा",
                 "श्रवण", "धनिष्ठा", "शतभिषा", "पूर्वा भाद्रपद",
                 "उत्तरा भाद्रपद", "रेवती"]

# Vimshottari order and years (BPHS ch. on Vimshottari dasha)
DASHA_ORDER = ["Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter",
               "Saturn", "Mercury"]
DASHA_YEARS = {"Ketu": 7, "Venus": 20, "Sun": 6, "Moon": 10, "Mars": 7,
               "Rahu": 18, "Jupiter": 16, "Saturn": 19, "Mercury": 17}
NAK_SPAN = 360 / 27          # 13°20'
PADA_SPAN = NAK_SPAN / 4     # 3°20'

SIGN_LORD = ["Mars", "Venus", "Mercury", "Moon", "Sun", "Mercury", "Venus",
             "Mars", "Jupiter", "Saturn", "Saturn", "Jupiter"]
# Exaltation / debilitation signs (BPHS). Rahu/Ketu follow the common
# Taurus/Scorpio convention; texts differ, flagged in output.
EXALT = {"Sun": 0, "Moon": 1, "Mars": 9, "Mercury": 5, "Jupiter": 3,
         "Venus": 11, "Saturn": 6, "Rahu": 1, "Ketu": 7}
OWN = {"Sun": [4], "Moon": [3], "Mars": [0, 7], "Mercury": [2, 5],
       "Jupiter": [8, 11], "Venus": [1, 6], "Saturn": [9, 10]}
MOOLA = {"Sun": 4, "Moon": 1, "Mars": 0, "Mercury": 5, "Jupiter": 8,
         "Venus": 6, "Saturn": 10}


def norm(x: float) -> float:
    return x % 360.0


def dms(x: float) -> str:
    d = int(x)
    m_f = (x - d) * 60
    m = int(m_f)
    s = round((m_f - m) * 60)
    if s == 60:
        s, m = 0, m + 1
    if m == 60:
        m, d = 0, d + 1
    return f"{d}°{m:02d}'{s:02d}\""


def nakshatra_info(lon: float) -> dict:
    idx = int(lon // NAK_SPAN)
    within = lon - idx * NAK_SPAN
    return {"nakshatra": NAKSHATRAS[idx], "nakshatra_hi": NAKSHATRAS_HI[idx],
            "nakshatra_no": idx + 1, "pada": int(within // PADA_SPAN) + 1,
            "nak_lord": DASHA_ORDER[idx % 9]}


def kp_lords(lon: float) -> dict:
    """Sign lord, star lord, sub lord, sub-sub lord (KP)."""
    idx = int(lon // NAK_SPAN)
    star = DASHA_ORDER[idx % 9]
    pos = lon - idx * NAK_SPAN

    def split(start_lord, span, offset):
        i0 = DASHA_ORDER.index(start_lord)
        acc = 0.0
        for k in range(9):
            lord = DASHA_ORDER[(i0 + k) % 9]
            part = span * DASHA_YEARS[lord] / 120
            if offset < acc + part - 1e-12 or k == 8:
                return lord, part, offset - acc
            acc += part

    sub, sub_span, sub_off = split(star, NAK_SPAN, pos)
    subsub, _, _ = split(sub, sub_span, sub_off)
    return {"sign_lord": SIGN_LORD[int(lon // 30)], "star_lord": star,
            "sub_lord": sub, "sub_sub_lord": subsub}


def dignity(planet: str, sign: int) -> str:
    if planet in EXALT:
        if sign == EXALT[planet]:
            return "exalted"
        if sign == (EXALT[planet] + 6) % 12:
            return "debilitated"
    if planet in MOOLA and sign == MOOLA[planet]:
        return "moolatrikona_sign"
    if sign in OWN.get(planet, []):
        return "own"
    return ""


def navamsa_sign(lon: float) -> int:
    return int(lon // (30 / 9)) % 12


@dataclass
class BirthData:
    year: int
    month: int
    day: int
    hour: int
    minute: int
    tz_hours: float          # e.g. 5.5 for IST
    lat: float               # north +
    lon: float               # east +
    second: float = 0
    place: str = ""
    true_node: bool = False

    def utc(self) -> datetime:
        local = datetime(self.year, self.month, self.day, self.hour,
                         self.minute, int(self.second))
        return local - timedelta(hours=self.tz_hours)

    def jd_ut(self) -> float:
        u = self.utc()
        return swe.julday(u.year, u.month, u.day,
                          u.hour + u.minute / 60 + u.second / 3600)


def _planet_longitudes(jd: float, sid_mode: int, true_node: bool) -> dict:
    swe.set_sid_mode(sid_mode)
    flags = FLAGS | swe.FLG_SIDEREAL
    out = {}
    for p, pid in SWE_ID.items():
        r, _ = swe.calc_ut(jd, pid, flags)
        out[p] = (norm(r[0]), r[3])
    node = swe.TRUE_NODE if true_node else swe.MEAN_NODE
    r, _ = swe.calc_ut(jd, node, flags)
    out["Rahu"] = (norm(r[0]), r[3])
    out["Ketu"] = (norm(r[0] + 180), r[3])
    return out


def vimshottari(moon_lon: float, birth_utc: datetime, year_days=365.25,
                levels=2) -> dict:
    idx = int(moon_lon // NAK_SPAN)
    lord = DASHA_ORDER[idx % 9]
    frac_done = (moon_lon - idx * NAK_SPAN) / NAK_SPAN
    balance_years = DASHA_YEARS[lord] * (1 - frac_done)
    # start of the birth mahadasha (in the past)
    start = birth_utc - timedelta(days=DASHA_YEARS[lord] * frac_done * year_days)

    def sub_periods(parent, p_start, p_years, depth):
        res = []
        i0 = DASHA_ORDER.index(parent)
        t = p_start
        for k in range(9):
            l = DASHA_ORDER[(i0 + k) % 9]
            yrs = p_years * DASHA_YEARS[l] / 120
            end = t + timedelta(days=yrs * year_days)
            item = {"lord": l, "start": t.date().isoformat(),
                    "end": end.date().isoformat()}
            if depth > 1:
                item["sub"] = sub_periods(l, t, yrs, depth - 1)
            res.append(item)
            t = end
        return res

    i0 = DASHA_ORDER.index(lord)
    t = start
    mds = []
    for k in range(9):
        l = DASHA_ORDER[(i0 + k) % 9]
        yrs = DASHA_YEARS[l]
        end = t + timedelta(days=yrs * year_days)
        item = {"lord": l, "start": t.date().isoformat(),
                "end": end.date().isoformat()}
        if levels > 1:
            item["sub"] = sub_periods(l, t, yrs, levels - 1)
        mds.append(item)
        t = end
    y = int(balance_years)
    m = int((balance_years - y) * 12)
    d = int(((balance_years - y) * 12 - m) * 30)
    return {"birth_dasha_lord": lord,
            "balance_at_birth": f"{y}y {m}m {d}d",
            "balance_years": round(balance_years, 4),
            "mahadashas": mds}


def current_dasha(dasha: dict, on: str) -> list[str]:
    chain, level = [], dasha["mahadashas"]
    while level:
        hit = next((x for x in level if x["start"] <= on < x["end"]), None)
        if not hit:
            break
        chain.append(hit["lord"])
        level = hit.get("sub")
    return chain


def vedic_chart(b: BirthData) -> dict:
    jd = b.jd_ut()
    lons = _planet_longitudes(jd, swe.SIDM_LAHIRI, b.true_node)
    ayan = swe.get_ayanamsa_ut(jd)
    _, ascmc = swe.houses_ex(jd, b.lat, b.lon, b"P", swe.FLG_SIDEREAL)
    asc = norm(ascmc[0])
    asc_sign = int(asc // 30)

    def body(name, lon, speed=None):
        s = int(lon // 30)
        d = {"name": name, "name_hi": PLANETS_HI[name],
             "longitude": round(lon, 6), "sign": SIGNS[s], "sign_hi": SIGNS_HI[s],
             "degree_in_sign": dms(lon - s * 30),
             "house": (s - asc_sign) % 12 + 1,
             "navamsa": SIGNS[navamsa_sign(lon)],
             **nakshatra_info(lon)}
        if speed is not None:
            d["retrograde"] = speed < 0 if name not in ("Rahu", "Ketu") else True
            d["dignity"] = dignity(name, s)
        return d

    planets = [body(p, lons[p][0], lons[p][1]) for p in PLANETS]
    # combustion (degrees from Sun; common classical orbs)
    orb = {"Moon": 12, "Mars": 17, "Mercury": 14, "Jupiter": 11,
           "Venus": 10, "Saturn": 15}
    sun = lons["Sun"][0]
    for p in planets:
        if p["name"] in orb:
            sep = abs((lons[p["name"]][0] - sun + 180) % 360 - 180)
            o = orb[p["name"]]
            if p["name"] == "Mercury" and p["retrograde"]:
                o = 12
            if p["name"] == "Venus" and p["retrograde"]:
                o = 8
            p["combust"] = sep < o

    houses = []
    for h in range(12):
        s = (asc_sign + h) % 12
        houses.append({"house": h + 1, "sign": SIGNS[s], "sign_hi": SIGNS_HI[s],
                       "lord": SIGN_LORD[s],
                       "occupants": [p["name"] for p in planets
                                     if p["house"] == h + 1]})
    moon = lons["Moon"][0]
    dasha = vimshottari(moon, b.utc().replace(tzinfo=None))
    return {"system": "Vedic (Parashari)",
            "settings": {"ayanamsa": "Lahiri", "ayanamsa_value": dms(ayan),
                         "houses": "whole sign",
                         "node": "true" if b.true_node else "mean"},
            "lagna": body("Lagna", asc),
            "planets": planets, "houses": houses,
            "moon_sign": SIGNS[int(moon // 30)],
            "vimshottari": dasha}


def kp_chart(b: BirthData) -> dict:
    jd = b.jd_ut()
    lons = _planet_longitudes(jd, swe.SIDM_KRISHNAMURTI, b.true_node)
    cusps, ascmc = swe.houses_ex(jd, b.lat, b.lon, b"P", swe.FLG_SIDEREAL)
    cusps = [norm(c) for c in cusps[:12]]

    def house_of(lon):
        for i in range(12):
            a, z = cusps[i], cusps[(i + 1) % 12]
            span = (z - a) % 360
            if (lon - a) % 360 < span:
                return i + 1
        return 12

    cusp_rows = [{"cusp": i + 1, "longitude": round(c, 6),
                  "sign": SIGNS[int(c // 30)], "degree": dms(c % 30),
                  **kp_lords(c)} for i, c in enumerate(cusps)]
    planet_rows = []
    for p in PLANETS:
        lon = lons[p][0]
        planet_rows.append({"planet": p, "longitude": round(lon, 6),
                            "sign": SIGNS[int(lon // 30)], "degree": dms(lon % 30),
                            "house": house_of(lon), **kp_lords(lon)})
    # significators (classic 4-level KP scheme)
    occupants = {h: [r["planet"] for r in planet_rows if r["house"] == h]
                 for h in range(1, 13)}
    owned = {h: SIGN_LORD[int(cusps[h - 1] // 30)] for h in range(1, 13)}
    star_of = {r["planet"]: r["star_lord"] for r in planet_rows}
    sig = {}
    for h in range(1, 13):
        occ = occupants[h]
        sig[h] = {
            "L1_planets_in_star_of_occupants":
                [p for p in PLANETS if star_of[p] in occ],
            "L2_occupants": occ,
            "L3_planets_in_star_of_owner":
                [p for p in PLANETS if star_of[p] == owned[h]],
            "L4_owner": owned[h]}
    swe.set_sid_mode(swe.SIDM_KRISHNAMURTI)
    return {"system": "KP (Krishnamurti Paddhati)",
            "settings": {"ayanamsa": "KP",
                         "ayanamsa_value": dms(swe.get_ayanamsa_ut(jd)),
                         "houses": "Placidus"},
            "cusps": cusp_rows, "planets": planet_rows,
            "significators": sig}


def lal_kitab_chart(vedic: dict) -> dict:
    """Lal Kitab Janam Kundli: lagna fixed as house 1, signs dropped."""
    houses = {h: [] for h in range(1, 13)}
    for p in vedic["planets"]:
        houses[p["house"]].append(p["name"])
    # Pakka ghar (permanent houses) as given in Lal Kitab
    import os as _os, sys as _sys                             # one pakka ghar table for the whole engine (rules/links.py)
    _sys.path.insert(0, _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), "rules"))
    from links import LK_PAKKA_GHAR as _PK
    pakka = {"Sun": 1, "Moon": 4, "Mars": 3, "Mercury": 7, "Jupiter": 2,
             "Venus": 7, "Saturn": 10, "Rahu": 12, "Ketu": 6}
    # Mars 8 also listed; Jupiter also 5, 9, 12 as kaarak houses in some readings
    planets = [{"planet": p["name"], "planet_hi": p["name_hi"],
                "house": p["house"],
                "in_pakka_ghar": p["house"] in _PK.get(p["name"], [pakka[p["name"]]])}
               for p in vedic["planets"]]
    empty = [h for h, v in houses.items() if not v]
    return {"system": "Lal Kitab",
            "houses": houses, "planets": planets,
            "empty_houses": empty,
            "note": "Varshphal (annual chart) needs the Lal Kitab 120-year "
                    "table; to be added from a verified source."}


def full_chart(b: BirthData) -> dict:
    v = vedic_chart(b)
    return {"birth": asdict(b), "utc": b.utc().isoformat(),
            "vedic": v, "kp": kp_chart(b), "lal_kitab": lal_kitab_chart(v)}


if __name__ == "__main__":
    import json, sys
    b = BirthData(2000, 1, 1, 12, 0, 5.5, 28.6139, 77.2090, place="New Delhi")
    c = full_chart(b)
    json.dump(c, sys.stdout, ensure_ascii=False, indent=1)
