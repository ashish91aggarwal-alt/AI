"""
MORE NUMEROLOGY: Lo Shu grid, personal year/month/day, Cheiro compound numbers, date-to-date number
compatibility, and mobile / vehicle number reading against mulank and bhagyank.

Tiers: everything here is tier C (modern numerology, not a granth). Cheiro lines come from
rules/corpus/numerology.json (Cheiro's Book of Numbers, 1926) and keep their refs; only rules marked
advise:true there are used. Lo Shu grid, planes and personal-year cycles are modern popular practice with no
free classical text (the corpus file records Lo Shu as NOT FOUND), so they carry ref "modern practice".

Remedies are free only: no gems, no paid products. A name-spelling change is offered only as an optional
suggestion, never as needed. Nothing here was tested as a predictor; say "maana jaata hai", not a forecast.
"""
from __future__ import annotations

import json
import os
from datetime import date

from links import MULANK_PLANET, FREE_REMEDY, COLOUR, DAY, reduce9, mulank, bhagyank

TIER = ("C", "Modern numerology practice (Lo Shu grid and personal-year cycles); Cheiro, Book of Numbers (1926) for compounds and compatibility")
FRAME = "maana jaata hai - numerology is tradition (tier C), not a forecast or a guarantee"
_CORPUS = os.path.join(os.path.dirname(__file__), "corpus", "numerology.json")

# ------------------------------------------------ Lo Shu grid (modern practice, tier C)
LO_SHU = [[4, 9, 2], [3, 5, 7], [8, 1, 6]]
PLANES = {   # name: (numbers, plain meaning when full) - as commonly taught in Indian Lo Shu courses
    "Mental plane (4-9-2)": ((4, 9, 2), "thinking, planning and memory come easily"),
    "Emotional plane (3-5-7)": ((3, 5, 7), "feelings are steady and expressed well"),
    "Practical plane (8-1-6)": ((8, 1, 6), "good at material, hands-on and money matters"),
    "Thought plane (4-3-8)": ((4, 3, 8), "ideas turn into plans"),
    "Will plane (9-5-1)": ((9, 5, 1), "strong will power and follow-through"),
    "Action plane (2-7-6)": ((2, 7, 6), "acts on plans, active and hands-on"),
    "Golden / success plane (4-5-6)": ((4, 5, 6), "steady growth and success through effort"),
    "Silver / property plane (2-5-8)": ((2, 5, 8), "support for property and lasting assets"),
}
NUM_TRAIT = {1: "communication, self-expression", 2: "sensitivity, intuition, cooperation", 3: "imagination, learning",
             4: "order, method, practical sense", 5: "balance, centre, adaptability", 6: "home, family, responsibility",
             7: "reflection, lessons through experience", 8: "money sense, persistence", 9: "drive, idealism, courage"}
REPEAT_NOTE = {2: "strong", 3: "very strong; can tip into excess", 4: "excess; use it consciously"}


def _digits(y, m, d):
    return [int(c) for c in f"{d:02d}{m:02d}{y:04d}" if c != "0"]


def lo_shu(year: int, month: int, day: int, add_core: bool = True) -> dict:
    """Lo Shu grid from the birth date (zeros ignored). add_core adds bhagyank, and mulank when the day has two
    digits (common Indian practice); set False for the date digits only."""
    ds = _digits(year, month, day)
    added = []
    if add_core:
        added.append(("bhagyank", bhagyank(year, month, day)))
        if day > 9:
            added.append(("mulank", mulank(day)))
        ds = ds + [n for _, n in added]
    count = {n: ds.count(n) for n in range(1, 10)}
    grid = [["".join(str(n) * count[n]) or "-" for n in row] for row in LO_SHU]
    present = [n for n in range(1, 10) if count[n]]
    missing = [n for n in range(1, 10) if not count[n]]
    repeated = {n: {"times": c, "note": REPEAT_NOTE[min(c, 4)]} for n, c in count.items() if c >= 2}
    planes = [{"plane": k, "numbers": list(v[0]), "meaning": v[1]} for k, v in PLANES.items() if all(count[n] for n in v[0])]
    empty_planes = [k for k, v in PLANES.items() if not any(count[n] for n in v[0])]
    remedies = [{"number": n, "planet": MULANK_PLANET[n], "text": FREE_REMEDY[MULANK_PLANET[n]], "cost": "free",
                 "ref": "planet free remedy (rules/links.py); number-planet link is tier C"} for n in missing]
    return {"digits_used": ds, "added": added, "count": count, "grid": grid, "present": present, "missing": missing,
            "missing_traits": {n: NUM_TRAIT[n] for n in missing}, "repeated": repeated,
            "planes_complete": planes, "planes_empty": empty_planes, "free_remedies_for_missing": remedies,
            "tier": "C", "ref": "modern practice (Lo Shu magic square layout 4-9-2 / 3-5-7 / 8-1-6)",
            "note": "Missing numbers are qualities to build, not faults. No crystals, bracelets or gems are advised.",
            "frame": FRAME}


# ------------------------------------------------ personal year / month / day (modern practice, tier C)
CYCLE = {1: "new starts, plant seeds", 2: "patience, partnerships, small steps", 3: "expression, learning, social life",
         4: "hard work, structure, health routine", 5: "change, travel, freedom", 6: "home, family, responsibility",
         7: "reflection, study, inner work", 8: "money, career, results of effort", 9: "completion, letting go, giving"}


def personal_numbers(birth_month: int, birth_day: int, on: date | None = None) -> dict:
    on = on or date.today()
    py = reduce9(reduce9(birth_day) + reduce9(birth_month) + reduce9(sum(int(c) for c in str(on.year))))
    pm = reduce9(py + on.month)
    pd = reduce9(pm + on.day)
    return {"date": on.isoformat(), "personal_year": py, "personal_month": pm, "personal_day": pd,
            "year_theme": CYCLE[py], "month_theme": CYCLE[pm], "day_theme": CYCLE[pd],
            "method": "year = birth day + birth month + current year (each reduced); month = year + month; day = month + day",
            "tier": "C", "ref": "modern practice (Cheiro instead keeps day, month and year numbers separate: Book of Numbers XV p.93)",
            "frame": FRAME}


# ------------------------------------------------ Cheiro compound numbers 10-52 (advisable only)
def _load():
    with open(_CORPUS, encoding="utf-8") as f:
        return json.load(f)["rules"]


def _compounds():
    rules = _load()
    own, alias = {}, {}
    for r in rules:
        if r["for"].startswith("compound number ") and r["for"][16:].isdigit():
            own[int(r["for"][16:])] = r
        if r["for"] == "compound numbers 33-52":
            for a, b in (p.split("=") for p in r["content"].split(": ", 1)[1].rstrip(".").split(", ")):
                alias[int(a)] = (int(b), r)
    return own, alias


COMPOUND_OWN, COMPOUND_ALIAS = _compounds()


def compound_meaning(n: int) -> dict:
    """Cheiro's meaning of a compound number 10-52, only when the corpus marks it advisable."""
    if not 10 <= n <= 52:
        return {"number": n, "advisable": False, "meaning": None, "note": "Cheiro reads compounds 10-52 only."}
    via = None
    r = COMPOUND_OWN.get(n)
    if r is None and n in COMPOUND_ALIAS:
        base, ar = COMPOUND_ALIAS[n]
        via = {"same_as": base, "ref": ar["ref"]}
        r = COMPOUND_OWN.get(base)
    if r is None:
        return {"number": n, "advisable": False, "meaning": None, "single": reduce9(n),
                "note": "No separate meaning in the corpus; read the single number."}
    if not r["advise"]:
        return {"number": n, "advisable": False, "meaning": None, "single": reduce9(n), "via": via,
                "note": "Not given: Cheiro's wording for this compound is fear-based; read the single number instead."}
    text = r["content"].split(": ", 1)[1] if ": " in r["content"] else r["content"]
    return {"number": n, "advisable": True, "meaning": text, "single": reduce9(n), "via": via,
            "ref": r["ref"], "tier": "C"}


def advisable_compounds() -> dict:
    return {n: compound_meaning(n)["meaning"] for n in range(10, 53) if compound_meaning(n)["advisable"]}


# ------------------------------------------------ compatibility between two dates (Cheiro)
FRIENDS = {   # number -> (friendly numbers, ref)
    1: ({1, 2, 4, 7}, "Cheiro, Book of Numbers III p.37-38; I p.34"),
    2: ({1, 2, 4, 7}, "Cheiro, Book of Numbers IV p.40-41; I p.34"),
    3: ({3, 6, 9}, "Cheiro, Book of Numbers V p.43-44"),
    4: ({1, 2, 4, 7, 8}, "Cheiro, Book of Numbers VI p.46-47"),
    5: (set(range(1, 10)), "Cheiro, Book of Numbers VII p.49-50"),
    6: ({3, 6, 9}, "Cheiro, Book of Numbers VIII p.52-53"),
    7: ({1, 2, 4, 7}, "Cheiro, Book of Numbers IX p.55-56; I p.34"),
    8: ({4, 8}, "Cheiro, Book of Numbers X p.58-61"),
    9: ({3, 6, 9}, "Cheiro, Book of Numbers XI p.64-67"),
}


def _pair(a, b):
    fa, fb = a in FRIENDS[b][0], b in FRIENDS[a][0]
    if a == b:
        lvl = "at ease (same number)"
    elif fa and fb:
        lvl = "harmonious"
    elif fa or fb:
        lvl = "friendly one way"
    else:
        lvl = "neutral (no special link in Cheiro)"
    return {"numbers": [a, b], "level": lvl, "refs": sorted({FRIENDS[a][1], FRIENDS[b][1]})}


def compatibility(date1: tuple, date2: tuple) -> dict:
    """date = (year, month, day). Compares mulank with mulank and bhagyank with bhagyank. Never says 'bad'."""
    (y1, m1, d1), (y2, m2, d2) = date1, date2
    a = {"mulank": mulank(d1), "bhagyank": bhagyank(y1, m1, d1)}
    b = {"mulank": mulank(d2), "bhagyank": bhagyank(y2, m2, d2)}
    mm, bb = _pair(a["mulank"], b["mulank"]), _pair(a["bhagyank"], b["bhagyank"])
    rank = {"at ease (same number)": 2, "harmonious": 2, "friendly one way": 1, "neutral (no special link in Cheiro)": 0}
    score = rank[mm["level"]] + rank[bb["level"]]
    summary = ("numbers sit easily together" if score >= 3 else "some natural ease" if score >= 1
               else "no special number link; that is not a problem - real compatibility is in conduct and talk")
    shared_days = sorted(FRIENDS[a["mulank"]][0] & FRIENDS[b["mulank"]][0])
    return {"person1": a, "person2": b, "mulank_pair": mm, "bhagyank_pair": bb, "score_0_4": score, "summary": summary,
            "good_dates_for_joint_plans": [d for d in range(1, 32) if reduce9(d) in shared_days],
            "tip": "For a joint plan, pick a date whose number suits both (Cheiro, Book of Numbers XXV p.131).",
            "tier": "C", "note": "Numerology match is light guidance only; it never replaces kundli matching or good sense.",
            "frame": FRAME}


# ------------------------------------------------ mobile / vehicle number reading
def number_reading(number: str, birth: tuple, kind: str = "mobile") -> dict:
    """Read a mobile or vehicle number against the owner's mulank and bhagyank. birth = (year, month, day).
    Letters in a vehicle plate are ignored (digits only, the common practice)."""
    y, m, d = birth
    ds = [int(c) for c in str(number) if c.isdigit()]
    if not ds:
        raise ValueError("no digits in number")
    tot = sum(ds)
    single = reduce9(tot) if tot else 0
    mu, bh = mulank(d), bhagyank(y, m, d)
    fit = []
    for label, own in (("mulank", mu), ("bhagyank", bh)):
        p = _pair(single, own) if single else {"level": "neutral (no special link in Cheiro)", "refs": []}
        fit.append({"against": label, "own": own, **p})
    good = [n for n in range(1, 10) if n in FRIENDS[mu][0] and n in FRIENDS[bh][0]] or sorted(FRIENDS[mu][0])
    notes = []
    if mu in (4, 8) and single in (4, 8):
        notes.append("Cheiro advised 4- and 8-born people not to add more 4s and 8s (his house-number rule, "
                     "Book of Numbers XIV p.89); applying it to phones and vehicles is our extension.")
    reps = {n: ds.count(n) for n in set(ds) if ds.count(n) >= 3}
    if reps:
        notes.append(f"Repeated digits {sorted(reps)} are read as that number's quality in excess (modern practice).")
    level_ok = any(f["level"] != "neutral (no special link in Cheiro)" for f in fit)
    return {"kind": kind, "digits": "".join(map(str, ds)), "total": tot, "single": single,
            "planet": MULANK_PLANET.get(single), "compound": compound_meaning(tot) if 10 <= tot <= 52 else None,
            "fit": fit, "verdict": "suits you" if level_ok else "neutral; no need to change it",
            "if_choosing_new": {"totals_that_suit": good,
                                "text": f"Only if you are getting a new {kind} number anyway, one that totals {good} suits your numbers. "
                                        "Do not pay extra or change a working number for this."},
            "free_remedy": {"text": FREE_REMEDY[MULANK_PLANET[mu]], "colour": COLOUR[MULANK_PLANET[mu]],
                            "day": DAY[MULANK_PLANET[mu]], "cost": "free"},
            "notes": notes, "tier": "C",
            "ref": "Cheiro, Book of Numbers XIV p.89 and XXIX (house and place numbers matched to birth number); "
                   "phone/vehicle use is modern practice", "frame": FRAME}


# ------------------------------------------------ optional name suggestion (never required)
def name_harmony(name: str, year: int, month: int, day: int) -> dict:
    from links import name_number
    nn = name_number(name)
    mu = mulank(day)
    p = _pair(nn["number"], mu) if nn["number"] else None
    ok = p is not None and p["level"] != "neutral (no special link in Cheiro)"
    return {"name_number": nn["number"], "name_total": nn["total"], "mulank": mu,
            "compound": compound_meaning(nn["total"]) if 10 <= nn["total"] <= 52 else None,
            "pair": p, "in_harmony": ok,
            "optional_suggestion": None if ok else
            ("Optional only: some people adjust a name's spelling so its number matches the birth number (Cheiro, "
             "Book of Numbers XIV p.88). It is not needed; your birth number matters most (XV p.90)."),
            "tier": "C", "frame": FRAME}


def numbers_report(year: int, month: int, day: int, on: date | None = None, name: str | None = None) -> dict:
    out = {"mulank": mulank(day), "bhagyank": bhagyank(year, month, day),
           "lo_shu": lo_shu(year, month, day), "personal": personal_numbers(month, day, on),
           "birth_day_compound": compound_meaning(day) if day >= 10 else None, "tier": TIER, "frame": FRAME}
    if name:
        out["name"] = name_harmony(name, year, month, day)
    return out


if __name__ == "__main__":
    print(json.dumps(numbers_report(1994, 8, 23, date(2026, 12, 15), "Asha Verma"), indent=1, ensure_ascii=False))
