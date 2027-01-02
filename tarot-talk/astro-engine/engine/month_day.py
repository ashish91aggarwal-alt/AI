"""Month charts and day charts inside a Tajika year (Hayanaratna ch.8; knowledge scout, 2 Jan 2027).

tajika_more.masa_pravesh casts the month charts. Here: the day chart, the lord of the month and of the day, the links between
ninth-part lords that the month is read by, where the main lords stand, the periods inside a month, the planet of a day, the
twelve states of the Moon, and hemming in. Houses are whole signs and a house's ninth-part is the one at the lagna's own degree
in that sign (our reading; the editor takes some verses to mean the sign's own first ninth-part, p.959 note). The muntha is the year's
sign, as in tajika_more; the text moves it on through the months. Everything here repeats what the text says; nothing was tested as timing.
Not used in reports yet."""
from __future__ import annotations

import swisseph as swe

from annual import FRIENDLY, TRI_RASHI, pick_year_lord, sign_dist, solar_return, varshaphal
from chart import BirthData, SIGNS, SIGN_LORD, _planet_longitudes, vedic_chart
from year_houses import house_lines as _house_lines, moon_is_benefic

SEVEN = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")
SUBS = ("Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury", "Ketu", "Venus")      # order of sub-periods (8.7, p.953)
MALEFICS = ("Sun", "Mars", "Saturn", "Rahu", "Ketu")
NINTH_DAYS = {"Sun": 10 / 3, "Mercury": 10 / 3, "Venus": 10 / 3, "Mars": 5, "Jupiter": 40, "Saturn": 100, "Rahu": 60}      # 8.5, p.947
MOON_STATES = (("going abroad", "mixed"), ("loss", "hard"), ("death", "hard"), ("victory", "good"), ("amusement", "good"), ("love", "good"),
               ("playing", "good"), ("asleep", "mixed"), ("consumed", "hard"), ("fever", "hard"), ("trembling", "hard"), ("stable", "good"))
DAY_PLANET = {1: "Sun", 6: "Moon", 0: "Mars", 2: "Mercury", 4: "Jupiter", 8: "Venus", 7: "Saturn", 3: "Rahu", 5: "Ketu"}      # 8.10; remainder 9 is 0


def _lons(vc: dict) -> dict:
    return {p["name"]: p["longitude"] for p in vc["planets"]}


def ninth_lord(lon: float) -> str:
    """lord of the ninth-part (navamsha) a point stands in"""
    return SIGN_LORD[int(lon % 360 * 9 // 30) % 12]


def _asp(a: float, b: float) -> int:
    return (sign_dist(a, b) - 1) * 30


def _tie(a: float, b: float) -> str:
    """friendly: same sign, or 3rd, 5th, 9th, 11th; hostile: 4th, 7th, 10th; none: 2nd, 6th, 8th, 12th"""
    x = _asp(a, b)
    return "friendly" if x == 0 or x in FRIENDLY else "hostile" if x in (90, 180, 270) else "none"


# ------------------------------------------------ charts
def _chart_at(b: BirthData, jd: float) -> tuple:
    from tajika_more import _local_from_jd
    t = _local_from_jd(jd, b.tz_hours)
    rb = BirthData(t.year, t.month, t.day, t.hour, t.minute, b.tz_hours, b.lat, b.lon, second=t.second)
    return rb, vedic_chart(rb), t


def day_entry(b: BirthData, year: int, day_no: int) -> dict:
    """8.2 and 8.8: the day chart is cast when the Sun has moved on by one more degree from its birth place; day 1 is the year's start.
    day_no 1 to 360, month = (day_no - 1) // 30 + 1. Cast for the birth place, like the month charts."""
    from tajika_more import _sun_at
    if not 1 <= day_no <= 360:
        raise ValueError("day_no runs from 1 to 360")
    sun = _planet_longitudes(b.jd_ut(), swe.SIDM_LAHIRI, False)["Sun"][0]
    jd = _sun_at((sun + day_no - 1) % 360, solar_return(b, year) + (day_no - 1) * 365.25 / 360)
    rb, vc, t = _chart_at(b, jd)
    return {"year": year, "day_no": day_no, "month_no": (day_no - 1) // 30 + 1, "entry_local": t.isoformat(timespec="minutes"), "chart": vc, "birth": rb}


def _pick(rb: BirthData, vc: dict, cands: dict) -> dict:
    """the strongest candidate that sees the lagna, by the year-chart texts' five-fold strength. Two steps are borrowed from the year lord
    (Yadava, "just like the ruler of the year"): all candidates if none sees it, the muntha lord if all are under 5 of 20"""
    P, asc = _lons(vc), vc["lagna"]["longitude"]
    return {"lord": pick_year_lord(rb, cands, lambda p: sign_dist(P[p], asc) not in (2, 6, 8, 12)), "candidates": cands}


def _day_birth(rb: BirthData) -> bool:
    from strength import shadbala
    return shadbala(rb)["is_day_birth"]


def _common(rb: BirthData, vc: dict) -> dict:
    s, day, P = int(vc["lagna"]["longitude"] // 30), _day_birth(rb), _lons(vc)
    return {"tri_rashi_lord": TRI_RASHI[s][0 if day else 1], "luminary_sign_lord": SIGN_LORD[int(P["Sun" if day else "Moon"] // 30)]}


def month_lord(b: BirthData, year: int, month_no: int, way: str = "varsha_tantra") -> dict:
    """8.4. way "varsha_tantra": six candidates (p.923); "yadava": five, without the birth lagna's lord (p.923); "lagna": simply the lord
    of the month's lagna (p.923); "ninth": the stronger of the two ninth-part lords, of the lagna lord and of the lagna (p.925).
    The muntha is the year's, as in tajika_more.masa_pravesh."""
    if not 1 <= month_no <= 12:
        raise ValueError("month_no runs from 1 to 12")
    d = day_entry(b, year, 30 * (month_no - 1) + 1)
    rb, vc, yv = d["birth"], d["chart"], varshaphal(b, year)
    P, asc = _lons(vc), vc["lagna"]["longitude"]
    ml = SIGN_LORD[int(asc // 30)]
    base = {"way": way, "month_no": month_no, "entry_local": d["entry_local"], "month_lagna": vc["lagna"]["sign"]}
    if way == "lagna":
        return {**base, "lord": ml, "candidates": {"month_lagna_lord": ml}}
    if way == "ninth":
        from rare_more import tajika_balas
        c = {"ninth_of_lagna_lord": ninth_lord(P[ml]), "ninth_of_lagna": ninth_lord(asc)}
        pv = tajika_balas(rb, "tajika")["Pancha Vargeeya Bala"]["planets"]
        return {**base, "lord": max(c.values(), key=lambda p: pv[p]["vimshopaka_of_20"]), "candidates": c}
    if way not in ("varsha_tantra", "yadava"):
        raise ValueError(way)
    c = {"muntha_lord": SIGN_LORD[SIGNS.index(yv["muntha_sign"])], "month_lagna_lord": ml, **_common(rb, vc),
         "year_lagna_lord": SIGN_LORD[SIGNS.index(yv["varsha_lagna"])]}
    if way == "varsha_tantra":
        c["birth_lagna_lord"] = yv["year_lord_candidates"]["janma_lagna_lord"]
    return {**base, **_pick(rb, vc, c)}


def day_lord(b: BirthData, year: int, day_no: int) -> dict:
    """8.9, p.963 (Varsha Tantra 18.17): seven candidates, the strongest that sees the day's lagna"""
    d, yv = day_entry(b, year, day_no), varshaphal(b, year)
    m = day_entry(b, year, 30 * (d["month_no"] - 1) + 1)
    c = {"muntha_lord": SIGN_LORD[SIGNS.index(yv["muntha_sign"])], **_common(d["birth"], d["chart"]), "year_lord": yv["year_lord"],
         "year_lagna_lord": SIGN_LORD[SIGNS.index(yv["varsha_lagna"])], "month_lagna_lord": SIGN_LORD[SIGNS.index(m["chart"]["lagna"]["sign"])],
         "day_lagna_lord": SIGN_LORD[SIGNS.index(d["chart"]["lagna"]["sign"])]}
    return {"day_no": day_no, "entry_local": d["entry_local"], **_pick(d["birth"], d["chart"], c)}


# ------------------------------------------------ reading a month chart
def ninth_part_links(vc: dict) -> dict:
    """8.4, Balabhadra's rule for every house (p.929): X = lord of the ninth-part the lagna lord stands in; Y = lord of the house's
    ninth-part. X and the Moon both friendly to Y (or in its sign): good for the house; both hostile: strain; else None. Same planet
    counts as together; when Y is the Moon itself, only X is asked. The brothers, friends, children, rivals and partner verses of Vamana
    (p.927-929) do not ask for the Moon."""
    P, asc = _lons(vc), vc["lagna"]["longitude"]
    x = ninth_lord(P[SIGN_LORD[int(asc // 30)]])
    out = {}
    for h in range(1, 13):
        y = ninth_lord(asc + 30 * (h - 1))
        t = {_tie(P[x], P[y])} | ({_tie(P["Moon"], P[y])} if y != "Moon" else set())
        out[h] = {"lords": (x, y), "state": "good" if t == {"friendly"} else "hard" if t == {"hostile"} else None}
    return out


def own_lord_links(vc: dict) -> dict:
    """8.4, Varsha Tantra 18.9 (p.931): Y = lord of the house's ninth-part, Z = lord of the ninth-part the house's own lord stands in.
    Together or friendly, and the Moon friendly to both: good; hostile or together, and the Moon hostile to both: strain. Here the Moon
    must see them by aspect; being in their sign is not one of the named aspects, so it gives None.
    When the Moon is itself one of the two, only its aspect to the other is asked."""
    P, asc = _lons(vc), vc["lagna"]["longitude"]
    moon = lambda q: "none" if _asp(P["Moon"], P[q]) == 0 else _tie(P["Moon"], P[q])
    out = {}
    for h in range(1, 13):
        y, z = ninth_lord(asc + 30 * (h - 1)), ninth_lord(P[SIGN_LORD[(int(asc // 30) + h - 1) % 12]])
        tie, ms = _tie(P[y], P[z]), {moon(q) for q in (y, z) if q != "Moon"}
        joined = _asp(P[y], P[z]) == 0
        out[h] = {"lords": (y, z), "state": "good" if tie == "friendly" and ms == {"friendly"} else
                  "hard" if (tie == "hostile" or joined) and ms == {"hostile"} else None}
    return out


def lords_placed(vc: dict, lords: dict, strong: dict | None = None, day: bool = False) -> dict:
    """8.4 and 8.9 (Varsha Tantra 18.12-13, 18.19): each main lord (lagna, month, year, muntha, day) in the 6th, 8th or 12th with a
    malefic, in a month chart also in a malefic's hostile aspect: "hard"; in an angle, trine or the 11th: "good". For a month the lord must
    be strong too (strong: name -> bool; without it the state is "good if strong") and the muntha lord is not in the good half of the verse.
    lords: name -> planet; the keys "muntha" and so on matter."""
    P, asc = _lons(vc), vc["lagna"]["longitude"]
    out = {}
    for k, p in lords.items():
        h = sign_dist(asc, P[p])
        bad = [m for m in MALEFICS if m != p and (_asp(P[m], P[p]) == 0 or (not day and m not in ("Rahu", "Ketu") and _asp(P[m], P[p]) in (90, 180, 270)))]
        state = None
        if h in (6, 8, 12):
            state = "hard" if bad else None
        elif h in (1, 4, 5, 7, 9, 10, 11):
            if day:
                state = "good"
            elif k != "muntha":
                state = "good if strong" if strong is None else "good" if strong.get(k) else None
        out[k] = {"planet": p, "house": h, "state": state}
    return out


def house_lines(vc: dict, include_held: bool = False) -> list:
    """8.6, p.947-949: planet-in-house lines for a month chart from three old lists"""
    return _house_lines(vc, include_held, ("vt", "pk", "mn"))


def month_haddas(sign: int) -> list:
    """8.7 (Yadava after Romaka): the haddas of a sign as the month's periods, a day to a degree, each with its sub-periods of one day
    in the order SUBS from its own planet (Balabhadra's example; the editor doubts the one-day length). sign: 0 to 11, the month's
    lagna, or the stronger of it and the muntha sign (Varsha Tantra 18.14). Days are for a month of 30."""
    from rare_more import HADDA_TN
    out, s = [], 0
    for p, e in HADDA_TN[sign % 12]:
        i = SUBS.index(p)
        out.append({"planet": p, "from_day": s + 1, "to_day": e, "days": e - s, "subs": [SUBS[(i + k) % 9] for k in range(e - s)]})
        s = e
    return out


def sub_tone(main: str, sub: str, benefics: tuple = ("Moon", "Mercury", "Jupiter", "Venus")) -> str:
    """8.7 (Yadava 15.10-13): only a benefic inside a benefic's period is good; the other three pairs are hard.
    benefics: pass the chart's own; the text counts the Moon malefic in houses 1, 2, 4, 8 and 9 of the month chart (p.955)"""
    return "good" if main in benefics and sub in benefics else "hard"


# ------------------------------------------------ reading a day
def day_period(birth_star: int, day_star: int, tithi: int, weekday: int) -> str:
    """8.10 (Rama Daivajna): planet of the day. Stars 1 to 27, counted inclusively from the birth star; weekday 1 = Sunday; tithi 1 to 30.
    The text does not say whether the dark half starts again at 1; 1 to 30 is our choice."""
    n = (day_star - birth_star) % 27 + 1
    return DAY_PLANET[(n * 4 + tithi + weekday) % 9]


def moon_state(vc: dict, birth_moon: float | None = None, wide: bool = False) -> dict:
    """8.11 (Varsha Tantra 18.30-33): the day's Moon passes twelve states of 2.5 degrees in every sign. Turned round when it is
    eighth from the lagna or from the birth Moon's sign (wide: sixth and twelfth too); a hard state turns good when the Moon is in the
    ninth-part of a benefic (Vamana). "amusement" is held back from clients."""
    P, asc = _lons(vc), vc["lagna"]["longitude"]
    m = P["Moon"]
    k = int(m % 30 * 2 // 5)
    name, tone = MOON_STATES[k]
    houses = (6, 8, 12) if wide else (8,)
    turned = sign_dist(asc, m) in houses or (birth_moon is not None and sign_dist(birth_moon, m) in houses)
    final = {"good": "hard", "hard": "good"}.get(tone, tone) if turned else tone
    soft = final == "hard" and ninth_lord(m) in (("Mercury", "Jupiter", "Venus") + (("Moon",) if moon_is_benefic(P["Sun"], m) else ()))
    return {"no": k + 1, "state": name, "tone": "good" if soft else final, "turned": turned, "softened": soft}


def besieged(vc: dict, house: int = 1, same_degree: bool = False) -> str | None:
    """8.9 (Varsha Tantra 18.26, Vasishtha 32.43): a house is hemmed in when one planet in the sign behind moves forward and one in
    the sign ahead is retrograde. Returns "malefics", "benefics" or None. Cancelled when the Moon or a benefic is ahead and Jupiter
    behind (Badarayana). same_degree: Garga's stricter rule, the lagna and both planets at the same whole degree."""
    asc = vc["lagna"]["longitude"]
    s = (int(asc // 30) + house - 1) % 12
    back, front = [[p for p in vc["planets"] if int(p["longitude"] // 30) == (s + d) % 12 and p["name"] in SEVEN + ("Rahu", "Ketu")] for d in (-1, 1)]
    same = lambda p: not same_degree or int(p["longitude"] % 30) == int(asc % 30)
    retro = lambda p: p["name"] in ("Rahu", "Ketu") or bool(p.get("retrograde"))
    hem = lambda group: any(p["name"] in group and not retro(p) and same(p) for p in back) and any(p["name"] in group and retro(p) and same(p) for p in front)
    if hem(MALEFICS):
        good_ahead = any(p["name"] in ("Moon", "Mercury", "Jupiter", "Venus") for p in front)
        return None if good_ahead and any(p["name"] == "Jupiter" for p in back) else "malefics"
    return "benefics" if hem(("Mercury", "Jupiter", "Venus")) else None
