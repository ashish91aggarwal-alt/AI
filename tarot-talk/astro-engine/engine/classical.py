"""
Classical extras: Ishta/Kashta, avasthas, upagrahas, special lagnas,
elements & gunas, sudarshana, AV shodhana & pinda, Nabhasa / Moon / Sun /
wealth / ascetic yogas, livelihood, body areas, inauspicious-birth checks,
planet maturity ages. Sources on every output; 'verse_to_verify' where the
exact verse is not yet checked.
"""
from __future__ import annotations

import math
from datetime import timedelta

import swisseph as swe

from chart import (SIGNS, SIGN_LORD, OWN, NAKSHATRAS, NAK_SPAN, BirthData,
                   _planet_longitudes, norm)
from strength import SEVEN, MT_RANGE, compound_relations, _sun_events, WEEKDAY_LORD

NINE = SEVEN + ["Rahu", "Ketu"]
FIRE, EARTH, AIR, WATER = {0, 4, 8}, {1, 5, 9}, {2, 6, 10}, {3, 7, 11}
MOVABLE, FIXED, DUAL = {0, 3, 6, 9}, {1, 4, 7, 10}, {2, 5, 8, 11}
GUNA = {"Sun": "sattva", "Moon": "sattva", "Jupiter": "sattva",
        "Mercury": "rajas", "Venus": "rajas", "Mars": "tamas", "Saturn": "tamas",
        "Rahu": "tamas", "Ketu": "tamas"}                       # BPHS ch.3
EXALT_SIGN = {"Sun": 0, "Moon": 1, "Mars": 9, "Mercury": 5, "Jupiter": 3,
              "Venus": 11, "Saturn": 6}
NAT_BEN = {"Jupiter", "Venus", "Mercury", "Moon"}
NAT_MAL = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}


# ------------------------------------------------ Ishta / Kashta (BPHS 28)
def ishta_kashta(shadbala: dict) -> dict:
    out = {}
    for p, d in shadbala["planets"].items():
        u = d["components_virupa"]["uchcha"]
        c = d["components_virupa"]["chesta"]
        ishta = math.sqrt(max(0, u) * max(0, c))
        kashta = math.sqrt(max(0, 60 - u) * max(0, 60 - c))
        out[p] = {"ishta": round(ishta, 2), "kashta": round(kashta, 2),
                  "net": round(ishta - kashta, 2),
                  "reading": "more good than bad" if ishta > kashta else "more bad than good"}
    return out


# ------------------------------------------------ Avasthas (BPHS 45)
def avasthas(chart: dict, planets_rel: dict) -> dict:
    P = {p["name"]: p for p in chart["planets"]}
    lons = {p: P[p]["longitude"] for p in NINE}
    sign = {p: int(lons[p] // 30) for p in NINE}
    rel = compound_relations({p: lons[p] for p in SEVEN})
    aspects = planets_rel     # set of (a, b) aspect pairs
    out = {}
    for p in SEVEN:
        s, deg = sign[p], lons[p] % 30
        part = int(deg // 6)
        names = ["Bala", "Kumara", "Yuva", "Vriddha", "Mrita"]
        share = [0.25, 0.5, 1.0, 0.25, 0.0]
        i = part if s % 2 == 0 else 4 - part
        baladi = {"state": names[i], "result_share": share[i]}
        lord = SIGN_LORD[s]
        if s == EXALT_SIGN[p] or s in OWN[p]:
            jag = ("Jagrat (awake)", 1.0)
        elif s != (EXALT_SIGN[p] + 6) % 12 and rel[p][lord] >= 0:      # BPHS 45.5: debilitated is asleep
            jag = ("Swapna (dreaming)", 0.5)
        else:
            jag = ("Sushupti (asleep)", 0.0)
        # Lajjitadi, BPHS 45.11-18 (checked against Santhanam's verse text 22 Dec 2026); a planet can have several
        mates = [q for q in NINE if q != p and sign[q] == s]
        asp_by = [a for (a, b) in aspects if b == p]
        h5 = (s - chart_lagna_sign(chart)) % 12 + 1 == 5
        laj = []
        if h5 and set(mates) & {"Rahu", "Ketu", "Sun", "Saturn", "Mars"}:
            laj.append("Lajjita (ashamed)")
        mt_sign, mt_from, mt_to = MT_RANGE[p]
        if s == EXALT_SIGN[p] or (s == mt_sign and mt_from <= deg < mt_to):
            laj.append("Garvita (proud)")
        enemy_link = [q for q in mates + asp_by if q in SEVEN and rel[p].get(q, 0) < 0]
        if (lord != p and rel[p][lord] < 0) or enemy_link or "Saturn" in mates:
            laj.append("Kshudhita (hungry)")
        if s in WATER and [q for q in asp_by if q in NAT_MAL] and not [q for q in asp_by if q in NAT_BEN - {"Moon"}]:
            laj.append("Trushita (thirsty)")
        if (lord != p and rel[p][lord] > 0) or [q for q in mates + asp_by if q in NAT_BEN - {"Moon"}]:
            laj.append("Mudita (delighted)")
        if "Sun" in mates and p != "Sun" and (
                [q for q in mates + asp_by if q in NAT_MAL - {"Sun"}]
                or [q for q in asp_by if q in SEVEN and rel[p].get(q, 0) < 0]):
            laj.append("Kshobhita (agitated)")
        # Deeptadi (Phaladeepika 3): by dignity, combustion and company
        sun_gap = abs((lons[p] - lons["Sun"] + 180) % 360 - 180)
        comb_orb = {"Moon": 12, "Mars": 17, "Mercury": 14, "Jupiter": 11, "Venus": 10, "Saturn": 15}.get(p, 0)
        if p != "Sun" and sun_gap < comb_orb:
            deep = "Vikala (eclipsed by the Sun)"
        elif s == EXALT_SIGN[p]:
            deep = "Deepta (shining)"
        elif s in OWN[p]:
            deep = "Swastha (at ease)"
        elif s == (EXALT_SIGN[p] + 6) % 12:
            deep = "Khala (low)"
        elif rel[p].get(lord, 0) >= 2:
            deep = "Mudita (glad)"
        elif rel[p].get(lord, 0) == 1:
            deep = "Shanta (calm)"
        elif rel[p].get(lord, 0) <= -2:
            deep = "Peedita (troubled)"
        elif rel[p].get(lord, 0) == -1:
            deep = "Duhkhita (unhappy)"
        else:
            deep = "Deena (meek)"
        out[p] = {"baladi": baladi, "jagradadi": {"state": jag[0], "result_share": jag[1]}, "deeptadi": deep,
                  "lajjitadi": laj or ["none"],
                  "source": "BPHS 45", "status": "baladi/jagradadi/lajjitadi conditions verified; old state counted 0.25, the verse says negligible"}
    return out


def chart_lagna_sign(chart):
    return SIGNS.index(chart["lagna"]["sign"])


# ------------------------------------------------ Upagrahas (BPHS 25, Phaladeepika 25)
def upagrahas(b: BirthData, chart: dict) -> dict:
    sun = next(p for p in chart["planets"] if p["name"] == "Sun")["longitude"]
    dhuma = norm(sun + 133 + 20 / 60)
    vyati = norm(360 - dhuma)
    pari = norm(vyati + 180)
    indra = norm(360 - pari)
    upak = norm(indra + 16 + 40 / 60)
    jd = b.jd_ut()
    rise, sset, nrise = _sun_events(b)
    day = rise <= jd < sset
    wd = int(rise + b.tz_hours / 24 + 1.5) % 7
    if day:
        start, length, first = rise, (sset - rise) / 8, wd
    else:
        start, length, first = sset, (nrise - sset) / 8, (wd + 4) % 7
    order = [(first + i) % 7 for i in range(8)]
    sat_part = order.index(6)
    g_jd = start + sat_part * length

    def asc_at(j):
        swe.set_sid_mode(swe.SIDM_LAHIRI)
        return norm(swe.houses_ex(j, b.lat, b.lon, b"P", swe.FLG_SIDEREAL)[1][0])
    gulika = asc_at(g_jd)
    mandi = asc_at(g_jd + length / 2)
    asc_sign = chart_lagna_sign(chart)
    out = {}
    for n, l, src in [("Gulika", gulika, "BPHS 25 (start of Saturn's part)"),
                      ("Mandi", mandi, "Phaladeepika 25 (middle of Saturn's part; variant)"),
                      ("Dhuma", dhuma, "BPHS 25"), ("Vyatipata", vyati, "BPHS 25"),
                      ("Parivesha", pari, "BPHS 25"), ("Indrachapa", indra, "BPHS 25"),
                      ("Upaketu", upak, "BPHS 25")]:
        out[n] = {"longitude": round(l, 4), "sign": SIGNS[int(l // 30)],
                  "house": (int(l // 30) - asc_sign) % 12 + 1, "source": src}
    return out


# ------------------------------------------------ Special lagnas (BPHS 5)
def special_lagnas(b: BirthData) -> dict:
    jd = b.jd_ut()
    rise, _, _ = _sun_events(b)
    sun_rise = _planet_longitudes(rise, swe.SIDM_LAHIRI, False)["Sun"][0]
    hours = (jd - rise) * 24
    bl = norm(sun_rise + hours * 15)
    hl = norm(sun_rise + hours * 30)
    gl = norm(sun_rise + hours * 75)
    f = lambda l: {"longitude": round(l, 3), "sign": SIGNS[int(l // 30)]}
    return {"bhava_lagna": f(bl), "hora_lagna": f(hl), "ghati_lagna": f(gl),
            "use": {"hora_lagna": "wealth", "ghati_lagna": "power/status",
                    "bhava_lagna": "self, as from lagna"},
            "source": "BPHS 5", "status": "verified formula (Sun at sunrise + elapsed time)"}


# ------------------------------------------------ Elements & gunas (BPHS 76-77)
def elements_gunas(chart: dict) -> dict:
    el = {"fire": 0.0, "earth": 0.0, "air": 0.0, "water": 0.0}
    gu = {"sattva": 0, "rajas": 0, "tamas": 0}
    items = [(p["name"], int(p["longitude"] // 30)) for p in chart["planets"]] + \
        [("Lagna", chart_lagna_sign(chart))]
    for n, s in items:
        w = 2.0 if n in ("Lagna", "Moon") else 1.0
        key = "fire" if s in FIRE else "earth" if s in EARTH else "air" if s in AIR else "water"
        el[key] += w
        if n in GUNA:
            gu[GUNA[n]] += 1
    dom = max(el, key=el.get)
    low = min(el, key=el.get)
    return {"elements": el, "dominant": dom, "weakest": low, "gunas": gu,
            "source": "BPHS 76-77 (counting method: our design)",
            "hint": {"fire": "drive, heat", "earth": "practical, steady",
                     "air": "ideas, movement", "water": "feeling, care"}}


# ------------------------------------------------ Sudarshana (BPHS 74)
def sudarshana(chart: dict, age_years: int) -> dict:
    P = {p["name"]: int(p["longitude"] // 30) for p in chart["planets"]}
    refs = {"lagna": chart_lagna_sign(chart), "moon": P["Moon"], "sun": P["Sun"]}
    rows = []
    for h in range(1, 13):
        score = 0
        for r, s0 in refs.items():
            s = (s0 + h - 1) % 12
            for q, qs in P.items():
                if qs == s:
                    score += 1 if q in ("Jupiter", "Venus") else (
                        -1 if q in NAT_MAL else 0.5)
        rows.append({"house": h, "score": score})
    year_house = age_years % 12 + 1
    return {"houses": rows, "running_year_house": year_house,
            "source": "BPHS 74", "status": "verse_to_verify (scoring is our design)"}


# ------------------------------------------------ AV shodhana & pinda (BPHS 67-69)
RASHI_GUNAKA = [7, 10, 8, 4, 10, 5, 7, 8, 9, 5, 11, 12]
GRAHA_GUNAKA = {"Sun": 5, "Moon": 5, "Mars": 8, "Mercury": 5, "Jupiter": 10,
                "Venus": 7, "Saturn": 5}


def trikona_shodhana(row):
    r = list(row)
    for g in range(4):
        idx = [g, g + 4, g + 8]
        vals = [r[i] for i in idx]
        if 0 in vals:
            continue
        m = min(vals)
        for i in idx:
            r[i] -= m
    return r


def ekadhipatya_shodhana(row, occupied: set):
    r = list(row)
    pairs = [(0, 7), (1, 6), (2, 5), (8, 11), (9, 10)]   # Mars, Venus, Merc, Jup, Sat
    for a, b in pairs:
        oa, ob = a in occupied, b in occupied
        if r[a] == 0 or r[b] == 0:
            continue
        if oa and ob:
            continue
        if not oa and not ob:
            if r[a] == r[b]:
                r[a] = r[b] = 0
            else:
                lo = a if r[a] < r[b] else b
                hi_ = b if lo == a else a
                r[hi_] = r[lo]
        else:
            occ, emp = (a, b) if oa else (b, a)
            if r[occ] >= r[emp]:
                r[emp] = 0
            else:
                r[emp] = r[occ]
                # note: when the empty one is larger, it is reduced to the occupied value
    return r


def av_pinda(bav: dict, sign_of: dict) -> dict:
    out = {}
    occupied_by = {}
    for p in SEVEN:
        occupied_by.setdefault(sign_of[p], []).append(p)
    occ = set(occupied_by)
    for p, row in bav.items():
        t = trikona_shodhana(row)
        e = ekadhipatya_shodhana(t, occ)
        rp = sum(e[s] * RASHI_GUNAKA[s] for s in range(12))
        gp = sum(e[s] * sum(GRAHA_GUNAKA[q] for q in occupied_by.get(s, [])) for s in range(12))
        out[p] = {"after_trikona": t, "after_ekadhipatya": e, "rashi_pinda": rp,
                  "graha_pinda": gp, "shodhya_pinda": rp + gp}
    return {"planets": out, "source": "BPHS 67-69",
            "status": "BPHS 67-69 rules: trikona; ekadhipatya (both empty: equal->0, else larger->smaller; one occupied: occupied >= empty -> empty 0, else empty->occupied; both occupied: none)"}


# ------------------------------------------------ Yogas: Nabhasa (BPHS 35)
def nabhasa_yogas(chart: dict) -> list:
    asc = chart_lagna_sign(chart)
    P = {p["name"]: int(p["longitude"] // 30) for p in chart["planets"] if p["name"] in SEVEN}
    signs = set(P.values())
    houses = {(s - asc) % 12 + 1 for s in signs}
    found = []

    def add(n, hi, why, kind):
        found.append({"yoga": n, "yoga_hi": hi, "type": kind, "why": why,
                      "source": "BPHS 35", "status": "verse_to_verify"})
    if signs <= MOVABLE:
        add("Rajju", "रज्जु", "all planets in movable signs", "ashraya")
    elif signs <= FIXED:
        add("Musala", "मुसल", "all planets in fixed signs", "ashraya")
    elif signs <= DUAL:
        add("Nala", "नल", "all planets in dual signs", "ashraya")
    ben = [P[q] for q in ("Jupiter", "Venus", "Mercury", "Moon")]
    mal = [P[q] for q in ("Sun", "Mars", "Saturn")]
    kendra = {(asc + k) % 12 for k in (0, 3, 6, 9)}
    # BPHS 35: Mala / Sarpa need the benefics / malefics spread over three kendras
    if set(ben) <= kendra and not set(mal) & kendra and len(set(ben)) >= 3:
        add("Mala", "माला", "benefics in three kendras, malefics outside", "dala")
    if set(mal) <= kendra and not set(ben) & kendra and len(set(mal)) >= 3:
        add("Sarpa", "सर्प", "malefics in three kendras, benefics outside", "dala")
    n = len(signs)
    sank = {7: "Vallaki", 6: "Daama", 5: "Paasha", 4: "Kedara", 3: "Shoola", 2: "Yuga", 1: "Gola"}
    add(sank[n], sank[n], f"planets occupy {n} signs", "sankhya")
    H = houses
    akriti = [
        ("Gada", any(H == {a, b} for a, b in [(1, 4), (4, 7), (7, 10), (10, 1)]), "two successive kendras"),
        ("Shakata", H == {1, 7}, "only 1st and 7th"),
        ("Vihaga", H == {4, 10}, "only 4th and 10th"),
        ("Shringataka", H == {1, 5, 9}, "only trines"),
        ("Hala", any(H == t for t in ({2, 6, 10}, {3, 7, 11}, {4, 8, 12})), "other trines"),
        ("Kamala", H <= {1, 4, 7, 10} and len(H) == 4, "all four kendras"),
        ("Vapi", (H <= {2, 5, 8, 11} or H <= {3, 6, 9, 12}) and len(H) >= 3, "all outside kendras"),
        ("Yupa", H <= {1, 2, 3, 4} and len(H) == 4, "houses 1-4"),
        ("Shara", H <= {4, 5, 6, 7} and len(H) == 4, "houses 4-7"),
        ("Shakti", H <= {7, 8, 9, 10} and len(H) == 4, "houses 7-10"),
        ("Danda", H <= {10, 11, 12, 1} and len(H) == 4, "houses 10-1"),
        ("Chakra", H <= {1, 3, 5, 7, 9, 11} and len(H) == 6, "alternate houses from 1"),
        ("Samudra", H <= {2, 4, 6, 8, 10, 12} and len(H) == 6, "alternate houses from 2"),
    ]
    bset = {(P[q] - asc) % 12 + 1 for q in ("Jupiter", "Venus", "Mercury", "Moon")}
    mset = {(P[q] - asc) % 12 + 1 for q in ("Sun", "Mars", "Saturn")}
    akriti += [
        ("Vajra", bset <= {1, 7} and mset <= {4, 10}, "benefics in 1st and 7th, malefics in 4th and 10th"),
        ("Yava", mset <= {1, 7} and bset <= {4, 10}, "malefics in 1st and 7th, benefics in 4th and 10th"),
    ]
    for start in (2, 3, 5, 6, 8, 9, 11, 12):          # Ardhachandra: 7 consecutive houses from a non-kendra
        span = {(start + k - 1) % 12 + 1 for k in range(7)}
        if H <= span and start in H and ((start + 5) % 12 + 1) in H:
            akriti.append(("Ardhachandra", True, f"7 consecutive houses from {start}"))
            break
    for name, ok, why in akriti:
        if ok:
            add(name, name, why, "akriti")
    for start, name in [(1, "Nauka"), (4, "Koota"), (7, "Chhatra"), (10, "Chapa")]:
        span = {(start + k - 1) % 12 + 1 for k in range(7)}
        if H <= span and start in H and ((start + 5) % 12 + 1) in H:
            add(name, name, f"7 consecutive houses from {start}", "akriti")
    return found


# ------------------------------------------------ Moon / Sun yogas (BPHS 37-38)
def moon_sun_yogas(chart: dict) -> list:
    P = {p["name"]: int(p["longitude"] // 30) for p in chart["planets"]}
    out = []
    five = ["Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
    m = P["Moon"]
    s2 = [q for q in five if P[q] == (m + 1) % 12]
    s12 = [q for q in five if P[q] == (m - 1) % 12]
    if s2 and s12:
        out.append(("Durudhara", "दुरुधरा", f"{s2} 2nd and {s12} 12th from Moon", +0.5))
    elif s2:
        out.append(("Sunapha", "सुनफा", f"{s2} in 2nd from Moon", +0.4))
    elif s12:
        out.append(("Anapha", "अनफा", f"{s12} in 12th from Moon", +0.4))
    adhi = [q for q in ("Mercury", "Jupiter", "Venus") if (P[q] - m) % 12 + 1 in (6, 7, 8)]
    if len(adhi) >= 2:
        out.append(("Adhi yoga", "अधि योग", f"{adhi} in 6/7/8 from Moon", +0.6))
    s = P["Sun"]
    v2 = [q for q in five if P[q] == (s + 1) % 12]
    v12 = [q for q in five if P[q] == (s - 1) % 12]
    if v2 and v12:
        out.append(("Ubhayachari", "उभयचारी", f"{v2} 2nd and {v12} 12th from Sun", +0.4))
    elif v2:
        out.append(("Vesi", "वेशि", f"{v2} in 2nd from Sun", +0.3))
    elif v12:
        out.append(("Vasi", "वाशि", f"{v12} in 12th from Sun", +0.3))
    return [{"yoga": a, "yoga_hi": b, "why": c, "base_weight": d,
             "source": "BPHS 37-38", "status": "verified definitions"} for a, b, c, d in out]


# ------------------------------------------------ Wealth / penury / ascetic (BPHS 41-42, 79)
def wealth_ascetic_yogas(chart: dict, planets: dict) -> list:
    asc = chart_lagna_sign(chart)
    lord = {h: SIGN_LORD[(asc + h - 1) % 12] for h in range(1, 13)}
    P = {p["name"]: int(p["longitude"] // 30) for p in chart["planets"]}
    out = []

    def linked(a, b):
        return a == b or P[a] == P[b] or (P[a] in OWN.get(b, []) and P[b] in OWN.get(a, []))
    wealth_l = {lord[2], lord[11]}
    luck_l = {lord[1], lord[5], lord[9]}
    for a in wealth_l:
        for b in luck_l:
            if a != b and linked(a, b):
                out.append({"yoga": "Dhana yoga", "yoga_hi": "धन योग",
                            "why": f"wealth lord {a} linked with {b}", "base_weight": 0.6,
                            "source": "BPHS 41", "status": "verse_to_verify"})
    l9 = lord[9]
    if (P[l9] in OWN.get(l9, []) or P[l9] == EXALT_SIGN.get(l9)) and \
            planets[l9]["house"] in (1, 4, 7, 10, 5, 9) and planets[lord[1]]["S"] >= 1:
        out.append({"yoga": "Lakshmi yoga", "yoga_hi": "लक्ष्मी योग",
                    "why": "strong 9th lord in kendra/kona, strong lagna lord",
                    "base_weight": 0.7, "source": "BPHS 41 / Phaladeepika 6",
                    "status": "verse_to_verify"})
    if planets[lord[11]]["house"] in (6, 8, 12) and planets[lord[1]]["S"] < 1:
        out.append({"yoga": "Daridra tendency", "yoga_hi": "दरिद्र योग (प्रवृत्ति)",
                    "why": "11th lord in 6/8/12 with weak lagna lord",
                    "base_weight": -0.4, "source": "BPHS 42", "status": "verse_to_verify"})
    # BPHS 41 (selected, general forms)
    if P[lord[1]] == (asc + 1) % 12 and P[lord[2]] == asc:
        out.append({"yoga": "Dhana yoga", "yoga_hi": "धन योग", "why": "lagna lord and 2nd lord exchange signs",
                    "base_weight": 0.6, "source": "BPHS 41", "status": "rule"})
    if lord[2] == lord[11] or (P[lord[2]] == P[lord[11]] and planets[lord[2]]["house"] in (1, 4, 5, 7, 9, 10, 11)):
        out.append({"yoga": "Dhana yoga", "yoga_hi": "धन योग", "why": "2nd and 11th lords together in a good house",
                    "base_weight": 0.5, "source": "BPHS 41", "status": "rule"})
    # BPHS 42 (poverty tendencies; always shown as a tendency, never a fate)
    if P[lord[1]] == (asc + 11) % 12 and P[lord[12]] == asc:
        out.append({"yoga": "Daridra tendency", "yoga_hi": "दरिद्र योग (प्रवृत्ति)", "why": "lagna lord and 12th lord exchange signs",
                    "base_weight": -0.4, "source": "BPHS 42", "status": "rule"})
    if planets[lord[1]]["house"] in (6, 8, 12) and planets[lord[2]]["house"] in (6, 8, 12) and planets[lord[1]]["S"] < 1:
        out.append({"yoga": "Daridra tendency", "yoga_hi": "दरिद्र योग (प्रवृत्ति)", "why": "weak lagna lord and 2nd lord both in hidden houses",
                    "base_weight": -0.4, "source": "BPHS 42", "status": "rule"})
    # BPHS 79 Pravrajya: four or more planets in one sign, with the 10th lord among them; the strongest names the path
    by = {}
    for q in SEVEN:
        by.setdefault(P[q], []).append(q)
    PATH = {"Sun": "devotion to Shiva or the Sun, austere discipline", "Moon": "pilgrimage and devotion to the Goddess",
            "Mars": "ascetic discipline", "Mercury": "scholarly or philosophical renunciation", "Jupiter": "renunciation through knowledge and teaching",
            "Venus": "devotion to Vishnu, temple service", "Saturn": "strict austerity"}
    for s_, mem in by.items():
        if len(mem) >= 4 and lord[10] in mem:
            strongest = max(mem, key=lambda q: planets[q]["S"])
            comb = strongest != "Sun" and abs((P[strongest] - P["Sun"])) == 0 and planets[strongest].get("dignity") == "combust"
            out.append({"yoga": "Pravrajya (renunciation) tendency", "yoga_hi": "प्रव्रज्या योग",
                        "why": f"{len(mem)} planets in {SIGNS[s_]} with the 10th lord; strongest {strongest}: {PATH[strongest]}" + ("; weakened by combustion" if comb else ""),
                        "base_weight": 0.3, "source": "BPHS 79", "status": "rule"})
    return out


# ------------------------------------------------ Livelihood (Phaladeepika 5)
PROFESSION = {
    "Sun": "government, administration, medicine, father's line, gold/copper",
    "Moon": "public dealing, liquids, food, agriculture, travel, caring work",
    "Mars": "land, engineering, police/army, fire, machinery, work as a surgeon or dentist, sports",
    "Mercury": "writing, accounts, trade, teaching, IT, communication, media",
    "Jupiter": "teaching, law, finance, religion, advice, management",
    "Venus": "arts, design, beauty, fashion, vehicles, hospitality, luxury goods",
    "Saturn": "labour, service, manufacturing, iron/oil, real estate, long processes",
    "Rahu": "technology, aviation, foreign/international work, research, media",
    "Ketu": "research, healing, occult/astrology, spiritual work, coding",
}


def livelihood(chart: dict, planets: dict) -> dict:
    asc = chart_lagna_sign(chart)
    P = {p["name"]: p for p in chart["planets"]}
    refs = {"lagna": (asc, planets[SIGN_LORD[asc]]["S"]),
            "Moon": (int(P["Moon"]["longitude"] // 30), planets["Moon"]["S"]),
            "Sun": (int(P["Sun"]["longitude"] // 30), planets["Sun"]["S"])}
    ref = max(refs, key=lambda k: refs[k][1])
    tenth = (refs[ref][0] + 9) % 12
    lord10 = SIGN_LORD[tenth]
    nav_sign = SIGNS.index(P[lord10]["navamsa"])
    karaka = SIGN_LORD[nav_sign]
    in10 = [q for q in SEVEN + ["Rahu", "Ketu"] if int(P[q]["longitude"] // 30) == tenth]
    return {"counted_from": ref, "tenth_lord": lord10,
            "navamsa_dispositor_of_10th_lord": karaka,
            "main_indication": PROFESSION[karaka],
            "planets_in_10th": {q: PROFESSION[q] for q in in10},
            "source": "Phaladeepika 5 (method), descriptions paraphrased/modernised",
            "status": "verse_to_verify"}


# ------------------------------------------------ Body areas (Kalapurusha)
BODY = ["head", "face, throat", "arms, shoulders, breath", "chest, stomach",
        "heart, upper back", "intestines, digestion", "kidneys, lower back",
        "reproductive organs", "hips, thighs", "knees, bones, joints",
        "calves, circulation", "feet, sleep"]
BODY_HI = ["सिर", "मुख, गला", "भुजाएँ, श्वास", "छाती, पेट", "हृदय, पीठ", "आंतें, पाचन",
           "गुर्दे, कमर", "जननांग", "कूल्हे, जांघें", "घुटने, हड्डियाँ", "पिंडली, रक्त संचार",
           "पैर, नींद"]


def body_areas(chart: dict, houses: list, planets: dict) -> dict:
    asc = chart_lagna_sign(chart)
    weak = sorted(houses, key=lambda h: h["score"])[:3]
    care = []
    for h in weak:
        s = (asc + h["house"] - 1) % 12
        care.append({"house": h["house"], "area": BODY[s], "area_hi": BODY_HI[s]})
    six = (asc + 5) % 12
    return {"look_after": care, "sixth_house_sign_area": BODY[six],
            "note": "for routine care and check-ups only, never a diagnosis; see a doctor",
            "source": "Kalapurusha body map (BPHS 4); Phaladeepika 14 for diseases (not loaded)"}


# ------------------------------------------------ Inauspicious birth (BPHS 85-94)
GANDANTA = [(NAK_SPAN * 9 - NAK_SPAN / 4, NAK_SPAN * 9 + NAK_SPAN / 4, "Ashlesha-Magha"),
            (NAK_SPAN * 18 - NAK_SPAN / 4, NAK_SPAN * 18 + NAK_SPAN / 4, "Jyeshtha-Mula"),
            (360 - NAK_SPAN / 4, 360, "Revati-Ashwini"), (0, NAK_SPAN / 4, "Revati-Ashwini")]


def inauspicious_birth(b: BirthData, chart: dict) -> list:
    from daily import limbs
    jd = b.jd_ut()
    lm = limbs(jd)
    P = {p["name"]: p["longitude"] for p in chart["planets"]}
    out = []

    def add(name, hi, ch):
        out.append({"condition": name, "condition_hi": hi, "source": f"BPHS {ch}",
                    "remedy": "free form: prayer to the birth-star deity on the birth-star day, and feeding the needy as general seva (not a planet's daan); the chapter's shanti puja only if the family wishes it (not required, never sold as must-do)",
                    "note": "describe gently; never as a curse or fear"})
    if lm["tithi"] == "Amavasya":
        add("Amavasya birth", "अमावस्या जन्म", 86)
    if lm["paksha"] == "Krishna" and lm["tithi"] == "Chaturdashi":
        add("Krishna chaturdashi birth", "कृष्ण चतुर्दशी जन्म", 87)
    if lm["bhadra"] or lm["yoga_bad"]:
        add("Bhadra / harsh yoga at birth", "भद्रा/अशुभ योग जन्म", 88)
    m = P["Moon"]
    for a, z, n in GANDANTA:
        if a <= m < z:
            add(f"Gandanta ({n})", "गंडांत जन्म", 92)
    lg = chart.get("lagna", {}).get("longitude") if isinstance(chart.get("lagna"), dict) else None
    if lg is not None:
        for a, z, n in GANDANTA:
            if a <= lg < z:
                add(f"Lagna gandanta ({n})", "लग्न गंडांत", 92)
    nk = int(m // NAK_SPAN)
    if nk in (17, 18) and (NAK_SPAN * 18 - NAK_SPAN * 2 / 60 <= m < NAK_SPAN * 18 + NAK_SPAN * 2 / 60):
        add("Abhukta mula", "अभुक्त मूल", 93)
    sun = P["Sun"]
    sun_prev = _planet_longitudes(jd - 1, swe.SIDM_LAHIRI, False)["Sun"][0]
    sun_next = _planet_longitudes(jd + 1, swe.SIDM_LAHIRI, False)["Sun"][0]
    if int(sun_prev // 30) != int(sun // 30) or int(sun_next // 30) != int(sun // 30):
        add("Sankranti birth (Sun changing sign within a day)", "संक्रांति जन्म", 90)
    for fn, kind in [(swe.sol_eclipse_when_glob, "solar"), (swe.lun_eclipse_when, "lunar")]:
        r = fn(jd - 1, swe.FLG_MOSEPH)
        if abs(r[1][0] - jd) < 0.5:
            add(f"Birth during {kind} eclipse", "ग्रहण जन्म", 91)
    return out


# ------------------------------------------------ Planet maturity ages
MATURITY = {"Jupiter": 16, "Sun": 22, "Moon": 24, "Venus": 25, "Mars": 28,
            "Mercury": 32, "Saturn": 36, "Rahu": 42, "Ketu": 48}


def maturity(age: int) -> dict:
    done = [p for p, a in MATURITY.items() if a <= age]
    nxt = min(((a, p) for p, a in MATURITY.items() if a > age), default=None)
    return {"matured": done, "next": {"planet": nxt[1], "age": nxt[0]} if nxt else None,
            "source": "popular/traditional maturity ages", "status": "popular_not_classical"}


# ------------------------------------------------ Bhava bala (BPHS 27, simplified)
def bhava_bala(chart: dict, shadbala_res: dict, edges: list = None) -> dict:
    """BPHS 27 (method as in B.V. Raman, Graha and Bhava Balas): bhavadhipati bala (lord's shadbala)
    + bhava dig bala (by the kind of sign on the cusp) + bhava drishti bala (aspects on the cusp:
    Jupiter and Mercury in full, other benefics +1/4, malefics -1/4) + occupation (+60 Jupiter/Mercury,
    -60 Saturn/Mars/Sun). Equal houses with cusps at the middle of each sign from the lagna degree."""
    from strength import drishti_value
    asc = chart_lagna_sign(chart)
    asc_deg = chart["lagna"]["longitude"] % 30
    lons = {p["name"]: p["longitude"] for p in chart["planets"]}
    occ = {}
    for p in SEVEN:
        occ.setdefault((int(lons[p] // 30) - asc) % 12 + 1, []).append(p)
    elong = (lons["Moon"] - lons["Sun"]) % 360
    ben = {"Jupiter", "Venus", "Mercury"} | ({"Moon"} if 90 <= elong <= 270 else set())

    def kind(s, deg):
        if s in (2, 5, 6, 10) or (s == 8 and deg < 15):
            return "nara", 1
        if s in (3, 11) or (s == 9 and deg >= 15):
            return "jala", 4
        if s == 7:
            return "keeta", 7
        return "pashu", 10                      # Aries, Taurus, Leo, 2nd half Sagittarius, 1st half Capricorn
    out = {}
    for h in range(1, 13):
        s = (asc + h - 1) % 12
        cusp = s * 30 + asc_deg
        lord = SIGN_LORD[s]
        lord_v = shadbala_res["planets"][lord]["total_virupa"]
        k, strong_h = kind(s, asc_deg)
        dist = min((h - strong_h) % 12, (strong_h - h) % 12)          # 0..6 houses away
        dig = 60 - 10 * dist
        drik = 0.0
        for q in SEVEN:
            v = drishti_value(q, (cusp - lons[q]) % 360)
            if q in ("Jupiter", "Mercury"):
                drik += v
            else:
                drik += v / 4 if q in ben else -v / 4
        o = sum(60 for q in occ.get(h, []) if q in ("Jupiter", "Mercury")) - sum(60 for q in occ.get(h, []) if q in ("Saturn", "Mars", "Sun"))
        tot = lord_v + dig + drik + o
        out[h] = {"lord": lord, "virupa": round(tot, 1), "rupas": round(tot / 60, 2),
                  "parts": {"lord": round(lord_v, 1), "dig": dig, "drishti": round(drik, 1), "occupation": o, "sign_kind": k}}
    ranked = sorted(out, key=lambda h: -out[h]["virupa"])
    return {"houses": out, "strongest": ranked[:3], "weakest": ranked[-3:], "source": "BPHS 27",
            "status": "built (Raman method; equal houses)"}


# ------------------------------------------------ Rashmi (planetary rays), BPHS 73
MAX_RAYS = {"Sun": 10, "Moon": 9, "Mars": 5, "Mercury": 5, "Jupiter": 7, "Venus": 8, "Saturn": 5}
DEEP_EX = {"Sun": 10, "Moon": 33, "Mars": 298, "Mercury": 165, "Jupiter": 95, "Venus": 357, "Saturn": 200}


def rashmi(chart: dict) -> dict:
    """Rays are full at deep exaltation and zero at deep debilitation, linear in between; doubled in own
    or exalted sign is NOT applied here (schools differ). Total rays: < 5 poor, 5-10 ordinary,
    10-20 comfortable, 20-30 prominent, > 30 eminent (BPHS 73, tradition's reading)."""
    lons = {p["name"]: p["longitude"] for p in chart["planets"]}
    rays = {}
    for p, mx in MAX_RAYS.items():
        d = abs((lons[p] - (DEEP_EX[p] + 180) + 180) % 360 - 180)       # distance from deep debilitation, 0..180
        rays[p] = round(mx * d / 180, 2)
    tot = round(sum(rays.values()), 1)
    band = "poor" if tot < 5 else "ordinary" if tot < 10 else "comfortable" if tot < 20 else "prominent" if tot < 30 else "eminent"
    return {"planets": rays, "total": tot, "band": band, "source": "BPHS 73", "status": "built (linear rays; no own-sign doubling)"}
