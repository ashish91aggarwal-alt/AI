"""The rare items that were still 'not built' in the yoga catalogue: Parashari/Jaimini sign dashas, planet-order
dashas, longevity spans (sensitive, astrologer view only), Sarvatobhadra chakra (straight vedha), Dagdha signs and
nakshatras, Vighati lagna, Tajika balas (Harsha, Pancha-vargeeya, Dwadasha-vargeeya) and the Prastara Ashtakavarga.

Every item carries conf:
  classical    rule as the text gives it
  simplified   the text's rule with its finer exceptions left out (named in 'note')
  uncertain    rule as commonly taught; books differ: check before relying on it
Sensitive items (longevity) are for the astrologer view only and never reach a client report.
Sources (ideas, not copied text): BPHS 44-47 (dashas, ayurdaya), Jaimini Sutras (Drig, Trikona, Sudasha, Shoola),
Narada Samhita / Muhurta texts (Sarvatobhadra), Tajika Neelakanthi (Harsha, Pancha-vargeeya, Dwadasha-vargeeya bala).
"""
from __future__ import annotations
import os, sys
from datetime import datetime, timedelta
sys.path.insert(0, os.path.dirname(__file__))
from chart import BirthData, vedic_chart, SIGNS, SIGN_LORD, DASHA_ORDER, DASHA_YEARS, EXALT, OWN, NAK_SPAN
from strength import NAT_FRIENDS, AV, _sun_events, ashtakavarga
from vargas import all_vargas

YEAR = 365.2425
SEVEN = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
NINE = SEVEN + ["Rahu", "Ketu"]
MOVABLE, FIXED = {0, 3, 6, 9}, {1, 4, 7, 10}
NAKS = ["Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra", "Punarvasu", "Pushya", "Ashlesha", "Magha",
        "Purva Phalguni", "Uttara Phalguni", "Hasta", "Chitra", "Swati", "Vishakha", "Anuradha", "Jyeshtha", "Mula",
        "Purva Ashadha", "Uttara Ashadha", "Shravana", "Dhanishta", "Shatabhisha", "Purva Bhadrapada", "Uttara Bhadrapada", "Revati"]


# ---------------------------------------------------------------- base facts
def _base(b: BirthData) -> dict:
    v = vedic_chart(b)
    lon = {p["name"]: p["longitude"] for p in v["planets"]}
    so = {p: int(l // 30) for p, l in lon.items()}
    asc = SIGNS.index(v["lagna"]["sign"])
    return {"v": v, "lon": lon, "so": so, "asc": asc, "asc_lon": v["lagna"]["longitude"], "birth": b.utc().replace(tzinfo=None)}


def _count(s, so): return sum(1 for p, x in so.items() if x == s and p not in ("Rahu", "Ketu"))


def _stronger(a, b_, so):
    """Jaimini first rule: more planets wins; tie -> sign whose lord is in a kendra from it, else a."""
    ca, cb = _count(a, so), _count(b_, so)
    if ca != cb: return a if ca > cb else b_
    ka = (so[SIGN_LORD[a]] - a) % 12 in (0, 3, 6, 9); kb = (so[SIGN_LORD[b_]] - b_) % 12 in (0, 3, 6, 9)
    return b_ if kb and not ka else a


def _chara_years(s, so):
    lord = SIGN_LORD[s]; n = ((so[lord] - s) % 12) if s % 2 == 0 else ((s - so[lord]) % 12)
    y = 12 if n == 0 else n
    if EXALT.get(lord) == so[lord]: y += 1
    elif (EXALT.get(lord, -99) + 6) % 12 == so[lord]: y -= 1
    return max(1, y)


def _sthira_years(s): return 7 if s in MOVABLE else 8 if s in FIXED else 9


def _kendradi(start):
    fwd = start % 2 == 0
    return [(start + (k if fwd else -k)) % 12 for k in (0, 3, 6, 9, 1, 4, 7, 10, 2, 5, 8, 11)]


def _run_signs(order, years_fn, birth, on, cycles=2):
    out, t = [], birth
    for c in range(cycles):
        for s in order:
            y = years_fn(s) if c == 0 else max(0, 12 - years_fn(s))
            if y <= 0: continue
            e = t + timedelta(days=y * YEAR)
            out.append({"sign": SIGNS[s], "start": t.date().isoformat(), "end": e.date().isoformat(), "years": round(y, 2)})
            t = e
    d = on.date().isoformat()
    return {"periods": out, "now": next((p for p in out if p["start"] <= d < p["end"]), None)}


def _run_planets(order, years_fn, birth, on, cycles=2):
    out, t = [], birth
    for c in range(cycles):
        for p in order:
            y = years_fn(p); e = t + timedelta(days=y * YEAR)
            out.append({"lord": p, "start": t.date().isoformat(), "end": e.date().isoformat(), "years": round(y, 2)}); t = e
    d = on.date().isoformat()
    return {"periods": out, "now": next((p for p in out if p["start"] <= d < p["end"]), None)}


def _day_part(b: BirthData):
    """Four parts of the day (BPHS as read by P.V.R. Narasimha Rao): each daytime and night is cut in six;
    the sixths next to sunrise are dawn, those next to sunset are dusk. Returns (part, share already gone)."""
    rise, sset, rise2 = _sun_events(b); jd = b.jd_ut()
    D, N = sset - rise, rise2 - sset
    for part, a, z in (("dawn", rise - N / 6, rise + D / 6), ("day", rise + D / 6, sset - D / 6),
                       ("dusk", sset - D / 6, sset + N / 6), ("night", sset + N / 6, rise2 - N / 6),
                       ("dawn", rise2 - N / 6, rise2 + D / 6)):
        if a <= jd < z: return part, (jd - a) / (z - a)
    return "day", 0.5


# ---------------------------------------------------------------- sign dashas
def sign_dashas(b: BirthData, on: datetime) -> dict:
    B = _base(b); so, asc, birth = B["so"], B["asc"], B["birth"]
    cy = lambda s: _chara_years(s, so)
    out = {}
    st = _stronger(asc, (asc + 6) % 12, so)
    out["Kendradi Dasha"] = {**_run_signs(_kendradi(st), cy, birth, on), "start": SIGNS[st], "conf": "simplified",
                             "note": "from the stronger of lagna and 7th, kendras then panapharas then apoklimas; Chara-style years"}
    out["Yogardha Dasha"] = {**_run_signs(_kendradi(st), lambda s: (cy(s) + _sthira_years(s)) / 2, birth, on), "start": SIGNS[st],
                             "conf": "simplified", "note": "years = average of Chara and Sthira years (Jaimini)"}
    jump = [(st + 3 * k) % 12 for k in range(4)]
    mand = [x for k in range(3) for x in [(s + k) % 12 for s in jump]]
    out["Mandooka Dasha"] = {**_run_signs(mand, _sthira_years, birth, on), "start": SIGNS[st], "conf": "simplified",
                             "note": "frog jumps through kendras; 7/8/9 years for movable/fixed/dual signs"}
    tri = max([asc, (asc + 4) % 12, (asc + 8) % 12], key=lambda s: (_count(s, so), -((s - asc) % 12)))
    tord = [(tri + k + 4 * j) % 12 for k in range(4) for j in range(3)]
    out["Trikona Dasha"] = {**_run_signs(tord, cy, birth, on), "start": SIGNS[tri], "conf": "simplified",
                            "note": "from the strongest of lagna, 5th, 9th; trines in turn; Chara-style years"}
    d9 = (asc + 8) % 12
    drig = []
    from jaimini import rashi_aspects
    for s in (d9, (d9 + 1) % 12, (d9 + 2) % 12):
        for x in [s] + sorted(rashi_aspects(s), key=lambda q: (q - s) % 12):
            if x not in drig: drig.append(x)
    drig += [s for s in range(12) if s not in drig]
    out["Drig Dasha"] = {**_run_signs(drig[:12], cy, birth, on), "start": SIGNS[d9], "conf": "simplified",
                         "note": "9th, 10th, 11th from lagna, each followed by the signs it aspects; Chara-style years"}
    from points_more import special
    sp = special(b)
    sri = SIGNS.index(sp["Sri Lagna"]["sign"])
    out["Sudasha"] = {**_run_signs(_kendradi(sri), cy, birth, on), "start": SIGNS[sri], "conf": "simplified",
                      "note": "from Sri Lagna, kendradi order; first period not shortened by Sri Lagna degree"}
    vl = SIGNS.index(sp["Varnada Lagna"]["sign"])
    out["Varnada Dasha"] = {**_run_signs(_kendradi(vl), cy, birth, on), "start": SIGNS[vl], "conf": "simplified",
                            "note": "from Varnada lagna (itself simplified), kendradi order"}
    al_lord = SIGN_LORD[asc]; al = (so[al_lord] + (so[al_lord] - asc)) % 12
    if al in (asc, (asc + 6) % 12): al = (al + 9) % 12
    pn = int(B["lon"][SIGN_LORD[al]] * 9 // 30) % 12
    out["Padanadhamsa Dasha"] = {**_run_signs(_kendradi(pn), cy, birth, on), "start": SIGNS[pn], "conf": "uncertain",
                                 "note": "from the navamsa sign of the Arudha Lagna's lord"}
    l6, l8, l12 = SIGN_LORD[(asc + 5) % 12], SIGN_LORD[(asc + 7) % 12], SIGN_LORD[(asc + 11) % 12]
    cand = [p for p in (l6, l8, l12) if so[p] % 2 == 0] or [l6, l8, l12]
    brahma = max(cand, key=lambda p: (_count(so[p], so), p))
    out["Brahma Dasha"] = {**_run_signs(_kendradi(so[brahma]), _sthira_years, birth, on), "start": SIGNS[so[brahma]],
                           "brahma_graha": brahma, "conf": "uncertain",
                           "note": "Brahma graha = strongest of 6th/8th/12th lords in an odd sign; Sthira years"}
    s2, s8 = (asc + 1) % 12, (asc + 7) % 12
    ns = _stronger(s2, s8, so)
    out["Niryana Shoola Dasha"] = {**_run_signs([(ns + (k if ns % 2 == 0 else -k)) % 12 for k in range(12)], lambda s: 9, birth, on, 1),
                                   "start": SIGNS[ns], "conf": "simplified", "sensitive": True,
                                   "note": "from the stronger of 2nd and 8th, 9 years each; timing of ends: astrologer view only"}
    part, _ = _day_part(b)
    cs = {"day": so[SIGN_LORD[asc]], "night": asc}.get(part, (asc + 1) % 12)
    out["Chakra Dasha"] = {**_run_signs([(cs + k) % 12 for k in range(12)], lambda s: 10, birth, on, 1), "start": SIGNS[cs],
                           "birth_part": part, "conf": "uncertain",
                           "note": "BPHS 46 as read by PVR Narasimha Rao: day birth from the lagna lord's sign, night from lagna, dawn or dusk from the 2nd; 10 years each"}
    return out


# ---------------------------------------------------------------- planet-order dashas
def planet_dashas(b: BirthData, on: datetime, name: str | None = None) -> dict:
    B = _base(b); so, asc, birth = B["so"], B["asc"], B["birth"]
    from strength import shadbala
    sb = shadbala(b)["planets"]
    strength = lambda p: sb.get(p, {}).get("ratio", 0.9)
    def grouped(ref):
        g = lambda p: ((so[p] - ref) % 12) % 3            # 0 kendra, 1 panaphara, 2 apoklima
        return sorted(NINE, key=lambda p: (g(p), -strength(p)))
    out = {}
    out["Tara Dasha"] = {**_run_planets(grouped(asc), lambda p: DASHA_YEARS[p], birth, on, 1), "conf": "simplified",
                         "note": "planets in kendras first, then panapharas, apoklimas; stronger first; Vimshottari years"}
    st = _stronger(asc, (asc + 6) % 12, so)
    out["Moola Dasha"] = {**_run_planets(grouped(st), lambda p: DASHA_YEARS[p], birth, on, 1), "conf": "simplified",
                          "note": "planets in kendradi order from the stronger of lagna/7th; Vimshottari years, no remainder correction"}
    part, frac = _day_part(b)
    F = 120 * frac; seq = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
    kp = [(p, (i + 1) * F / 45) for i, p in enumerate(seq)] + [(p, (i + 1) * (120 - F) / 45) for i, p in enumerate(seq)]
    t, per = birth, []
    for p, y in kp:
        e = t + timedelta(days=y * YEAR); per.append({"lord": p, "start": t.date().isoformat(), "end": e.date().isoformat(), "years": round(y, 2)}); t = e
    d = on.date().isoformat()
    out["Kala Dasha"] = {"periods": per, "now": next((x for x in per if x["start"] <= d < x["end"]), None), "birth_part": part,
                         "first_cycle_years": round(F, 2), "conf": "uncertain",
                         "note": "BPHS 46 as read by PVR Narasimha Rao: first cycle = 120 x share of the birth's day-part gone; planet k gets k/45 of its cycle"}
    if name:
        v = next((ch for ch in name.lower() if ch in "aeiou"), "a")
        order = list("aeiou"); i = order.index(v)
        out["Panchaswara Dasha"] = {"periods": [{"swara": order[(i + k) % 5].upper(), "years": 12} for k in range(5)],
                                    "conf": "uncertain", "note": "swara from the first vowel of the name; 12 years each"}
    else:
        out["Panchaswara Dasha"] = {"periods": [], "conf": "uncertain", "note": "needs the name; pass name="}
    return out


# ---------------------------------------------------------------- longevity spans (sensitive)
FULL = {"Sun": 19, "Moon": 25, "Mars": 15, "Mercury": 12, "Jupiter": 15, "Venus": 21, "Saturn": 20}


def longevity(b: BirthData) -> dict:
    from strength import DEEP_EXALT
    B = _base(b); lon = B["lon"]
    pinda = {p: round(FULL[p] * (180 - abs(((lon[p] - DEEP_EXALT[p] + 180) % 360) - 180)) / 180, 2) for p in SEVEN}   # full span at DEEP exaltation (BPHS 43.4-8)
    amsa = {p: round(((lon[p] * 9 / 30) % 12), 2) for p in SEVEN}
    so = dict(B["so"]); so["Lagna"] = B["asc"]
    av = ashtakavarga(so)
    avy = {p: round(sum(av["bav"][p]) * 7 / 27, 2) for p in SEVEN}
    note = "no reductions (haranas) applied: raw spans only"
    return {"Pindayu Dasha": {"years": pinda, "total": round(sum(pinda.values()), 1), "conf": "simplified", "note": note},
            "Amsayu Dasha": {"years": amsa, "total": round(sum(amsa.values()), 1), "conf": "simplified", "note": note},
            "Ashtakavarga Dasha": {"years": avy, "total": round(sum(avy.values()), 1), "conf": "uncertain", "note": "bindus x 7/27 per planet; " + note},
            "sensitive": True}


# ---------------------------------------------------------------- Sarvatobhadra chakra (outer ring + straight vedha)
SBC_TOP = ["Krittika", "Rohini", "Mrigashira", "Ardra", "Punarvasu", "Pushya", "Ashlesha"]
SBC_RIGHT = ["Magha", "Purva Phalguni", "Uttara Phalguni", "Hasta", "Chitra", "Swati", "Vishakha"]
SBC_BOTTOM = ["Shravana", "Abhijit", "Uttara Ashadha", "Purva Ashadha", "Mula", "Jyeshtha", "Anuradha"]   # left to right
SBC_LEFT = ["Bharani", "Ashwini", "Revati", "Uttara Bhadrapada", "Purva Bhadrapada", "Shatabhisha", "Dhanishta"]  # top to bottom


def sarvatobhadra(b: BirthData, when: datetime | None = None) -> dict:
    """Straight (front) vedha across the 9x9 chakra; diagonal vedhas, which depend on speed and retrogression, are left out."""
    front = {}
    for a, z in zip(SBC_TOP, SBC_BOTTOM): front[a], front[z] = z, a
    for a, z in zip(SBC_LEFT, SBC_RIGHT): front[a], front[z] = z, a
    B = _base(b)
    natal = {p: NAKS[int(l // NAK_SPAN)] for p, l in B["lon"].items()}
    out = {"natal": {p: {"nakshatra": n, "front_vedha_on": front.get(n)} for p, n in natal.items()}, "conf": "simplified",
           "note": "outer ring of 28 nakshatras; straight vedha only"}
    if when:
        import swisseph as swe
        from chart import _planet_longitudes
        L = _planet_longitudes(swe.julday(when.year, when.month, when.day, 12), swe.SIDM_LAHIRI, False)
        jn = natal["Moon"]
        out["transit_vedha_on_birth_star"] = [p for p in NINE if front.get(NAKS[int(L[p][0] // NAK_SPAN)]) == jn or NAKS[int(L[p][0] // NAK_SPAN)] == jn]
    return out


# ---------------------------------------------------------------- Dagdha signs / nakshatras, Vighati lagna
DAGDHA_RASHI = {1: [6, 9], 2: [8, 11], 3: [4, 9], 4: [1, 10], 5: [2, 5], 6: [0, 4], 7: [3, 8], 8: [2, 5], 9: [4, 7], 10: [4, 7],
                11: [8, 11], 12: [6, 9], 13: [1, 4], 14: [2, 5, 8, 11]}
DAGDHA_NAK = {0: "Bharani", 1: "Chitra", 2: "Uttara Ashadha", 3: "Dhanishta", 4: "Uttara Phalguni", 5: "Jyeshtha", 6: "Revati"}  # weekday Sun=0


def dagdha(b: BirthData) -> dict:
    B = _base(b); lon = B["lon"]
    tithi = int(((lon["Moon"] - lon["Sun"]) % 360) // 12) + 1
    t = tithi if tithi <= 15 else tithi - 15
    signs = DAGDHA_RASHI.get(t, [])
    rise, _, _ = _sun_events(b)
    import swisseph as swe
    wd = (int(swe.day_of_week(rise)) + 1) % 7                      # swe: Monday=0 -> Sunday=0 scale
    hits = [p for p, s in B["so"].items() if s in signs]
    return {"tithi": tithi, "dagdha_rashi": [SIGNS[s] for s in signs], "planets_in_dagdha_rashi": hits,
            "dagdha_nakshatra": DAGDHA_NAK[wd], "birth_star_is_dagdha": NAKS[int(lon["Moon"] // NAK_SPAN)] == DAGDHA_NAK[wd],
            "conf": "uncertain", "note": "tables as commonly taught; books differ"}


def vighati_lagna(b: BirthData) -> dict:
    B = _base(b); rise, _, _ = _sun_events(b)
    vig = (b.jd_ut() - rise) * 86400 / 24.0
    l = (B["lon"]["Sun"] + vig * 30) % 360
    return {"sign": SIGNS[int(l // 30)], "deg": round(l % 30, 2), "conf": "uncertain",
            "note": "one sign per vighati from the Sun at sunrise (one common reading)"}


# ---------------------------------------------------------------- Tajika balas
HADDA = [  # Egyptian terms used in Tajika: (lord, end degree)
    [("Jupiter", 6), ("Venus", 12), ("Mercury", 20), ("Mars", 25), ("Saturn", 30)],
    [("Venus", 8), ("Mercury", 14), ("Jupiter", 22), ("Saturn", 27), ("Mars", 30)],
    [("Mercury", 6), ("Jupiter", 12), ("Venus", 17), ("Mars", 24), ("Saturn", 30)],
    [("Mars", 7), ("Venus", 13), ("Mercury", 19), ("Jupiter", 26), ("Saturn", 30)],
    [("Jupiter", 6), ("Venus", 11), ("Saturn", 18), ("Mercury", 24), ("Mars", 30)],
    [("Mercury", 7), ("Venus", 17), ("Jupiter", 21), ("Mars", 28), ("Saturn", 30)],
    [("Saturn", 6), ("Mercury", 14), ("Jupiter", 21), ("Venus", 28), ("Mars", 30)],
    [("Mars", 7), ("Venus", 11), ("Mercury", 19), ("Jupiter", 24), ("Saturn", 30)],
    [("Jupiter", 12), ("Venus", 17), ("Mercury", 21), ("Saturn", 26), ("Mars", 30)],
    [("Mercury", 7), ("Jupiter", 14), ("Venus", 22), ("Saturn", 26), ("Mars", 30)],
    [("Mercury", 7), ("Venus", 13), ("Jupiter", 20), ("Mars", 25), ("Saturn", 30)],
    [("Venus", 12), ("Jupiter", 16), ("Mercury", 19), ("Mars", 28), ("Saturn", 30)]]


def hadda_lord(lon, table=HADDA): s, d = int(lon // 30) % 12, lon % 30; return next(l for l, e in table[s] if d < e)


def _rel(p, lord):
    if lord == p: return "own"
    fr, en = NAT_FRIENDS[p]
    return "friend" if lord in fr else "enemy" if lord in en else "neutral"


# The three verse ways of Tajika Neelakanthi that differ from the engine's (28 Dec 2026; they lead for the year lord since 29 Dec 2026, see rules/variants.py)
HADDA_TN = [list(x) for x in HADDA]   # Samjna Tantra 1.33-38; the same as HADDA except in Gemini and Sagittarius (Hayanaratna 2.5, critical edition;
# our copy of Samjna Tantra has Venus before Mercury in Aquarius, where the critical text agrees with HADDA)
HADDA_TN[2] = [("Mercury", 6), ("Venus", 12), ("Jupiter", 17), ("Mars", 24), ("Saturn", 30)]
HADDA_TN[8] = [("Jupiter", 12), ("Venus", 17), ("Mercury", 21), ("Mars", 26), ("Saturn", 30)]
_WEEK = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]


def tajika_decanate_lord(lon: float) -> str:
    """Samjna Tantra 1.30: first tens of degrees count from Mars, second from the Sun, third from Venus, in weekday
    order from Aries (Aries: Mars, Sun, Venus; Taurus: Mercury, Moon, Saturn)."""
    return _WEEK[((2, 0, 5)[int(lon % 30 // 10)] + int(lon // 30) % 12) % 7]


def tajika_relation(p: str, lord: str, so: dict) -> str:
    """Friendship by place in the year chart: 3, 5, 9, 11 friend; 2, 6, 8, 12 neutral; 1, 4, 7, 10 enemy
    (edition's verses after Samjna Tantra 1.40; the same grouping of aspects in 2.13)."""
    if lord == p: return "own"
    h = (so[lord] - so[p]) % 12 + 1
    return "friend" if h in (3, 5, 9, 11) else "neutral" if h in (2, 6, 8, 12) else "enemy"


def uchcha_20(p: str, lon: float) -> float:
    """Tajika exaltation strength out of 20: distance from the deepest debility point, in degrees, over 9
    (Tajika Neelakanthi, Samjna Tantra 1.31-32; full at the deep exaltation degree, not at the start of the sign)."""
    from strength import DEEP_EXALT
    return (180 - abs(((lon - DEEP_EXALT[p] + 180) % 360) - 180)) / 9


def tajika_balas(b: BirthData, way: str = "engine") -> dict:
    """way "engine": natural friendships, Parashari decanates, Egyptian terms. way "tajika": the verse's own friendship
    by place, decanate lords and hadda table, for the five-fold strength only; it leads for the year lord (annual.pick_year_lord)."""
    B = _base(b); lon, so, asc = B["lon"], B["so"], B["asc"]
    rise, sset, _ = _sun_events(b); day = rise <= b.jd_ut() < sset
    HOUSE = {"Sun": 9, "Moon": 3, "Mars": 6, "Mercury": 1, "Jupiter": 11, "Venus": 5, "Saturn": 12}
    harsha = {}
    for p in SEVEN:
        h = (so[p] - asc) % 12 + 1; pts = []
        if h == HOUSE[p]: pts.append("own joy house")
        if so[p] in OWN[p] or so[p] == EXALT[p]: pts.append("own or exaltation sign")
        fem = p in ("Moon", "Venus", "Saturn")
        if (fem and h in (1, 2, 3, 7, 8, 9)) or (not fem and h in (4, 5, 6, 10, 11, 12)): pts.append("gender half of the chart")
        if (day and not fem) or (not day and fem): pts.append("day/night match")
        harsha[p] = {"points": 5 * len(pts), "of": 20, "why": pts}
    W = {"own": 1.0, "friend": .75, "neutral": .5, "enemy": .25}
    va = all_vargas({p: lon[p] for p in SEVEN})
    tj = way == "tajika"
    rel = (lambda p, l: tajika_relation(p, l, so)) if tj else _rel
    panch = {}
    for p in SEVEN:
        k = W[rel(p, SIGN_LORD[so[p]])] * 30
        u = uchcha_20(p, lon[p])
        hd = W[rel(p, hadda_lord(lon[p], HADDA_TN if tj else HADDA))] * 15
        dr = W[rel(p, tajika_decanate_lord(lon[p]) if tj else SIGN_LORD[SIGNS.index(va[p]["D3"])])] * 10
        nv = W[rel(p, SIGN_LORD[SIGNS.index(va[p]["D9"])])] * 5
        tot = k + u + hd + dr + nv
        panch[p] = {"kshetra": round(k, 2), "uchcha": round(u, 2), "hadda": round(hd, 2), "drekkana": round(dr, 2), "navamsa": round(nv, 2),
                    "total": round(tot, 2), "vimshopaka_of_20": round(tot / 4, 2)}
    VG = ["D1", "D2", "D3", "D4", "D7", "D9", "D10", "D12", "D16", "D20", "D24", "D30"]
    dw = {}
    for p in SEVEN:
        good = [v for v in VG if _rel(p, SIGN_LORD[SIGNS.index(va[p][v])]) in ("own", "friend") or SIGNS.index(va[p][v]) == EXALT[p]]
        dw[p] = {"good_vargas": len(good), "of": 12, "list": good}
    return {"Harsha Bala": {"planets": harsha, "conf": "classical"},
            "Pancha Vargeeya Bala": {"planets": panch, "conf": "classical" if tj else "simplified",
                                     "note": "friendship by place, decanates and hadda as in Tajika Neelakanthi" if tj else "natural friendships; Egyptian terms for hadda"},
            "Dwadasha Vargeeya Bala": {"planets": dw, "conf": "simplified", "note": "count of 12 vargas in own, friendly or exaltation sign"}}


# ---------------------------------------------------------------- Prastara Ashtakavarga
def prastara(b: BirthData) -> dict:
    B = _base(b); so = dict(B["so"]); so["Lagna"] = B["asc"]
    out = {}
    for p, table in AV.items():
        rows = {}
        for c_, places in table.items():
            row = [0] * 12
            for n in places: row[(so[c_] + n - 1) % 12] = 1
            rows[c_] = row
        out[p] = {"rows": rows, "totals": [sum(r[s] for r in rows.values()) for s in range(12)]}
    return {"planets": out, "conf": "classical", "note": "one row per contributor, 1 = bindu in that sign (Aries first)"}


def all_rare(b: BirthData, on: datetime, name: str | None = None) -> dict:
    return {"sign_dashas": sign_dashas(b, on), "planet_dashas": planet_dashas(b, on, name), "longevity": longevity(b),
            "sarvatobhadra": sarvatobhadra(b, on), "dagdha": dagdha(b), "vighati_lagna": vighati_lagna(b),
            "tajika_balas": tajika_balas(b), "prastara_ashtakavarga": prastara(b)}


if __name__ == "__main__":
    b = BirthData(1990, 3, 15, 10, 20, 5.5, 26.91, 75.79)   # fictional sample
    r = all_rare(b, datetime(2026, 12, 11), "Sample")
    for k, x in r["sign_dashas"].items(): print(k, x["start"], (x["now"] or {}).get("sign"), x["conf"])
    for k, x in r["planet_dashas"].items(): print(k, (x.get("now") or {}).get("lord"), x["conf"])
    print({k: v["total"] for k, v in r["longevity"].items() if isinstance(v, dict)})
    print(r["sarvatobhadra"]["natal"]["Moon"], r["dagdha"], r["vighati_lagna"])
    print({p: x["points"] for p, x in r["tajika_balas"]["Harsha Bala"]["planets"].items()})
    print({p: x["vimshopaka_of_20"] for p, x in r["tajika_balas"]["Pancha Vargeeya Bala"]["planets"].items()})
    print(r["prastara_ashtakavarga"]["planets"]["Sun"]["totals"])
