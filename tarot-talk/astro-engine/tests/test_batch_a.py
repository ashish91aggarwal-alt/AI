"""Batch A of the remedy handover (Dec 2026): wrong output found in the T1 test case.
A1 main pressure and running period lords get a remedy; A2 area picking; A3 frequency; A4 no planet-based medical lines.
T1 is a fictional test client (claude/client-T1-remedy-case.md), not a real person.
Run: python3 tests/test_batch_a.py"""
import json
import os
import random
import re
import sys
from datetime import datetime

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "engine"))
sys.path.insert(0, os.path.join(HERE, "..", "rules"))
import problem_reading as PR                                        # noqa: E402
import arbiter as AR                                                # noqa: E402
from chart import BirthData                                         # noqa: E402

T1 = BirthData(1988, 3, 14, 10, 20, 5.5, 26.91, 75.79)
T1_TODAY = datetime(2026, 12, 7, 12)
T1_PROFILE = {"minutes_per_day": 20, "budget": "small", "preference": "both", "faith": "hindu", "relation": "married", "debt": "no"}
T1_NOTES = "I spend on shopping and comfort, salary finishes by month end"
MEDICAL = r"check-?ups?|health check|screening|\b(kidneys?|liver|hormones?|blood|dental|teeth|doctor)\b"

_t1 = None


def t1():
    global _t1
    if _t1 is None:
        keys = PR.resolve("money not saving, income stuck", "married", "no")
        _t1 = PR.reading(T1, keys, T1_TODAY, "female", "money not saving, income stuck " + T1_NOTES, T1_PROFILE)
    return _t1


# A1 ---------------------------------------------------------------------------------------------
def test_a1_t1_gets_jupiter():
    out = t1()
    jup = [c for c in out["faults"] if c["planet"] == "Jupiter"]
    assert jup, "Jupiter (main pressure, running major and sub-period lord) has no card"
    c = jup[0]
    assert c["action"] == "calm" and c["worship"], c
    assert c.get("worship_in_plan"), "Jupiter's prayer is not in the plan"
    assert not c.get("daan"), "a no-fault pressure card never gives daan"
    assert any("(Jupiter card)" in x for x in out["start_with"]["weekly"] + out["start_with"]["daily"])


def test_a1_every_chart_covers_pressure_and_period_lords():
    rng = random.Random(11)
    keysets = [["savings_retention", "money_income"], ["career_job"], ["marital_harmony", "family_harmony"], ["mental_health"], ["debt_loans"]]
    for i in range(12):
        b = BirthData(rng.randint(1960, 2004), rng.randint(1, 12), rng.randint(1, 28), rng.randint(0, 23), rng.randint(0, 59),
                      5.5, round(rng.uniform(10, 30), 2), round(rng.uniform(70, 90), 2))
        keys = keysets[i % len(keysets)]
        out = PR.reading(b, keys, T1_TODAY, rng.choice(["male", "female"]), "", {"relation": "married", "debt": "yes"})
        carded = {c["planet"] for c in out["faults"]}
        ctx = PR._context(b, T1_TODAY.date().isoformat())
        for k in keys:
            r = PR.domain_reading(b, k, T1_TODAY, None, ctx)
            if r.get("score_mode") != "scored" or len(out["faults"]) >= 6:
                continue
            need = {r["drivers"][0]["planet"]} if r["drivers"] else set()
            need |= {p for p in r["running_dasha"][:2] if p in r["planets"] and r["planets"][p]["c"] < -0.15}
            assert need <= carded, (i, k, need - carded)
        for c in out["faults"]:
            if c.get("kind") == "pressure":
                assert c["remedies"] and not c.get("daan"), c["planet"]
                assert c["action"] in ("calm", "channel", "protect", "strengthen")


# A2 ---------------------------------------------------------------------------------------------
def test_a2_area_picking():
    assert PR.resolve("money not saving, income stuck", None, "no") == ["savings_retention", "money_income"]
    assert "savings_retention" in PR.resolve("paisa nahi bachta")
    assert PR.resolve("salary finishes by month end") == ["savings_retention", "expenses_losses"]
    assert PR.resolve("income stuck") == ["money_income"]
    assert "debt_loans" not in PR.resolve("debt, money", None, "no")
    assert PR.resolve("debt, money", None, "yes")[0] == "debt_loans"
    assert PR.resolve("business loss") == ["business"]                 # unchanged: not grief, not savings
    assert PR.resolve("mental health") == ["mental_health"]
    # review round 1: money phrases must not take over non-money questions
    assert PR.resolve("save my marriage", "married") == ["marital_harmony"]
    assert PR.resolve("shaadi shopping", "married") == ["marital_harmony"]
    assert PR.resolve("income tax notice") == ["tax_compliance"]
    assert PR.resolve("business income stuck") == ["business"]
    assert PR.resolve("loan for house", None, "no") == ["property_home"]
    assert PR.resolve("debt problem")[0] == "debt_loans"
    out = t1()
    keys = [a["key"] for a in out["areas"]]
    assert "savings_retention" in keys and "debt_loans" not in keys, keys


# A3 ---------------------------------------------------------------------------------------------
def test_a3_one_time_tasks_never_daily():
    for t in ["Keep a will, nominations and important papers up to date", "Health check of kidneys as your doctor advises",
              "Age-appropriate check-ups", "Take responsibility for parents' papers and health checks", "Book a free session at the bank"]:
        assert AR._freq({"text": t, "how": ""}) == "once", t
        assert AR._freq({"text": t, "how": "", "role": "area"}) == "once", t
    assert AR._freq({"text": "Write down every comfort or luxury expense", "how": ""}) == "daily"
    assert AR._freq({"text": "Start long-term plans with patience", "how": ""}) != "once"   # 'term plan' is not insurance
    assert AR._freq({"text": "A tidy, fragrant bedroom", "how": ""}) == "weekly"           # default is weekly now
    # review round 1: frequencies that went wrong under a plain 'default weekly'
    for t, want in {"List every debt with its rate; pay the highest rate first": "once", "Plan in 90-day steps": "once",
                    "Write down why you want each big goal; drop the rest": "once", "Separate personal and business money": "once",
                    "Fix leaks and broken things": "once", "10 minutes of reading or prayer on waking": "daily",
                    "Count to ten before replying in any dispute": "daily", "Stretching and walking": "daily",
                    "Re-check figures and contracts before sending": "daily", "Join a sports club or a volunteer team": "weekly"}.items():
        assert AR._freq({"text": t, "how": "", "role": "pressure"}) == want, (t, want)
    daily = " ".join(t1()["start_with"]["daily"]).lower()
    assert not re.search(r"\bwill\b|health check|check-?up", daily), daily


# A4 ---------------------------------------------------------------------------------------------
def test_a4_no_planet_medical_lines():
    per = json.load(open(os.path.join(HERE, "..", "rules", "planet_persona.json"), encoding="utf-8"))
    for p, v in per.items():
        if p.startswith("_"):
            continue
        for f, m in v["faults"].items():
            for ax, txt in m["remedies"].items():
                assert not re.search(MEDICAL, txt.lower()), (p, f, txt)
    import remedy_catalog as RC
    for e in RC.R:
        if e.get("planet"):                                   # every planet-tagged line, any dimension
            assert not re.search(r"check-?ups?|health checks?|screening|dental|donate blood", e["text"].lower()), e["text"]
    out = t1()
    for c in out["faults"]:
        for x in c["remedies"]:
            assert not re.search(MEDICAL, x["text"].lower()), (c["planet"], x["text"])


def test_a1_client_copy_shows_jupiter():
    """the client copy (not only Sakshi's) carries the Jupiter prayer, with no daan"""
    import subprocess, tempfile
    kr = os.path.join(HERE, "..", "..", "kundli-report")
    out = os.path.join(tempfile.mkdtemp(), "t1.txt")
    subprocess.run(["node", os.path.join(kr, "dist", "make_report.js"), "--name", "T1 Test", "--date", "1988-03-14", "--time", "10:20",
                    "--lat", "26.91", "--lon", "75.79", "--tz", "5.5", "--gender", "female", "--relation", "married", "--work", "job",
                    "--debt", "no", "--today", "2026-12-07", "--problems", "money not saving, income stuck", "--notes", T1_NOTES,
                    "--copy", "client", "--format", "text", "--out", out], check=True, capture_output=True)
    t = open(out, encoding="utf-8").read()
    part1 = t.split("# Part 2")[0]
    assert re.search(r"guru or Vishnu prayer on Thursdays", part1), "no Jupiter remedy in the client copy"
    assert not re.search(r"Daan: .*(chana|turmeric|yellow)", part1)
    assert "Debt and loans" not in part1


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f()
            print("ok", n)
