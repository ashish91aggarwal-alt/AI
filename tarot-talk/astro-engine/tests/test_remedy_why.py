"""Tests for engine/remedy_why.py (owner 8 Dec 2026: say why each remedy, and why not the usual ones).
Run: python3 tests/test_remedy_why.py"""
import os
import random
import sys
from datetime import date, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "engine"))
import remedy_why as RW            # noqa: E402
import problem_reading as PR       # noqa: E402

fails = []


def ok(c, m):
    if not c:
        fails.append(m)


# 1. unit rules
dec = {"Mars": {"action": "calm", "S": 1.08, "daan_ok": False, "own_lord": True, "prayer_ok": True},
       "Rahu": {"action": "calm", "S": 1.15, "daan_ok": False, "own_lord": False, "prayer_ok": True},
       "Venus": {"action": "strengthen", "S": 0.97, "borderline": True, "prayer_ok": False, "daan_ok": False},
       "Saturn": {"action": "protect", "S": 1.58, "daan_ok": False, "prayer_ok": False}}
x = {p["planet"]: p for p in RW.explain(dec, {"Mars", "Rahu"}, ["Mars"])["planets"]}
ok(x["Mars"]["not"][0][0].startswith("Red coral") and "louder" in x["Mars"]["not"][0][1], "Mars gem must be left out as adding pressure")
ok(any(n[0].startswith("daan of") and "rules what you asked" in n[1] for n in x["Mars"]["not"]), "Mars daan must be withheld: it rules what was asked")
ok(any("opal" in n[0] and "past enough" in n[1] for n in x["Venus"]["not"]), "Venus at the line: opal/diamond push it past enough")
ok(any(n[0].startswith("prayer to build") for n in x["Venus"]["not"]), "Venus at the line: no prayer to build it until the birth time is confirmed")
ok(any("oil" in n[0] for n in x["Saturn"]["not"]) and any("mustard oil" in n[0] for n in x["Saturn"]["not"]), "Saturn helper: no oil/daan/calming")
ok(list(x)[0] == "Mars", "focus planets come first")
lk = [n[0] for p in RW.explain({"Moon": {"action": "calm", "S": 0.9, "daan_ok": False, "prayer_ok": True}, "Jupiter": {"action": "calm", "S": 1.2, "daan_ok": False, "prayer_ok": True}})["planets"] for n in p["not"]]
ok(not any(x.startswith("Lal Kitab giving") for x in lk), "keep/wear/apply Lal Kitab items (silver glass, tilak) are not called giving")
gen = " ".join(g[0] + g[1] for g in RW.explain(dec)["general"]).lower()
ok("gem" in gen and "puja" in gen and "borrow" in gen, "the general reasons cover gems, pujas and never borrowing")

# 2. every chart, every planet: a gem is always in the left-out list, never recommended; daan never both withheld and given
random.seed(7)
for i in range(20):
    y, m, d = random.randint(1960, 2005), random.randint(1, 12), random.randint(1, 28)
    b = PR.BirthData(y, m, d, random.randint(0, 23), random.randint(0, 59), 5.5, 28.6, 77.2)
    out = PR.reading(b, PR.resolve("money not saving, debt, career", "married", "yes"), datetime(2026, 12, 8, 12), "male")
    wn = out.get("why_not") or {}
    ok("error" not in wn, f"chart {i}: why_not error {wn.get('error')}")
    for p in wn.get("planets", []):
        b = out["balance"][p["planet"]]
        ok(any(n[0].split()[0] in RW.GEM_NAME.get(p["planet"], "") for n in p["not"]), f"chart {i} {p['planet']}: its gem is always in the left-out list")
        ok(b.get("daan_ok") or any(n[0].startswith("daan of") for n in p["not"]), f"chart {i} {p['planet']}: daan withheld but no reason given")
        ok(not b.get("daan_ok") or not any(n[0].startswith("daan of") for n in p["not"]), f"chart {i} {p['planet']}: daan allowed but listed as left out")
print("REMEDY WHY TESTS:", "PASS" if not fails else "FAIL\n" + "\n".join(fails))
sys.exit(1 if fails else 0)
