"""Why this remedy, and why not the usual ones (owner request 8 Dec 2026).

Clients hear "wear this gem, give this daan, do this puja" from many astrologers. For every planet that matters to
their questions, the report says what we do, and why the common remedies for that planet are left out for THIS
chart. Reasons come only from the balance decision (balance.py) and the planet remedy sheet (rules/remedies.py),
never invented here.

Principles used (research, Dec 2026):
- A gem amplifies its planet; it does not correct it. Strengthening a planet that presses, or one already at
  "enough", makes the problem louder (KP risk-based view: "when in doubt, no gem"; jagannathhora.com; astromitra).
- Daan (giving a planet's things) is a way of reducing a planet; tradition warns against giving the items of a
  planet that works for you or rules what you want to grow (common caution on donating a benefic's items).
- Softer remedies first: prayer, conduct, small giving where it fits (jyotisha learn page on gem cautions).
- Owner's rules: no gems, no costly pujas, no yantras, never borrow; balance to "enough", never past it.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "rules"))
from remedies import PLANET_REMEDIES  # noqa: E402

PLANETS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
EXCESS_OF = {"Venus": "indulgence and overspending", "Jupiter": "over-confidence and over-giving", "Mars": "haste and anger",
             "Sun": "ego and rigid pride", "Moon": "mood swings", "Mercury": "over-thinking and too many deals",
             "Saturn": "rigidity and fear", "Rahu": "restless risk-taking", "Ketu": "detachment"}

GEM_NAME = {"Venus": "Diamond, opal or white sapphire", "Saturn": "Blue sapphire (neelam)", "Jupiter": "Yellow sapphire (pukhraj)", "Mars": "Red coral (moonga)", "Moon": "Pearl (moti)", "Sun": "Ruby (manik)", "Mercury": "Emerald (panna)", "Rahu": "Hessonite (gomed)", "Ketu": "Cat's eye (lehsunia)"}

# said once for every report (the general "why not")
GENERAL = [
    ("Gems", "in our practice a gem only makes its planet louder and cannot be dosed or stopped like a prayer; in your chart that would add pressure or push a planet past enough, and it costs money you can use better"),
    ("Costly pujas (Manglik, Kaal Sarp, Navgraha shanti), paid jaap, yantras, rudraksha and special rings", "we see no added benefit over your own short prayer kept for weeks, and they cost money; never borrow for a remedy"),
    ("Fasts and big mantra counts", "not needed here; skip fasting if pregnant, diabetic or on medicine"),
    ("Feeding animals, oil to Shani, things in flowing water", "these are forms of giving a planet's things (daan), so the daan reason for that planet applies"),
]


def _en(s):
    return str(s or "").split(" / ")[0].strip()


def _state(d):
    """what the balance layer actually decided, in reason terms (protect does NOT always mean strong)"""
    act, S, fl = d.get("action"), d.get("S") or 1.0, d.get("flags") or []
    if act == "protect":
        if "cross_area_block" in fl:
            return "block_cross"
        if "dusthana_block" in fl:
            return "block_dusthana"
        if d.get("borderline"):
            return "line"
        return "strong" if S >= 1.1 else "leave"
    if d.get("borderline") and act == "strengthen":
        return "line"
    return act or "leave"


# state -> (gem reason, gem short, daan reason, daan short); "calm" daan depends on prayer_ok, set below
REASON = {
    "calm": ("it presses on your questions; a gem would make that pressure louder", "it would make the pressure louder", None, None),
    "channel": ("your own words show too much of it already; a gem would feed %s", "it would feed the excess",
                "its energy is put to a useful outlet instead (see your daily steps)", "it is put to use instead"),
    "line": ("it sits right at the enough line; a gem would push it past enough, into %s", "it would push it past enough",
             "giving a planet's things is a way of reducing it, and this one is already at enough", "it is already at enough"),
    "strengthen": ("a gem cannot be dosed or stopped like a prayer; it would push past enough, into %s", "it could overshoot",
                   "giving a planet's things reduces it, and this one needs support", "it needs support, not reducing"),
    "strong": ("it is already strong for you; it needs no push", "it is already strong",
               "giving a planet's things is a way of reducing it, and this one works for you", "it works for you"),
    "block_cross": ("building it would pull other life areas down", "it would pull other areas down",
                    "it is left as it is: neither built up nor reduced", "it is left as it is"),
    "block_dusthana": ("it rules a 6th, 8th or 12th house, so a gem would build those too", "it would also build a hard house",
                       "it is left as it is: neither built up nor reduced", "it is left as it is"),
    "leave": ("it is steady enough as it is; a gem could tip it, and steady conduct keeps it", "it is steady enough; more could tip it",
              "it is left as it is: neither built up nor reduced", "it is left as it is"),
}


def explain(dec: dict, plan_planets=None, focus=None, faults=None) -> dict:
    """dec = balance decisions {planet: {...}}; plan_planets = planets whose prayer/giving is in the plan (if known);
    focus = planets that matter to the client's questions. Returns {"general": [...], "planets": [...]}; each
    planet: state, doing (draft; the report replaces it with the plan's real remedy), not = [[item, reason, short]]."""
    plan_planets = set(plan_planets or [])
    order = [p for p in (focus or []) if p in dec] + [p for p in PLANETS if p in dec and p not in (focus or [])]
    out = []
    for p in order:
        d, sheet = dec[p], PLANET_REMEDIES.get(p, {})
        st, S = _state(d), d.get("S")
        if st == "strong" and any(t in ("debilitated", "combust") for t, _ in ((faults or {}).get(p) or [])):
            st = "leave"                                   # strong by number but in its weakest sign or burnt: never called "strong"
        gem, daan, lk = GEM_NAME.get(p) or _en(sheet.get("gem")), _en(sheet.get("daan")), _en(sheet.get("lalkitab"))
        g = REASON.get(st, REASON["leave"])
        nots = [[gem, (g[0] % EXCESS_OF.get(p, "excess")) if "%s" in g[0] else g[0], g[1]]]
        if not d.get("daan_ok"):
            if d.get("own_lord"):
                dr = ("it also rules what you asked about; giving its things away would weaken what it gives you", "it also rules what you asked about")
            elif st == "calm":
                dr = ("prayer is enough at this level of pressure", "prayer is enough") if d.get("prayer_ok") else \
                     ("the pressure is light; conduct comes first", "conduct comes first")
            else:
                dr = (g[2], g[3])
            nots.append(["daan of " + daan, dr[0], dr[1]])
            if lk and re.search(r"\b(feed|donat|offer|flow|give|giving|daan)", lk, re.I):   # only real giving, never keep/wear/apply items
                nots.append(["Lal Kitab giving (" + lk + ")", "it counts as giving its things: " + dr[0], dr[1]])
        if p not in plan_planets and d.get("borderline"):
            nots.append(["prayer to build it", "a few minutes' error in the birth time could flip it; confirm the time first", "confirm the birth time first"])
        if p not in plan_planets and st == "strong":
            nots.append(["calming rituals (oil, daan, shanti)", "calming a helper weakens the support it gives you", "it is your helper"])
        doing = ("its prayer" if p in plan_planets else
                 {"strong": "nothing to add (it is strong for you)", "line": "conduct only (at the enough line)", "channel": "put to use (see your daily steps)"}.get(st, "conduct only (left as it is)" if st.startswith("block") or st == "leave" else "conduct only for now"))
        out.append({"planet": p, "state": st, "doing": doing, "not": nots, "S": S, "action": d.get("action"), "daan_items": daan, "gem": gem,
                    "sheet": {k: sheet.get(k) for k in ("mantra", "japa", "day", "daan", "fast", "behaviour", "lalkitab")}})
    return {"general": [list(x) for x in GENERAL], "planets": out}


if __name__ == "__main__":
    import json
    demo = {"Mars": {"action": "calm", "S": 1.08, "daan_ok": False, "own_lord": True, "prayer_ok": True},
            "Venus": {"action": "strengthen", "S": 0.97, "borderline": True, "prayer_ok": False},
            "Saturn": {"action": "protect", "S": 1.58}}
    print(json.dumps(explain(demo, {"Mars"}, ["Mars", "Venus"]), indent=1, ensure_ascii=False))
