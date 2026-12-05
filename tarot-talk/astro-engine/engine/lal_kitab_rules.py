"""
LAL KITAB RULES from free secondary sources (AstroSage Lal Kitab pages, astromitra, astrobix).
The 1939-52 books themselves are still under copyright in India and were not used directly.

- Houses are fixed: the teva keeps each planet's house from the lagna and drops signs (house 1 is read as Aries).
- Drishti (Lal Kitab aspects, house to house): 100% 1->7, 4->10; 50% 3->9, 3->11, 5->9; 25% 2->6, 6->12.
- Soya grah (sleeping planet): it casts no drishti on any planet and is not in its pakka ghar.
- Soya ghar (sleeping house): empty and receiving no drishti; each has an awakening planet (AstroSage list).
- Nabalig (minor) teva: houses 1, 4, 7, 10 empty, or holding only Saturn, Rahu, Ketu or a lone Mercury;
  its effects are read year by year for the first 12 years (AstroSage order).
- Dharmi teva: Jupiter and Saturn together.
- Andha teva: AstroSage gives one example (Sun in 4, Saturn in 7); only that form is detected.
- Lal Kitab dasha: a 35-year cycle from birth: Saturn 6, Rahu 6, Ketu 3, Jupiter 6, Sun 2, Moon 1, Venus 3,
  Mars 6, Mercury 2 (astromitra's published order).
- Varshphal: only rows 1-4 of the 120-year table were found in a free source; the yearly chart is given for
  those years only and the rest is marked as needing the book.
"""
from __future__ import annotations

from datetime import datetime, timedelta

from links import LK_PAKKA_GHAR

DRISHTI = {1: [(7, 1.0)], 4: [(10, 1.0)], 3: [(9, 0.5), (11, 0.5)], 5: [(9, 0.5)], 2: [(6, 0.25)], 6: [(12, 0.25)]}
AWAKEN = {1: "Mars", 2: "Moon", 3: "Mercury", 4: "Moon", 5: "Sun", 6: "Rahu", 7: "Venus", 8: "Moon", 9: "Jupiter",
          10: "Saturn", 11: "Jupiter", 12: "Ketu"}
NABALIG_ORDER = [7, 4, 9, 10, 11, 3, 2, 5, 6, 12, 1, 8]        # house read in years 1..12
LK_DASHA = [("Saturn", 6), ("Rahu", 6), ("Ketu", 3), ("Jupiter", 6), ("Sun", 2), ("Moon", 1), ("Venus", 3), ("Mars", 6), ("Mercury", 2)]
VARSHPHAL_ROWS = {   # running year -> destination house for birth houses 1..12 (free source: rows 1-4 only)
    1: [1, 9, 10, 3, 5, 2, 11, 7, 6, 12, 4, 8],
    2: [4, 1, 12, 9, 3, 7, 5, 6, 2, 8, 10, 11],
    3: [9, 4, 1, 2, 8, 3, 10, 5, 7, 11, 12, 6],
    4: [3, 8, 4, 1, 10, 9, 6, 11, 5, 7, 2, 12],
}
for _r in VARSHPHAL_ROWS.values():
    assert sorted(_r) == list(range(1, 13))


def teva(chart: dict) -> dict:
    """house -> planets: the lagna chart's houses kept, signs dropped (house 1 is then read as Aries)."""
    out = {h: [] for h in range(1, 13)}
    for p in chart["planets"]:
        out[p["house"]].append(p["name"])
    return out


def analyse_teva(chart: dict, birth: datetime, on: datetime) -> dict:
    T = teva(chart)
    house_of = {p: h for h, ps in T.items() for p in ps}
    seen_by = {h: [] for h in range(1, 13)}
    for h, ps in T.items():
        for tgt, w in DRISHTI.get(h, []):
            for p in ps:
                seen_by[tgt].append((p, w))
    sleeping_planets = []
    for p, h in house_of.items():
        casts = any(T[tgt] for tgt, _ in DRISHTI.get(h, []))
        if not casts and h not in LK_PAKKA_GHAR.get(p, []):
            sleeping_planets.append(p)
    sleeping_houses = [{"house": h, "awaken_with": AWAKEN[h]} for h in range(1, 13) if not T[h] and not seen_by[h]]
    kend = [p for h in (1, 4, 7, 10) for p in T[h]]
    nabalig = not kend or all(p in ("Saturn", "Rahu", "Ketu") for p in kend) or kend == ["Mercury"]
    dharmi = house_of.get("Jupiter") == house_of.get("Saturn")
    andha = house_of.get("Sun") == 4 and house_of.get("Saturn") == 7
    # 35-year dasha from birth
    t, i, now = birth, 0, None
    while t <= on:
        lord, yrs = LK_DASHA[i % 9]
        end = t + timedelta(days=yrs * 365.2425)
        if t <= on < end:
            now = {"lord": lord, "start": t.date().isoformat(), "end": end.date().isoformat(), "house": house_of.get(lord)}
        t, i = end, i + 1
    run_year = (on - birth).days // 365 + 1
    vrow = VARSHPHAL_ROWS.get(run_year)
    varsh = {h2: [] for h2 in range(1, 13)}
    if vrow:
        for h, ps in T.items():
            varsh[vrow[h - 1]] += ps
    return {"teva": T, "sleeping_planets": sleeping_planets, "sleeping_houses": sleeping_houses,
            "nabalig": nabalig, "nabalig_years": NABALIG_ORDER if nabalig else None, "dharmi": dharmi, "andha": andha,
            "lk_dasha_now": now, "running_year": run_year,
            "varshphal": varsh if vrow else None,
            "varshphal_note": None if vrow else "the 120-year table beyond year 4 needs the Lal Kitab book; not computed",
            "source": "AstroSage / astromitra / astrobix summaries of Lal Kitab"}
