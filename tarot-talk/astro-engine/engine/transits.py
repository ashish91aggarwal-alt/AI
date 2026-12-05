"""Transits over natal points, double transit, sign changes & retrograde
stations, eclipses on natal points, Jupiter/Venus combust, vrat days."""
from __future__ import annotations

from datetime import datetime, timedelta

import swisseph as swe

from chart import SIGNS, _planet_longitudes, PLANETS
from analysis import aspects_of

SLOW = ["Jupiter", "Saturn", "Rahu", "Ketu", "Mars"]


def _jd(dt: datetime, tz=5.5):
    u = dt - timedelta(hours=tz)
    return swe.julday(u.year, u.month, u.day, u.hour + u.minute / 60)


def _local(jd, tz=5.5):
    y, m, d, h = swe.revjul(jd + tz / 24)
    return datetime(y, m, d) + timedelta(hours=h)


def L(jd):
    return _planet_longitudes(jd, swe.SIDM_LAHIRI, False)


def over_natal(chart: dict, when: datetime, orb=3.0) -> list:
    T = L(_jd(when))
    natal = {p["name"]: p["longitude"] for p in chart["planets"]}
    natal["Lagna"] = chart["lagna"]["longitude"]
    out = []
    for t in SLOW:
        for n, nl in natal.items():
            d = abs((T[t][0] - nl + 180) % 360 - 180)
            if d <= orb:
                out.append({"transit": t, "over": n, "orb": round(d, 2),
                            "applying": None})
    return out


def double_transit(chart: dict, when: datetime) -> list:
    T = L(_jd(when))
    asc = SIGNS.index(chart["lagna"]["sign"])
    touched = {}
    for g in ("Jupiter", "Saturn"):
        s = int(T[g][0] // 30)
        touched[g] = {s} | aspects_of(g, s)
    both = touched["Jupiter"] & touched["Saturn"]
    return sorted((s - asc) % 12 + 1 for s in both)


def ingress_and_stations(start: datetime, days=90, tz=5.5) -> list:
    out = []
    j0 = _jd(start, tz)
    prev = L(j0)
    for k in range(1, days + 1):
        j = j0 + k
        cur = L(j)
        for p in ["Sun", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu"]:
            a, b = prev[p], cur[p]
            if int(a[0] // 30) != int(b[0] // 30):
                lo, hi = j - 1, j
                for _ in range(25):
                    m = (lo + hi) / 2
                    if int(L(m)[p][0] // 30) == int(a[0] // 30):
                        lo = m
                    else:
                        hi = m
                out.append({"planet": p, "event": f"enters {SIGNS[int(b[0] // 30)]}",
                            "when": _local(hi, tz).isoformat(timespec="minutes")})
            if p not in ("Sun", "Rahu") and (a[1] > 0) != (b[1] > 0):
                out.append({"planet": p, "event": "turns retrograde" if b[1] < 0 else "turns direct",
                            "when": _local(j, tz).date().isoformat()})
        prev = cur
    return sorted(out, key=lambda x: x["when"])


def eclipses_on_natal(chart: dict, start: datetime, months=12, orb=5.0) -> list:
    natal = {p["name"]: p["longitude"] for p in chart["planets"]}
    natal["Lagna"] = chart["lagna"]["longitude"]
    out = []
    j = _jd(start)
    end = j + months * 30.5
    for fn, kind in [(swe.sol_eclipse_when_glob, "solar"), (swe.lun_eclipse_when, "lunar")]:
        t = j
        while True:
            r = fn(t, swe.FLG_MOSEPH)
            jm = r[1][0]
            if jm > end:
                break
            pt = L(jm)["Sun" if kind == "solar" else "Moon"][0]
            if kind == "lunar" and not (r[0] & (swe.ECL_TOTAL | swe.ECL_PARTIAL)):
                t = jm + 10                       # penumbral only: classically not an eclipse
                continue
            hits = [n for n, l in natal.items() if abs((pt - l + 180) % 360 - 180) <= orb]
            out.append({"kind": kind, "date": _local(jm).date().isoformat(),
                        "sign": SIGNS[int(pt // 30)], "touches_natal": hits})
            t = jm + 10
    return sorted(out, key=lambda x: x["date"])


def combust_check(when: datetime) -> dict:
    T = L(_jd(when))
    sun = T["Sun"][0]
    sep = lambda p: abs((T[p][0] - sun + 180) % 360 - 180)
    vorb = 8 if T["Venus"][1] < 0 else 10
    return {"jupiter_combust": sep("Jupiter") < 11, "venus_combust": sep("Venus") < vorb,
            "note": "marriage and similar muhurtas are avoided while either is combust"}


def vrat_days(year: int, month: int, lat=28.6139, lon=77.2090) -> list:
    """Every tithi present in a day (sunrise to next sunrise), so a
    'kshaya' tithi that contains no sunrise is not missed."""
    from daily import panchang
    names = {11: "Ekadashi", 26: "Ekadashi", 13: "Pradosh", 28: "Pradosh",
             15: "Purnima", 30: "Amavasya", 19: "Sankashti Chaturthi",
             29: "Masik Shivratri"}
    out = []
    d = datetime(year, month, 1)
    while d.month == month:
        a = panchang(d, lat, lon)["tithi_no"]
        b = panchang(d + timedelta(days=1), lat, lon)["tithi_no"]
        present = [a]
        x = a
        while (x % 30) + 1 != b and len(present) < 3:
            x = (x % 30) + 1
            present.append(x)
        for t in present:
            if t in names:
                out.append({"date": d.date().isoformat(), "vrat": names[t],
                            "kshaya": t != a})
        d += timedelta(days=1)
    return out
