"""
Day, hour and moment layer.

panchang(date, place)            tithi, vara, nakshatra, yoga, karana,
                                 sunrise/sunset, Rahu kaal etc., choghadiya,
                                 horas, abhijit, panchaka, bhadra
personal_day(birth, date, place) tarabala, chandrabala, Moon transit bindus,
                                 gochara from Moon, sade sati, dasha chain
                                 to sookshma, day score + best/avoid windows
moment(birth, when, place)       rising sign now, hora, choghadiya, prana
                                 dasha, KP ruling planets
All times returned in the place's local time (IST for India).
"""
from __future__ import annotations

import os
import sys
from datetime import datetime, timedelta

import swisseph as swe

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "rules"))

from chart import (BirthData, NAKSHATRAS, NAKSHATRAS_HI, SIGNS, SIGNS_HI,
                   DASHA_ORDER, DASHA_YEARS, NAK_SPAN, SIGN_LORD, PLANETS_HI,
                   _planet_longitudes, vedic_chart)
from strength import ashtakavarga, HORA_SEQ, WEEKDAY_LORD
import weights as W

TITHI = ["Pratipada", "Dwitiya", "Tritiya", "Chaturthi", "Panchami",
         "Shashthi", "Saptami", "Ashtami", "Navami", "Dashami", "Ekadashi",
         "Dwadashi", "Trayodashi", "Chaturdashi"]
TITHI_HI = ["प्रतिपदा", "द्वितीया", "तृतीया", "चतुर्थी", "पंचमी", "षष्ठी",
            "सप्तमी", "अष्टमी", "नवमी", "दशमी", "एकादशी", "द्वादशी",
            "त्रयोदशी", "चतुर्दशी"]
YOGAS = ["Vishkumbha", "Priti", "Ayushman", "Saubhagya", "Shobhana",
         "Atiganda", "Sukarma", "Dhriti", "Shula", "Ganda", "Vriddhi",
         "Dhruva", "Vyaghata", "Harshana", "Vajra", "Siddhi", "Vyatipata",
         "Variyana", "Parigha", "Shiva", "Siddha", "Sadhya", "Shubha",
         "Shukla", "Brahma", "Indra", "Vaidhriti"]
BAD_YOGAS = {"Vishkumbha", "Atiganda", "Shula", "Ganda", "Vyaghata",
             "Vajra", "Vyatipata", "Parigha", "Vaidhriti"}
KARANA_MOV = ["Bava", "Balava", "Kaulava", "Taitila", "Gara", "Vanija",
              "Vishti"]
VARA_HI = ["रविवार", "सोमवार", "मंगलवार", "बुधवार", "गुरुवार", "शुक्रवार",
           "शनिवार"]
VARA_EN = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday",
           "Saturday"]
# 1/8th part of daytime (1-based) for each weekday, Sunday first
RAHU_KAAL = [8, 2, 7, 5, 6, 4, 3]
YAMAGANDA = [5, 4, 3, 2, 1, 7, 6]
GULIKA_KAAL = [7, 6, 5, 4, 3, 2, 1]
CHOG = [("Udveg", "उद्वेग", "bad"), ("Char", "चर", "neutral"),
        ("Labh", "लाभ", "good"), ("Amrit", "अमृत", "good"),
        ("Kaal", "काल", "bad"), ("Shubh", "शुभ", "good"),
        ("Rog", "रोग", "bad")]          # in hora order Sun, Ven, Mer, Moon, Sat, Jup, Mars
CHOG_DAY_START = [0, 3, 6, 2, 5, 1, 4]
CHOG_NIGHT_START = [5, 1, 4, 0, 3, 6, 2]
TARA = ["Janma", "Sampat", "Vipat", "Kshema", "Pratyak", "Sadhana",
        "Naidhana", "Mitra", "Parama Mitra"]
TARA_HI = ["जन्म", "संपत", "विपत", "क्षेम", "प्रत्यक", "साधक", "नैधन", "मित्र",
           "परम मित्र"]
TARA_SCORE = [0.0, 1.0, -1.0, 1.0, -1.0, 1.0, -1.0, 1.0, 1.0]
CHANDRA_GOOD = {1, 3, 6, 7, 10, 11}
# Gochara: good houses from natal Moon (Phaladeepika 26)
GOCHARA_GOOD = {"Sun": {3, 6, 10, 11}, "Moon": {1, 3, 6, 7, 10, 11},
                "Mars": {3, 6, 11}, "Mercury": {2, 4, 6, 8, 10, 11},
                "Jupiter": {2, 5, 7, 9, 11},
                "Venus": {1, 2, 3, 4, 5, 8, 9, 11, 12},
                "Saturn": {3, 6, 11}, "Rahu": {3, 6, 11}, "Ketu": {3, 6, 11}}
# Vedha (good house: obstructing house)
VEDHA = {"Sun": {3: 9, 6: 12, 10: 4, 11: 5},
         "Moon": {1: 5, 3: 9, 6: 12, 7: 2, 10: 4, 11: 8},
         "Mars": {3: 12, 6: 9, 11: 5},
         "Mercury": {2: 5, 4: 3, 6: 9, 8: 1, 10: 8, 11: 12},
         "Jupiter": {2: 12, 5: 4, 7: 3, 9: 10, 11: 8},
         "Venus": {1: 8, 2: 7, 3: 1, 4: 10, 5: 9, 8: 5, 9: 11, 11: 3, 12: 6},
         "Saturn": {3: 12, 6: 9, 11: 5},
         "Rahu": {3: 12, 6: 9, 11: 5}, "Ketu": {3: 12, 6: 9, 11: 5}}
# verified against two independent gochara tables (Phaladeepika 26 tradition)
NO_VEDHA_PAIRS = [{"Sun", "Saturn"}, {"Moon", "Mercury"}, {"Rahu", "Ketu"}]   # the nodes are always 7 apart, so they never obstruct each other


def _jd(dt_local: datetime, tz: float) -> float:
    u = dt_local - timedelta(hours=tz)
    return swe.julday(u.year, u.month, u.day, u.hour + u.minute / 60 + u.second / 3600)


def _local(jd: float, tz: float) -> datetime:
    y, m, d, h = swe.revjul(jd + tz / 24)
    return datetime(y, m, d) + timedelta(hours=h)


def _sun_rs(jd0, lat, lon, what):
    geo = (lon, lat, 0)
    return swe.rise_trans(jd0, swe.SUN, what, geo, 0, 0,
                          swe.FLG_MOSEPH | swe.BIT_DISC_CENTER)[1][0]


def _sun_moon(jd):
    L = _planet_longitudes(jd, swe.SIDM_LAHIRI, False)
    return L["Sun"][0], L["Moon"][0], L


def limbs(jd):
    sun, moon, L = _sun_moon(jd)
    el = (moon - sun) % 360
    t = int(el // 12)                     # 0..29
    paksha = "Shukla" if t < 15 else "Krishna"
    tn = t % 15
    if t == 14:
        tname, thi = "Purnima", "पूर्णिमा"
    elif t == 29:
        tname, thi = "Amavasya", "अमावस्या"
    else:
        tname, thi = TITHI[tn], TITHI_HI[tn]
    k = int(el // 6)                      # 0..59
    if k == 0:
        kar = "Kimstughna"
    elif k >= 57:
        kar = ["Shakuni", "Chatushpada", "Naga"][k - 57]
    else:
        kar = KARANA_MOV[(k - 1) % 7]
    nk = int(moon // NAK_SPAN)
    yg = int(((sun + moon) % 360) // NAK_SPAN)
    return {"tithi_no": t + 1, "tithi": tname, "tithi_hi": thi,
            "paksha": paksha, "paksha_hi": "शुक्ल" if t < 15 else "कृष्ण",
            "nakshatra": NAKSHATRAS[nk], "nakshatra_hi": NAKSHATRAS_HI[nk],
            "nakshatra_no": nk + 1, "yoga": YOGAS[yg],
            "yoga_bad": YOGAS[yg] in BAD_YOGAS, "karana": kar,
            "bhadra": kar == "Vishti", "moon_sign": SIGNS[int(moon // 30)],
            "moon_lon": moon, "_L": L}


def _end_time(jd, fn, step=1 / 96):
    """Find when a limb value changes (bisection), up to 2 days ahead."""
    v0 = fn(jd)
    a, b = jd, jd + step
    while fn(b) == v0 and b - jd < 2.2:
        a, b = b, b + step
    for _ in range(30):
        m = (a + b) / 2
        if fn(m) == v0:
            a = m
        else:
            b = m
    return b


def panchang(day: datetime, lat: float, lon: float, tz: float = 5.5) -> dict:
    jd_mid = _jd(datetime(day.year, day.month, day.day), tz)
    rise = _sun_rs(jd_mid, lat, lon, swe.CALC_RISE)
    sset = _sun_rs(rise, lat, lon, swe.CALC_SET)
    nrise = _sun_rs(sset, lat, lon, swe.CALC_RISE)
    wd = int(rise + tz / 24 + 1.5) % 7
    lm = limbs(rise)
    ends = {
        "tithi_ends": _local(_end_time(rise, lambda j: int(((_sun_moon(j)[1] - _sun_moon(j)[0]) % 360) // 12)), tz),
        "nakshatra_ends": _local(_end_time(rise, lambda j: int(_sun_moon(j)[1] // NAK_SPAN)), tz),
    }
    dl = (sset - rise) / 8
    nl = (nrise - sset) / 8

    def part(i):
        a = rise + (i - 1) * dl
        return {"start": _local(a, tz), "end": _local(a + dl, tz)}
    chog = []
    for i in range(8):
        k = (CHOG_DAY_START[wd] + i) % 7
        a = rise + i * dl
        chog.append({"slot": "day", "name": CHOG[k][0], "name_hi": CHOG[k][1],
                     "quality": CHOG[k][2], "start": _local(a, tz),
                     "end": _local(a + dl, tz)})
    for i in range(8):
        k = (CHOG_NIGHT_START[wd] - 2 * i) % 7
        a = sset + i * nl
        chog.append({"slot": "night", "name": CHOG[k][0], "name_hi": CHOG[k][1],
                     "quality": CHOG[k][2], "start": _local(a, tz),
                     "end": _local(a + nl, tz)})
    horas = []
    hd, hn = (sset - rise) / 12, (nrise - sset) / 12
    lord0 = HORA_SEQ.index(WEEKDAY_LORD[wd])
    for i in range(24):
        a = rise + i * hd if i < 12 else sset + (i - 12) * hn
        horas.append({"lord": HORA_SEQ[(lord0 + i) % 7], "start": _local(a, tz),
                      "end": _local(a + (hd if i < 12 else hn), tz)})
    mid = (rise + sset) / 2
    muh = (sset - rise) / 15
    abhijit = {"start": _local(mid - muh / 2, tz), "end": _local(mid + muh / 2, tz),
               "note": "traditionally not used on Wednesday" if wd == 3 else ""}
    panchaka = lm["nakshatra_no"] >= 23 and (lm["moon_lon"] >= 293.333)
    return {"date": day.date().isoformat(), "vara": VARA_EN[wd], "vara_hi": VARA_HI[wd],
            "vara_lord": WEEKDAY_LORD[wd],
            "sunrise": _local(rise, tz), "sunset": _local(sset, tz),
            **{k: v for k, v in lm.items() if not k.startswith("_")}, **ends,
            "rahu_kaal": part(RAHU_KAAL[wd]), "yamaganda": part(YAMAGANDA[wd]),
            "gulika_kaal": part(GULIKA_KAAL[wd]), "choghadiya": chog,
            "horas": horas, "abhijit": abhijit, "panchaka": panchaka,
            "_rise_jd": rise, "_set_jd": sset, "_wd": wd}


# ------------------------------------------------ dasha down to prana
def dasha_at(moon_lon, birth_utc: datetime, when_utc: datetime, levels=5):
    idx = int(moon_lon // NAK_SPAN)
    lord = DASHA_ORDER[idx % 9]
    done = (moon_lon - idx * NAK_SPAN) / NAK_SPAN
    start = birth_utc - timedelta(days=DASHA_YEARS[lord] * done * 365.25)
    chain = []
    seq_lord, seq_start, seq_years = lord, start, None
    # top level: walk mahadashas
    t = start
    i0 = DASHA_ORDER.index(lord)
    k = 0
    while True:
        l = DASHA_ORDER[(i0 + k) % 9]
        end = t + timedelta(days=DASHA_YEARS[l] * 365.25)
        if when_utc < end:
            break
        t, k = end, k + 1
    chain.append({"lord": l, "start": t, "end": end})
    p_lord, p_start, p_years = l, t, DASHA_YEARS[l]
    for _ in range(levels - 1):
        j0 = DASHA_ORDER.index(p_lord)
        t = p_start
        for m in range(9):
            sl = DASHA_ORDER[(j0 + m) % 9]
            yrs = p_years * DASHA_YEARS[sl] / 120
            end = t + timedelta(days=yrs * 365.25)
            if when_utc < end or m == 8:
                chain.append({"lord": sl, "start": t, "end": end})
                p_lord, p_start, p_years = sl, t, yrs
                break
            t = end
    names = ["mahadasha", "antardasha", "pratyantar", "sookshma", "prana"]
    for c, n in zip(chain, names):
        c["level"] = n
    return chain


# ------------------------------------------------ personal day
def personal_day(b: BirthData, day: datetime, lat: float, lon: float,
                 tz: float = 5.5, analysis: dict | None = None) -> dict:
    from analysis import analyse
    r = analysis or analyse(b, day.date().isoformat())
    natal = r["chart"]
    P = r["planets"]
    pc = panchang(day, lat, lon, tz)
    jd = pc["_rise_jd"] + 3 / 24        # read the day's sky ~3h after sunrise
    _, moon_now, L = _sun_moon(jd)
    natal_moon = next(p for p in natal["planets"] if p["name"] == "Moon")
    birth_nak = natal_moon["nakshatra_no"]
    day_nak = int(moon_now // NAK_SPAN) + 1
    tara_i = (day_nak - birth_nak) % 9
    nm_sign = int(natal_moon["longitude"] // 30)
    chandra_house = (int(moon_now // 30) - nm_sign) % 12 + 1
    av = r["ashtakavarga"]
    moon_bav = av["bav"]["Moon"][int(moon_now // 30)]

    goch = []
    for g in ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn",
              "Rahu", "Ketu"]:
        s = int(L[g][0] // 30)
        h = (s - nm_sign) % 12 + 1
        good = h in GOCHARA_GOOD[g]
        blocked_by = None
        if good and g in VEDHA and h in VEDHA[g]:
            vh = VEDHA[g][h]
            for o in L:
                if o == g or {o, g} in NO_VEDHA_PAIRS or o not in VEDHA and o not in ("Rahu", "Ketu"):
                    continue
                if (int(L[o][0] // 30) - nm_sign) % 12 + 1 == vh:
                    blocked_by = o
                    break
        bav = av["bav"][g][s] if g in av["bav"] else None
        relieved_by = None                                  # vipareeta vedha (Phaladeepika 26): a planet in the
        if not good and g in VEDHA:                         # paired house relieves a planet in a bad house
            for gh, vh in VEDHA[g].items():
                if vh == h:
                    for o in L:
                        if o == g or {o, g} in NO_VEDHA_PAIRS:
                            continue
                        if (int(L[o][0] // 30) - nm_sign) % 12 + 1 == gh:
                            relieved_by = o
                            break
                if relieved_by:
                    break
        goch.append({"planet": g, "sign": SIGNS[s], "house_from_moon": h,
                     "good": (good and not blocked_by) or bool(relieved_by), "vedha_by": blocked_by, "relieved_by": relieved_by,
                     "bindus": bav})
    sat_h = next(x for x in goch if x["planet"] == "Saturn")["house_from_moon"]
    sade = {12: "Sade sati - phase 1", 1: "Sade sati - phase 2 (peak)",
            2: "Sade sati - phase 3", 4: "Dhaiya (kantaka)",
            8: "Dhaiya (ashtama)"}.get(sat_h)

    birth_utc = b.utc()
    when_utc = _local(jd, 0)
    chain = dasha_at(natal_moon["longitude"], birth_utc, when_utc, 5)
    D = W.DAILY
    dasha_score = sum(w * P[c["lord"]]["E"] for w, c in
                      zip(D["dasha_level_weights"], chain))
    tithi_bad = pc["tithi"] in ("Chaturthi", "Navami", "Chaturdashi", "Amavasya")
    pan = (-0.5 if tithi_bad else 0.25) + (-0.5 if pc["yoga_bad"] else 0.25)
    import notes_layer as NL
    sun_now = L["Sun"][0]
    pyogas = NL.panchang_yogas(pc["_wd"], moon_now, sun_now, pc["tithi_no"])
    pan += 0.25 * sum(y["effect"] for y in pyogas) * W.TIER["B"]
    pan = max(-1.5, min(1.5, pan))
    fast_goch = [x for x in goch if x["planet"] in ("Sun", "Mars", "Mercury", "Venus")]
    goch_score = sum(1 if x["good"] else -1 for x in fast_goch) / len(fast_goch)
    parts = {"tarabala": TARA_SCORE[tara_i],
             "chandrabala": 1.0 if chandra_house in CHANDRA_GOOD else -1.0,
             "moon_bindus": (moon_bav - 4) / 4,
             "dasha_chain": max(-2, min(2, dasha_score)),
             "panchang": pan, "fast_transits": goch_score}
    score = sum(D[k] * v for k, v in parts.items())
    en, hi = W.label(score)

    good_slots = [c for c in pc["choghadiya"] if c["slot"] == "day" and c["quality"] == "good"]
    avoid = [("Rahu kaal / राहुकाल", pc["rahu_kaal"]), ("Yamaganda / यमगंड", pc["yamaganda"])]

    def clash(c):
        return any(not (c["end"] <= a["start"] or c["start"] >= a["end"]) for _, a in avoid)
    best = [c for c in good_slots if not clash(c)]
    focus = sorted(set(P[chain[0]["lord"]]["owns"] + P[chain[1]["lord"]]["owns"]
                       + [chandra_house]))
    return {"date": pc["date"], "panchang": pc, "score": round(score, 3),
            "verdict": en, "verdict_hi": hi,
            "parts": {k: round(v, 3) for k, v in parts.items()},
            "tarabala": {"tara": TARA[tara_i], "tara_hi": TARA_HI[tara_i],
                         "good": TARA_SCORE[tara_i] > 0},
            "chandrabala": {"house_from_moon": chandra_house,
                            "good": chandra_house in CHANDRA_GOOD},
            "moon_bindus": moon_bav, "gochara": goch, "saturn_phase": sade,
            "panchang_yogas": pyogas,
            "dasha_chain": [{"level": c["level"], "lord": c["lord"],
                             "start": c["start"].isoformat(timespec="minutes"),
                             "end": c["end"].isoformat(timespec="minutes"),
                             "E": P[c["lord"]]["E"]} for c in chain],
            "best_windows": best, "avoid_windows": avoid,
            "focus_houses_from_lagna_and_moon": focus}


# ------------------------------------------------ moment
def moment(b: BirthData, when_local: datetime, lat: float, lon: float,
           tz: float = 5.5) -> dict:
    jd = _jd(when_local, tz)
    _, ascmc = swe.houses_ex(jd, lat, lon, b"P", swe.FLG_SIDEREAL)[0:2], None
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    asc = swe.houses_ex(jd, lat, lon, b"P", swe.FLG_SIDEREAL)[1][0] % 360
    day = when_local if when_local.hour >= 4 else when_local - timedelta(days=1)
    pc = panchang(datetime(day.year, day.month, day.day), lat, lon, tz)
    cur = lambda lst: next((x for x in lst if x["start"] <= when_local < x["end"]), None)
    # KP ruling planets (KP ayanamsa)
    swe.set_sid_mode(swe.SIDM_KRISHNAMURTI)
    kasc = swe.houses_ex(jd, lat, lon, b"P", swe.FLG_SIDEREAL)[1][0] % 360
    kmoon = swe.calc_ut(jd, swe.MOON, swe.FLG_MOSEPH | swe.FLG_SIDEREAL)[0][0]
    ruling = {"day_lord": pc["vara_lord"],
              "moon_star_lord": DASHA_ORDER[int(kmoon // NAK_SPAN) % 9],
              "moon_sign_lord": SIGN_LORD[int(kmoon // 30)],
              "lagna_star_lord": DASHA_ORDER[int(kasc // NAK_SPAN) % 9],
              "lagna_sign_lord": SIGN_LORD[int(kasc // 30)]}
    natal = vedic_chart(b)
    nm = next(p for p in natal["planets"] if p["name"] == "Moon")
    chain = dasha_at(nm["longitude"], b.utc(), when_local - timedelta(hours=tz), 5)
    natal_lagna = SIGNS.index(natal["lagna"]["sign"])
    return {"when": when_local.isoformat(timespec="minutes"),
            "rising_sign": SIGNS[int(asc // 30)], "rising_sign_hi": SIGNS_HI[int(asc // 30)],
            "rising_is_house_from_natal_lagna": (int(asc // 30) - natal_lagna) % 12 + 1,
            "hora": cur(pc["horas"]), "choghadiya": cur(pc["choghadiya"]),
            "in_rahu_kaal": pc["rahu_kaal"]["start"] <= when_local < pc["rahu_kaal"]["end"],
            "kp_ruling_planets": ruling,
            "prana_dasha": chain[-1]["lord"], "dasha_chain": [c["lord"] for c in chain]}
