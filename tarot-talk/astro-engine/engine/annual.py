"""Yogini dasha, Tajika annual chart (varshaphal), muntha, year-lord
candidates, mudda dasha, sahams."""
from __future__ import annotations

from datetime import datetime, timedelta

import swisseph as swe

from chart import (BirthData, SIGNS, SIGN_LORD, NAK_SPAN, DASHA_ORDER,
                   DASHA_YEARS, _planet_longitudes, vedic_chart, norm)
from strength import shadbala, SEVEN

YOGINI = [("Mangala", "मंगला", "Moon", 1), ("Pingala", "पिंगला", "Sun", 2),
          ("Dhanya", "धान्या", "Jupiter", 3), ("Bhramari", "भ्रामरी", "Mars", 4),
          ("Bhadrika", "भद्रिका", "Mercury", 5), ("Ulka", "उल्का", "Saturn", 6),
          ("Siddha", "सिद्धा", "Venus", 7), ("Sankata", "संकटा", "Rahu", 8)]


def yogini_dasha(moon_lon: float, birth_utc: datetime, on: str) -> dict:
    nk = int(moon_lon // NAK_SPAN) + 1
    i0 = (nk + 3) % 8 or 8
    first = YOGINI[i0 - 1]
    left = 1 - (moon_lon % NAK_SPAN) / NAK_SPAN
    t = birth_utc - timedelta(days=first[3] * (1 - left) * 365.25)
    out, k = [], 0
    while t.year < birth_utc.year + 110:
        y = YOGINI[(i0 - 1 + k) % 8]
        end = t + timedelta(days=y[3] * 365.25)
        out.append({"yogini": y[0], "yogini_hi": y[1], "lord": y[2], "years": y[3],
                    "start": t.date().isoformat(), "end": end.date().isoformat()})
        t, k = end, k + 1
    now = next((p for p in out if p["start"] <= on < p["end"]), None)
    return {"periods": out, "now": now, "source": "BPHS 46 (Yogini, 36-year cycle)",
            "status": "verified rule: (nakshatra + 3) mod 8"}


def solar_return(b: BirthData, year: int) -> float:
    natal_sun = _planet_longitudes(b.jd_ut(), swe.SIDM_LAHIRI, False)["Sun"][0]
    jd = swe.julday(year, b.month, b.day, 12) - 2
    for _ in range(50):
        s = _planet_longitudes(jd, swe.SIDM_LAHIRI, False)["Sun"][0]
        d = (natal_sun - s + 180) % 360 - 180
        if abs(d) < 1e-6:
            break
        jd += d / 0.9856
    return jd


def varshaphal(b: BirthData, year: int, lat=None, lon=None, tz=None) -> dict:
    lat = b.lat if lat is None else lat
    lon = b.lon if lon is None else lon
    tz = b.tz_hours if tz is None else tz
    jd = solar_return(b, year)
    y, m, d, h = swe.revjul(jd + tz / 24)
    local = datetime(y, m, d) + timedelta(hours=h)
    rb = BirthData(local.year, local.month, local.day, local.hour, local.minute,
                   tz, lat, lon, second=local.second)
    vc = vedic_chart(rb)
    natal = vedic_chart(b)
    age = year - b.year
    natal_lagna = SIGNS.index(natal["lagna"]["sign"])
    vl = SIGNS.index(vc["lagna"]["sign"])
    muntha = (natal_lagna + age) % 12
    sb = shadbala(rb)
    P = {p["name"]: p for p in vc["planets"]}
    day = sb["is_day_birth"]
    cands = {"muntha_lord": SIGN_LORD[muntha], "janma_lagna_lord": SIGN_LORD[natal_lagna],
             "varsha_lagna_lord": SIGN_LORD[vl],
             "din_ratri_pati": SIGN_LORD[int(P["Sun" if day else "Moon"]["longitude"] // 30)]}
    # Tajika: a planet must aspect the varsha lagna (not 2/6/8/12 from it)
    def aspects_lagna(p):
        h = (vl - int(P[p]["longitude"] // 30)) % 12 + 1
        return h not in (2, 6, 8, 12)
    ok = {k: v for k, v in cands.items() if aspects_lagna(v)}
    pool = ok or cands
    lord = max(pool.values(), key=lambda p: sb["planets"][p]["rupas"])
    return {"year": year, "age": age, "return_moment_local": local.isoformat(timespec="minutes"),
            "varsha_lagna": SIGNS[vl], "muntha_sign": SIGNS[muntha],
            "muntha_house": (muntha - vl) % 12 + 1,
            "muntha_reading": ("growth year" if (muntha - vl) % 12 + 1 in (1, 4, 5, 7, 9, 10, 11)
                               else "effort/caution year" if (muntha - vl) % 12 + 1 in (6, 8, 12)
                               else "mixed year"),
            "year_lord_candidates": cands, "year_lord": lord,
            "planets": {p["name"]: {"sign": p["sign"], "house": p["house"]} for p in vc["planets"]},
            "_chart": vc, "_birth": rb, "_day": day,
            "source": "Tajika Neelakanthi", "status":
            "partial: tri-rashi pati not included; Tajika aspects simplified"}


def mudda_dasha(b: BirthData, year: int, start_local: datetime) -> list:
    natal = vedic_chart(b)
    moon = next(p for p in natal["planets"] if p["name"] == "Moon")
    age = year - b.year
    seq = ["Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury", "Ketu", "Venus"]
    r = (moon["nakshatra_no"] + age - 2) % 9
    first = seq[r - 1] if r else "Venus"
    i0 = DASHA_ORDER.index(first)
    t, out = start_local, []
    for k in range(9):
        l = DASHA_ORDER[(i0 + k) % 9]
        days = DASHA_YEARS[l] * 3
        out.append({"lord": l, "days": days, "start": t.date().isoformat(),
                    "end": (t + timedelta(days=days)).date().isoformat()})
        t += timedelta(days=days)
    return out


def sahams(vc: dict, day: bool) -> dict:
    P = {p["name"]: p["longitude"] for p in vc["planets"]}
    asc = vc["lagna"]["longitude"]

    def f(a, b_, rev=False):
        x, y = (P[a], P[b_]) if (day ^ rev) else (P[b_], P[a])
        return norm(x - y + asc)
    out = {"Punya (fortune)": (f("Moon", "Sun"), "verified formula"),
           "Vidya (learning)": (f("Sun", "Moon"), "verse_to_verify"),
           "Vivaha (marriage)": (norm(P["Venus"] - P["Saturn"] + asc), "verse_to_verify"),
           "Karma (work)": (f("Mars", "Mercury"), "verse_to_verify"),
           "Putra (children)": (norm(P["Jupiter"] - P["Moon"] + asc), "verse_to_verify")}
    vl = int(asc // 30)
    return {k: {"sign": SIGNS[int(v // 30)], "house": (int(v // 30) - vl) % 12 + 1,
                "status": s} for k, (v, s) in out.items()}


def year_view(b: BirthData, year: int) -> dict:
    v = varshaphal(b, year)
    start = datetime.fromisoformat(v["return_moment_local"])
    v["mudda_dasha"] = mudda_dasha(b, year, start)
    v["sahams"] = sahams(v["_chart"], v["_day"])
    v["tajika_yogas"] = tajika_yogas(v["_chart"])
    return {k: x for k, x in v.items() if not k.startswith("_")}


# ------------------------------------------------ Ashtottari (conditional)
ASHTOTTARI = [("Sun", 6, 4), ("Moon", 15, 3), ("Mars", 8, 4), ("Mercury", 17, 3),
              ("Saturn", 10, 4), ("Jupiter", 19, 3), ("Rahu", 12, 4), ("Venus", 21, 3)]
# nakshatra groups start at Ardra (index 5); Abhijit counted inside
# Saturn's group as zero-width here (simplification, labelled)


def ashtottari(chart: dict, birth_utc: datetime, on: str) -> dict:
    P = {p["name"]: p for p in chart["planets"]}
    asc = SIGNS.index(chart["lagna"]["sign"])
    lagna_lord = SIGN_LORD[asc]
    rahu_from_ll = (int(P["Rahu"]["longitude"] // 30) - int(P[lagna_lord]["longitude"] // 30)) % 12 + 1
    applies = rahu_from_ll in (1, 4, 5, 7, 9, 10) and P["Rahu"]["house"] != 1
    seq = []
    for lord, yrs, n in ASHTOTTARI:
        seq += [(lord, yrs, n)] * (n if lord != "Saturn" else 3)
    moon = P["Moon"]["longitude"]
    idx = (int(moon // NAK_SPAN) - 5) % 27
    pos, gi = 0, 0
    groups = []
    for lord, yrs, n in ASHTOTTARI:
        k = 3 if lord == "Saturn" else n
        groups.append((lord, yrs, list(range(pos, pos + k))))
        pos += k
    g = next(i for i, (_, _, ns) in enumerate(groups) if idx in ns)
    lord, yrs, ns = groups[g]
    done = (ns.index(idx) + (moon % NAK_SPAN) / NAK_SPAN) / len(ns)
    t = birth_utc - timedelta(days=yrs * done * 365.25)
    out = []
    for k in range(16):
        l, y, _ = groups[(g + k) % 8]
        end = t + timedelta(days=y * 365.25)
        out.append({"lord": l, "years": y, "start": t.date().isoformat(), "end": end.date().isoformat()})
        t = end
    now = next((p for p in out if p["start"] <= on < p["end"]), None)
    return {"applies_to_this_chart": applies, "periods": out, "now": now,
            "source": "BPHS 46 (Ashtottari, conditional)",
            "status": "verse_to_verify: Abhijit handling simplified"}


# ------------------------------------------------ Tajika: Ithasala / Ishrafa
DEEPTAMSA = {"Sun": 15, "Moon": 12, "Mars": 8, "Mercury": 7, "Jupiter": 9,
             "Venus": 7, "Saturn": 9}
TAJIKA_ASPECT = {0, 60, 90, 120, 180, 240, 270, 300}


def tajika_yogas(vc: dict, sig_houses=(1, 2, 7, 10, 11)) -> list:
    P = {p["name"]: p for p in vc["planets"] if p["name"] in DEEPTAMSA}
    asc = SIGNS.index(vc["lagna"]["sign"])
    lords = {h: SIGN_LORD[(asc + h - 1) % 12] for h in range(1, 13)}
    out = []
    L1 = lords[1]
    from strength import _planet_longitudes  # noqa
    for h in sig_houses:
        if h == 1:
            continue
        a, b = L1, lords[h]
        if a == b or a not in P or b not in P:
            continue
        la, lb = P[a]["longitude"], P[b]["longitude"]
        sep = (lb - la) % 360
        asp = min(TAJIKA_ASPECT, key=lambda x: abs((sep - x + 180) % 360 - 180))
        off = (sep - asp + 180) % 360 - 180
        orb = (DEEPTAMSA[a] + DEEPTAMSA[b]) / 2
        if abs(off) > orb or (sign_dist(la, lb) not in (1, 3, 4, 5, 7, 9, 10, 11)):
            continue
        # faster planet = larger mean speed
        speed_rank = ["Moon", "Mercury", "Venus", "Sun", "Mars", "Jupiter", "Saturn"]
        fast, slow = (a, b) if speed_rank.index(a) < speed_rank.index(b) else (b, a)
        fast_lon = P[fast]["longitude"]
        slow_lon = P[slow]["longitude"]
        applying = (fast_lon % 30) < (slow_lon % 30)
        out.append({"yoga": "Ithasala" if applying else "Ishrafa",
                    "between": (a, b), "house_matter": h,
                    "meaning": "matter of this house is coming together this year" if applying
                    else "matter of this house has passed its peak this year",
                    "source": "Tajika Neelakanthi (16 yogas)", "status": "verse_to_verify"})
    return out


def sign_dist(a, b):
    return (int(b // 30) - int(a // 30)) % 12 + 1
