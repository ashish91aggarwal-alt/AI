"""Periods inside a year chart, system by system (Hayanaratna ch.7; knowledge scout, 1 Jan 2027).

The patyayini periods (7.1) are in tajika_more, the plain mudda periods in annual.mudda_dasha. Here are the other systems the
digest describes, the mudda periods with the first planet's balance, the sub-periods, how much a period can give, which system
the text would use, and the period results as lines. Days are "solar days", 360 to the year; civil() turns them into calendar
days. Every system returns [(planet, solar days), ...] in order, and a first planet that is cut in two stands again at the end.
Nothing here was tested as timing. Not used in reports yet."""
from __future__ import annotations

SPAN = 40 / 3
YEAR = 360.0
CIVIL_YEAR = 365.25875                                  # 365;15,31,30, the text's own year (7.1, p.747)
WEEK = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
MUDDA = [("Sun", 18), ("Moon", 30), ("Mars", 21), ("Rahu", 54), ("Jupiter", 48), ("Saturn", 57), ("Mercury", 51), ("Ketu", 21), ("Venus", 60)]
MUDDA_SUB = {"Sun": 4, "Moon": 8, "Mars": 5, "Rahu": 7, "Jupiter": 10, "Saturn": 6, "Mercury": 9, "Ketu": 5, "Venus": 6}      # of 60 (7.9, p.845)
NATURAL = [("Moon", 3), ("Mars", 6), ("Mercury", 27), ("Venus", 60), ("Jupiter", 54), ("Sun", 60), ("Saturn", 150)]
# school of Balarama: (planet, asterisms it rules counted from Ardra among 28 with Abhijit, days)
BALARAMA = [("Sun", 4, 20), ("Moon", 3, 50), ("Mars", 4, 80 / 3), ("Mercury", 3, 170 / 3), ("Saturn", 4, 100 / 3), ("Jupiter", 3, 190 / 3), ("Rahu", 4, 40), ("Venus", 3, 70)]
ABHIJIT = (276 + 40 / 60, 280 + 53 / 60 + 20 / 3600)    # the last quarter of Uttara Ashadha and the first 0;53,20 of Shravana
# sub-periods that help inside each major period (Vamana, 7.8.8, p.841)
GOOD_SUBS = {"Sun": ("Moon", "Mars", "Jupiter"), "Moon": ("Mercury", "Jupiter", "Venus"), "Mars": ("Sun", "Moon"), "Mercury": ("Saturn", "Mercury", "Venus"),
             "Jupiter": ("Sun", "Moon", "Venus"), "Venus": ("Mercury", "Jupiter", "Saturn"), "Saturn": ("Jupiter", "Mercury", "Venus")}
# houses where even a weak planet gives half of its good results (Tajikasara, 7.7.1-7.7.7)
HALF_GOOD = {"Sun": (3, 6, 10, 11), "Moon": (2, 3, 11), "Mars": (3, 6, 11), "Saturn": (3, 6, 11),
             **{p: (1, 2, 3, 4, 5, 7, 9, 10, 11) for p in ("Mercury", "Jupiter", "Venus")}}


def civil(solar_days: float) -> float:
    return solar_days * CIVIL_YEAR / YEAR


def _cut(order: list, i: int, gone: float) -> list:
    """order from place i on; the first one keeps the part still to come, its past part closes the year"""
    p, d = order[i]
    out = [(p, d * (1 - gone))] + [order[(i + k) % len(order)] for k in range(1, len(order))]
    return out + [(p, d * gone)] if gone > 0 else out


def mudda(birth_moon: float, years_done: int, balance: bool = True) -> list:
    """7.9, school of Gauri: birth star number + completed years - 2, by nines, in the order Sun, Moon, Mars, Rahu...; the
    first period is cut by the part of the birth star the Moon had crossed. Same first planet as annual.mudda_dasha."""
    n = int(birth_moon // SPAN) + 1
    return _cut(MUDDA, (n + years_done - 3) % 9, (birth_moon % SPAN) / SPAN if balance else 0)


def mahadeva(lon: float) -> list:
    """7.9, school of Mahadeva: the same planets and days, three asterisms to each planet from Ardra. The example cuts only the
    school of Gauri, so the first period is given whole."""
    return _cut(MUDDA, (int(lon // SPAN) - 5) % 27 // 3, 0)


def mudda_subs(planet: str) -> list:
    """sub-periods of one mudda period by the text's multipliers, starting with its own planet"""
    names = [p for p, _ in MUDDA]
    i, days = names.index(planet), dict(MUDDA)[planet]
    return [(q, days * MUDDA_SUB[q] / 60) for q in names[i:] + names[:i]]


def _star28(lon: float) -> tuple:
    """(place from Ardra among 28 asterisms, part crossed)"""
    a, b = ABHIJIT
    if a <= lon < b:
        k, gone = 21, (lon - a) / (b - a)
    elif b <= lon < 22 * SPAN:
        k, gone = 22, (lon - b) / (22 * SPAN - b)
    elif 20 * SPAN <= lon < a:
        k, gone = 20, (lon - 20 * SPAN) / (a - 20 * SPAN)
    else:
        n = int(lon // SPAN)
        k, gone = n + (n > 21), (lon % SPAN) / SPAN
    return (k - 5) % 28, gone


def balarama(year_moon: float) -> list:
    """7.10: from the asterism of the Moon at the year's start; each planet's days are shared equally by its asterisms"""
    k, gone = _star28(year_moon)
    for i, (p, n, d) in enumerate(BALARAMA):
        if k < n:
            return _cut([(q, x) for q, _, x in BALARAMA], i, (k + gone) / n)
        k -= n


def balarama_subs(planet: str) -> list:
    names, days = [p for p, _, _ in BALARAMA], {p: d for p, _, d in BALARAMA}
    i = names.index(planet)
    return [(q, days[planet] * days[q] / 360) for q in names[i:] + names[:i]]


def aspect_periods(points: dict, total: float = YEAR) -> list:
    """7.3, tasira periods: only planets that see the lagna, strongest aspect first, days in proportion. points: planet -> aspect strength"""
    s = sum(points.values())
    return [(p, total * x / s) for p, x in sorted(points.items(), key=lambda t: -t[1]) if x > 0]


def hour_periods(day_lord: str, ghatis: float) -> list:
    """7.4: ghatis since the weekday began; 2.5 to an hour. A seventh of the year each, every sixth planet from the hour lord."""
    h = ghatis * 2 / 5
    i = (WEEK.index(day_lord) + 5 * int(h)) % 7
    return _cut([(WEEK[(i + 5 * k) % 7], YEAR / 7) for k in range(7)], 0, h % 1)


def hadda_periods(lagna: float) -> list:
    """7.5, school of Devakirti: twelve days for each degree of the haddas of the lagna's sign, from the lagna's own hadda"""
    from rare_more import HADDA_TN
    t, d = HADDA_TN[int(lagna // 30) % 12], lagna % 30
    ends = [e for _, e in t]
    order = [(p, 12.0 * (e - s)) for (p, e), s in zip(t, [0] + ends)]
    i = next(k for k, e in enumerate(ends) if d < e)
    s = ([0] + ends)[i]
    return _cut(order, i, (d - s) / (ends[i] - s))


def natural_periods(moon_sign_lord: str, lord_lon: float) -> list:
    """7.6: from the lord of the Moon's sign in the year chart, cut by the degrees that lord has crossed in its sign; used when the Moon is strong"""
    return _cut(NATURAL, [p for p, _ in NATURAL].index(moon_sign_lord), (lord_lon % 30) / 30)


def lagna_period_tone(lagna: float) -> str:
    """7.7.8 (Varsha Tantra 17.44; Hayanottama): the lagna's own period by its decanate"""
    kind, dec = int(lagna // 30) % 3, int(lagna % 30 // 10)
    return (("good", "middling", "poor"), ("bad", "good", "neutral"), ("bad", "middling", "good"))[kind][dec]


def systems_to_use(strong: dict, seen_by: int | None = None) -> list:
    """7.11: every system whose own condition holds. strong: truth values for least_degrees (the planet with the fewest degrees),
    lagna, hour_lord, hadda_lord, moon, birth_moon_lord, year_moon_lord; seen_by: how many of the seven planets see the lagna. All equal: the
    tasira periods (we read "all equal" as all marks strong or none). None sees the lagna: house periods (Balabhadra's gloss, p.879)
    unless another mark is strong. The house periods themselves (7.3) are not coded."""
    pairs = (("least_degrees", "patyayini"), ("lagna", "house tasira"), ("hour_lord", "hour"), ("hadda_lord", "hadda"), ("moon", "natural"),
             ("birth_moon_lord", "mudda"), ("year_moon_lord", "balarama"))
    hold = [s for k, s in pairs if strong.get(k)]
    if seen_by is not None and seen_by == 0:
        return hold or ["house tasira"]
    if len(hold) in (0, len(pairs)):
        return ["tasira"]
    return (["tasira"] if seen_by == 7 else []) + hold


def _rules() -> dict:
    global _R
    if _R is None:
        import json, os
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "rules", "corpus", "hayanaratna.json"), encoding="utf-8") as f:
            _R = {r["id"]: r for r in json.load(f)["rules"] if r["ref"].startswith("Hayanaratna 7.")}
    return _R


_R = None


def period_lines(planet: str, points: float | None = None, house: int | None = None, sub: str | None = None, system: str = "patyayini", include_held: bool = False) -> list:
    """Result lines. The four grades of points are our match for the books' four strengths. Without sub: the planet's own period by its year-chart strength (points of 20) from both books, plus half of the
    good results for a weak planet in a helping house. With sub: that sub-period in system patyayini, mudda or balarama.
    Held-back lines (health, birth, marriage, rivals, hard results) only with include_held, for private reading."""
    import os, sys
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "rules")
    if root not in sys.path:
        sys.path.append(root)
    from corpus_loader import gate_hits
    from tajika_more import year_lord_grade
    R, p = _rules(), planet.lower()
    half = False
    if sub is None or (system == "patyayini" and sub == planet):
        if points is None:
            raise ValueError("a planet's own period is read by its strength: give points")
        if planet == "Lagna":                   # points: those of the lagna's lord (7.7.8); weak and powerless are one grade here
            g = {"full": "full", "middling": "mid"}.get(year_lord_grade(points), "low")
            p, planet = "lagna", None
        else:
            g = None
        g = (g, g) if g else {"full": ("full", "full"), "middling": ("mid", "mid"), "little": ("low", "low"), "powerless": ("burnt", "lost")}[year_lord_grade(points)]
        keys = [f"hayanaratna_7_7_hl_lagna_{g[0]}"] if p == "lagna" else [f"hayanaratna_7_7_ts_{p}_{g[0]}", f"hayanaratna_7_7_vm_{p}_{g[1]}"]
        if g[0] == "low" and house in HALF_GOOD.get(planet, ()):
            keys.append(f"hayanaratna_7_7_ts_{p}_full_g")
            half = True
    else:
        q, n = sub.lower(), {"patyayini": 8, "mudda": 9, "balarama": 10}[system]
        keys = [f"hayanaratna_7_{n}_{p}_{q}"] + (["hayanaratna_7_9_rahu_rahu2"] if (n, p, q) == (9, "rahu", "rahu") else [])
        if q in ("rahu", "ketu"):
            keys.append(f"hayanaratna_7_{n}_{p}_nodes")
    out = []
    for k in keys:
        for i in ([k] if k.endswith("_g") else [k + "_g", k + "_h"]):
            r = R.get(i)
            held = r and (not r["advise"] or bool(gate_hits(r)))
            if r and (include_held or not held):
                out.append({"id": i, "text": r["content"], "ref": r["ref"], "held": bool(held), "half": half and i == keys[-1]})
    return out
