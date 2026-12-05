"""Computations for rules adopted from the teacher's notes (see
rules/teacher_notes.py for each rule's source and weight)."""
from __future__ import annotations

from chart import SIGNS, SIGN_LORD, OWN, NAK_SPAN, NAKSHATRAS, navamsa_sign
from strength import SEVEN, NAT_FRIENDS

EXALT_SIGN = {"Sun": 0, "Moon": 1, "Mars": 9, "Mercury": 5, "Jupiter": 3,
              "Venus": 11, "Saturn": 6}
MOVABLE, FIXED, DUAL = {0, 3, 6, 9}, {1, 4, 7, 10}, {2, 5, 8, 11}
MKS = {"Sun": 12, "Moon": 8, "Mars": 7, "Mercury": 7, "Jupiter": 3, "Venus": 6,
       "Saturn": 1, "Rahu": 9, "Ketu": 4}
PUSHKARA_NAV = {0: (7, 9), 1: (3, 5), 2: (6, 8), 3: (1, 3)}   # by element (sign % 4)
PUSHKARA_BHAGA = {0: 21, 4: 19, 8: 23, 1: 14, 5: 9, 9: 14}      # Jataka Parijata 1.58 (fire, earth)


def badhaka_lord(asc_sign: int):
    h = 11 if asc_sign in MOVABLE else (9 if asc_sign in FIXED else 7)
    return h, SIGN_LORD[(asc_sign + h - 1) % 12]


def in_mks(planet: str, house: int) -> bool:
    return MKS.get(planet) == house


def pushkara(lon: float) -> dict:
    s = int(lon // 30)
    part = int((lon % 30) // (30 / 9)) + 1
    nav = part in PUSHKARA_NAV[s % 4]
    bhaga = s in PUSHKARA_BHAGA and abs((lon % 30) - PUSHKARA_BHAGA[s]) < 1
    return {"pushkara_navamsa": nav, "pushkara_bhaga": bhaga}


def neecha_bhanga(p: str, sign_of: dict, asc_sign: int, aspects: set) -> list:
    """Classical cancellation conditions present for a debilitated planet."""
    s = sign_of[p]
    disp = SIGN_LORD[s]
    ex_lord = SIGN_LORD[EXALT_SIGN[p]]
    exalted_here = [q for q, e in EXALT_SIGN.items() if e == s]
    moon = sign_of["Moon"]
    kendra = lambda x: (sign_of[x] - asc_sign) % 12 in (0, 3, 6, 9) or \
        (sign_of[x] - moon) % 12 in (0, 3, 6, 9)
    c = []
    if kendra(disp):
        c.append(f"sign lord {disp} in kendra from lagna/Moon")
    if ex_lord != disp and kendra(ex_lord):
        c.append(f"lord of its exaltation sign {ex_lord} in kendra")
    for q in exalted_here:
        if q != p and kendra(q):
            c.append(f"{q} (exalted in this sign) in kendra")
    if (disp, p) in aspects:
        c.append(f"sign lord {disp} aspects it")
    if sign_of[disp] == s and disp != p:
        c.append(f"sign lord {disp} sits with it")
    if sign_of[disp] in OWN.get(p, []):
        c.append(f"exchange with sign lord {disp}")
    if navamsa_sign_of(p, sign_of) == EXALT_SIGN[p]:
        c.append("exalted in navamsa")
    return c


_NAV = {}


def navamsa_sign_of(p, sign_of):
    return _NAV.get(p)


def set_navamsa(lons: dict):
    _NAV.clear()
    for p, l in lons.items():
        _NAV[p] = navamsa_sign(l)


# ------------------------------------------------ yogas from notes (classical names)
def extra_yogas(planets: dict, sign_of: dict, asc_sign: int, lons: dict) -> list:
    out = []
    lords = {h: SIGN_LORD[(asc_sign + h - 1) % 12] for h in range(1, 13)}
    ben = {"Jupiter", "Venus", "Mercury", "Moon"}
    mal = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}

    def add(name, hi, members, w, src, tier, why):
        out.append({"yoga": name, "yoga_hi": hi, "members": members, "base_weight": w,
                    "source": src, "tier": tier, "why": why})
    for dh, nm, hi in [(6, "Harsha", "हर्ष"), (8, "Sarala", "सरल"), (12, "Vimala", "विमल")]:
        l = lords[dh]
        if planets[l]["house"] in (6, 8, 12):
            add(f"{nm} (Viparita)", f"{hi} (विपरीत राज योग)", [l], 0.5,
                "classical (Uttara Kalamrita)", "A", f"{dh}th lord {l} in house {planets[l]['house']}")
    for ref, rs in (("lagna", asc_sign), ("Moon", sign_of["Moon"])):
        tenth = (rs + 9) % 12
        occ = [q for q in SEVEN if sign_of[q] == tenth]
        if occ and set(occ) <= ben:
            add("Amala", "अमला", occ, 0.5, "Phaladeepika 6", "A", f"benefic {occ} in 10th from {ref}")
            break
    kend = {(asc_sign + k) % 12 for k in (0, 3, 6, 9)}
    in_kendra = [q for q in SEVEN if sign_of[q] in kend]
    s6, s8 = (asc_sign + 5) % 12, (asc_sign + 7) % 12
    occ68 = [q for q in SEVEN + ["Rahu", "Ketu"] if sign_of[q] in (s6, s8)]
    if in_kendra and set(in_kendra) <= ben and set(occ68) <= ben:
        add("Parvata", "पर्वत", in_kendra, 0.5, "BPHS 36 / Phaladeepika 6", "A",
            "only benefics in kendras; 6th/8th empty or benefic")
    ll = lords[1]
    if sign_of[ll] == EXALT_SIGN.get(ll) and planets[ll]["house"] in (1, 4, 7, 10):
        jup_asp = (sign_of[ll] - sign_of["Jupiter"]) % 12 + 1 in (5, 7, 9) or sign_of[ll] == sign_of["Jupiter"]
        if jup_asp:
            add("Chamara", "चामर", [ll, "Jupiter"], 0.6, "BPHS 36", "A",
                "exalted lagna lord in kendra with Jupiter's aspect")
    sep = abs((lons["Sun"] - lons["Mercury"] + 180) % 360 - 180)
    if sign_of["Sun"] == sign_of["Mercury"] and sep > 8:
        add("Budhaditya", "बुधादित्य", ["Sun", "Mercury"], 0.3, "popular practice", "B",
            "Sun and Mercury together, Mercury not deeply combust")
    if sign_of["Jupiter"] == sign_of["Rahu"]:
        add("Guru-chandal (popular)", "गुरु चांडाल", ["Jupiter", "Rahu"], -0.3, "popular practice", "B",
            "Jupiter with Rahu: unconventional views, friction with teachers")
    if sign_of["Mars"] == sign_of["Rahu"]:
        add("Angaraka (popular)", "अंगारक", ["Mars", "Rahu"], -0.3, "popular practice", "B",
            "Mars with Rahu: impulsiveness, accident care")
    l5, l7 = lords[5], lords[7]
    if l5 != l7 and (sign_of[l5] == sign_of[l7] or
                     (sign_of[l5] in OWN.get(l7, []) and sign_of[l7] in OWN.get(l5, [])) or
                     (sign_of[l5] - sign_of[l7]) % 12 == 6):
        add("Love-marriage link", "प्रेम विवाह योग", [l5, l7], 0.3, "modern practice", "B",
            f"5th lord {l5} and 7th lord {l7} linked")
    return out


# ------------------------------------------------ child capacity (Phaladeepika 12)
def bija_kshetra(lons: dict) -> dict:
    from chart import norm
    bija = norm(lons["Sun"] + lons["Venus"] + lons["Jupiter"])
    kshe = norm(lons["Moon"] + lons["Mars"] + lons["Jupiter"])
    bs, bn = int(bija // 30), navamsa_sign(bija)
    ks, kn = int(kshe // 30), navamsa_sign(kshe)
    return {"bija_sphuta": {"sign": SIGNS[bs], "navamsa": SIGNS[bn],
                            "favourable": bs % 2 == 0 and bn % 2 == 0},
            "kshetra_sphuta": {"sign": SIGNS[ks], "navamsa": SIGNS[kn],
                               "favourable": ks % 2 == 1 and kn % 2 == 1},
            "note": "consultant only; never a verdict on fertility - medical advice comes first",
            "source": "Phaladeepika 12", "tier": "A"}


def child_houses():
    return {"first_child": 5, "second_child": 7, "third_child": 9, "tier": "B"}


# ------------------------------------------------ Ashtakavarga uses
KARAKA_BHAVA = {"Sun": (9, "father"), "Moon": (4, "mother, peace"), "Mars": (3, "siblings, courage"),
                "Mercury": (2, "speech"), "Jupiter": (5, "children, wisdom"), "Venus": (7, "spouse")}


def karaka_bindus(bav: dict, sign_of: dict) -> dict:
    out = {}
    for p, (h, m) in KARAKA_BHAVA.items():
        s = (sign_of[p] + h - 1) % 12
        b = bav[p][s]
        out[p] = {"matter": m, "house_from_planet": h, "bindus": b,
                  "reading": "strong" if b >= 5 else "average" if b == 4 else "weak"}
    return out


def sav_flow(sav: list, asc_sign: int) -> dict:
    h = lambda n: sav[(asc_sign + n - 1) % 12]
    return {"effort_over_luck(10>9)": h(10) > h(9), "gains_over_effort(11>10)": h(11) > h(10),
            "income_over_spend(12<11)": h(12) < h(11),
            "values": {9: h(9), 10: h(10), 11: h(11), 12: h(12)}, "tier": "B"}


def good_months(bav: dict) -> dict:
    """Signs where the Sun has the most own bindus = best solar months."""
    row = bav["Sun"]
    best = sorted(range(12), key=lambda s: -row[s])[:3]
    avoid = [s for s in range(12) if row[s] <= 2]
    return {"best_sun_signs": [SIGNS[s] for s in best], "weak_sun_signs": [SIGNS[s] for s in avoid],
            "source": "BPHS 70", "tier": "A"}


# ------------------------------------------------ sensitive points (BPHS 44)
def sensitive_points(chart: dict) -> dict:
    asc_lon = chart["lagna"]["longitude"]
    asc = int(asc_lon // 30)
    dk = int((asc_lon % 30) // 10)
    eighth = (asc + 7) % 12
    d22_sign = (eighth + 4 * dk) % 12
    moon = next(p for p in chart["planets"] if p["name"] == "Moon")["longitude"]
    n64 = (navamsa_sign(moon) + 3) % 12
    return {"22nd_drekkana_lord": SIGN_LORD[d22_sign], "64th_navamsa_from_moon": SIGNS[n64],
            "use": "health-care timing only (never told as danger)", "source": "BPHS 44", "tier": "A"}


# ------------------------------------------------ panchang yogas
AMRIT_SIDDHI = {0: "Hasta", 1: "Mrigashira", 2: "Ashwini", 3: "Anuradha", 4: "Pushya",
                5: "Revati", 6: "Rohini"}
YAMAGHANTA = {0: "Magha", 1: "Vishakha", 2: "Ardra", 3: "Mula", 4: "Krittika",
              5: "Rohini", 6: "Hasta"}
JWALAMUKHI = {("Mula", 1), ("Bharani", 5), ("Krittika", 8), ("Rohini", 9), ("Ashlesha", 10)}
AANANDADI = ["Aananda", "Kaladanda", "Dhumra", "Prajapati", "Saumya", "Dhwanksha", "Dhwaja",
             "Shrivatsa", "Vajra", "Mudgara", "Chhatra", "Mitra", "Manasa", "Padma", "Lumbaka",
             "Utpata", "Mrityu", "Kana", "Siddhi", "Shubha", "Amrita", "Musala", "Gada",
             "Matanga", "Rakshasa", "Chara", "Sthira", "Vardhamana"]
AANANDADI_GOOD = {"Aananda", "Prajapati", "Saumya", "Dhwaja", "Shrivatsa", "Chhatra", "Mitra",
                  "Manasa", "Siddhi", "Shubha", "Amrita", "Matanga", "Sthira", "Vardhamana"}
AANANDADI_BAD = {"Kaladanda", "Dhumra", "Vajra", "Mudgara", "Lumbaka", "Utpata", "Mrityu",
                 "Kana", "Gada", "Rakshasa"}
ANANDADI_START = {0: 0, 1: 4, 2: 8, 3: 12, 4: 16, 5: 20, 6: 24}   # index in 28-nakshatra list
ABHIJIT_START, ABHIJIT_END = 276 + 40 / 60, 280 + 53 / 60 + 20 / 3600


def nak28(moon_lon: float) -> int:
    """Index in the 28-nakshatra list (Abhijit inserted after Uttara Ashadha)."""
    if ABHIJIT_START <= moon_lon < ABHIJIT_END:
        return 21
    n = int(moon_lon // NAK_SPAN)
    return n if n <= 20 else n + 1


def panchang_yogas(weekday: int, moon_lon: float, sun_lon: float, tithi_no: int) -> list:
    out = []
    nk = NAKSHATRAS[int(moon_lon // NAK_SPAN)]
    if AMRIT_SIDDHI[weekday] == nk:
        out.append(("Amrit siddhi", "अमृत सिद्धि", +1))
    if YAMAGHANTA[weekday] == nk:
        out.append(("Yamaghanta", "यमघंट", -1))
    t = (tithi_no - 1) % 15 + 1
    if (nk, t) in JWALAMUKHI:
        out.append(("Jwalamukhi", "ज्वालामुखी", -1))
    d = (int(moon_lon // NAK_SPAN) - int(sun_lon // NAK_SPAN)) % 27 + 1
    if d in (4, 6, 9, 10, 13, 20):
        out.append(("Ravi yoga", "रवि योग", +1))
    a = AANANDADI[(nak28(moon_lon) - ANANDADI_START[weekday]) % 28]
    out.append((f"{a} (Aanandadi)", a, +1 if a in AANANDADI_GOOD else (-1 if a in AANANDADI_BAD else 0)))
    return [{"yoga": n, "yoga_hi": h, "effect": e, "tier": "B"} for n, h, e in out]


# ------------------------------------------------ Lal Kitab rin (secondary sources)
RIN = [
 ("Pitri rin (ancestors)", "पितृ ऋण", ["Venus", "Mercury", "Rahu"], [2, 5, 9, 12], "agreed by 2+ sources"),
 ("Matri rin (mother)", "मातृ ऋण", ["Ketu"], [4], "agreed by 2+ sources"),
 ("Swa rin (self)", "स्व ऋण", ["Venus", "Saturn", "Rahu", "Ketu"], [5], "agreed by 2+ sources"),
 ("Stri rin (wife)", "स्त्री ऋण", ["Sun", "Rahu"], [2, 7], "core agreed; lists differ"),
 ("Bandhu rin (relatives)", "बंधु ऋण", ["Mercury", "Ketu"], [1, 8], "single source"),
 ("Kanya rin (daughter/sister)", "कन्या ऋण", ["Moon"], [3, 6], "single source"),
]


def lk_rin(planets: dict) -> list:
    out = []
    for name, hi, ps, hs, agree in RIN:
        hit = [p for p in ps if planets[p]["house"] in hs]
        if hit:
            out.append({"rin": name, "rin_hi": hi, "planets": hit, "agreement": agree,
                        "remedy": "family remedy: equal small contribution from blood relatives, "
                                  "offered together at a place of worship / charity (Lal Kitab practice)",
                        "tier": "C" if agree == "single source" else "C+",
                        "note": "Lal Kitab via secondary sources; check against the 1952 edition"})
    return out


# ------------------------------------------------ gems: finger / metal / day, conflicts
GEM_WEAR = {"Sun": ("ring finger", "gold or copper", "Sunday"),
            "Moon": ("little finger", "silver", "Monday"),
            "Mars": ("ring finger", "gold or copper", "Tuesday"),
            "Mercury": ("little finger", "gold or silver", "Wednesday"),
            "Jupiter": ("index finger", "gold", "Thursday"),
            "Venus": ("middle or ring finger (schools differ)", "silver or platinum", "Friday"),
            "Saturn": ("middle finger", "silver or panchdhatu", "Saturday"),
            "Rahu": ("middle finger", "silver", "Saturday"),
            "Ketu": ("ring or little finger", "silver", "Tuesday")}


def gem_conflicts(planets_with_gems: list) -> list:
    out = []
    for i, a in enumerate(planets_with_gems):
        for b in planets_with_gems[i + 1:]:
            if a in NAT_FRIENDS and b in NAT_FRIENDS[a][1] or b in NAT_FRIENDS and a in NAT_FRIENDS[b][1]:
                out.append(f"do not wear {a} and {b} gems together (natural enemies)")
    return out


# ------------------------------------------------ double transit events (K.N. Rao)
DT_EVENT = {7: "marriage/partnership", 5: "children/studies", 4: "property/home/vehicle",
            10: "career rise/job change", 11: "gains/income", 12: "foreign travel/investment",
            9: "fortune/higher study", 2: "savings/family addition"}


def double_transit_events(houses: list) -> list:
    return [{"house": h, "event": DT_EVENT[h]} for h in houses if h in DT_EVENT]


# ------------------------------------------------ Jaimini karaka houses
KARAKA_HOUSES = {"Atmakaraka": [1], "Amatyakaraka": [2, 10, 11], "Bhratrikaraka": [3, 9],
                 "Matrikaraka": [4], "Putrakaraka": [5], "Gnatikaraka": [6, 8, 12],
                 "Darakaraka": [7]}
AK_THEME = {"Sun": "lead with integrity; learn humility", "Moon": "care for others; keep emotional boundaries",
            "Mars": "courage for good causes; master anger", "Mercury": "communicate and learn; steady the mind",
            "Jupiter": "teach and guide; avoid rigidity", "Venus": "create beauty and harmony; avoid excess",
            "Saturn": "serve with patience and discipline; accept slow growth"}


def karaka_alerts(karakas: list, sign_of: dict) -> list:
    k = {x["karaka"]: x["planet"] for x in karakas}
    gk = k["Gnatikaraka"]
    out = []
    for name, p in k.items():
        if name != "Gnatikaraka" and sign_of[p] == sign_of[gk]:
            out.append(f"{gk} (the obstacle indicator, gnatikaraka) sits with {p} ({name}): matters of house {', '.join(str(h) for h in KARAKA_HOUSES[name])} need patience")
    return out


# ------------------------------------------------ careers / study subject
CAREER_EXTRA = {"Rahu": "technology, aviation, foreign/international work, research, media",
                "Ketu": "research, healing, occult/astrology, spiritual work, coding"}
SUBJECT = {"Sun": "political science, medicine, government/competitive exams",
           "Moon": "hospitality, nursing, psychology, marine fields",
           "Mars": "engineering, chemistry, defence/police, dentistry",
           "Mercury": "commerce, CA, marketing, law, communication",
           "Jupiter": "economics, law, teaching, astronomy",
           "Venus": "fine arts, design, fashion, media, software",
           "Saturn": "mechanical engineering, agriculture, archaeology, hardware",
           "Rahu": "international studies, IT, electronics, aviation, research",
           "Ketu": "research, philosophy, healing sciences, spiritual studies"}


def study_subject(planets: dict, asc_sign: int) -> dict:
    l4 = SIGN_LORD[(asc_sign + 3) % 12]
    l5 = SIGN_LORD[(asc_sign + 4) % 12]
    best = max((l4, l5), key=lambda p: planets[p]["S"])
    return {"4th_lord": l4, "5th_lord": l5, "stronger": best, "fields": SUBJECT[best], "tier": "B"}
