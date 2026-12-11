"""Year-by-year life plan from the engine: what to do with money, property, children, health, family and travel each year.

Every action comes from engine readings, never from the chat:
  area readings   timeline.Person.score(area, date) direction, averaged over 4 points a year, ranked against the
                  person's own 50-year range (good = top 30%, hard = bottom 30%)
  transit flags   Saturn 8th / 4th from the Moon, Sade Sati, Saturn over the natal 12th-house sign, Saturn return
  life calendar   the person's own milestones (children's school, board exams, college) from the intake
Rules (stated, so a checker can test them):
  REPAY    while in the debt phase (intake: debt_until)
  SAVE     money reading not hard, and no buy this year
  BUY      property good + money not hard + no careful flag + at least 3 saving years before it
  WAIT     property good but a careful flag is on: look, do not buy
  CHECKUP  health reading hard, or Saturn 8th from the Moon, or Sade Sati (care only: a check-up, never a prediction)
  FAMILY   family-peace or marriage reading hard: give time, avoid money disputes
  TRAVEL   foreign/travel reading good and money not hard
  PAPERS   legal reading hard: keep documents clean, avoid disputes
  CHILD    a child milestone this year, or a fee year coming within 3 years
"""
from __future__ import annotations
import os, sys
from datetime import datetime
sys.path.insert(0, os.path.dirname(__file__))
import swisseph as swe
from chart import BirthData, _planet_longitudes, vedic_chart
from timeline import Person

AREAS = ["money_debt", "property_home", "career_job", "business_loss", "children", "education", "family_peace",
         "marital_discord", "health", "mental_peace", "foreign_travel", "legal_dispute"]


def _sat_sign(y, m=7):
    return int(_planet_longitudes(swe.julday(y, m, 1, 12), swe.SIDM_LAHIRI, False)["Saturn"][0] // 30)


def _signs(y, m):
    L = _planet_longitudes(swe.julday(y, m, 15, 12), swe.SIDM_LAHIRI, False)
    return int(L["Jupiter"][0] // 30), int(L["Saturn"][0] // 30)


def _aspects(planet, s):
    d = {"Jupiter": (0, 4, 6, 8), "Saturn": (0, 2, 6, 9)}[planet]
    return {(s + k) % 12 for k in d}


def property_months(y, asc, lord4_sign, moon, sat_yk=False):
    """Months where both Jupiter and Saturn occupy or aspect the 4th house sign or its lord's natal sign (double transit),
    and Saturn is not 8th/4th from the Moon, in Sade Sati, or over the natal 12th house sign that month."""
    h4 = (asc + 3) % 12
    out = []
    for m in range(1, 13):
        j, sa = _signs(y, m)
        tj, ts = _aspects("Jupiter", j), _aspects("Saturn", sa)
        bad = (sa - moon) % 12 in (7, 3, 11, 0, 1) or sa == (asc + 11) % 12
        if (h4 in tj or lord4_sign in tj) and (h4 in ts or lord4_sign in ts) and not bad:
            out.append(m)
    return out


def child_calendar(birth: tuple, y: int) -> list[str]:
    """Indian school calendar: class 1 at age 6 on 31 March (NEP / Delhi from 2026-27), boards in March, college from July."""
    by, bm = birth
    c1 = by + 6 + (1 if bm > 3 else 0)       # first April when the child is 6 by 31 March
    marks = {c1 - 3: "pre-school starts", c1: "class 1 starts", c1 + 10: "class 10 boards (March)", c1 + 12: "class 12 boards (March), college starts (July)"}
    out = [marks[y]] if y in marks else []
    if c1 + 9 <= y <= c1 + 11: out.append("college fund: last years to add, then move it to safe options")
    if c1 + 12 <= y <= c1 + 16: out.append("college fees")
    return out


def year_plan(b: BirthData, start: int, end: int, profile: dict) -> list[dict]:
    per = Person(b, f"{start}-01-01")
    v = vedic_chart(b)
    asc = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"].index(v["lagna"]["sign"])
    moon = per.moon_sign
    from chart import SIGN_LORD
    lord4_sign = per.sign_of[SIGN_LORD[(asc + 3) % 12]]
    from annual import yogini_dasha
    YOG = yogini_dasha(per.moon_lon, b.utc(), f"{start}-01-01")["periods"]
    def yog(y): return next(p for p in YOG if p["start"] <= f"{y}-07-01" < p["end"])
    natal_sat = per.sign_of["Saturn"]
    from daily import dasha_at
    raw, act, md = {}, {}, {}
    for y in range(start, end + 1):
        sc = {a: [per.score(a, datetime(y, m, 15)) for m in (2, 5, 8, 11)] for a in AREAS}
        raw[y] = {a: sum(x[1] for x in sc[a]) / 4 for a in AREAS}
        act[y] = {a: sum(x[0] for x in sc[a]) / 4 for a in AREAS}
        md[y] = dasha_at(per.moon_lon, b.utc(), datetime(y, 7, 1), 1)[0]["lord"]
    def pct(vals, q): vals = sorted(vals); return vals[int(q * (len(vals) - 1))]
    ab = {a: (pct([raw[y][a] for y in raw], .3), pct([raw[y][a] for y in raw], .7)) for a in AREAS}
    fo = {a: pct([act[y][a] for y in act], .7) for a in AREAS}
    def lvl(y, a):                     # absolute: against the person's own 50 years
        lo, hi = ab[a]; x = raw[y][a]
        return "good" if x >= hi else "hard" if x <= lo else "mid"
    def rel(y, a):                     # inside the same main period: is this year easier or harder than its neighbours?
        same = [raw[z][a] for z in raw if md[z] == md[y]]
        if len(same) < 3: return "mid"
        lo, hi = pct(same, .3), pct(same, .7); x = raw[y][a]
        return "easier" if x >= hi else "harder" if x <= lo else "mid"
    def focus(y, a): return act[y][a] >= fo[a]
    kids = profile.get("children_birth_years", [])
    debt_until = profile.get("debt_until", 0)
    rows, saved = [], 0
    for y in range(start, end + 1):
        L = {a: lvl(y, a) for a in AREAS}
        Rl = {a: rel(y, a) for a in AREAS}
        Fo = [a for a in AREAS if focus(y, a)]
        ss = [_sat_sign(y, m) for m in (2, 7, 11)]
        flags = []
        if any((s - moon) % 12 == 7 for s in ss): flags.append("Saturn 8th from Moon")
        if any((s - moon) % 12 == 3 for s in ss): flags.append("Saturn 4th from Moon")
        if any((s - moon) % 12 in (11, 0, 1) for s in ss): flags.append("Sade Sati")
        if any(s == (asc + 11) % 12 for s in ss): flags.append("Saturn over 12th house")
        if any(s == natal_sat for s in ss): flags.append("Saturn return")
        # plain notes: Sade Sati phase from the Moon, which Saturn return, what the 12th-house transit also is
        notes = []
        PH = {11: "Sade Sati phase 1 (Saturn 12th from Moon)", 0: "Sade Sati phase 2 (Saturn over the Moon)", 1: "Sade Sati phase 3 (Saturn 2nd from Moon)"}
        for k in sorted({(s - moon) % 12 for s in ss} & set(PH)): notes.append(PH[k])
        if "Saturn over 12th house" in flags and (asc + 11) % 12 == moon: notes.append("the 12th-house sign is also the Moon sign: same transit as Sade Sati phase 2")
        if "Saturn return" in flags: notes.append(("first" if y - b.year < 40 else "second" if y - b.year < 70 else "third") + " Saturn return")
        yg = yog(y)
        if yg["yogini"] == "Sankata": flags.append("Yogini Sankata (crisis cycle)")
        sat_yk = per.P["Saturn"]["role"] == "yogakaraka"
        if sat_yk and "Saturn return" in flags:
            flags[flags.index("Saturn return")] = "Saturn return (own sign, yogakaraka: supportive)"
        careful = any(f in flags for f in ("Saturn 8th from Moon", "Saturn over 12th house", "Saturn return", "Sade Sati",
                                            "Saturn 4th from Moon", "Yogini Sankata (crisis cycle)"))
        pm = property_months(y, asc, lord4_sign, moon) if yg["yogini"] != "Sankata" else []
        acts, why = [], []
        indebt = y <= debt_until
        if indebt:
            acts.append("REPAY+" if (Rl["money_debt"] == "easier" and not careful and L["money_debt"] != "hard") else "REPAY")
        buy = (not indebt and y - b.year <= 70 and saved >= 3 and L["money_debt"] != "hard" and bool(pm)
               and (L["property_home"] in ("good", "mid") or "property_home" in Fo))
        if buy:
            acts.append("BUY"); acts.append("PAPERS"); saved = 0
        elif not indebt and (L["property_home"] == "good" or "property_home" in Fo) and (careful or L["money_debt"] == "hard"):
            acts.append("WAIT")
        if not indebt and not buy and L["money_debt"] != "hard":
            acts.append("SAVE"); saved += 1
        elif not indebt and not buy:
            acts.append("SAVE-CAREFUL"); saved += 1
        if y - b.year >= 45 or "Saturn 8th from Moon" in flags or "Sade Sati" in flags or ("health" in Fo and Rl["health"] == "harder") or (L["health"] == "hard" and Rl["health"] == "harder"):
            acts.append("CHECKUP")
        if any(a in Fo and Rl[a] == "harder" for a in ("family_peace", "marital_discord")) or any(L[a] == "hard" and Rl[a] == "harder" for a in ("family_peace", "marital_discord")):
            acts.append("FAMILY")
        if Rl["foreign_travel"] == "easier" and L["money_debt"] != "hard" and not indebt and not (y - b.year > 70 and "Sade Sati" in flags):
            acts.append("TRAVEL")
        if ("legal_dispute" in Fo and Rl["legal_dispute"] == "harder") or (L["legal_dispute"] == "hard" and Rl["legal_dispute"] == "harder"):
            acts.append("PAPERS")
        if (Rl["career_job"] == "easier" or Rl["business_loss"] == "easier") and y - b.year <= 70 and not careful:
            acts.append("GROW")
        kid_notes = []
        for kb in kids:
            kid_notes += child_calendar(kb if isinstance(kb, tuple) else (kb, 7), y)
        if kid_notes:
            acts.append("CHILD")
        acts = list(dict.fromkeys(acts))
        rows.append({"year": y, "age": y - b.year, "md": md[y], "levels": L, "relative": Rl, "focus": Fo, "flags": flags, "actions": acts, "child": kid_notes, "yogini": yg["yogini"], "property_months": pm, "notes": notes})
    return rows


if __name__ == "__main__":
    import json
    b = BirthData(1990, 3, 15, 10, 20, 5.5, 26.91, 75.79)  # fictional sample
    print(json.dumps(year_plan(b, 2027, 2076, {"children_birth_years": [2024], "debt_until": 2031})[:3], indent=1))
