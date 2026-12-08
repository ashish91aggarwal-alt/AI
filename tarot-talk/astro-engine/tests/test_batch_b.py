"""Batch B of the remedy handover (Dec 2026): balance (owner rule P1: bring a planet to enough, never past it).
B1 excess from the client's words; B2 enough-line buffer; B3 dose by need; B4 no daan for the area's own lord;
B5 cross-area check before strengthening; B6 friend/enemy; B7 at most 2 prayers.
T1 is a fictional test client (claude/client-T1-remedy-case.md). Run: python3 tests/test_batch_b.py"""
import os
import random
import re
import sys
from datetime import datetime

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "engine"))
sys.path.insert(0, os.path.join(HERE, "..", "rules"))
import problem_reading as PR                                        # noqa: E402
import balance as BAL                                               # noqa: E402
from strength import NAT_FRIENDS                                    # noqa: E402
from chart import BirthData                                         # noqa: E402

T1 = BirthData(1988, 3, 14, 10, 20, 5.5, 26.91, 75.79)
TODAY = datetime(2026, 12, 7, 12)
T1_WORDS = "money not saving, income stuck I spend on shopping and comfort, salary finishes by month end"
PRAYER = r"(?<!reading or )prayer|stotra|stotram|chalisa|sahasranama|suktam|aarti|hridayam|mantra|japa|namah|puja"
_t1, _rand = None, None


def t1():
    global _t1
    if _t1 is None:
        _t1 = PR.reading(T1, PR.resolve("money not saving, income stuck", "married", "no"), TODAY, "female", T1_WORDS,
                         {"relation": "married", "debt": "no", "minutes_per_day": 20, "budget": "small", "preference": "both", "faith": "hindu"})
    return _t1


def rand_runs(n=24):
    global _rand
    if _rand is None:
        rng, _rand = random.Random(21), []
        P = ["money", "job, promotion", "shaadi", "married life", "health, stress", "business loss", "children", "sleep, overthinking",
             "property", "savings", "debt", "I get angry and fight at work", "shopping too much, no savings"]
        for _ in range(n):
            b = BirthData(rng.randint(1955, 2005), rng.randint(1, 12), rng.randint(1, 28), rng.randint(0, 23), rng.randint(0, 59),
                          5.5, round(rng.uniform(9, 31), 2), round(rng.uniform(69, 91), 2))
            pr = rng.choice(P)
            _rand.append(PR.reading(b, PR.resolve(pr, "married", "yes"), TODAY, rng.choice(["male", "female"]), pr,
                                    {"relation": "married", "debt": "yes"}))
    return _rand


def plan_text(o):
    sw = o["start_with"]
    return sw["once"] + sw["daily"] + sw["weekly"]


def test_b1_excess_from_words():
    assert BAL.excess_in("I spend on shopping and comfort")["Venus"] == ["shopping"]
    assert "Mars" in BAL.excess_in("I get angry and fight")
    assert BAL.excess_in("money not saving, income stuck") == {}
    o = t1()
    v = o["balance"]["Venus"]
    assert v["excess"] and v["action"] == "channel" and not v["prayer_ok"]
    assert not any("(Venus card)" in x and re.search(PRAYER, x.lower()) for x in plan_text(o)), plan_text(o)
    vc = next(c for c in o["faults"] if c["planet"] == "Venus")
    assert vc["worship"] is None and vc["no_worship"] and not vc.get("daan")
    assert any("no-shopping day" in x for x in plan_text(o))


def test_b1_excess_only_in_own_words():
    """review round 1: other people's behaviour, negations and look-alike words are not the client's excess"""
    for t in ["my husband gets angry and fights with me", "comfort for my mother", "I want to fight for my rights",
              "I stopped shopping", "misery at home", "my rash on skin", "I take pride in my work", "I avoid sweets",
              "fear of speculation", "the preacher at our temple"]:
        assert BAL.excess_in(t) == {}, (t, BAL.excess_in(t))
    assert BAL.excess_in("I get angry quickly") == {"Mars": ["get angry"]}
    assert BAL.excess_in("mujhe gussa aata hai")["Mars"]


def test_b1_calm_planet_keeps_calming_prayer():
    """an angry client's Mars, when Mars is being calmed, keeps its calming prayer (review round 1)"""
    for r in rand_runs():
        for p, d in r["balance"].items():
            if d["excess"] and d["action"] == "calm" and d["dose"] != "conduct":
                assert d["prayer_ok"], (p, d)


def test_b2_enough_line():
    o = t1()
    assert o["balance"]["Venus"]["borderline"] and "birth_time_check" in o["balance"]["Venus"]["flags"]
    for r in rand_runs():
        for p, d in r["balance"].items():
            if d["borderline"]:
                assert d["dose"] == "conduct" and not d["prayer_ok"], (p, d)


def test_b3_dose_by_need():
    for r in rand_runs():
        for p, d in r["balance"].items():
            if d["action"] == "calm" and d["pressure"] < BAL.DOSE_CALM[0]:
                assert d["dose"] == "conduct" and not d["prayer_ok"], (p, d)
            if d["action"] in ("protect", "channel"):
                assert d["dose"] == "conduct", (p, d)
        planned = {x.split("(")[-1].split(" card")[0] for x in plan_text(r) if re.search(PRAYER, x.lower()) and "card)" in x}
        for p in planned:                     # planets outside a scored area (care-only questions) have no balance entry
            assert r["balance"].get(p, {"prayer_ok": True})["prayer_ok"], (p, r["balance"][p])
    mc = next(c for c in t1()["faults"] if c["planet"] == "Mercury")        # small pull: conduct only (case section 5)
    assert mc["worship"] is None and not mc.get("daan")


def test_b4_no_daan_for_own_lord():
    jc = next(c for c in t1()["faults"] if c["planet"] == "Jupiter")
    assert not jc.get("daan") and not re.search(r"chana|turmeric", " ".join(plan_text(t1())).lower())
    for r in rand_runs():
        for c in r["faults"]:
            d = c.get("balance") or {}
            if d.get("own_lord"):
                assert not c.get("daan"), (c["planet"], c.get("daan"))


def test_b3_fallback_never_revives_a_ruled_out_prayer():
    for r in rand_runs() + [t1()]:
        for x in plan_text(r):
            m = re.search(r"\((\w+) card\)", x)
            if m and re.search(PRAYER, x.lower()) and m.group(1) in r["balance"]:
                assert r["balance"][m.group(1)]["prayer_ok"], x


def test_b5_cross_area():
    for r in rand_runs():
        for p, d in r["balance"].items():
            if d["action"] == "strengthen":
                assert d["net"] >= 0, (p, d)


def test_b6_friend_enemy():
    for r in rand_runs():
        b = r["balance"]
        built = [p for p, d in b.items() if d["action"] == "strengthen" and d["prayer_ok"]]
        calmed = [p for p, d in b.items() if d["action"] == "calm" and d["prayer_ok"]]
        for p in built:
            fr, en = NAT_FRIENDS.get(p, (set(), set()))
            assert not ((fr | en) & set(calmed)), (p, calmed)


def test_b7_two_prayers_at_most():
    for r in rand_runs() + [t1()]:
        n = [x for x in plan_text(r) if re.search(PRAYER.replace("(?<!reading or )", ""), x.lower())]   # strict: 'reading or prayer' counts
        assert len(n) <= 2, n


def test_b7_client_copy():
    import subprocess
    import tempfile
    kr = os.path.join(HERE, "..", "..", "kundli-report")
    out = os.path.join(tempfile.mkdtemp(), "t1.txt")
    subprocess.run(["node", os.path.join(kr, "dist", "make_report.js"), "--name", "T1 Test", "--date", "1988-03-14", "--time", "10:20",
                    "--lat", "26.91", "--lon", "75.79", "--tz", "5.5", "--gender", "female", "--relation", "married", "--work", "job",
                    "--debt", "no", "--today", "2026-12-07", "--problems", "money not saving, income stuck", "--notes",
                    "I spend on shopping and comfort, salary finishes by month end", "--copy", "client", "--format", "text", "--out", out],
                   check=True, capture_output=True)
    part1 = open(out, encoding="utf-8").read().split("# Part 2")[0]
    assert not re.search(r"Kanakadhara|Sri Suktam|Lakshmi aarti", part1), "Venus/Lakshmi prayer still in the client copy"
    assert "Do first" in part1 and "no-shopping day" in part1
    sec = part1.split("# What your chart shows")[1].split("\n# ")[0]
    assert len(re.findall(r"\[ \] .*(prayer|stotra|chalisa|sahasranama)", sec, re.I)) <= 2
    assert "Write down every comfort" in sec and "free, creative hobby" in sec
    # review round 1: care-only questions (sleep, health) used to add a third prayer
    for probs in ("sleep, overthinking, money, job", "health, stress, business loss, married life"):
        subprocess.run(["node", os.path.join(kr, "dist", "make_report.js"), "--name", "X Y", "--date", "1990-05-05", "--time", "08:00",
                        "--lat", "28.6", "--lon", "77.2", "--tz", "5.5", "--gender", "female", "--relation", "married", "--work", "job",
                        "--debt", "no", "--today", "2026-12-07", "--problems", probs, "--copy", "client", "--format", "text", "--out", out],
                       check=True, capture_output=True)
        p1 = open(out, encoding="utf-8").read().split("# Part 2")[0]
        sec = p1.split("# What your chart shows")[1].split("\n# ")[0]
        n = re.findall(r"\[ \] .*(prayer|stotra|chalisa|sahasranama|suktam|namah|aditya|shivling)", sec, re.I)
        assert len(n) <= 2, (probs, n)


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f()
            print("ok", n)
