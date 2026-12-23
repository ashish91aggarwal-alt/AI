"""Jaimini layer: rashi drishti, chara karakas, karakamsa, arudha padas,
upapada, chara dasha (K.N. Rao method). Sources: BPHS 8, 29-32, 50;
Jaimini Upadesa Sutras ch.1."""
from datetime import timedelta

from chart import SIGNS, SIGN_LORD, OWN
from strength import SEVEN

MOVABLE, FIXED, DUAL = {0, 3, 6, 9}, {1, 4, 7, 10}, {2, 5, 8, 11}
ODD_FOOTED = {0, 1, 2, 6, 7, 8}          # Aries-Gemini, Libra-Sagittarius
KARAKA_NAMES = ["Atmakaraka", "Amatyakaraka", "Bhratrikaraka", "Matrikaraka",
                "Putrakaraka", "Gnatikaraka", "Darakaraka"]
KARAKA_HI = ["आत्मकारक", "अमात्यकारक", "भ्रातृकारक", "मातृकारक", "पुत्रकारक",
             "ज्ञातिकारक", "दारकारक"]
KARAKA_MEANING = ["soul, self", "career, advisor", "siblings, courage", "mother, home",
                  "children, intellect", "rivals, obstacles", "spouse"]
EXALT_SIGN = {"Sun": 0, "Moon": 1, "Mars": 9, "Mercury": 5, "Jupiter": 3,
              "Venus": 11, "Saturn": 6, "Rahu": 1, "Ketu": 7}
CO_LORD = {7: ("Mars", "Ketu"), 10: ("Saturn", "Rahu")}


def rashi_aspects(s: int) -> set:
    if s in MOVABLE:
        return {x for x in FIXED if x != (s + 1) % 12}
    if s in FIXED:
        return {x for x in MOVABLE if x != (s - 1) % 12}
    return DUAL - {s}


def chara_karakas(lons: dict) -> list:
    order = sorted(SEVEN, key=lambda p: -(lons[p] % 30))
    return [{"karaka": KARAKA_NAMES[i], "karaka_hi": KARAKA_HI[i], "planet": p,
             "meaning": KARAKA_MEANING[i]} for i, p in enumerate(order)]


def sign_lord_jaimini(s, sign_of, lons):
    if s not in CO_LORD:
        return SIGN_LORD[s]
    a, b = CO_LORD[s]
    if sign_of[a] == s and sign_of[b] != s:
        return b
    if sign_of[b] == s and sign_of[a] != s:
        return a
    ca = sum(1 for q, x in sign_of.items() if x == sign_of[a] and q != a)
    cb = sum(1 for q, x in sign_of.items() if x == sign_of[b] and q != b)
    if ca != cb:
        return a if ca > cb else b
    return a if lons[a] % 30 >= lons[b] % 30 else b


def arudha(s, sign_of, lons):
    lord = sign_lord_jaimini(s, sign_of, lons)
    ls = sign_of[lord]
    n = (ls - s) % 12
    a = (ls + n) % 12
    if a == s or a == (s + 6) % 12:
        a = (a + 9) % 12
    return a


def jaimini(chart: dict, birth_utc, on_date: str) -> dict:
    P = {p["name"]: p for p in chart["planets"]}
    lons = {n: P[n]["longitude"] for n in P}
    sign_of = {n: int(l // 30) for n, l in lons.items()}
    asc = SIGNS.index(chart["lagna"]["sign"])
    ck = chara_karakas(lons)
    ak = ck[0]["planet"]
    kmsa = SIGNS.index(P[ak]["navamsa"])
    nav = {n: SIGNS.index(P[n]["navamsa"]) for n in P}
    from_kmsa = {n: (nav[n] - kmsa) % 12 + 1 for n in P}
    padas = {}
    for h in range(1, 13):
        s = (asc + h - 1) % 12
        a = arudha(s, sign_of, lons)
        padas[f"A{h}" if h > 1 else "AL"] = {"sign": SIGNS[a],
                                            "house_from_lagna": (a - asc) % 12 + 1}
    ul = padas["A12"]
    # aspects between signs, and which planets aspect lagna by rashi drishti
    asp_lagna = [n for n in P if asc in rashi_aspects(sign_of[n])]
    # chara dasha: the 9th sign, not the lagna, sets the direction (BPHS 46.167; K.N. Rao)
    forward = (asc + 8) % 12 in ODD_FOOTED
    seq = [(asc + (i if forward else -i)) % 12 for i in range(12)]
    periods, t = [], birth_utc
    for s in seq:
        lord = sign_lord_jaimini(s, sign_of, lons)
        ls = sign_of[lord]
        cnt = ((ls - s) % 12 if s in ODD_FOOTED else (s - ls) % 12)
        yrs = cnt if cnt else 12    # K.N. Rao: no year added or taken for exaltation (BPHS 46.158-166 does)
        end = t + timedelta(days=yrs * 365.25)
        periods.append({"sign": SIGNS[s], "years": yrs,
                        "start": t.date().isoformat(), "end": end.date().isoformat()})
        t = end
    running = next((p for p in periods if p["start"] <= on_date < p["end"]), None)
    return {"chara_karakas": ck, "atmakaraka": ak,
            "karakamsa": SIGNS[kmsa], "houses_from_karakamsa": from_kmsa,
            "arudha_padas": padas, "upapada": ul,
            "rashi_drishti_on_lagna": asp_lagna,
            "chara_dasha": periods, "chara_dasha_now": running,
            "source": "BPHS 8, 29-32, 46.155-167, 50; Jaimini Sutras 1.1",
            "status": "7-karaka scheme; chara dasha per K.N. Rao (one school; no year for exalted or debilitated lords)"}
