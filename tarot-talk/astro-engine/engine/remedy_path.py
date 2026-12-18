"""Remedy paths: from a goal or a foreseen problem, through the chart, to a remedy that works through the planet's
own channel (owner, 18 Dec 2026: "go beyond keyword remedies; build remedies with proper path and explanations").

A keyword remedy says "Mars is weak: red lentils on Tuesday". A path says:
  goal / problem   -> which house carries it, and which planet carries that house (lord, occupant, running period)
  chart fact       -> what is wrong or right with that planet here (faults from fault_funnel.detect)
  mechanism        -> a planet gives its results through people, places and acts it stands for; the strongest
                      channel is where the planet's own people meet the people of the house it rules
                      (Mars + 3rd house = a younger brother; Moon + 4th = the mother; Saturn + 6th = helpers)
  mode             -> build (the planet works for you but is weak) or settle (it presses on this chart)
  steps            -> the channel step first, then the planet's conduct for its exact fault (planet_persona), the day
  when             -> start before the window opens; the window's dates come from the Vimshottari sub-periods
  expect / check   -> what should shift, and a day-30 yes/no check
  fallback         -> the next channel (the house's other carrier) if the first does not move anything

House rules kept: health is care-only (doctor first, no prediction, no timing); no marriage, children or family timing;
no gems, costly pujas or yantras; no daan of a weak helpful planet's own items; never borrow for a remedy; no source
names in client text. Traditional guidance, not a guarantee.
"""
from __future__ import annotations

import json
import os
import sys
from datetime import date, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "rules"))
from chart import BirthData, vedic_chart, SIGNS          # noqa: E402
from analysis import analyse                             # noqa: E402
import fault_funnel as FF                                # noqa: E402

PERSONA = json.load(open(os.path.join(HERE, "..", "rules", "planet_persona.json")))
LORD = ["Mars", "Venus", "Mercury", "Moon", "Sun", "Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Saturn", "Jupiter"]
DAY = {"Sun": "Sunday", "Moon": "Monday", "Mars": "Tuesday", "Mercury": "Wednesday", "Jupiter": "Thursday",
       "Venus": "Friday", "Saturn": "Saturday", "Rahu": "Saturday", "Ketu": "Tuesday"}
ORD = lambda n: {1: "1st", 2: "2nd", 3: "3rd"}.get(n, f"{n}th")

# who and what each house stands for (BPHS 11-23, Phaladeepika 1)
HOUSE = {1: ("you, your body and your name", "your own routine"),
         2: ("the family you live with and your savings", "what you say and what you keep"),
         3: ("younger siblings, cousins and neighbours", "your own effort, messages and short trips"),
         4: ("your mother and your home", "home, land and vehicles"),
         5: ("children and students", "learning and mantra"),
         6: ("helpers, staff and the maternal uncle", "daily work, dues and service"),
         7: ("your spouse, partners and clients", "agreements"),
         8: ("in-laws and other people's money", "sudden changes and hidden matters"),
         9: ("your father, teachers and elders", "faith, luck and long trips"),
         10: ("your boss and seniors at work", "work and standing"),
         11: ("elder siblings, friends and your network", "gains and income"),
         12: ("people far away, hospitals and ashrams", "spending, sleep and letting go")}
# the planet's own people (BPHS 32 karakas, with common practice)
PEOPLE = {"Sun": "father and people in authority", "Moon": "mother and caring women", "Mars": "brothers, especially younger",
          "Mercury": "younger relatives, the maternal uncle and friends", "Jupiter": "teachers, elders and children",
          "Venus": "spouse and the women of the house", "Saturn": "workers, helpers and the elderly",
          "Rahu": "outsiders and in-laws", "Ketu": "ascetics and the maternal grandfather's side"}
# the strongest channel: where the planet's people meet the people of a house it rules or sits in
DOUBLE = {("Mars", 3): "a younger brother (or a cousin or rakhi brother who stands in for one)",
          ("Mars", 11): "an elder brother or a brother-like friend", ("Moon", 4): "your mother",
          ("Sun", 9): "your father", ("Sun", 10): "your boss or a senior at work", ("Jupiter", 9): "a teacher or elder you respect",
          ("Jupiter", 5): "your children or students", ("Jupiter", 11): "an elder sibling or senior friend",
          ("Venus", 7): "your spouse", ("Venus", 4): "the women at home", ("Mercury", 3): "younger cousins or siblings",
          ("Mercury", 6): "your maternal uncle or a young helper", ("Saturn", 6): "helpers and staff",
          ("Saturn", 10): "workers at your workplace", ("Saturn", 11): "older people in your network",
          ("Moon", 11): "women friends or elder sisters", ("Moon", 2): "the women of your family",
          ("Mercury", 11): "friends and younger contacts", ("Venus", 2): "the women of your family",
          ("Saturn", 4): "old workers or helpers at home", ("Sun", 1): "people who rely on your word",
          ("Jupiter", 2): "elders of the family", ("Mercury", 10): "colleagues"}
BUILD_ACT = "build the bond: keep in regular touch, keep every promise to them, and accept their help when offered"
SETTLE_ACT = "give without keeping score: help them in small, steady ways, never quarrel with them or borrow from them"
AREA_WORDS = {2: "savings", 3: "own effort", 4: "home and property", 6: "work and dues", 9: "luck and elders' help",
              10: "work and standing", 11: "income and gains", 12: "spending", 1: "your own plans", 5: "learning",
              7: "clients and partners", 8: "sudden changes"}


def _ctx(b, on):
    r = analyse(b, on)
    P = r["planets"]
    so = {p: SIGNS.index(d["sign"]) for p, d in P.items()}
    return {"P": P, "sign_of": so, "r": r}


def _channel(p, d, skip=None):
    """Best channel for planet p: a double signification first, else the people of the house it rules/sits in.
    skip: a house already used for this planet (the next channel is then the fallback)."""
    hs = [h for h in [d["house"]] + [h for h in d.get("owns", []) if h != d["house"]] if h != skip] or [d["house"]]
    for h in hs:
        if (p, h) in DOUBLE:
            return {"who": DOUBLE[(p, h)], "house": h, "double": True,
                    "why": f"{p} stands for {PEOPLE[p]}, and it rules or sits in your {ORD(h)} house, which stands for "
                           f"{HOUSE[h][0]}; where the two meet is the planet's strongest channel"}
    h = hs[0]
    return {"who": HOUSE[h][0], "house": h, "double": False,
            "why": f"{p} works through the {ORD(h)} house it {'sits in' if h == d['house'] else 'rules'}, which stands for {HOUSE[h][0]}"}


def _mode(d):
    return "settle" if d.get("F", 0) < 0 or d.get("E", 0) < -0.3 else "build"


GOAL_AXES = {"wealth": ("money", "giving", "work", "people", "speech", "home"),
             "health": ("body", "food", "morning", "time", "mind"),
             "problem": ("money", "people", "work", "speech", "giving", "home", "mind", "morning", "time", "digital", "body", "food", "clothing")}


def path(p, goal, houses, ctx, window=None, care_only=False, used=None, kind="problem", lead=None):
    """One remedy path for planet p carrying a goal tied to houses."""
    d = ctx["P"][p]
    faults = FF.detect(p, ctx) if p in FF.PERSONA else []
    mode = _mode(d)
    ch = _channel(p, d, skip=(ctx.setdefault("_ch_used", {}).get(p)))
    fb = _channel(p, d, skip=ch["house"])
    ctx["_ch_used"].setdefault(p, ch["house"])
    per = PERSONA.get(p, {})
    steps = []
    used = used if used is not None else set()
    act = BUILD_ACT if mode == "build" else SETTLE_ACT
    if not care_only:
        steps.append({"kind": "channel", "text": f"With {ch['who']}: {act}.", "day": DAY[p]})
    part = None
    axes = GOAL_AXES[kind]
    for ft, _ in faults:                     # the planet's own conduct for its exact fault, on the goal's parts of life
        F_ = per.get("faults", {}).get(ft, {})
        for axis, txt in F_.get("remedies", {}).items():
            if axis in axes and txt not in used and len(steps) < 3:
                steps.append({"kind": axis, "text": txt[0].upper() + txt[1:] + "."})
                used.add(txt)
                part = part or F_.get("your_part")
        if len(steps) >= 3:
            break
    if mode == "build" and per.get("worship"):
        steps.append({"kind": "prayer", "text": per["worship"] + " (optional)."})
    owns_txt = " and ".join(ORD(h) for h in d.get("owns", []))
    fact = "; ".join(f for _, f in faults) if faults else (f"{p} rules your {owns_txt} and sits in your {ORD(d['house'])}; for your lagna it is "
                                                           f"{'helpful' if mode == 'build' else 'difficult'}")
    tie = ", ".join(f"{ORD(h)} ({AREA_WORDS.get(h, HOUSE[h][1])})" for h in houses)
    out = {"goal": goal, "planet": p, "mode": mode, "houses": houses,
           "chart": (lead or f"{goal[0].upper() + goal[1:]} is read from your {tie} house{'s' if len(houses) > 1 else ''}, and {p} carries it.") + f" {fact}.",
           "mechanism": ch["why"] + ".", "channel": ch["who"],
           "why_mode": ("so the remedy builds it up" if mode == "build" else
                        f"{p} is difficult for your lagna, so the remedy settles it: you give through its channel instead of feeding it"),
           "your_part": part, "steps": steps, "window": window,
           "expect": _expect(goal, mode), "check": f"Day 30: has anything moved in {goal}? Note yes or no.",
           "fallback": (f"If nothing moves by day 30, work the next channel: with {fb['who']}, the same way."
                        if fb["who"] != ch["who"] else "If nothing moves by day 30, keep the conduct steps and add the planet's day prayer."),
           "care_only": care_only}
    return out


def _expect(goal, mode):
    return (f"Tradition reads this as {goal} getting steadier support over the next months" if mode == "build"
            else f"Tradition reads this as fewer knocks in {goal}: problems arrive smaller and settle faster")


def _fmt(iso):
    y, m, d = iso[:10].split("-")
    return f"{int(d)} {['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][int(m)-1]} {y}"


def _subs(v, on, years=3):
    end = (date.fromisoformat(on) + timedelta(days=365 * years)).isoformat()
    return [(m["lord"], s["lord"], s["start"], s["end"]) for m in v["vimshottari"]["mahadashas"]
            for s in m.get("sub", []) if s["end"] > on and s["start"] < end]


def build(b: BirthData, on: str | None = None, years: int = 3) -> dict:
    on = on or date.today().isoformat()
    ctx = _ctx(b, on)
    v = vedic_chart(b)
    asc = SIGNS.index(v["lagna"]["sign"])
    lord = lambda h: LORD[(asc + h - 1) % 12]
    P = ctx["P"]
    used = set()
    out = {"foresee": [], "wealth": [], "health": [], "note": "Traditional guidance, not a guarantee."}

    # 1. problems foreseen: the running main period first, then sub-periods whose lord presses on this chart
    md_now = next((m for m in v["vimshottari"]["mahadashas"] if m["start"] <= on < m["end"]), None)
    if md_now and (_mode(P[md_now["lord"]]) == "settle"):
        p = md_now["lord"]; d = P[p]
        hs = [h for h in sorted({d["house"]} | set(d.get("owns", []))) if h not in (1, 5, 7, 8)] or [d["house"]]
        lead = (f"You are in the {p} main period until {_fmt(md_now['end'])}. {p} sits in your {ORD(d['house'])} house"
                + (" and rules your " + " and ".join(ORD(h) for h in d.get("owns", []) if h != d["house"]) if d.get("owns") else "") + ".")
        pth = path(p, "the main period", hs, ctx, {"from": md_now["start"], "to": md_now["end"], "start_remedy": on}, used=used, lead=lead)
        pth["watch"] = [AREA_WORDS.get(h, HOUSE[h][1]) for h in hs]
        out["foresee"].append(pth)
    for md, ad, s, e in _subs(v, on, years):
        d = P[ad]
        hs = sorted({d["house"]} | set(d.get("owns", [])))
        hard = [h for h in hs if h in (6, 8, 12)]
        if _mode(d) == "settle" or hard:
            work = [h for h in hs if h not in (1, 5, 7, 8)] or hs      # family/health/marriage areas never timed
            start = (date.fromisoformat(s) - timedelta(days=30)).isoformat()
            goal = f"the {md}–{ad} sub-period"
            lead = (f"From {_fmt(s)} to {_fmt(e)} the {md}–{ad} sub-period runs, and {ad} takes charge. It sits in your "
                    f"{ORD(d['house'])} house" + (" and rules your " + " and ".join(ORD(h) for h in d.get('owns', []) if h != d['house']) if [h for h in d.get('owns', []) if h != d['house']] else "")
                    + ": " + ", ".join(AREA_WORDS.get(h, HOUSE[h][1]) for h in work) + ".")
            pth = path(ad, goal, work, ctx, {"from": s, "to": e, "start_remedy": max(start, on)}, used=used, lead=lead)
            pth["watch"] = [AREA_WORDS.get(h, HOUSE[h][1]) for h in work]
            out["foresee"].append(pth)

    # 2. wealth: 2nd (savings) and 11th (income) lords, then the natural giver of wealth (Jupiter)
    seen = set()
    for h, g in ((2, "savings"), (11, "income and gains")):
        p = lord(h)
        if p in seen:
            continue
        seen.add(p)
        out["wealth"].append(path(p, g, [h], ctx, used=used, kind="wealth"))
    if "Jupiter" not in seen:
        out["wealth"].append(path("Jupiter", "the flow of wealth", [2, 11], ctx, used=used, kind="wealth",
                                  lead="Jupiter is the natural giver of wealth in every chart."))

    # 3. health: care only. The lagna lord is the body's keeper; the 6th lord the daily routine
    ll = lord(1)
    hp = path(ll, "your energy and routine", [1], ctx, care_only=True, used=used, kind="health",
              lead=f"Your energy and routine are read from the lagna; its lord {ll} is their keeper.")
    hp["steps"] = [{"kind": "care", "text": "See a doctor for any concern and keep regular check-ups; nothing here replaces that."}] + \
                  [s for s in hp["steps"] if s["kind"] not in ("money", "giving")]
    hp["expect"] = "Tradition reads a settled lagna lord as steadier energy; this is care, never a forecast"
    out["health"].append(hp)
    return out


if __name__ == "__main__":
    a = sys.argv[1:]
    y, mo, dd = map(int, a[0].split("-")); hh, mm = map(int, a[1].split(":"))
    b = BirthData(y, mo, dd, hh, mm, 5.5, float(a[2]), float(a[3]))
    print(json.dumps(build(b, a[4] if len(a) > 4 else None), ensure_ascii=False, indent=1))
