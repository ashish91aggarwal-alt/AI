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


# Tajika tri-rashi pati by the year's lagna sign: (day, night) - Samjna Tantra 1.60; Hayanaratna 5.7 (Manittha). Sagittarius to
# Pisces have one lord for day and night: Saturn, Mars, Jupiter, Moon (night lords of the last three corrected 29 Dec 2026)
TRI_RASHI = [("Sun", "Jupiter"), ("Venus", "Moon"), ("Saturn", "Mercury"), ("Venus", "Mars"), ("Jupiter", "Sun"),
             ("Moon", "Venus"), ("Mercury", "Saturn"), ("Mars", "Venus"), ("Saturn", "Saturn"), ("Mars", "Mars"),
             ("Jupiter", "Jupiter"), ("Moon", "Moon")]
# Muntha houses from the year's lagna that help; 4, 6, 7, 8 and 12 ask for effort and care (Varsha Tantra 2.5-16; Hayanaratna
# 5.3-5.4; corrected 29 Dec 2026: 4 and 7 used to count as growth, 2 and 3 as mixed)
MUNTHA_GOOD = (1, 2, 3, 5, 9, 10, 11)


def pick_year_lord(rb: BirthData, cands: dict, sees_lagna, way: str = "tajika") -> str:
    """Year lord = the strongest of the five candidates that see the year lagna (all five if none does), by five-fold
    strength; the muntha lord if all five are under 5 of 20 and one sees the lagna (Samjna Tantra 1.63-64). way "tajika" (leads, Ashish 29 Dec
    2026): the year-chart texts' own strength tables; way "engine": natural friendships and Parashari decanates."""
    from rare_more import tajika_balas
    pv = tajika_balas(rb, way)["Pancha Vargeeya Bala"]["planets"]
    ok = [p for p in cands.values() if sees_lagna(p)]
    if ok and all(pv[p]["vimshopaka_of_20"] < 5 for p in cands.values()):
        return cands["muntha_lord"]
    return max(ok or cands.values(), key=lambda p: pv[p]["vimshopaka_of_20"])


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
             "din_ratri_pati": SIGN_LORD[int(P["Sun" if day else "Moon"]["longitude"] // 30)],
             "tri_rashi_pati": TRI_RASHI[vl][0 if day else 1]}
    # Tajika: a planet must aspect the varsha lagna (not 2/6/8/12 from it)
    def aspects_lagna(p):
        h = (vl - int(P[p]["longitude"] // 30)) % 12 + 1
        return h not in (2, 6, 8, 12)
    ok = {k: v for k, v in cands.items() if aspects_lagna(v)}
    pool = ok or cands
    lord = pick_year_lord(rb, cands, aspects_lagna)
    by_shadbala = max(pool.values(), key=lambda p: sb["planets"][p]["rupas"])      # the engine's way before 29 Dec 2026, a fallback
    return {"year": year, "age": age, "return_moment_local": local.isoformat(timespec="minutes"),
            "varsha_lagna": SIGNS[vl], "muntha_sign": SIGNS[muntha],
            "muntha_house": (muntha - vl) % 12 + 1,
            "muntha_reading": "growth year" if (muntha - vl) % 12 + 1 in MUNTHA_GOOD else "effort/caution year",
            "year_lord_candidates": cands, "year_lord": lord, "year_lord_shadbala": by_shadbala,
            "planets": {p["name"]: {"sign": p["sign"], "house": p["house"]} for p in vc["planets"]},
            "_chart": vc, "_birth": rb, "_day": day,
            "source": "Tajika Neelakanthi", "status": "built: year lord from five candidates incl. tri-rashi pati, chosen by the Tajika texts' own pancha-vargiya bala; Tajika aspects with deeptamsa orbs"}


SOLAR_DAY = 365.25875 / 360   # the 360 "solar days" of a year chart in calendar days (Hayanaratna 7.1, 7.5)


def mudda_dasha(b: BirthData, year: int, start_local: datetime, way: str = "engine") -> list:
    """The year's periods from the birth star and the completed years (Hayanaratna 7.9). way "engine": every period whole, from the
    birthday on; way "balance" (fallback, rules/variants.py mudda_balance): the first one is cut by the part of the birth star the
    Moon had crossed and its past part closes the year. "days" are the text's 360 solar days; the dates are stretched to
    the calendar year since 1 Jan 2027 (before, the last five days of the year had no period)."""
    natal = vedic_chart(b)
    moon = next(p for p in natal["planets"] if p["name"] == "Moon")
    age = year - b.year
    seq = ["Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury", "Ketu", "Venus"]
    r = (moon["nakshatra_no"] + age - 2) % 9
    first = seq[r - 1] if r else "Venus"
    i0 = DASHA_ORDER.index(first)
    parts = [(DASHA_ORDER[(i0 + k) % 9], DASHA_YEARS[DASHA_ORDER[(i0 + k) % 9]] * 3) for k in range(9)]
    gone = (moon["longitude"] % NAK_SPAN) / NAK_SPAN
    if way == "balance" and gone > 0:
        whole = parts[0][1]
        parts = [(first, round(whole * (1 - gone), 2))] + parts[1:] + [(first, round(whole * gone, 2))]
    t, out = start_local, []
    for l, days in parts:
        end = t + timedelta(days=days * SOLAR_DAY)
        out.append({"lord": l, "days": days, "start": t.date().isoformat(), "end": end.date().isoformat()})
        t = end
    return out


SAHAM = {   # name: (A, B, reverse at night) ; saham = A - B + lagna (+30 if lagna is not between B and A)
    "Punya (fortune)": ("Moon", "Sun", True), "Vidya (learning)": ("Sun", "Moon", True), "Yasas (fame)": ("Jupiter", "Punya", True),
    "Mitra (friends)": ("Jupiter", "Punya", False), "Mahatmya (greatness)": ("Punya", "Mars", True), "Asha (hopes)": ("Saturn", "Mars", True),
    "Samartha (ability)": ("Mars", "L1", True), "Bhratri (siblings)": ("Jupiter", "Saturn", False), "Pitri (father)": ("Saturn", "Sun", True),
    "Matri (mother)": ("Moon", "Venus", True), "Putra (children)": ("Jupiter", "Moon", False), "Karma (work)": ("Mars", "Mercury", True),
    "Vivaha (marriage)": ("Venus", "Saturn", False), "Vanik (trade)": ("Moon", "Mercury", False), "Artha (money)": ("H2", "L2", False),
    "Paradesa (abroad)": ("H9", "L9", False), "Labha (gains)": ("H11", "L11", False),
}


def saham_point(a: float, b_: float, add: float, extra_sign: bool = True) -> float:
    """a - b_ + add, and one more sign when `add` is not between b_ and a counted forward (Samjna Tantra 3.5; Hayanaratna
    4.2). extra_sign False: Haribhatta, Keshava and Ganesha leave that step out (fallback, rules/variants.py)."""
    v = norm(a - b_ + add)
    return norm(v + 30) if extra_sign and not ((add - b_) % 360 <= (a - b_) % 360) else v


def sahams(vc: dict, day: bool, variant: str = "engine") -> dict:
    """variant 'tajika_neelakanthi' (fallback, rules/variants.py): Asha = Saturn - Venus, Mitra = Guru saham - Punya + Venus,
    no Labha saham (not among that text's 50; Hayanaratna 4.3 has it from Hillaja). variant 'no_extra_sign': see saham_point.
    Corrected 30 Dec 2026: Punya carries its extra sign when Yasas, Mitra and Mahatmya are built on it, and Samartha is
    Jupiter - Mars when Mars itself rules the lagna (Samjna Tantra 3.9, Hayanaratna 4.3)."""
    xs = variant != "no_extra_sign"
    P = {p["name"]: p["longitude"] for p in vc["planets"]}
    asc = vc["lagna"]["longitude"]
    asc_s = int(asc // 30)
    P["Punya"] = saham_point(*((P["Moon"], P["Sun"]) if day else (P["Sun"], P["Moon"])), asc, xs)
    for h in (1, 2, 9, 11):
        P[f"H{h}"] = norm(asc + 30 * (h - 1))
        P[f"L{h}"] = P[SIGN_LORD[(asc_s + h - 1) % 12]]
    out = {}
    table = dict(SAHAM)
    if SIGN_LORD[asc_s] == "Mars":
        table["Samartha (ability)"] = ("Jupiter", "Mars", False)
    if variant == "tajika_neelakanthi":
        table["Asha (hopes)"] = ("Saturn", "Venus", True)
        table.pop("Labha (gains)", None)
    for name, (a, b_, rev) in table.items():
        A, B = (P[a], P[b_]) if (day or not rev) else (P[b_], P[a])
        v = saham_point(A, B, asc, xs)
        if variant == "tajika_neelakanthi" and name.startswith("Mitra"):      # Guru saham is Punya with day and night reversed
            guru = saham_point(*((P["Sun"], P["Moon"]) if day else (P["Moon"], P["Sun"])), asc)
            v = saham_point(*((guru, P["Punya"]) if day else (P["Punya"], guru)), P["Venus"])
        s_ = int(v // 30)
        hh = (s_ - asc_s) % 12 + 1
        out[name] = {"sign": SIGNS[s_], "house": hh, "reading": "weak this year" if hh in (6, 8, 12) else "supported this year" if hh in (1, 4, 5, 7, 9, 10, 11) else "steady"}
    return out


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


SPEED_RANK = ["Moon", "Mercury", "Venus", "Sun", "Mars", "Jupiter", "Saturn"]      # fastest first
FRIENDLY = {60, 120, 240, 300}                                                     # 3/11, 5/9
HOSTILE = {0, 90, 180, 270}                                                        # 1/7, 4/10


def _tajika_link(P, a, b, orb_way="mean"):
    """aspect between a and b within the mean of their deeptamsas; applying or separating (retrograde aware). The aspect is the
    one their signs make (30 Dec 2026: 1 deg Aries and 29 deg Cancer were read as a trine of 118 deg; by sign they are a square, far
    out of orb). orb_way "swifter": the texts' own measure, the swifter planet's orb (Samjna Tantra 2.19-20; Hayanaratna 3.3),
    a fallback in rules/variants.py."""
    la, lb = P[a]["longitude"], P[b]["longitude"]
    asp = (sign_dist(la, lb) - 1) * 30
    if asp not in TAJIKA_ASPECT:
        return None
    off = (lb - la) % 360 - asp if asp else lb - la
    fast, slow = sorted((a, b), key=SPEED_RANK.index)
    if abs(off) > ((DEEPTAMSA[a] + DEEPTAMSA[b]) / 2 if orb_way == "mean" else DEEPTAMSA[fast]):
        return None
    df, ds = P[fast]["longitude"] % 30, P[slow]["longitude"] % 30
    to_go = df - ds if P[fast].get("retrograde") else ds - df          # degrees until the aspect is exact, minus once past
    applying = to_go > -1      # equal, or less than one degree past, is still ithasala (Samjna Tantra 2.18; Hayanaratna 3.3-3.4)
    return {"aspect": asp, "kind": "friendly" if asp in FRIENDLY else "hostile", "applying": applying,
            "fast": fast, "slow": slow, "gap": abs(ds - df), "to_go": to_go}


def tajika_yogas(vc: dict, sig_houses=(2, 4, 5, 7, 9, 10, 11)) -> list:
    """The 16 Tajika yogas (Tajika Neelakanthi), judged between the year's lagna lord and each house lord. Corrected 30 Dec
    2026 from the texts' own examples (Hayanaratna 3.5-3.8): Nakta, Yamaya, Manau (Mars or Saturn on either side of the
    swifter lord), Kamboola (the Moon reaching either lord, not only the lagna lord), Dutthottha-davira for linked weak lords,
    and Gairi-kamboola (used to be given to a Moon that already had links)."""
    P = {p["name"]: p for p in vc["planets"] if p["name"] in DEEPTAMSA}
    asc = SIGNS.index(vc["lagna"]["sign"])
    lords = {h: SIGN_LORD[(asc + h - 1) % 12] for h in range(1, 13)}
    house = {q: (int(P[q]["longitude"] // 30) - asc) % 12 + 1 for q in P}
    weak = lambda q: P[q].get("dignity") == "debilitated" or P[q].get("retrograde") or house[q] in (6, 8, 12)
    dignified = lambda q: P[q].get("dignity") in ("exalted", "own", "moolatrikona_sign")
    strong = lambda q: dignified(q) or house[q] in (1, 4, 7, 10)
    out = []
    hs = set(house.values())
    if hs <= {1, 2, 4, 5, 7, 8, 10, 11}:
        out.append({"yoga": "Ikkavala", "between": [], "house_matter": 1, "meaning": "all planets in strong houses: a well-supported year"})
    if hs <= {3, 6, 9, 12}:
        out.append({"yoga": "Induvara", "between": [], "house_matter": 1, "meaning": "all planets in weak houses: a year to go slow and steady"})
    L1 = lords[1]
    for h in sig_houses:
        a, b = L1, lords[h]
        if a == b or a not in P or b not in P:
            continue
        link = _tajika_link(P, a, b)
        def add(y, m):
            out.append({"yoga": y, "between": (a, b), "house_matter": h, "meaning": m,
                        "source": "Tajika Neelakanthi", "status": "rule"})
        if link:
            if not link["applying"]:
                add("Ishrafa", "matter of this house has passed its peak this year")
                continue
            # two weak lords, linked, one of them also linked to a third planet in its own or exalted sign (Hayanaratna 3.13)
            helper = next((q for q in P if q not in (a, b) and dignified(q) and (_tajika_link(P, q, a) or _tajika_link(P, q, b))), None)
            blockers = [m for m in ("Mars", "Saturn") if m not in (a, b) and m in P and
                        (l2 := _tajika_link(P, link["fast"], m)) and l2["kind"] == "hostile"]
            if weak(a) and weak(b) and helper:
                add("Dutthottha-davira", f"both significators weak, but strong {helper} helps: support from others")
            elif blockers:
                add("Manau", f"the matter is promised but {blockers[0]} obstructs it; expect delay")
            elif weak(a) or weak(b):
                add("Radda", "the matter starts but a weak significator holds it back")
            elif strong(a) and strong(b):
                add("Kuttha", "both significators strong: the matter is well placed to succeed")
            elif strong(link["slow"]) and weak(link["fast"]) is False and not strong(link["fast"]):
                add("Duhphali-kuttha", "the stronger partner carries the matter: success with effort")
            else:
                add("Ithasala", "matter of this house is coming together this year")
            if "Moon" not in (a, b) and any((ml := _tajika_link(P, "Moon", q)) and ml["applying"] for q in (a, b)):
                add("Kamboola", "the Moon joins the link: the matter is helped along")
            continue
        # no direct link: transfer or collection of light, or a sign change about to make the link
        helpers = [q for q in P if q not in (a, b)]
        done = False
        for q in helpers:
            la_, lb_ = _tajika_link(P, q, a), _tajika_link(P, q, b)
            if la_ and lb_:
                rq, ra, rb_ = (SPEED_RANK.index(x) for x in (q, a, b))
                # Nakta: a swifter planet leaves one lord and reaches the other; Yamaya: a planet slower than both, which the
                # swifter lord is reaching (Samjna Tantra 2.25-30 with its two examples; Hayanaratna 3.5-3.6)
                if rq < min(ra, rb_) and la_["applying"] != lb_["applying"]:
                    add("Nakta", f"{q} carries the link between them: the matter happens through a go-between")
                    done = True
                    break
                if rq > max(ra, rb_) and (la_ if ra < rb_ else lb_)["applying"]:
                    add("Yamaya", f"{q} gathers the link: the matter happens through an elder or authority")
                    done = True
                    break
            if (la_ or lb_) and weak(a) and weak(b) and strong(q):
                add("Dutthottha-davira", f"both significators weak, but strong {q} helps: support from others")
                done = True
                break
        if not done:
            fast = a if SPEED_RANK.index(a) < SPEED_RANK.index(b) else b
            if P[fast]["longitude"] % 30 > 27:
                add("Tambira", "the link forms only after a sign change: the matter is delayed, then comes")
            elif weak(a) and weak(b):
                add("Durupha", "both significators weak and unlinked: the matter is not supported this year")
    moon_links = [q for q in P if q != "Moon" and (l := _tajika_link(P, "Moon", q)) and l["applying"]]
    if not moon_links:
        # Gairi-kamboola: the Moon, linked to none, is about to enter a sign where it reaches a planet in its own or exalted sign,
        # while the lagna lord is in ithasala with some lord (Samjna Tantra 2.56-60; Hayanaratna 3.9); "about to" = past 27 degrees
        nxt = (int(P["Moon"]["longitude"] // 30) + 1) % 12
        P2 = {**P, "Moon": {**P["Moon"], "longitude": nxt * 30.0}}
        reach = [q for q in P if q != "Moon" and int(P[q]["longitude"] // 30) == nxt and dignified(q)
                 and (l := _tajika_link(P2, "Moon", q)) and l["applying"]]
        pair = any((l := _tajika_link(P, L1, lords[h])) and l["applying"] for h in sig_houses if lords[h] != L1)
        if P["Moon"]["longitude"] % 30 > 27 and reach and pair:
            out.append({"yoga": "Gairi-kamboola", "between": ["Moon"], "house_matter": 4, "meaning": f"the Moon links only after changing sign, to {reach[0]}: help comes late, through another person"})
        else:
            out.append({"yoga": "Khallasara", "between": ["Moon"], "house_matter": 4, "meaning": "the Moon links to no planet: plans can drift; keep them simple"})
    return out


def sign_dist(a, b):
    return (int(b // 30) - int(a // 30)) % 12 + 1
