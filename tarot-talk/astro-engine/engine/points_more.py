"""Special lagnas, sensitive degrees, Shayanadi states, Jaimini Sthira/Shoola dashas, Patyayini, and transit checks
(Kakshya, Latta, Murti) that were missing. Each result carries conf: classical / simplified / uncertain.
Sources: BPHS 4-5, 45; Phaladeepika 10, 26; Jaimini Sutras; Tajika Neelakanthi (Patyayini); Narada Samhita (Latta). Ideas only."""
from __future__ import annotations
import os, sys
from datetime import datetime, timedelta
sys.path.insert(0, os.path.dirname(__file__))
import swisseph as swe
from chart import BirthData, vedic_chart, SIGNS, SIGN_LORD, _planet_longitudes
from strength import AV, _sun_events

NAK = 360 / 27
PUSHKARA_BHAGA = [21, 14, 18, 8, 19, 9, 24, 11, 23, 14, 19, 9]                     # degree per sign (common table)
MRITYU = {  # Mrityu bhaga degree per sign, Aries..Pisces (common Phaladeepika-based table; books differ: conf uncertain)
 "Sun": [20, 9, 12, 6, 8, 24, 16, 17, 22, 2, 3, 23], "Moon": [26, 12, 13, 25, 24, 11, 26, 14, 13, 25, 5, 12],
 "Mars": [19, 28, 25, 23, 29, 28, 14, 21, 2, 15, 11, 6], "Mercury": [15, 14, 13, 12, 8, 18, 20, 10, 21, 22, 7, 5],
 "Jupiter": [19, 29, 12, 27, 6, 4, 13, 10, 17, 11, 15, 28], "Venus": [28, 15, 11, 17, 10, 13, 4, 6, 27, 12, 29, 19],
 "Saturn": [10, 4, 7, 9, 12, 16, 3, 18, 28, 14, 13, 15], "Rahu": [14, 13, 12, 11, 24, 23, 22, 21, 10, 20, 18, 8],
 "Ketu": [8, 18, 20, 10, 21, 22, 23, 24, 11, 12, 13, 14], "Lagna": [1, 9, 22, 22, 25, 2, 4, 23, 18, 20, 24, 10]}
MOVABLE, FIXED = {0, 3, 6, 9}, {1, 4, 7, 10}
PNUM = {"Sun": 1, "Moon": 2, "Mars": 3, "Mercury": 4, "Jupiter": 5, "Venus": 6, "Saturn": 7, "Rahu": 8, "Ketu": 9}
SHAYANADI = ["Shayana (lying)", "Upaveshana (sitting)", "Netrapani (hand to eyes)", "Prakasha (shining)", "Gamana (going)", "Agamana (coming)",
             "Sabha (in assembly)", "Agama (arriving)", "Bhojana (eating)", "Nritya-lipsa (wish to dance)", "Kautuka (eager)", "Nidra (sleeping)"]


def _f(l): return {"sign": SIGNS[int(l // 30) % 12], "deg": round(l % 30, 2), "longitude": round(l % 360, 3)}


def special(b: BirthData) -> dict:
    v = vedic_chart(b)
    lon = {p["name"]: p["longitude"] for p in v["planets"]}; asc = v["lagna"]["longitude"]
    frac = (lon["Moon"] % NAK) / NAK
    sri = (asc + frac * 360) % 360                                                        # Sri lagna (Jaimini)
    rise, _, _ = _sun_events(b)
    secs = (b.jd_ut() - rise) * 86400
    vigh = secs / 24.0
    sun_s = int(lon["Sun"] // 30)
    base = lon["Sun"] + (0 if sun_s in MOVABLE else 240 if sun_s in FIXED else 120)
    prana = (base + vigh * 2) % 360                                                         # Pranapada (BPHS 3): 1 vighati = 2 degrees
    from classical import special_lagnas
    hl = special_lagnas(b)["hora_lagna"]["longitude"]
    def cnt(s): return s + 1 if s % 2 == 0 else 12 - s                                     # odd signs from Aries, even from Pisces
    la, ha = int(asc // 30), int(hl // 30)
    n = cnt(la) + cnt(ha) if (la % 2) == (ha % 2) else abs(cnt(la) - cnt(ha))
    vl = (n - 1) % 12 if la % 2 == 0 else (11 - (n - 1)) % 12                              # Varnada lagna (simplified)
    out = {"Sri Lagna": {**_f(sri), "conf": "classical"}, "Pranapada": {**_f(prana), "conf": "simplified"},
           "Varnada Lagna": {"sign": SIGNS[vl], "conf": "simplified"}}
    sens = []
    for p, l in list(lon.items()) + [("Lagna", asc)]:
        sg, d = int(l // 30), l % 30
        if abs(d - PUSHKARA_BHAGA[sg]) <= 1: sens.append({"planet": p, "point": "Pushkara bhaga (helpful degree)", "conf": "classical"})
        if p in MRITYU and abs(d - MRITYU[p][sg]) <= 1: sens.append({"planet": p, "point": "Mrityu bhaga (sensitive degree)", "conf": "uncertain", "sensitive": True})
    out["sensitive_degrees"] = sens
    # Shayanadi avastha (BPHS 45): (nakshatra no x planet no x navamsa no) + (janma nakshatra + ghatis + lagna no), mod 12
    jn = int(lon["Moon"] // NAK) + 1; gh = int(secs / 1440) + 1; ln = la + 1
    av = {}
    for p, l in lon.items():
        if p not in PNUM: continue
        nk = int(l // NAK) + 1; nv = int((l % 30) // (30 / 9)) + 1
        av[p] = SHAYANADI[((nk * PNUM[p] * nv) + jn + gh + ln) % 12 - 1]
    out["shayanadi"] = {"states": av, "conf": "uncertain"}
    return out


def time_upagrahas(b: BirthData) -> dict:
    """Kala (Sun's part), Mrityu (Mars), Ardhaprahara (Mercury), Yamaghantaka (Jupiter): like Gulika (Saturn's part), BPHS 25."""
    import swisseph as swe_
    from strength import _sun_events as se
    rise, sset, nrise = se(b); jd = b.jd_ut(); day = rise <= jd < sset
    wd = int(rise + b.tz_hours / 24 + 1.5) % 7
    start, length, first = (rise, (sset - rise) / 8, wd) if day else (sset, (nrise - sset) / 8, (wd + 4) % 7)
    order = [(first + i) % 7 for i in range(8)]
    def asc_at(j):
        swe_.set_sid_mode(swe_.SIDM_LAHIRI); return swe_.houses_ex(j, b.lat, b.lon, b"P", swe_.FLG_SIDEREAL)[1][0] % 360
    out = {}
    for name, wdn in (("Kala", 0), ("Mrityu", 2), ("Ardhaprahara", 3), ("Yamaghantaka", 4)):
        out[name] = {**_f(asc_at(start + order.index(wdn) * length)), "conf": "classical", "sensitive": name == "Mrityu"}
    return out


def sphutas(b: BirthData) -> dict:
    """Prashna Marga sphutas from lagna, Moon, Sun, Rahu and Gulika; Beeja (male) and Kshetra (female) fertility points."""
    from classical import upagrahas
    v = vedic_chart(b); lon = {p["name"]: p["longitude"] for p in v["planets"]}; asc = v["lagna"]["longitude"]
    g = upagrahas(b, v)["Gulika"]["longitude"]
    tri = (lon["Moon"] + asc + g) % 360; chat = (tri + lon["Sun"]) % 360; panch = (chat + lon["Rahu"]) % 360
    return {"Prana sphuta": _f(asc * 5 + g), "Deha sphuta": _f(lon["Moon"] * 8 + g), "Mrityu sphuta": {**_f(g * 7 + lon["Sun"]), "sensitive": True},
            "Tri sphuta": _f(tri), "Chatus sphuta": _f(chat), "Pancha sphuta": _f(panch),
            "Beeja sphuta": {**_f(lon["Sun"] + lon["Venus"] + lon["Jupiter"]), "sensitive": True},
            "Kshetra sphuta": {**_f(lon["Moon"] + lon["Mars"] + lon["Jupiter"]), "sensitive": True},
            "Kunda": _f(asc * 81), "64th navamsa from Moon": {"sign": SIGNS[int(((lon["Moon"] + 63 * (10 / 3)) % 360) // (10 / 3)) % 12]},
            "conf": "classical (Prashna Marga); Kunda simplified"}


NAISARGIKA = [("Moon", 1), ("Mars", 2), ("Mercury", 9), ("Venus", 20), ("Jupiter", 18), ("Sun", 20), ("Saturn", 50)]


def naisargika(b: BirthData) -> list:
    t = b.utc(); out = []
    for p, y in NAISARGIKA:
        out.append({"lord": p, "start": t.date().isoformat(), "years": y}); t += timedelta(days=y * 365.2425)
    return out


def natal_sahams(b: BirthData) -> dict:
    from annual import sahams
    v = vedic_chart(b)
    from strength import _sun_events as se
    rise, sset, _ = se(b)
    try: return {k: {kk: vv for kk, vv in x.items() if kk != "reading"} for k, x in sahams(v, rise <= b.jd_ut() < sset).items()}
    except Exception as e: return {"error": str(e)}


def _stronger(a, b_, sign_of):
    ca = sum(1 for s in sign_of.values() if s == a); cb = sum(1 for s in sign_of.values() if s == b_)
    return a if ca >= cb else b_


def sthira_shoola(b: BirthData) -> dict:
    v = vedic_chart(b); so = {p["name"]: int(p["longitude"] // 30) for p in v["planets"]}
    asc = SIGNS.index(v["lagna"]["sign"]); start = _stronger(asc, (asc + 6) % 12, so)
    t = b.utc(); st, sh = [], []
    t1 = t2 = t
    for k in range(12):
        s = (start + k) % 12
        y1 = 7 if s in MOVABLE else 8 if s in FIXED else 9
        st.append({"sign": SIGNS[s], "start": t1.date().isoformat(), "years": y1}); t1 += timedelta(days=y1 * 365.2425)
        sh.append({"sign": SIGNS[s], "start": t2.date().isoformat(), "years": 9}); t2 += timedelta(days=9 * 365.2425)
    return {"Sthira": {"periods": st, "conf": "simplified (start = stronger of lagna and 7th by occupants)"},
            "Shoola": {"periods": sh, "conf": "simplified"}}


def patyayini(year_lons: dict, lagna_lon: float, start: datetime) -> list:
    """Tajika Patyayini: krishamsha (degrees within sign) sorted, differences share the 365.2425-day year."""
    items = sorted([(l % 30, p) for p, l in year_lons.items() if p in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")] + [(lagna_lon % 30, "Lagna")])
    out, prev, t = [], 0.0, start
    for k, p in items:
        days = (k - prev) / 30 * 365.2425 if items[-1][0] else 0
        out.append({"lord": p, "start": t.date().isoformat(), "days": round(days, 1)}); t += timedelta(days=days); prev = k
    if out: out[0], out = out[0], out          # first period runs to the smallest degree
    return out


KAKSHYA_LORDS = ["Saturn", "Jupiter", "Mars", "Sun", "Venus", "Mercury", "Moon", "Lagna"]


def kakshya(b: BirthData, when: datetime) -> dict:
    """Transit planet's kakshya (3deg45 part of the sign); good if that kakshya lord gave a bindu in the planet's BAV there."""
    v = vedic_chart(b); so = {p["name"]: int(p["longitude"] // 30) for p in v["planets"]}; so["Lagna"] = SIGNS.index(v["lagna"]["sign"])
    L = _planet_longitudes(swe.julday(when.year, when.month, when.day, 12), swe.SIDM_LAHIRI, False)
    out = {}
    for p in AV:
        l = L[p][0]; sg = int(l // 30); kk = int((l % 30) // 3.75); lord = KAKSHYA_LORDS[kk]
        bindu = any((so[lord] + n - 1) % 12 == sg for n in AV[p][lord])
        out[p] = {"sign": SIGNS[sg], "kakshya_lord": lord, "bindu": bindu}
    return {"date": when.date().isoformat(), "planets": out, "conf": "classical"}


LATTA = {"Sun": 12, "Mars": 3, "Jupiter": 6, "Saturn": 8, "Moon": -22, "Rahu": -9, "Venus": -5, "Mercury": -7}


def latta(b: BirthData, when: datetime) -> list:
    """Which transiting planets kick (latta) the birth nakshatra on a date (Narada Samhita rule)."""
    v = vedic_chart(b); jn = int(next(p for p in v["planets"] if p["name"] == "Moon")["longitude"] // NAK)
    L = _planet_longitudes(swe.julday(when.year, when.month, when.day, 12), swe.SIDM_LAHIRI, False)
    hits = []
    for p, k in LATTA.items():
        nk = int(L[p][0] // NAK)
        tgt = (nk + k - (1 if k > 0 else -1)) % 27
        if tgt == jn: hits.append(p)
    return hits


def murti(b: BirthData, when: datetime) -> str:
    """Murti nirnaya: Moon's house from the natal Moon when a slow planet changes sign."""
    v = vedic_chart(b); nm = int(next(p for p in v["planets"] if p["name"] == "Moon")["longitude"] // 30)
    tm = int(_planet_longitudes(swe.julday(when.year, when.month, when.day, 12), swe.SIDM_LAHIRI, False)["Moon"][0] // 30)
    h = (tm - nm) % 12 + 1
    return "gold (best)" if h in (1, 6, 11) else "silver (good)" if h in (2, 5, 9) else "copper (middling)" if h in (3, 7, 10) else "iron (hard)"


if __name__ == "__main__":
    b = BirthData(1990, 3, 15, 10, 20, 5.5, 26.91, 75.79)  # fictional sample
    print(special(b)); print(sthira_shoola(b)["Sthira"]["periods"][:2]); print(kakshya(b, datetime(2027, 1, 1))["planets"]["Saturn"])
    print(latta(b, datetime(2027, 1, 1)), murti(b, datetime(2027, 6, 3)))
