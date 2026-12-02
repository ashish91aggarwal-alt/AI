"""All 16 divisional charts of BPHS ch.6 and Vimshopaka bala (BPHS ch.7).
Each function takes a sidereal longitude, returns sign index 0..11."""
from strength import d2, d3, d7, d12, d30, compound_relations, SEVEN
from chart import navamsa_sign, OWN, SIGN_LORD, SIGNS

MOVABLE, FIXED, DUAL = {0, 3, 6, 9}, {1, 4, 7, 10}, {2, 5, 8, 11}


def _p(lon, n):
    return int((lon % 30) // (30 / n))


def d1(l): return int(l // 30)
def d4(l): return (d1(l) + 3 * _p(l, 4)) % 12
def d10(l):
    s = d1(l)
    return ((s if s % 2 == 0 else s + 8) + _p(l, 10)) % 12
def d16(l):
    s = d1(l)
    base = 0 if s in MOVABLE else (4 if s in FIXED else 8)
    return (base + _p(l, 16)) % 12
def d20(l):
    s = d1(l)
    base = 0 if s in MOVABLE else (8 if s in FIXED else 4)
    return (base + _p(l, 20)) % 12
def d24(l):
    s = d1(l)
    return ((4 if s % 2 == 0 else 3) + _p(l, 24)) % 12
def d27(l):
    s = d1(l)
    base = [0, 3, 6, 9][s % 4]          # fire Aries, earth Cancer, air Libra, water Cap
    return (base + _p(l, 27)) % 12
def d40(l):
    s = d1(l)
    return ((0 if s % 2 == 0 else 6) + _p(l, 40)) % 12
def d45(l):
    s = d1(l)
    base = 0 if s in MOVABLE else (4 if s in FIXED else 8)
    return (base + _p(l, 45)) % 12
def d60(l):
    return (d1(l) + _p(l, 60)) % 12


VARGA_FN = {"D1": d1, "D2": d2, "D3": d3, "D4": d4, "D7": d7, "D9": navamsa_sign,
            "D10": d10, "D12": d12, "D16": d16, "D20": d20, "D24": d24,
            "D27": d27, "D30": d30, "D40": d40, "D45": d45, "D60": d60}
VARGA_MEANING = {"D1": "body, overall", "D2": "wealth", "D3": "siblings, courage",
                 "D4": "property, fortune", "D7": "children", "D9": "spouse, dharma, inner strength",
                 "D10": "career", "D12": "parents", "D16": "vehicles, comforts",
                 "D20": "spiritual practice", "D24": "education", "D27": "strength, stamina",
                 "D30": "misfortunes, health", "D40": "maternal legacy",
                 "D45": "paternal legacy, character", "D60": "past karma (needs exact time)"}
# Shodasavarga weights (sum 20) - BPHS ch.7
SHODASA_W = {"D1": 3.5, "D2": 1, "D3": 1, "D4": 0.5, "D7": 0.5, "D9": 3,
             "D10": 0.5, "D12": 0.5, "D16": 2, "D20": 0.5, "D24": 0.5,
             "D27": 0.5, "D30": 1, "D40": 0.5, "D45": 0.5, "D60": 4}
EXALT_SIGN = {"Sun": 0, "Moon": 1, "Mars": 9, "Mercury": 5, "Jupiter": 3,
              "Venus": 11, "Saturn": 6}
DIG_POINTS = {"exalted": 20, "own": 20, 2: 18, 1: 15, 0: 10, -1: 7, -2: 5}


def all_vargas(lons: dict) -> dict:
    return {p: {v: SIGNS[f(l)] for v, f in VARGA_FN.items()} for p, l in lons.items()}


def vimshopaka(lons7: dict) -> dict:
    rel = compound_relations(lons7)
    out = {}
    for p in SEVEN:
        tot, det = 0.0, {}
        for v, w in SHODASA_W.items():
            s = VARGA_FN[v](lons7[p])
            if s == EXALT_SIGN[p]:
                pts = DIG_POINTS["exalted"]
            elif s in OWN[p]:
                pts = DIG_POINTS["own"]
            else:
                pts = DIG_POINTS[rel[p][SIGN_LORD[s]]]
            det[v] = pts
            tot += w * pts / 20
        out[p] = {"score_of_20": round(tot, 2), "detail": det}
    return out


def vargottama_count(lons: dict) -> dict:
    """In how many vargas a planet sits in its own D1 sign (consistency)."""
    return {p: sum(1 for f in VARGA_FN.values() if f(l) == d1(l)) - 1
            for p, l in lons.items()}
