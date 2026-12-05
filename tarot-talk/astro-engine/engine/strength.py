"""
Classical numeric strength: Shadbala (six-fold strength, BPHS ch. 27 in
Santhanam's numbering) and Ashtakavarga (BPHS Ashtakavarga chapters).

Units: virupas (60 virupas = 1 rupa). Every component is returned so the
score is explainable. Choices where texts/software differ are listed in
SHADBALA_NOTES and returned with the result.
"""
from __future__ import annotations

import math
from datetime import timedelta

import swisseph as swe

from chart import (SIGN_LORD, OWN, BirthData, norm, _planet_longitudes,
                   navamsa_sign)

SEVEN = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]

SHADBALA_NOTES = [
    "Abda (15) and Masa (30) bala use the Kali-yuga ahargana (epoch JD 588465.5, a Friday), as in B.V. Raman; "
    "software with another epoch can differ by these amounts.",
    "Yuddha bala: two of Mars-Saturn within 1 degree; the more northerly wins; the difference of sthana + dig + "
    "kala bala moves from loser to winner.",
    "Chesta bala for Mars-Saturn uses BPHS's eight motion types from actual "
    "speed, not the cheshta-kendra formula.",
    "Kendra bala uses whole-sign houses.",
    "Drik bala = 1/4 of (benefic aspects - malefic aspects); Mercury taken as "
    "benefic.",
]

# Deep exaltation points (sidereal degrees) - BPHS ch. 3
DEEP_EXALT = {"Sun": 10, "Moon": 33, "Mars": 298, "Mercury": 165,
              "Jupiter": 95, "Venus": 357, "Saturn": 200}
# Moolatrikona ranges in D1 (sign, from, to) - BPHS ch. 3
MT_RANGE = {"Sun": (4, 0, 20), "Moon": (1, 3, 30), "Mars": (0, 0, 12),
            "Mercury": (5, 15, 20), "Jupiter": (8, 0, 10),
            "Venus": (6, 0, 15), "Saturn": (10, 0, 20)}
# Natural relationships - BPHS ch. 3
NAT_FRIENDS = {
    "Sun": ({"Moon", "Mars", "Jupiter"}, {"Venus", "Saturn"}),
    "Moon": ({"Sun", "Mercury"}, set()),
    "Mars": ({"Sun", "Moon", "Jupiter"}, {"Mercury"}),
    "Mercury": ({"Sun", "Venus"}, {"Moon"}),
    "Jupiter": ({"Sun", "Moon", "Mars"}, {"Mercury", "Venus"}),
    "Venus": ({"Mercury", "Saturn"}, {"Sun", "Moon"}),
    "Saturn": ({"Mercury", "Venus"}, {"Sun", "Moon", "Mars"}),
}
REQUIRED_RUPAS = {"Sun": 6.5, "Moon": 6.0, "Mars": 5.0, "Mercury": 7.0,
                  "Jupiter": 6.5, "Venus": 5.5, "Saturn": 5.0}
NAISARGIKA = {"Sun": 60.0, "Moon": 51.43, "Venus": 42.85, "Jupiter": 34.28,
              "Mercury": 25.70, "Mars": 17.14, "Saturn": 8.57}
MEAN_SPEED = {"Mars": 0.524, "Mercury": 0.9856, "Venus": 0.9856,
              "Jupiter": 0.0831, "Saturn": 0.0335}
HORA_SEQ = ["Sun", "Venus", "Mercury", "Moon", "Saturn", "Jupiter", "Mars"]
WEEKDAY_LORD = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]


# ---------------- divisional charts used by Saptavargaja bala ----------
def d2(lon):
    s, d = int(lon // 30), lon % 30
    odd = s % 2 == 0
    return 4 if (odd and d < 15) or (not odd and d >= 15) else 3  # Leo/Cancer


def d3(lon):
    s, d = int(lon // 30), lon % 30
    return (s + 4 * int(d // 10)) % 12


def d7(lon):
    s, d = int(lon // 30), lon % 30
    start = s if s % 2 == 0 else (s + 6) % 12
    return (start + int(d // (30 / 7))) % 12


def d12(lon):
    s, d = int(lon // 30), lon % 30
    return (s + int(d // 2.5)) % 12


def d30(lon):
    s, d = int(lon // 30), lon % 30
    if s % 2 == 0:   # odd sign
        for lim, sign in [(5, 0), (10, 10), (18, 8), (25, 2), (30, 6)]:
            if d < lim:
                return sign
    for lim, sign in [(5, 1), (12, 5), (20, 11), (25, 9), (30, 7)]:
        if d < lim:
            return sign


VARGAS = {"D1": lambda l: int(l // 30), "D2": d2, "D3": d3, "D7": d7,
          "D9": navamsa_sign, "D12": d12, "D30": d30}


def compound_relations(lons: dict) -> dict:
    """Panchadha maitri: natural + temporal (from D1 positions)."""
    rel = {}
    for p in SEVEN:
        fr, en = NAT_FRIENDS[p]
        ps = int(lons[p] // 30)
        rel[p] = {}
        for q in SEVEN:
            if q == p:
                continue
            nat = 1 if q in fr else (-1 if q in en else 0)
            dist = (int(lons[q] // 30) - ps) % 12 + 1
            tmp = 1 if dist in (2, 3, 4, 10, 11, 12) else -1
            rel[p][q] = nat + tmp      # 2 adhimitra .. -2 adhishatru
    return rel


REL_VIRUPA = {2: 22.5, 1: 15.0, 0: 7.5, -1: 3.75, -2: 1.875}


def saptavargaja(p, lon, rel):
    total, detail = 0.0, {}
    for name, fn in VARGAS.items():
        sign = fn(lon)
        lord = SIGN_LORD[sign]
        if name == "D1" and p in MT_RANGE:
            s, a, z = MT_RANGE[p]
            if sign == s and a <= lon % 30 < z:
                detail[name] = 45.0
                total += 45.0
                continue
        if sign in OWN[p]:
            v = 30.0
        else:
            v = REL_VIRUPA[rel[p][lord]]
        detail[name] = v
        total += v
    return total, detail


# ---------------- aspects (sputa drishti, BPHS ch. 26/27) --------------
def drishti_value(aspecting, d):
    """d = longitude(aspected) - longitude(aspecting), 0..360."""
    if d < 30 or d >= 300:
        v = 0.0
    elif d < 60:
        v = (d - 30) / 2
    elif d < 90:
        v = d - 60 + 15
    elif d < 120:
        v = (120 - d) / 2 + 30
    elif d < 150:
        v = 150 - d
    elif d < 180:
        v = (d - 150) * 2
    else:
        v = (300 - d) / 2
    if aspecting == "Saturn" and (60 <= d < 90 or 270 <= d < 300):
        v += 45
    if aspecting == "Jupiter" and (120 <= d < 150 or 240 <= d < 270):
        v += 30
    if aspecting == "Mars" and (90 <= d < 120 or 210 <= d < 240):
        v += 15
    return min(v, 60.0)


# ---------------- time-based helpers ----------------------------------
def _sun_events(b: BirthData):
    jd = b.jd_ut()
    geo = (b.lon, b.lat, 0)
    flags = swe.FLG_MOSEPH | swe.BIT_DISC_CENTER

    def nxt(start, what):
        return swe.rise_trans(start, swe.SUN, what, geo, 0, 0, flags)[1][0]
    rise_after = nxt(jd, swe.CALC_RISE)
    rise_before = nxt(jd - 1, swe.CALC_RISE)
    if rise_before > jd:
        rise_before = nxt(jd - 2, swe.CALC_RISE)
    set_after_rise = nxt(rise_before, swe.CALC_SET)
    return rise_before, set_after_rise, rise_after


def shadbala(b: BirthData) -> dict:
    jd = b.jd_ut()
    L = _planet_longitudes(jd, swe.SIDM_LAHIRI, False)
    lons = {p: L[p][0] for p in SEVEN}
    speed = {p: L[p][1] for p in SEVEN}
    _, ascmc = swe.houses_ex(jd, b.lat, b.lon, b"P", swe.FLG_SIDEREAL)
    asc, mc = norm(ascmc[0]), norm(ascmc[1])
    asc_sign = int(asc // 30)
    rel = compound_relations(lons)
    eps = swe.calc_ut(jd, swe.ECL_NUT)[0][0]
    ayan = swe.get_ayanamsa_ut(jd)

    rise, sset, next_rise = _sun_events(b)
    is_day = rise <= jd < sset
    # apparent local time from Sun's hour angle
    sun_eq = swe.calc_ut(jd, swe.SUN, swe.FLG_MOSEPH | swe.FLG_EQUATORIAL)[0]
    lst = (swe.sidtime(jd) * 15 + b.lon) % 360
    ha = (lst - sun_eq[0]) % 360
    hrs_from_midnight = ((ha + 180) % 360) / 15
    unnata = min(hrs_from_midnight, 24 - hrs_from_midnight)  # 0 midnight .. 12 noon

    elong = (lons["Moon"] - lons["Sun"]) % 360
    elong = elong if elong <= 180 else 360 - elong

    # weekday counted sunrise to sunrise, local date of that sunrise
    wk_jd = rise + b.tz_hours / 24
    weekday = int(wk_jd + 1.5) % 7          # 0 = Sunday
    vara_lord = WEEKDAY_LORD[weekday]
    # abda and masa lords (BPHS 27): weekday lord of the first day of the running 360-day year and
    # 30-day month, counted from the Kali yuga epoch (ahargana; convention as in B.V. Raman's Graha and Bhava Balas)
    KALI = 588465.5
    day0 = math.floor(rise + b.tz_hours / 24 + 0.5) - 0.5          # local civil day of the sunrise
    ah = int(day0 - KALI)
    abda_lord = WEEKDAY_LORD[int(KALI + 360 * (ah // 360) + 1.5) % 7]
    masa_lord = WEEKDAY_LORD[int(KALI + 30 * (ah // 30) + 1.5) % 7]
    hora_idx = int((jd - rise) * 24)
    hora_lord = HORA_SEQ[(HORA_SEQ.index(vara_lord) + hora_idx) % 7]

    out, sv_all = {}, {}
    for p in SEVEN:
        lon = lons[p]
        sign = int(lon // 30)
        c = {}
        # --- Sthana bala
        c["uchcha"] = (180 - abs((lon - DEEP_EXALT[p] + 180) % 360 - 180)) / 3
        c["saptavargaja"], sv_detail = saptavargaja(p, lon, rel)
        sv_all[p] = sv_detail
        fem = p in ("Moon", "Venus")
        oj = 0
        for s in (sign, navamsa_sign(lon)):
            even = s % 2 == 1
            oj += 15 if (even == fem) else 0
        c["ojayugma"] = oj
        h = (sign - asc_sign) % 12 + 1
        c["kendra"] = 60 if h in (1, 4, 7, 10) else (30 if h in (2, 5, 8, 11) else 15)
        dk = int((lon % 30) // 10)
        c["drekkana"] = 15 if ((p in ("Sun", "Mars", "Jupiter") and dk == 0) or
                               (p in ("Mercury", "Saturn") and dk == 1) or
                               (fem and dk == 2)) else 0
        # --- Dig bala
        strong_at = {"Jupiter": asc, "Mercury": asc, "Sun": mc, "Mars": mc,
                     "Saturn": norm(asc + 180), "Moon": norm(mc + 180),
                     "Venus": norm(mc + 180)}[p]
        c["dig"] = (180 - abs((lon - strong_at + 180) % 360 - 180)) / 3
        # --- Kala bala
        if p == "Mercury":
            c["nathonnata"] = 60
        elif p in ("Sun", "Jupiter", "Venus"):
            c["nathonnata"] = 60 * unnata / 12
        else:
            c["nathonnata"] = 60 * (1 - unnata / 12)
        if p in ("Sun", "Mars", "Saturn"):
            c["paksha"] = 60 - elong / 3
        else:
            c["paksha"] = elong / 3
        if p == "Moon":
            c["paksha"] *= 2
        tri = 60 if p == "Jupiter" else 0
        if is_day:
            part = int(3 * (jd - rise) / (sset - rise))
            tri += 60 if p == ["Mercury", "Sun", "Saturn"][min(part, 2)] else 0
        else:
            part = int(3 * (jd - sset) / (next_rise - sset)) if jd >= sset else \
                int(3 * (jd - (sset - 1)) / (rise - (sset - 1)))
            tri += 60 if p == ["Moon", "Venus", "Mars"][max(0, min(part, 2))] else 0
        c["tribhaga"] = tri
        c["abda"] = 15 if p == abda_lord else 0       # lord of the 360-day year (Kali ahargana)
        c["masa"] = 30 if p == masa_lord else 0       # lord of the 30-day month
        c["vara"] = 45 if p == vara_lord else 0
        c["hora"] = 60 if p == hora_lord else 0
        kr = math.degrees(math.asin(math.sin(math.radians(eps)) *
                                    math.sin(math.radians(lon + ayan))))
        if p == "Mercury":
            ay = (24 + abs(kr)) / 48 * 60
        elif p in ("Moon", "Saturn"):
            ay = (24 - kr) / 48 * 60
        else:
            ay = (24 + kr) / 48 * 60
        if p == "Sun":
            ay *= 2
        c["ayana"] = ay
        # --- Chesta bala
        if p == "Sun":
            c["chesta"] = c["ayana"] / 2
        elif p == "Moon":
            c["chesta"] = elong / 3
        else:
            r = speed[p] / MEAN_SPEED[p]
            if r < 0:
                c["chesta"] = 60           # vakra
            elif r < 0.1:
                c["chesta"] = 15           # vikala (stationary)
            elif r < 0.5:
                c["chesta"] = 15           # mandatara
            elif r < 0.9:
                c["chesta"] = 30           # manda
            elif r <= 1.1:
                c["chesta"] = 7.5          # sama
            elif r <= 1.5:
                c["chesta"] = 45           # chara
            else:
                c["chesta"] = 30           # atichara
        # --- Naisargika
        c["naisargika"] = NAISARGIKA[p]
        # --- Drik bala
        ben = {"Jupiter", "Venus", "Mercury"} | ({"Moon"} if elong >= 90 else set())
        net = 0.0
        for q in SEVEN:
            if q == p:
                continue
            v = drishti_value(q, (lon - lons[q]) % 360)
            net += v if q in ben else -v
        c["drik"] = net / 4

        out[p] = {"_c": c}
    # yuddha bala (BPHS 27): two of Mars..Saturn within 1 degree are at war; the planet further north
    # in latitude wins, and the difference of their totals moves from the loser to the winner
    from chart import SWE_ID, FLAGS
    lat = {p: swe.calc_ut(jd, SWE_ID[p], FLAGS | swe.FLG_SIDEREAL)[0][1] for p in SEVEN}
    war = []
    TARA = ["Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
    for i, a in enumerate(TARA):
        for q in TARA[i + 1:]:
            if abs((lons[a] - lons[q] + 180) % 360 - 180) < 1.0:
                win, lose = (a, q) if lat.get(a, 0) >= lat.get(q, 0) else (q, a)
                SDK = ("uchcha", "saptavargaja", "ojayugma", "kendra", "drekkana", "dig", "nathonnata", "paksha",
                       "tribhaga", "abda", "masa", "vara", "hora", "ayana")          # sthana + dig + kala (Raman)
                d = sum(out[win]["_c"].get(k, 0) for k in SDK) - sum(out[lose]["_c"].get(k, 0) for k in SDK)
                d = abs(d)
                out[win]["_c"]["yuddha"] = out[win]["_c"].get("yuddha", 0) + d
                out[lose]["_c"]["yuddha"] = out[lose]["_c"].get("yuddha", 0) - d
                war.append({"winner": win, "loser": lose, "virupa": round(d, 2)})
    for p in SEVEN:
        c = out[p].pop("_c")
        sv_detail = sv_all[p]
        total = sum(c.values())
        rupas = total / 60
        out[p] = {"components_virupa": {k: round(v, 2) for k, v in c.items()},
                  "saptavarga_detail": sv_detail,
                  "total_virupa": round(total, 2),
                  "rupas": round(rupas, 3),
                  "required_rupas": REQUIRED_RUPAS[p],
                  "ratio": round(rupas / REQUIRED_RUPAS[p], 3)}
    return {"planets": out, "is_day_birth": is_day, "vara_lord": vara_lord, "abda_lord": abda_lord, "masa_lord": masa_lord, "war": war,
            "hora_lord": hora_lord, "notes": SHADBALA_NOTES}


# ---------------- Ashtakavarga -----------------------------------------
# Benefic places (counted from each contributor) - BPHS Ashtakavarga ch.
AV = {
 "Sun": {"Sun": [1,2,4,7,8,9,10,11], "Moon": [3,6,10,11],
         "Mars": [1,2,4,7,8,9,10,11], "Mercury": [3,5,6,9,10,11,12],
         "Jupiter": [5,6,9,11], "Venus": [6,7,12],
         "Saturn": [1,2,4,7,8,9,10,11], "Lagna": [3,4,6,10,11,12]},
 "Moon": {"Sun": [3,6,7,8,10,11], "Moon": [1,3,6,7,10,11],
          "Mars": [2,3,5,6,9,10,11], "Mercury": [1,3,4,5,7,8,10,11],
          "Jupiter": [1,4,7,8,10,11,12], "Venus": [3,4,5,7,9,10,11],
          "Saturn": [3,5,6,11], "Lagna": [3,6,10,11]},
 "Mars": {"Sun": [3,5,6,10,11], "Moon": [3,6,11],
          "Mars": [1,2,4,7,8,10,11], "Mercury": [3,5,6,11],
          "Jupiter": [6,10,11,12], "Venus": [6,8,11,12],
          "Saturn": [1,4,7,8,9,10,11], "Lagna": [1,3,6,10,11]},
 "Mercury": {"Sun": [5,6,9,11,12], "Moon": [2,4,6,8,10,11],
             "Mars": [1,2,4,7,8,9,10,11], "Mercury": [1,3,5,6,9,10,11,12],
             "Jupiter": [6,8,11,12], "Venus": [1,2,3,4,5,8,9,11],
             "Saturn": [1,2,4,7,8,9,10,11], "Lagna": [1,2,4,6,8,10,11]},
 "Jupiter": {"Sun": [1,2,3,4,7,8,9,10,11], "Moon": [2,5,7,9,11],
             "Mars": [1,2,4,7,8,10,11], "Mercury": [1,2,4,5,6,9,10,11],
             "Jupiter": [1,2,3,4,7,8,10,11], "Venus": [2,5,6,9,10,11],
             "Saturn": [3,5,6,12], "Lagna": [1,2,4,5,6,7,9,10,11]},
 "Venus": {"Sun": [8,11,12], "Moon": [1,2,3,4,5,8,9,11,12],
           "Mars": [3,5,6,9,11,12], "Mercury": [3,5,6,9,11],
           "Jupiter": [5,8,9,10,11], "Venus": [1,2,3,4,5,8,9,10,11],
           "Saturn": [3,4,5,8,9,10,11], "Lagna": [1,2,3,4,5,8,9,11]},
 "Saturn": {"Sun": [1,2,4,7,8,10,11], "Moon": [3,6,11],
            "Mars": [3,5,6,10,11,12], "Mercury": [6,8,9,10,11,12],
            "Jupiter": [5,6,11,12], "Venus": [6,11,12],
            "Saturn": [3,5,6,11], "Lagna": [1,3,4,6,10,11]},
}
AV_TOTALS = {"Sun": 48, "Moon": 49, "Mars": 39, "Mercury": 54,
             "Jupiter": 56, "Venus": 52, "Saturn": 39}


def ashtakavarga(sign_of: dict) -> dict:
    """sign_of: {'Sun':0..11, ..., 'Lagna':0..11}. Returns BAV and SAV
    per sign index (0 = Aries)."""
    bav = {}
    for p, table in AV.items():
        row = [0] * 12
        for contributor, places in table.items():
            for n in places:
                row[(sign_of[contributor] + n - 1) % 12] += 1
        bav[p] = row
    sav = [sum(bav[p][s] for p in AV) for s in range(12)]
    return {"bav": bav, "sav": sav}
