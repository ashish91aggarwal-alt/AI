"""Nakshatra lore and Ashtakavarga readings adopted through the knowledge scout (15 Dec 2026).

First batch came from scouting @officiallovegautam (20 reels watched). Nothing here is copied from the
reels: each item was checked against a higher source and is stored with a tier (A 1.0 classical text,
B 0.7 several modern authorities agree, C 0.4 single teacher or lists disagree) and its source.
Where the reel and the source differed, the source won (see rules/scouted_knowledge.py for the
full ledger, including what was rejected and why).

Every function returns plain data with `rule`, `tier` and `source`, so the rule-only report gate can
cite it. None of this is a dated prediction (see README: timing methods did not beat chance).
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chart import NAKSHATRAS, SIGNS
from daily import TARA, TARA_HI, TARA_SCORE

N = 27


def _nak(n):
    """1-based nakshatra number, wrapping."""
    return (n - 1) % N + 1


def count_from(janma_no, target_no):
    """Inclusive count from janma (janma = 1) to target, 1..27."""
    return (target_no - janma_no) % N + 1


# ------------------------------------------------------------------ Navatara (Tara chakra), tier A
def navatara(janma_no):
    """All 27 nakshatras grouped into the 9 taras for one birth star.
    Muhurta Chintamani / Muhurta tradition (tarabala); same cycle the engine already uses in daily.py."""
    rows = []
    for i in range(9):
        naks = [_nak(janma_no + i + 9 * k) for k in range(3)]
        rows.append({"tara_no": i + 1, "tara": TARA[i], "tara_hi": TARA_HI[i],
                     "good": TARA_SCORE[i] > 0, "neutral": TARA_SCORE[i] == 0,
                     "counts": [i + 1, i + 10, i + 19],
                     "nakshatras": [NAKSHATRAS[n - 1] for n in naks]})
    return {"rule": "navatara", "tier": "A", "source": "Muhurta tradition (tarabala); Muhurta Chintamani",
            "rows": rows}


def tara_of(janma_no, target_no):
    i = (target_no - janma_no) % 9
    return {"tara_no": i + 1, "tara": TARA[i], "good": TARA_SCORE[i] > 0}


def dasha_lord_tara(janma_no, lord_nak_no):
    """Tara of the nakshatra the dasha lord sits in, counted from the birth star.
    Tier C: taught by modern schools (SJC, the scouted teacher) to colour a dasha; not in BPHS."""
    t = tara_of(janma_no, lord_nak_no)
    return {**t, "rule": "dasha_lord_tara", "tier": "C",
            "source": "modern practice (Navatara for dasha); no classical verse found"}


# ------------------------------------------------------------------ special nakshatras, tier A
# Phaladeepika 26: v.28 names Janma 1, Karma 10, Adhana 19, Vainashika 23 (tier A); the Sarvatobhadra passage
# (wisdomlib OCR ~vv.49-50) adds Sanghatika, Samudayika, Jati, Desha, Abhisheka without clear counts, so
# Sanghatika 16 / Samudayika 18 are B (modern lists agree) and Jati 26 / Desha 27 are C (lists disagree:
# some give Jati 4, Desha 12). Malefic vedha harms the matter named; benefic vedha helps.
# Counts are inclusive from the janma star in the 27-star scheme (Vainashika is 22nd if Abhijit is counted).
SPECIAL = [
    (1, "Janma", "जन्म", "body and life", "A"),
    (10, "Karma", "कर्म", "work; distress when afflicted", "A"),
    (16, "Sanghatika", "सांघातिक", "loss when afflicted", "B"),
    (18, "Samudayika", "सामुदायिक", "untoward events when afflicted", "B"),
    (19, "Adhana", "आधान", "travel away from home when afflicted", "A"),
    (23, "Vainashika", "वैनाशिक", "quarrels with own people when afflicted", "A"),
    (26, "Jati", "जाति", "family line when afflicted", "C"),
    (27, "Desha", "देश", "one's place or country when afflicted", "C"),
    (25, "Manasa", "मानस", "the mind; worry when afflicted", "C"),
]
SPECIAL_SOURCE = {"A": "Phaladeepika 26.28",
                  "B": "Phaladeepika 26 Sarvatobhadra passage names it; count from modern lists (several agree)",
                  "C": "Jati/Desha: counts differ between sources. Manasa: modern SJC teaching (25th, some count 11th); the scouted teacher counts it "
                       "25th in the 28-star scheme with Abhijit, which lands one star earlier"}


def special_nakshatras(janma_no):
    out = []
    for cnt, name, hi, matter, tier in SPECIAL:
        n = _nak(janma_no + cnt - 1)
        out.append({"count": cnt, "name": name, "name_hi": hi, "nakshatra": NAKSHATRAS[n - 1],
                    "nakshatra_no": n, "matter": matter, "tier": tier, "source": SPECIAL_SOURCE[tier]})
    return {"rule": "special_nakshatras", "rows": out}


MALEFICS = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}


def transit_on_special(janma_no, transit_naks):
    """transit_naks: {planet: nakshatra_no} now. Reports planets sitting ON a special star.
    Tier B as a simplification: the full Sarvatobhadra vedha lines are not built yet (queued)."""
    hits = []
    sp = special_nakshatras(janma_no)["rows"]
    for p, nk in transit_naks.items():
        for r in sp:
            if r["nakshatra_no"] == nk:
                hits.append({"planet": p, "malefic": p in MALEFICS, "special": r["name"],
                             "matter": r["matter"], "tier": "B" if r["tier"] in ("A", "B") else "C"})
    return {"rule": "transit_on_special", "source": "Phaladeepika 26 (occupation only, no vedha lines)",
            "hits": hits, "note": "tradition, not a forecast"}


# ------------------------------------------------------------------ nakshatra mukha, tier A
URDHVA = {"Rohini", "Ardra", "Pushya", "Uttara Phalguni", "Uttara Ashadha", "Shravana", "Dhanishta",
          "Shatabhisha", "Uttara Bhadrapada"}
ADHO = {"Bharani", "Krittika", "Ashlesha", "Magha", "Purva Phalguni", "Vishakha", "Mula",
        "Purva Ashadha", "Purva Bhadrapada"}
MUKHA_USE = {
    "Urdhva": "upward work: raising a roof or upper floor, crowning ceremonies, flag or kalash on a temple, planting",
    "Adho": "downward work: foundations, wells, borewells, mining, digging, treasuries",
    "Tiryak": "level work: travel, vehicles, roads, ploughing, trade journeys",
}


def _check(name, allow_abhijit=False):
    if name not in NAKSHATRAS and not (allow_abhijit and name == "Abhijit"):
        raise ValueError("unknown nakshatra: %r" % name)


def nakshatra_mukha(name):
    _check(name)
    m = "Urdhva" if name in URDHVA else "Adho" if name in ADHO else "Tiryak"
    return {"rule": "nakshatra_mukha", "tier": "A", "mukha": m, "use": MUKHA_USE[m],
            "source": "Muhurta Chintamani / Narada Samhita (urdhva, adho, tiryak mukha)"}


# ------------------------------------------------------------------ nakshatra lochana, tier B
# Cycle of 4 over the 28 stars with Abhijit, starting from Rohini: Andha, Manda, Madhya, Sulochana.
# Classical use is prashna for a lost or stolen object (andha: found soon nearby east; sulochana: not found).
_STARS28 = NAKSHATRAS[:21] + ["Abhijit"] + NAKSHATRAS[21:]
LOCHANA = ["Andha", "Manda", "Madhya", "Sulochana"]
LOCHANA_USE = {"Andha": "lost object likely found soon (east)", "Manda": "found with effort (south)",
               "Madhya": "news of it but hard to get back (west)", "Sulochana": "unlikely to be found (north)"}


def nakshatra_lochana(name):
    _check(name, allow_abhijit=True)
    i = (_STARS28.index(name) - _STARS28.index("Rohini")) % 28
    l = LOCHANA[i % 4]
    return {"rule": "nakshatra_lochana", "tier": "B", "lochana": l, "use": LOCHANA_USE[l],
            "source": "Muhurta/prashna tradition for lost articles (several texts agree on the 4-cycle with Abhijit)",
            "note": "the teacher's use for business launches is not traditional and is not adopted"}


# ------------------------------------------------------------------ janma paya, tier C
PAYA = {1: "Swarna", 6: "Swarna", 11: "Swarna", 2: "Rajat", 5: "Rajat", 9: "Rajat",
        3: "Tamra", 7: "Tamra", 10: "Tamra", 4: "Loha", 8: "Loha", 12: "Loha"}
PAYA_HI = {"Swarna": "सोना", "Rajat": "चांदी", "Tamra": "तांबा", "Loha": "लोहा"}
PAYA_READ = {"Rajat": "favoured in panchang practice", "Tamra": "favoured; effort-made gains",
             "Swarna": "mixed: name more than ease", "Loha": "hard: delays and expenses, gains after effort"}


def janma_paya(moon_house):
    p = PAYA[moon_house]
    return {"rule": "janma_paya", "tier": "C", "paya": p, "paya_hi": PAYA_HI[p], "reading": PAYA_READ[p],
            "source": "panchang practice (Moon's house from lagna); no classical verse traced; "
                      "some traditions count from the birth nakshatra instead"}


# ------------------------------------------------------------------ Ashtakavarga readings, tier C
def _sav_by_house(chart):
    from strength import ashtakavarga
    so = {p["name"]: SIGNS.index(p["sign"]) for p in chart["planets"] if p["name"] not in ("Rahu", "Ketu")}
    asc = SIGNS.index(chart["lagna"]["sign"])
    so["Lagna"] = asc
    sav = ashtakavarga(so)["sav"]
    return [sav[(asc + h) % 12] for h in range(12)]          # index 0 = house 1


TRIKONA = {"Dharma": (1, 5, 9), "Artha": (2, 6, 10), "Kama": (3, 7, 11), "Moksha": (4, 8, 12)}


def sav_trikona(chart):
    """Purushartha weight: SAV totals of the four trikonas. Tier C (modern teaching)."""
    h = _sav_by_house(chart)
    tot = {k: sum(h[i - 1] for i in v) for k, v in TRIKONA.items()}
    return {"rule": "sav_trikona", "tier": "C", "totals": tot, "lead": max(tot, key=tot.get),
            "source": "modern Ashtakavarga teaching; groups are the classical purushartha trikonas (A)"}


def sav_wealth_balance(chart):
    """(2nd + 11th) - 12th SAV. Tier C. Extends the engine's sav_flow rule (B)."""
    h = _sav_by_house(chart)
    return {"rule": "sav_wealth_balance", "tier": "C", "value": h[1] + h[10] - h[11],
            "parts": {"2": h[1], "11": h[10], "12": h[11]},
            "source": "modern teaching; no fixed thresholds adopted (the reel's 25-40 bands are untested)"}


def sav_income_house(chart):
    """House that has the highest-SAV house as its 11th. Tier C (single modern teacher)."""
    h = _sav_by_house(chart)
    top = max(range(12), key=lambda i: h[i]) + 1
    src = (top - 11) % 12 + 1
    return {"rule": "sav_income_house", "tier": "C", "highest_sav_house": top, "income_house": src,
            "source": "single modern teacher (scouted); logic = 11th as gains from a house (bhavat bhavam, B)"}


# Planet in the 7th house of the navamsha (D9) and the partner's temperament. Tier C: a single modern
# teacher (scouted 16 Dec 2026); classical texts read the 7th lord and its navamsha instead. Traits only,
# never fidelity, harm or a marriage verdict; wording softened from the reel ("obsessive" -> intense).
D9_SEVENTH_NATURE = {
    "Venus": "romantic, with an eye for style and beauty",
    "Mars": "energetic and protective, can be quick-tempered",
    "Rahu": "intense, clever and unconventional",
    "Ketu": "detached, spiritual or inward-looking",
}


def d9_seventh_partner_nature(planets_in_d9_7th):
    """Temperament hints for the partner from planets in the D9 7th house. Tier C."""
    hits = {p: D9_SEVENTH_NATURE[p] for p in planets_in_d9_7th if p in D9_SEVENTH_NATURE}
    return {"rule": "d9_seventh_partner_nature", "tier": "C", "traits": hits,
            "source": "single modern teacher (@officiallovegautam DT9ZhIWk2Rn); not a classical verse"}


# ------------------------------------------------------------------ Star class -> work it suits, tier A
# Brihat Samhita 98.6-11 (rules/corpus/brihat_samhita_w5c.json); the class lists are muhurta.STAR_GROUP
# (Kalaprakasika 21). BS 98.11 names Hasta (not Punarvasu) among the movable stars: kept as a fallback.
STAR_CLASS_WORK = {
    "sthira": ("Brihat Samhita 98.6", "lasting starts: coronation, expiation, tree planting, town building, public works, sowing"),
    "laghu": ("Brihat Samhita 98.9", "trade and sales, learning, arts and crafts, wearing ornaments, buying vehicles"),
    "mridu": ("Brihat Samhita 98.10", "friendship, buying clothes and ornaments, music, auspicious acts"),
    "chara": ("Brihat Samhita 98.11", "movable works such as travel"),
    "sadharana": ("Brihat Samhita 98.11", "mixed results (soft and sharp together)"),
    # BS 98.7-8 give these classes harsh work only (punishment, confinement, deceit, weapons): held back
    "tikshna": ("Brihat Samhita 98.7", None),
    "ugra": ("Brihat Samhita 98.8", None),
}
BS_CHARA_VARIANT = {"Hasta"}          # BS 98.11 movable list adds Hasta; KP 21 has Punarvasu instead


def star_class_work(name):
    """Class of a nakshatra and the work Brihat Samhita says it suits. Harsh classes return work None (held back)."""
    from muhurta import STAR_GROUP
    _check(name)
    out = []
    for cls, members in STAR_GROUP.items():
        if name in members:
            ref, work = STAR_CLASS_WORK[cls]
            out.append({"class": cls, "work": work, "source": ref, "held_back": work is None})
    fallback = None
    if name in BS_CHARA_VARIANT:
        fallback = {"class": "chara", "work": STAR_CLASS_WORK["chara"][1], "source": "Brihat Samhita 98.11"}
    if name == "Punarvasu":
        fallback = {"class": None, "work": None, "source": "Brihat Samhita 98.11 leaves Punarvasu out of the movable list"}
    return {"rule": "star class -> suited work", "nakshatra": name, "classes": out, "fallback": fallback,
            "tier": "A", "source": "Brihat Samhita 98.6-11; classes Kalaprakasika 21"}


_BPHS24 = None


def bhava_lord_verse(lord_of, in_house, include_held_back=False):
    """BPHS 24: what Parashara says when the lord of house `lord_of` sits in house `in_house` (1-12).
    Reads rules/corpus/bphs_24.json (read 19 Dec 2026). Held-back halves (spouse, health, harsh labels,
    longevity) are left out unless include_held_back (private sacred reading only)."""
    global _BPHS24
    import json
    if not (1 <= lord_of <= 12 and 1 <= in_house <= 12):
        raise ValueError("houses are 1-12")
    if _BPHS24 is None:
        path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "rules", "corpus", "bphs_24.json")
        _BPHS24 = json.load(open(path))["rules"]
    n = (lord_of - 1) * 12 + in_house           # sloka order: lagna lord in 1..12, then 2nd lord ...
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "rules"))
    from corpus_loader import gate_hits
    hits = [(r, r["advise"] and not gate_hits(r)) for r in _BPHS24 if r["id"].rstrip("b") == f"bphs_24_{n}"]
    # conditional verses (with benefic / malefic, strong / weak) come back as both branches; `when` says which
    return {"rule": "lord of house in house (BPHS 24)", "lord_of": lord_of, "in_house": in_house,
            "lines": [{"text": r["content"], "ref": r["ref"], "when": r.get("when"), "held_back": not ok}
                      for r, ok in hits if ok or include_held_back],
            "tier": "A", "source": f"BPHS 24.{n} (Santhanam)"}


_BPHS25 = None
# engine/classical.py upagrahas() names -> BPHS 25 names
# Mandi is not mapped: classical.py computes it at the middle of Saturn's part (Phaladeepika), BPHS 25 speaks of Gulika only
UPAGRAHA_ALIAS = {"Parivesha": "Paridhi", "Indrachapa": "Chapa", "Upaketu": "Dhwaja", "Sikhi": "Dhwaja"}


def upagraha_house_verse(name, house, include_held_back=False):
    """BPHS 25: what Parashara says for an upagraha (Dhuma, Vyatipata, Paridhi, Chapa, Dhwaja, Gulika,
    Pranapada) in house 1-12. Reads rules/corpus/bphs_25_31.json (read 20 Dec 2026). Held-back halves
    (health, harsh labels, spouse, guarantees) are left out unless include_held_back (private reading only).
    BPHS 25.86-87: weigh these with the depositor's strength before using them."""
    global _BPHS25
    import json, re
    if not 1 <= house <= 12:
        raise ValueError("houses are 1-12")
    base = UPAGRAHA_ALIAS.get(name, name)
    if base not in ("Dhuma", "Vyatipata", "Paridhi", "Chapa", "Dhwaja", "Gulika", "Pranapada"):
        raise ValueError(f"unknown upagraha {name}")
    if _BPHS25 is None:
        path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "rules", "corpus", "bphs_25_31.json")
        _BPHS25 = [r for r in json.load(open(path))["rules"] if r["ref"].startswith("BPHS 25.")]
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "rules"))
    from corpus_loader import gate_hits
    hits = []
    for r in _BPHS25:
        m = re.match(r"(\w+).* in (\d+)\w\w house", r["for"])
        if m and m.group(1) == base and int(m.group(2)) == house:
            hits.append((r, r["advise"] and not gate_hits(r)))
    return {"rule": "upagraha in house (BPHS 25)", "upagraha": base, "house": house,
            "lines": [{"text": r["content"], "ref": r["ref"], "held_back": not ok}
                      for r, ok in hits if ok or include_held_back],
            "refs": sorted({r["ref"] for r, _ in hits}),
            "tier": "A", "source": "BPHS 25 (Santhanam); weigh with depositor per BPHS 25.86-87"}


KARAKA8 = ["Atmakaraka", "Amatyakaraka", "Bhratrikaraka", "Matrikaraka", "Pitrikaraka",
           "Putrakaraka", "Gnatikaraka", "Darakaraka"]


def chara_karakas_8(lons):
    """BPHS 32.3-8, 13-17: the eight-karaka scheme. Sun..Saturn and Rahu ranked by degrees
    travelled in the sign, highest first; Rahu counts as 30 minus his degrees in the sign.
    The engine's default is the seven-karaka list (engine/jaimini.py); this is the variant.
    Equal degrees are split by minutes, then seconds (32.3-8); only planets at the same
    longitude to the arc-second share a karaka (32.13-17): flagged in 'ties' so the sthira
    karaka can be used for the missing relative."""
    eight = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu"]
    deg = {p: (30 - lons[p] % 30) if p == "Rahu" else lons[p] % 30 for p in eight}
    order = sorted(eight, key=lambda p: -deg[p])
    ties = [(a, b) for i, a in enumerate(order) for b in order[i + 1:]
            if abs(deg[a] - deg[b]) < 1 / 3600]
    return {"rule": "eight chara karakas (BPHS 32)",
            "karakas": [{"karaka": KARAKA8[i], "planet": p, "degrees": round(deg[p], 4)}
                        for i, p in enumerate(order)],
            "ties": ties, "tier": "A",
            "source": "BPHS 32.3-8, 32.13-17 (Santhanam); rules/corpus/bphs_32_34_39_40.json"}


AMSA_NAMES = {2: "Parijatamsa", 3: "Uttamamsa", 4: "Gopuramsa", 5: "Simhasanamsa", 6: "Paravatamsa",
              7: "Devalokamsa", 8: "Brahmalokamsa", 9: "Airavatamsa"}
_BPHS41 = None


def good_vargas(planet, longitude):
    """How many of the ten vargas (BPHS 6.42-53, dasavarga) hold the planet in its own or exaltation sign.
    The verse also counts signs of the lords of the kendras from the arudha lagna; Santhanam advises against
    that wide reading, so it is left out here (as in yoga_rules_more._vaiseshika). The verse also ignores the
    vargas of a combust, defeated, weak or badly placed (avastha) planet: the caller must check that."""
    from vargas import VARGA_FN, EXALT_SIGN
    from chart import OWN
    if planet not in EXALT_SIGN:
        raise ValueError(f"good vargas are counted for Sun to Saturn, not {planet}")
    signs = [VARGA_FN[v](longitude) for v in ("D1", "D2", "D3", "D7", "D9", "D10", "D12", "D16", "D30", "D60")]
    return sum(s in OWN[planet] or s == EXALT_SIGN[planet] for s in signs)


def lord_amsa_verse(house, count, include_held_back=False):
    """BPHS 41.18-27: what the lord of a kendra (1, 4, 7, 10), the 5th or the 9th gives in Parijatamsa (2 good
    vargas) up to Airavatamsa (9). Below 2 there is no designation, and the verse is silent on 10."""
    global _BPHS41
    import json
    who = {1: "lord of a kendra", 4: "lord of a kendra", 7: "lord of a kendra", 10: "lord of a kendra",
           5: "5th lord", 9: "9th lord"}.get(house)
    if who is None:
        raise ValueError("BPHS 41.18-27 speaks only of the lords of 1, 4, 5, 7, 9 and 10")
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if _BPHS41 is None:
        with open(os.path.join(root, "rules", "corpus", "bphs_11_41_42_45.json"), encoding="utf-8") as f:
            _BPHS41 = {r["for"]: r for r in json.load(f)["rules"] if r["ref"].startswith("BPHS 41.")}
    sys.path.insert(0, os.path.join(root, "rules"))
    from corpus_loader import gate_hits
    r = _BPHS41.get(f"{who} in {AMSA_NAMES.get(count)}")
    held = bool(r) and not (r["advise"] and not gate_hits(r))
    return {"rule": "house lord by good vargas (BPHS 41)", "house": house, "good_vargas": count,
            "amsa": AMSA_NAMES.get(count), "text": r["content"] if r and (include_held_back or not held) else None,
            "held_back": held,
            "not_tested": "BPHS 6.52-53: ignore if the lord is combust, defeated in war, weak or in a bad avastha",
            "tier": "A", "source": (r["ref"] if r else "BPHS 41.18-27") + " (Santhanam)"}


def house_wellbeing(chart, house):
    """BPHS 11.14-16: the supports and strains the verse names for a house, each with what met it.
    No score and no verdict: the verse gives a list, not weights. Defeat in planetary war is not tested."""
    from chart import OWN, SIGN_LORD
    from classical_match import Chart, aspects
    from vargas import EXALT_SIGN
    from strength import compound_relations
    if not 1 <= house <= 12:
        raise ValueError("houses are 1-12")
    lon = {p["name"]: p["longitude"] for p in chart["planets"]}
    c = Chart({p: int(l // 30) for p, l in lon.items()}, int(chart["lagna"]["longitude"] // 30),
              waxing=(lon["Moon"] - lon["Sun"]) % 360 < 180)
    sign = (c.lagna + house - 1) % 12
    lord, s = c.lord(house), c.sign[c.lord(house)]
    sees = lambda p: c.sign[p] == sign or sign in aspects(p, c.sign[p])
    part = int(lon[lord] % 30 // 6)
    state = ["bala", "kumara", "yuva", "vriddha", "mrita"][part if s % 2 == 0 else 4 - part]
    awake = s in OWN[lord] or s == EXALT_SIGN[lord]
    rel = compound_relations({p: lon[p] for p in EXALT_SIGN})
    asleep = not awake and (s == (EXALT_SIGN[lord] + 6) % 12 or rel[lord][SIGN_LORD[s]] < 0)
    mates = [p for p in c.sign if p != lord and c.sign[p] == s]
    good, bad = [], []
    ben = sorted(p for p in c.benefics() if sees(p))
    if ben: good.append("joined or aspected by a benefic: " + ", ".join(ben))
    if state in ("yuva", "kumara"): good.append(f"lord {lord} in {state} state")
    if awake: good.append(f"lord {lord} awake (own or exaltation sign)")
    if c.house(lord) == 10: good.append(f"lord {lord} in the 10th")
    if not sees(lord): bad.append(f"not aspected by its lord {lord}")
    mal = [p for p in mates if p in c.malefics()]
    if mal: bad.append(f"lord {lord} with a malefic: " + ", ".join(mal))
    evil = [p for p in mates if p in {c.lord(h) for h in (3, 6, 8, 11, 12)}]
    if evil: bad.append(f"lord {lord} with the lord of the 3rd, 6th, 8th, 11th or 12th: " + ", ".join(evil))
    if state in ("vriddha", "mrita"): bad.append(f"lord {lord} in {state} state")
    if asleep: bad.append(f"lord {lord} asleep (enemy's or debilitation sign)")
    return {"rule": "house wellbeing (BPHS 11)", "house": house, "lord": lord, "supports": good, "strains": bad,
            "not_tested": "defeat in planetary war", "tier": "A", "source": "BPHS 11.14-16 (Santhanam)"}


_BPHS45 = None
SHAYANADI_STATES = ["Shayana", "Upaveshana", "Netrapani", "Prakasha", "Gamana", "Agamana", "Sabha", "Agama",
                    "Bhojana", "Nrityalipsa", "Kautuka", "Nidra"]


def shayanadi_state(planet_no, nakshatra_no, navamsa_no, janma_no, ghati_no, lagna_no):
    """BPHS 45.30-37: star x planet x navamsa number + birth star + running ghati + lagna, by 12 (0 = the 12th).
    Same formula as points_more.special, kept pure so the book's example can be tested."""
    r = (nakshatra_no * planet_no * navamsa_no + janma_no + ghati_no + lagna_no) % 12
    return SHAYANADI_STATES[(r or 12) - 1]


def shayanadi_verse(planet, state, include_held_back=False):
    """BPHS 45.40-146: what a planet gives in one of its twelve states. Reads rules/corpus/bphs_45b.json.
    Lines with a condition (house, sign, Moon phase, company) carry it in `when`; the reader checks it.
    The state changes with the ghati of birth (24 minutes), so it needs a well-known birth time."""
    global _BPHS45
    import json
    if state not in SHAYANADI_STATES:
        raise ValueError("unknown state " + str(state))
    if planet not in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"):
        raise ValueError("unknown planet " + str(planet))
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if _BPHS45 is None:
        _BPHS45 = json.load(open(os.path.join(root, "rules", "corpus", "bphs_45b.json"), encoding="utf-8"))["rules"]
    sys.path.insert(0, os.path.join(root, "rules"))
    from corpus_loader import gate_hits
    lines = []
    for r in _BPHS45:
        if r["planet"] == planet and r.get("state") == state:
            ok = r["advise"] and not gate_hits(r)
            if ok or include_held_back:
                lines.append({"text": r["content"], "ref": r["ref"], "when": r.get("when"), "held_back": not ok})
    return {"rule": "planet in a shayanadi state (BPHS 45)", "planet": planet, "state": state, "lines": lines,
            "tier": "A", "source": "BPHS 45.40-146 (Santhanam)", "conf": "uncertain: depends on the ghati of birth"}


def sav_house_bands(sav, asc_sign):
    """BPHS 72.3-8: a house or sign with more than 30 points is raised, 25-30 middling, under 25 weakened; and the
    wealth sign: 11th above 10th, 12th below 11th, lagna the highest of all. sav: 12 totals from Aries."""
    pts = {h: sav[(asc_sign + h - 1) % 12] for h in range(1, 13)}
    band = lambda n: "raised" if n > 30 else "middling" if n >= 25 else "weakened"
    wealth = pts[11] > pts[10] and pts[12] < pts[11] and pts[1] == max(pts.values())
    return {"rule": "house strength by total Ashtakavarga points", "points": pts,
            "bands": {h: band(n) for h, n in pts.items()}, "wealth_and_comfort": wealth,
            "tier": "A", "source": "BPHS 72.3-8 (Santhanam)"}


def life_thirds(house_of):
    """BPHS 72.9-10: houses 1-4 childhood, 5-8 youth and adulthood, 9-12 old age; the part with more benefics is
    happier, equal numbers mixed. house_of: planet -> house. A lean only, never a promise; the hard half of the
    verse is returned as 'needs more effort'. Moon counted as a benefic and Mercury as a benefic (no phase or company test)."""
    ben = {"Moon", "Mercury", "Jupiter", "Venus"}
    out = {}
    for name, lo in (("childhood", 1), ("youth and adulthood", 5), ("old age", 9)):
        here = [p for p, h in house_of.items() if lo <= h <= lo + 3]
        b, m = [p for p in here if p in ben], [p for p in here if p not in ben]
        out[name] = {"houses": [lo, lo + 3], "benefics": b, "malefics": m,
                     "lean": "easier" if len(b) > len(m) else "needs more effort" if len(m) > len(b) else "mixed"}
    return {"rule": "three parts of life", "parts": out, "tier": "A", "source": "BPHS 72.9-10 (Santhanam)"}


AIMS = {"dharma": (1, 5, 9), "artha": (2, 6, 10), "kama": (3, 7, 11), "moksha": (4, 8, 12)}
AIM_WORDS = {"dharma": "learning, principles and guidance", "artha": "work, effort and earning",
             "kama": "wishes, relationships and partnership", "moksha": "inner peace and the spiritual side"}


def lagna_lord_aim(house):
    """The group of houses (one of the four aims of life) the lagna lord sits in: a leaning of interest, one hint among
    many. The four groups are common modern teaching (B); reading the lagna lord's group as life's direction is one
    teacher's (C). Not 'the purpose of birth', and not from one planet alone."""
    if not 1 <= house <= 12:
        raise ValueError("houses are 1-12")
    aim = next(a for a, hs in AIMS.items() if house in hs)
    return {"rule": "lagna lord by the four aims", "house": house, "aim": aim, "houses": list(AIMS[aim]),
            "leans_to": AIM_WORDS[aim], "tier": "C", "source": "officiallovegautam Df_Xwaszy6O; house groups: common modern teaching"}


def luck_after_marriage(seventh_lord_house, jupiter_aspects_lord=False):
    """7th lord's house as a hint that luck improves after marriage. Jataka Tattva M.73 names 3, 6, 7, 10 and 11;
    the 5th and 9th with Jupiter's aspect are one teacher's addition. A leaning, never 'only after marriage'.
    None when neither applies."""
    if not 1 <= seventh_lord_house <= 12:
        raise ValueError("houses are 1-12")
    out = {"rule": "luck after marriage", "house": seventh_lord_house, "hint": "luck tends to improve after marriage"}
    if seventh_lord_house in (3, 6, 7, 10, 11):
        return dict(out, tier="A", source="Jataka Tattva M.73")
    if seventh_lord_house in (5, 9) and jupiter_aspects_lord:
        return dict(out, tier="C", source="officiallovegautam DUKWOmrE2dB")
    return None


def mirror_house(house):
    """Bhavat bhavam: as many houses on from a house as its own number (5th -> 9th, 10th -> 7th). A second place to
    look at for the same matter, never a verdict by itself."""
    if not 1 <= house <= 12:
        raise ValueError("houses are 1-12")
    return {"rule": "bhavat bhavam", "house": house, "mirror": (2 * house - 2) % 12 + 1, "tier": "B",
            "source": "Saral Jyotish Part I p.21-22; common modern practice; parent rule Phaladeepika 15.20"}


_SIGN_LIST = ("Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces")
# Pancha Mahapurusha: own or exaltation signs of the five planets (BPHS 75.1-2: that sign must be a kendra)
_MAHAPURUSHA = {"Ruchaka": ("Mars", (0, 7, 9)), "Bhadra": ("Mercury", (2, 5)), "Hamsa": ("Jupiter", (8, 11, 3)),
                "Malavya": ("Venus", (1, 6, 11)), "Shasha": ("Saturn", (9, 10, 6))}


def mahapurusha_for_lagna(lagna_sign):
    """Which of the five Mahapurusha yogas a lagna can form at all, with the sign and house the planet would need.
    Only Malavya is open to all twelve: Venus's three signs are one movable, one fixed and one dual."""
    L = _SIGN_LIST.index(lagna_sign)
    out = {}
    for yoga, (planet, signs) in _MAHAPURUSHA.items():
        seats = [{"sign": _SIGN_LIST[s], "house": (s - L) % 12 + 1} for s in signs if (s - L) % 3 == 0]
        if seats:
            out[yoga] = {"planet": planet, "seats": seats}
    return {"rule": "mahapurusha yogas open to a lagna", "lagna": lagna_sign, "open": out, "tier": "A",
            "source": "computed from the yoga's definition (BPHS 75.1-2)"}


def transit_act_part(planet, degree_in_sign):
    """Which part of a sign a transiting planet acts in, and whether it is there now: Sun and Mars the first ten degrees,
    Jupiter and Venus the middle ten, Saturn and Moon the last ten, Mercury all through. The verses say beginning, middle
    and end; ten degrees each is the usual reading. For transits only, not for the parts of a dasha."""
    if not 0 <= degree_in_sign < 30:
        raise ValueError("degree in sign is 0 to under 30")
    part = {"Sun": "first", "Mars": "first", "Jupiter": "middle", "Venus": "middle", "Saturn": "last", "Moon": "last",
            "Mercury": "all"}.get(planet)
    if part is None:
        return None                                     # the verses name no part for Rahu and Ketu
    now = ("first", "middle", "last")[int(degree_in_sign // 10)]
    return {"rule": "part of the sign a transit acts in", "planet": planet, "part": part, "now": now,
            "acting": part in ("all", now), "tier": "A",
            "source": "Brihat Jataka 22.6; Saravali 53.9-10; Jataka Parijata 2.82; Muhurta Chintamani 4.19"}


def dasha_result_part(sign):
    """Which third of its dasha a planet gives its result in, by the rising type of the sign it sits in."""
    if sign in ("Gemini", "Leo", "Virgo", "Libra", "Scorpio", "Aquarius"):
        part = "first"
    elif sign == "Pisces":
        part = "middle"
    elif sign in _SIGN_LIST:
        part = "last"
    else:
        raise ValueError(sign)
    return {"rule": "part of a dasha", "sign": sign, "part": part, "tier": "A",
            "source": "BPHS 50.88-89; Saravali 41.75 (which also puts a debilitated planet's result last)"}


def lore_for_chart(chart):
    moon = next(p for p in chart["planets"] if p["name"] == "Moon")
    j = moon["nakshatra_no"]
    return {"navatara": navatara(j), "special": special_nakshatras(j),
            "paya": janma_paya(moon["house"]),
            "mukha_of_birth_star": nakshatra_mukha(moon["nakshatra"]),
            "sav_trikona": sav_trikona(chart), "sav_wealth_balance": sav_wealth_balance(chart),
            "sav_income_house": sav_income_house(chart)}


if __name__ == "__main__":
    import json
    from chart import BirthData, vedic_chart
    c = vedic_chart(BirthData(1990, 1, 1, 10, 0, 5.5, 28.6, 77.2))
    print(json.dumps(lore_for_chart(c), ensure_ascii=False, indent=1)[:3000])
