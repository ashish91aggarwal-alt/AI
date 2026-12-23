"""Bhava Kutuhalam (Jivanatha) planet states, kept as a SECOND READING beside the engine's own avasthas.

Owner, 21 Dec 2026: add the new rules from the Drive ebook bundle "as a second reading": nothing here replaces
engine/points_more.py (Shayanadi, BPHS 45 formula) or engine/classical.py (lajjitadi). Both readings are shown.

1. Shayanadi 12 states, Bhava Kutuhalam 11.3-4 (formula part). The book's worked example (Sun 7 deg in Mula,
   Dhanishta janma, Mithuna lagna, 26 ghatis -> 185 -> 5 = Gamana) multiplies by the planet's DEGREE in its sign,
   where BPHS / points_more.py multiply by its navamsa number. Ghatis are the completed ghatis from sunrise
   (the example's "isht 26"). Remainder 0 counts as 12 (Nidra).
   Sub-state (11.4): remainder r -> r*r + name vowel number, mod 12, + planet constant, mod 3:
   1 Drishti, 2 Cheshta, 0 Vicheshta. Needs the vowel of the name's first syllable (a=1 i=2 u=3 e=4 o=5), so it is
   only computed when that number is given. Planet constants as the Hindi tika prints them (page image p.129;
   the verse's "dvir" = two twice): Sun 5, Moon 2, Mars 2, Mercury 3, Jupiter 5, Venus 3, Saturn 3, Rahu 4 (Ketu
   taken as Rahu, per BK 11.14). Same as BPHS 45 and Hora Ratnam 3.214. The degree is the completed degree
   (a reading choice; the tika says "running degree", so a planet at 0-1 deg is the doubtful case).
2. Garvitadi 6 moods, Bhava Kutuhalam 17.1-2 (verse reading, with the Hindi tika where the verse is ambiguous):
   Garvita   - in moolatrikona or exaltation sign
   Mudita    - in a friend's sign, or with Jupiter, or joined/aspected by a friend
   Lajjita   - in the 5th house, or joined with Rahu, Mars, Saturn or the Sun (the anvaya and tika read "or";
               BPHS / engine/classical.py read "5th AND joined", which is kept there)
   Kshobhita - aspected by a malefic or an enemy, or by the Sun
   Kshudhita - in an enemy's sign AND joined/aspected by Saturn or an enemy
   Trishita  - in a water sign, joined/aspected by a malefic or an enemy, and no benefic aspect
   Results: 17.3-5 (by house) and 17.6-11 (dasha of a planet in each mood), in rules/corpus/bhava_kutuhalam_b.json.
Results of the 12 states are in rules/corpus/bhava_kutuhalam_a.json (ch.11-12). The coded atom is
{"avastha": [system, planet, state]} with system "shayanadi_bk" | "cheshta_bk" | "garvitadi_bk" | "shayanadi_bphs"
(engine/coded_eval.py); the last is the engine's own BPHS 45 state, read by rules/coded/bphs_45b.json.
"""
from __future__ import annotations

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
CORPUS = os.path.join(HERE, "..", "rules", "corpus")

STATES = ["Shayana", "Upaveshana", "Netrapani", "Prakasha", "Gamana", "Agamana", "Sabha", "Agama", "Bhojana",
          "Nrityalipsa", "Kautuka", "Nidra"]
CHESHTA = {1: "Drishti", 2: "Cheshta", 0: "Vicheshta"}
MOODS = ["Garvita", "Mudita", "Lajjita", "Kshobhita", "Kshudhita", "Trishita"]
PNUM = {"Sun": 1, "Moon": 2, "Mars": 3, "Mercury": 4, "Jupiter": 5, "Venus": 6, "Saturn": 7, "Rahu": 8, "Ketu": 9}
KSHEPA = {"Sun": 5, "Moon": 2, "Mars": 2, "Mercury": 3, "Jupiter": 5, "Venus": 3, "Saturn": 3, "Rahu": 4, "Ketu": 4}   # BK 11.4 tika
NAK = 360 / 27
SEVEN = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
NINE = SEVEN + ["Rahu", "Ketu"]
WATER = {3, 7, 11}
EXALT = {"Sun": 0, "Moon": 1, "Mars": 9, "Mercury": 5, "Jupiter": 3, "Venus": 11, "Saturn": 6}
MOOLA = {"Sun": 4, "Moon": 1, "Mars": 0, "Mercury": 5, "Jupiter": 8, "Venus": 6, "Saturn": 10}
LORD = ["Mars", "Venus", "Mercury", "Moon", "Sun", "Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Saturn", "Jupiter"]
NAT_BEN = {"Jupiter", "Venus", "Mercury", "Moon"}
NAT_MAL = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}
LAJJA_MATES = {"Rahu", "Mars", "Saturn", "Sun"}


def shayanadi_core(lon: dict, lagna_lon: float, ghatis: int, name_vowel: int | None = None) -> dict:
    """Pure formula (testable without an ephemeris). lon: planet -> sidereal longitude."""
    jn = int((lon["Moon"] % 360) // NAK) + 1
    ln = int((lagna_lon % 360) // 30) + 1
    out = {}
    for p, l in lon.items():
        if p not in PNUM:
            continue
        nk = int((l % 360) // NAK) + 1
        deg = int(l % 30)
        r = (nk * PNUM[p] * deg + ghatis + jn + ln) % 12
        st = {"state": STATES[(r or 12) - 1], "remainder": r or 12}
        if name_vowel and p in KSHEPA:
            q = ((r * r + name_vowel) % 12 + KSHEPA[p]) % 3
            st["sub"] = CHESHTA[q]
        out[p] = st
    return out


def ghatis_from_sunrise(b) -> int:
    from strength import _sun_events
    rise, _, _ = _sun_events(b)
    return int((b.jd_ut() - rise) * 86400 // 1440)


def shayanadi_bk(b, name_vowel: int | None = None) -> dict:
    from chart import vedic_chart
    v = vedic_chart(b)
    lon = {p["name"]: p["longitude"] for p in v["planets"]}
    st = shayanadi_core(lon, v["lagna"]["longitude"], ghatis_from_sunrise(b), name_vowel)
    return {"states": st, "source": "Bhava Kutuhalam 11.3-4",
            "method": "nakshatra no x planet no x degree in sign + ghatis + janma nakshatra + lagna, mod 12",
            "conf": "uncertain", "sub_conf": "uncertain (name vowel must be given; Ketu constant taken as Rahu)"}


def _aspects(p: str, s: int, sign: dict) -> set:
    """Planets aspecting planet p in sign s: full aspects only (7th for all; also Mars 4/8, Jupiter 5/9,
    Saturn 3/10). Rahu and Ketu get the 7th only."""
    special = {"Mars": (4, 8), "Jupiter": (5, 9), "Saturn": (3, 10)}
    out = set()
    for q, qs in sign.items():
        if q == p:
            continue
        d = (s - qs) % 12 + 1
        if d == 7 or d in special.get(q, ()):
            out.add(q)
    return out


def garvitadi_core(sign: dict, lagna_sign: int, rel: dict) -> dict:
    """sign: planet -> sign index (0-11) for the nine; rel: compound relation p -> q -> int (>0 friend, <0 enemy)
    for the seven. Returns planet -> list of moods (a planet can hold several)."""
    out = {}
    for p in NINE:
        if p not in sign:
            continue
        s = sign[p]
        mates = {q for q in sign if q != p and sign[q] == s}
        seen = _aspects(p, s, sign)
        linked = mates | seen
        r = rel.get(p, {})
        friend = lambda q: r.get(q, 0) > 0
        enemy = lambda q: r.get(q, 0) < 0
        lord = LORD[s]
        m = []
        if p in EXALT and (s == EXALT[p] or s == MOOLA[p]):
            m.append("Garvita")
        if (lord != p and friend(lord)) or "Jupiter" in mates or any(friend(q) for q in linked):
            m.append("Mudita")
        if (s - lagna_sign) % 12 + 1 == 5 or mates & LAJJA_MATES:
            m.append("Lajjita")
        if any(q in NAT_MAL or enemy(q) for q in seen):          # the Sun is a malefic, so "or by the Sun" is inside
            m.append("Kshobhita")
        if lord != p and enemy(lord) and ("Saturn" in linked or any(enemy(q) for q in linked)):
            m.append("Kshudhita")
        if s in WATER and any(q in NAT_MAL or enemy(q) for q in linked) and not (seen & NAT_BEN):
            m.append("Trishita")
        out[p] = m
    return out


def garvitadi_bk(v: dict) -> dict:
    from strength import compound_relations
    lon = {p["name"]: p["longitude"] for p in v["planets"]}
    sign = {p: int(lon[p] // 30) for p in NINE if p in lon}
    rel = compound_relations({p: lon[p] for p in SEVEN})
    return {"moods": garvitadi_core(sign, int(v["lagna"]["longitude"] // 30), rel),
            "source": "Bhava Kutuhalam 17.1-2", "conf": "verse reading (tika where ambiguous)"}


def _rules(stem: str) -> list:
    p = os.path.join(CORPUS, stem + ".json")
    return json.load(open(p))["rules"] if os.path.exists(p) else []


def attach(c, b=None, v=None, name_vowel=None):
    """Fill coded_eval.FullChart.avastha so {"avastha": [...]} atoms can be read. Without b, the
    Shayanadi states stay unknown (they need the time from sunrise)."""
    av = {}
    if v is not None:
        av["garvitadi_bk"] = {p: set(m) for p, m in garvitadi_bk(v)["moods"].items()}
    if b is not None:
        sh = shayanadi_bk(b, name_vowel)["states"]
        av["shayanadi_bk"] = {p: {x["state"]} for p, x in sh.items()}
        if name_vowel:
            av["cheshta_bk"] = {p: {x["sub"]} for p, x in sh.items() if "sub" in x}
        # the engine's own reading (BPHS 45.30-37) for rules/coded/bphs_45b.json; that file is "live": false
        import points_more
        names = points_more.SHAYANADI
        av["shayanadi_bphs"] = {p: {STATES[names.index(x)]} for p, x in points_more.special(b)["shayanadi"]["states"].items()}
    c.avastha = av
    return c


def second_reading(b, name_vowel: int | None = None) -> dict:
    """Both state systems by Bhava Kutuhalam, with the engine's own reading beside them, and the coded book
    rules that hold for this chart (ids + refs), for reports that want to show the second reading."""
    from chart import vedic_chart
    import coded_eval as CE
    v = vedic_chart(b)
    sh = shayanadi_bk(b, name_vowel)
    gv = garvitadi_bk(v)
    try:
        import points_more
        own = points_more.special(b).get("shayanadi", {}).get("states", {})
    except Exception:  # noqa: BLE001
        own = {}
    c = attach(CE.FullChart.from_vedic(v), b, v, name_vowel)
    refs = {r["id"]: r for st in ("bhava_kutuhalam_a", "bhava_kutuhalam_b") for r in _rules(st)}
    coded = {}
    for st in ("bhava_kutuhalam_a", "bhava_kutuhalam_b"):
        p = os.path.join(HERE, "..", "rules", "coded", st + ".json")
        if os.path.exists(p):
            coded.update(json.load(open(p))["entries"])
    hits = []
    for i, e in coded.items():
        if CE.evaluate(e, c) is True:
            r = refs.get(i.split("#")[0], {})
            hits.append({"id": i, "ref": r.get("ref"), "content": r.get("content"), "advise": r.get("advise")})
    return {"shayanadi_bk": sh, "shayanadi_engine": own, "garvitadi_bk": gv, "rules_holding": hits,
            "note": "Second reading (Bhava Kutuhalam). The engine's own BPHS reading is kept and is not replaced."}
