"""Strength measures as BPHS itself words them (Santhanam, chapters 5-7, 27, 28), read 24 Dec 2026.

Where the engine already follows another text (strength.py, classical.py, points_more.py) its way stays first and the
BPHS way here is the named fallback in rules/variants.py; nothing in a report changes. Longitudes are sidereal degrees.
Not wired into client reports: numbers for the astrologer, never a verdict on their own."""
from __future__ import annotations

from chart import SIGNS, SIGN_LORD, OWN
from strength import SEVEN, compound_relations, drishti_value, saptavargaja
from vargas import VARGA_FN, SHODASA_W, EXALT_SIGN, DIG_POINTS

BENEFICS = {"Moon", "Mercury", "Jupiter", "Venus"}          # by nature; no Moon-phase or company test

# BPHS 6.33-41: names for odd signs, reversed in even ones. Kind (+) or harsh (-) is Santhanam's mark, not the verse's.
D60 = [(n[:-1], n[-1] == "+") for n in """Ghora- Rakshasa- Deva+ Kubera+ Yaksha+ Kinnara+ Bhrashta- Kulaghna- Garala-
Vahni- Maya- Purishaka- Apampati+ Marut+ Kala- Sarpa- Amrita+ Indu+ Mridu+ Komala+ Heramba+ Brahma+ Vishnu+ Maheshvara+
Deva+ Ardra+ Kalinasha+ Kshitisha+ Kamalakara+ Gulika- Mrityu- Kala- Davagni- Ghora- Yama- Kantaka- Sudha+ Amrita+
Purnachandra+ Vishadagdha- Kulanasha- Vamshakshaya- Utpata- Kala- Saumya+ Komala+ Shitala+ Karaladamshtra-
Chandramukhi+ Pravina+ Kalapavaka- Dandayudha- Nirmala+ Saumya+ Krura- Atishitala+ Amrita+ Payodhi+ Bhramana-
Chandrarekha+""".split()]

# BPHS 6.42-51: names by the number of good divisions, from 2 upward
VARGA_NAMES = {
    "shadvarga": "Kimshuka Vyanjana Chamara Chhatra Kundala".split(),
    "saptavarga": "Kimshuka Vyanjana Chamara Chhatra Kundala Mukuta".split(),
    "dashavarga": "Parijata Uttama Gopura Simhasana Paravata Devaloka Brahmaloka Shakravahana Shridhama".split(),
    "shodashavarga": ("Bhedaka Kusuma Nagapushpa Kanduka Kerala Kalpavriksha Chandanavana Purnachandra Uchchaihshrava "
                      "Dhanvantari Suryakanta Vidruma Shakrasimhasana Goloka Shrivallabha").split()}

# BPHS 7.17-24: weight of each division, 20 in all
SCHEMES = {
    "shadvarga": {"D1": 6, "D2": 2, "D3": 4, "D9": 5, "D12": 2, "D30": 1},
    "saptavarga": {"D1": 5, "D2": 2, "D3": 3, "D9": 2.5, "D12": 4.5, "D30": 2, "D7": 1},
    "dashavarga": {"D1": 3, "D60": 5, **{v: 1.5 for v in ("D2", "D3", "D7", "D9", "D10", "D12", "D16", "D30")}},
    "shodashavarga": SHODASA_W}

DIGNITY_POINTS = {"exalted": 60, "moolatrikona": 45, "own": 30, 2: 22, 1: 15, 0: 8, -1: 4, -2: 2, "debilitated": 0}   # 28.7-9

# BPHS 27.34-36, units per part. The translation prints 50 / 30 / 40 as time and 112 / 100 / 67 as motion; read the other
# way round, because the motion strength of the five planets cannot pass 60 units.
_NEED = {("Sun", "Mercury", "Jupiter"): (165, 35, 50, 112, 30), ("Moon", "Venus"): (133, 50, 30, 100, 40),
         ("Mars", "Saturn"): (96, 30, 40, 67, 20)}
PARTS_NEEDED = {p: dict(zip(("sthana", "dig", "chesta", "kala", "ayana"), v)) for ps, v in _NEED.items() for p in ps}
_STHANA = ("uchcha", "saptavargaja", "ojayugma", "kendra", "drekkana")
_KALA = ("nathonnata", "paksha", "tribhaga", "abda", "masa", "vara", "hora")


def shashtiamsa(lon):
    """BPHS 6.33-41: which of the sixty half-degree parts, its name and nature. The lagna moves one part in about
    2 minutes, so its name needs an exact birth time."""
    s, n = int(lon // 30) % 12, int(lon % 30 * 2)
    name, kind = D60[n if s % 2 == 0 else 59 - n]
    return {"part": n + 1, "name": name, "kind": kind, "sign": SIGNS[VARGA_FN["D60"](lon)], "tier": "A",
            "source": "BPHS 6.33-41 (Santhanam; kind or harsh by his marks)"}


def house_lord_divisions(chart, house):
    """BPHS 7.7-8: a house weakens when its lord is in a harsh shashtiamsa, and does well when its lord is in the
    shodasamsa (D16) of a benefic. Two leanings, reported side by side; they can disagree."""
    if not 1 <= house <= 12:
        raise ValueError("houses are 1-12")
    lord = SIGN_LORD[(int(chart["lagna"]["longitude"] // 30) + house - 1) % 12]
    lon = next(p["longitude"] for p in chart["planets"] if p["name"] == lord)
    d60, d16 = shashtiamsa(lon), SIGN_LORD[VARGA_FN["D16"](lon)]
    return {"rule": "house lord in D60 and D16", "house": house, "lord": lord, "d60": d60["name"], "d16_lord": d16,
            "strain": not d60["kind"], "support": d16 in BENEFICS, "tier": "A", "source": "BPHS 7.7-8 (Santhanam)"}


def vimshopaka_band(score):
    """BPHS 7.26-27."""
    return ("not able to give good results" if score < 5 else "some good results" if score < 10 else
            "middling" if score <= 15 else "wholly favourable")


def vimshopaka_scheme(lons, scheme="shodashavarga"):
    """BPHS 7.17-27: 20-point strength in one of the four schemes. lons: the seven planets."""
    rel, out = compound_relations(lons), {}
    for p in SEVEN:
        t = 0.0
        for v, w in SCHEMES[scheme].items():
            s = VARGA_FN[v](lons[p])
            t += w * (20 if s == EXALT_SIGN[p] or s in OWN[p] else DIG_POINTS[rel[p][SIGN_LORD[s]]]) / 20
        out[p] = {"score_of_20": round(t, 2), "band": vimshopaka_band(t)}
    return out


def hora_effect(planet, lon):
    """BPHS 7.13-15: Sun, Mars, Jupiter work in the Sun's hora; Moon, Venus, Saturn in the Moon's; Mercury in both.
    Full in the first third of the hora, medium in the second, nil in the last."""
    if planet not in SEVEN:
        raise ValueError("no hora rule for " + str(planet))
    owner = "Sun" if VARGA_FN["D2"](lon) == 4 else "Moon"
    works = planet == "Mercury" or (planet in ("Sun", "Mars", "Jupiter")) == (owner == "Sun")
    strong = (int(lon // 30) % 2 == 0) == (owner == "Sun")          # the Sun's hora in odd signs, the Moon's in even
    return {"hora": owner, "works": works, "hora_strong": strong, "share": ("full", "medium", "nil")[int(lon % 15 // 5)],
            "tier": "A", "source": "BPHS 7.13-15 (Santhanam)"}


def sun_distance_share(lon, sun_lon):
    """BPHS 7.28-29: 1.0 opposite the Sun, 0.0 at the Sun's degree, by proportion between."""
    return abs((lon - sun_lon + 180) % 360 - 180) / 180


def karaka_houses(house):
    """BPHS 7.39-43: planets from which the same house number is also read. The 8th and 12th (from Saturn) are about
    the end of life and are left out here on purpose."""
    table = {"Sun": (9, 10, 11), "Moon": (1, 2, 4, 9, 11), "Mars": (3,), "Mercury": (6,), "Jupiter": (5,), "Venus": (7,)}
    return [p for p, hs in table.items() if house in hs]


def varnada_bphs(lagna_sign, hora_sign):
    """BPHS 5.10-13 as in Santhanam's example: odd or even is taken from the two COUNTS, not from the signs.
    Counts from Aries for odd signs and backward from Pisces for even ones are always odd, so they are always added
    and the even result is counted backward from Pisces. So the verse's 'difference' never applies and only the six odd
    signs can come out: a weak second reading, kept because it is the translator's own. Signs 0-11; returns a sign 0-11."""
    count = lambda s: s + 1 if s % 2 == 0 else 12 - s
    n = count(lagna_sign) + count(hora_sign)
    return (12 - n) % 12


def drekkana_bala_bphs(planet, lon):
    """BPHS 27.6, Hora Ratnam 1.176: male planets in the 1st drekkana, female in the 2nd, neuter in the 3rd."""
    want = 0 if planet in ("Sun", "Mars", "Jupiter") else 1 if planet in ("Moon", "Venus") else 2
    return 15 if int(lon % 30 // 10) == want else 0


def saptavargaja_bphs(planet, lon, rel):
    """BPHS 27.2-4 units (45, 30, 20, 15, 10, 4, 2) on the engine's own division signs and moolatrikona degrees."""
    swap = {22.5: 20, 7.5: 10, 3.75: 4, 1.875: 2}
    return sum(swap.get(v, v) for v in saptavargaja(planet, lon, rel)[1].values())


def drishti_value_bphs(aspecting, d):
    """BPHS 26.6-12 as the verses word it: the special aspects of Saturn, Mars and Jupiter rise and fall without a jump
    into and out of their full place. d = aspected minus aspecting longitude, 0-360. strength.drishti_value uses the
    translator's add-on form (plus 45, 30 or 15) instead."""
    d %= 360
    sign, r = int(d // 30), d % 30
    special = {"Saturn": {1: 2 * r, 2: 60 - r / 2, 8: 30 + r, 9: 2 * (30 - r)},
               "Mars": {2: 15 + 1.5 * r, 3: 60 - r, 6: 60, 7: 60 - r},
               "Jupiter": {3: 45 + r / 2, 4: 60 - r, 7: 45 + r / 2, 8: 60 - r}}.get(aspecting, {})
    return float(special[sign]) if sign in special else drishti_value("Sun", d)          # the Sun has no special aspect


def drik_bala_bphs(planet, lons):
    """BPHS 27.19: a fourth of benefic aspects less a fourth of malefic ones, plus the whole aspect of Mercury and
    Jupiter. Moon a benefic from 90 degrees of the Sun, as in strength.py; aspect values by drishti_value_bphs."""
    waxing = abs((lons["Moon"] - lons["Sun"] + 180) % 360 - 180) >= 90
    ben, net = {"Mercury", "Jupiter", "Venus"} | ({"Moon"} if waxing else set()), 0.0
    for q in SEVEN:
        if q != planet:
            v = drishti_value_bphs(q, (lons[planet] - lons[q]) % 360)
            net += (v if q in ben else -v) / 4 + (v if q in ("Mercury", "Jupiter") else 0)
    return net


def shadbala_parts_needed(shadbala):
    """BPHS 27.34-36: which of the five named parts reach the least units the verse asks for."""
    out = {}
    for p, need in PARTS_NEEDED.items():
        c = shadbala["planets"][p]["components_virupa"]
        have = {"sthana": sum(c[k] for k in _STHANA), "dig": c["dig"], "chesta": c["chesta"],
                "kala": sum(c[k] for k in _KALA), "ayana": c["ayana"]}
        out[p] = {k: {"have": round(have[k], 1), "need": n, "ok": have[k] >= n} for k, n in need.items()}
    return out


def ishta_kashta_bphs(shadbala):
    """BPHS 28.5-6: good tendency = half the sum of exaltation and motion strength; bad = 60 minus it. Uses the engine's
    motion strength (BPHS 27.21-23), not the cheshta kendra the verse starts from (for the Sun too:
    ayana strength in place of his tropical longitude plus three signs)."""
    out = {}
    for p, d in shadbala["planets"].items():
        c = d["components_virupa"]
        i = (c["uchcha"] + c["chesta"]) / 2
        out[p] = {"ishta": round(i, 2), "kashta": round(60 - i, 2)}
    return out


def bhava_rising_bala(sign, part):
    """BPHS 27.31: +15 units for a head-rising sign by day, a dual sign at twilight, a back-rising sign at night.
    Santhanam's BPHS 4.17 prints Sagittarius as head-rising; Saravali 3.24 and Hora Ratnam 1.36 say
    back-rising, and that list is used."""
    sets = {"day": {2, 4, 5, 6, 7, 10}, "twilight": {2, 5, 8, 11}, "night": {0, 1, 3, 8, 9}}
    if part not in sets:
        raise ValueError("part is day, twilight or night")
    return 15 if sign in sets[part] else 0
