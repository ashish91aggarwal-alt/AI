"""Batch C of the remedy handover (Dec 2026): fallback and strategy change with real dates (owner rule P3).
C1 no adding on improvement; C2 one swap at a time (next cause or a direction change); C3 dated triggers merged with
the review count; C4 money measured in money; C5 chart score vs the client's own report.
T1 is a fictional test client (claude/client-T1-remedy-case.md); dates checked against the case file (Swiss Ephemeris, Lahiri).
Run: python3 tests/test_batch_c.py"""
import os
import random
import re
import sys
from datetime import datetime

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "engine"))
sys.path.insert(0, os.path.join(HERE, "..", "rules"))
import problem_reading as PR                                        # noqa: E402
from chart import BirthData                                         # noqa: E402

T1 = BirthData(1988, 3, 14, 10, 20, 5.5, 26.91, 75.79)
TODAY = datetime(2026, 12, 7, 12)
_t1, _rand = None, None


def t1():
    global _t1
    if _t1 is None:
        _t1 = PR.reading(T1, PR.resolve("money not saving, income stuck", "married", "no"), TODAY, "female",
                         "money not saving, income stuck I spend on shopping and comfort, salary finishes by month end",
                         {"relation": "married", "debt": "no"})
    return _t1


def rand_runs(n=20):
    global _rand
    if _rand is None:
        rng, _rand = random.Random(33), []
        P = ["money", "job, promotion", "shaadi", "married life", "business loss", "children", "property", "savings", "debt", "health, stress"]
        for _ in range(n):
            b = BirthData(rng.randint(1955, 2005), rng.randint(1, 12), rng.randint(1, 28), rng.randint(0, 23), rng.randint(0, 59),
                          5.5, round(rng.uniform(9, 31), 2), round(rng.uniform(69, 91), 2))
            pr = rng.choice(P)
            _rand.append((pr, PR.reading(b, PR.resolve(pr, "married", "yes"), TODAY, "female", pr, {"relation": "married", "debt": "yes"})))
    return _rand


def fb(o):
    return o["start_with"]["fallback"]


def stage(o, rx):
    return next(s for s in fb(o)["stages"] if re.search(rx, s["when"]))


def test_c1_no_adding_on_improvement():
    for _, o in rand_runs() + [("t1", t1())]:
        s = stage(o, r"working")
        txt = " ".join(s["do"]).lower()
        assert "do not add" in txt and "lighter" in txt and "add one step" not in txt, s


def test_c2_one_swap_at_a_time():
    for _, o in rand_runs() + [("t1", t1())]:
        s = stage(o, r"nothing improved")
        swaps = [x for x in s["do"] if re.search(r"\bswap\b", x.lower())]
        assert len(swaps) <= 1, swaps
        d60 = stage(o, r"Second review")
        assert not any(x.startswith("Next steps to add") for x in d60["do"]), d60
    s = stage(t1(), r"nothing improved")
    assert any("Test the next cause" in x for x in s["do"])


def test_c3_dated_triggers_t1():
    f = fb(t1())
    dates = {e["date"]: e for e in f["dated"]}
    assert "Saturn sub-period" in dates["2027-01-28"]["what"] or "Jupiter–Saturn" in dates["2027-01-28"]["what"], dates
    assert "12th house" in dates["2027-06-03"]["what"] and dates["2027-06-03"]["resets"]
    assert "briefly steps" in dates["2027-10-20"]["what"] and not dates["2027-10-20"]["resets"]      # retrograde step back: a note
    assert not dates["2028-02-23"]["resets"]
    assert "Rahu over your Moon sign ends" in dates["2028-06-24"]["what"]
    assert f["reviews"][0] == "2027-01-06"                       # day 30 from 7 Dec 2026
    assert f["reviews"][1] == "2027-02-27"                       # restarted by the 28 Jan sub-period change
    assert "2027-05-28" not in f["reviews"]                      # within 10 days before the 3 Jun fixed date
    assert "Rahu over your Moon sign" in f["now_phase"]
    jup = dates["2027-01-28"]
    assert any("light Jupiter step" in x for x in jup["do"]) and any("never in addition" in x or "no new remedy" in x for x in jup["do"])
    txt = " ".join(x for e in f["dated"] for x in e["do"]).lower()
    assert not re.search(r"\bcan rise\b|\bwill\b|\beases\b", txt), txt                         # advice for a re-check, never a forecast


def test_c3_running_phase_end_is_dated():
    """review round 1: a phase already running today (Sade Sati 3 for an Aquarius Moon) gets its end date"""
    import domain_model as DM
    rng = random.Random(4)
    while True:
        b = BirthData(rng.randint(1960, 2000), rng.randint(1, 12), rng.randint(1, 28), rng.randint(0, 23), 0, 5.5, 28.6, 77.2)
        if DM._context(b, "2026-12-07")["P"]["Moon"]["sign"] == "Aquarius":
            break
    f = fb(PR.reading(b, ["career_job"], TODAY, "female", "job stuck", {"relation": "married"}))
    e = next(e for e in f["dated"] if e["date"] == "2027-06-03")
    assert "Sade Sati, phase 3" in e["what"] and "ends" in e["what"] and e["resets"]
    assert "Sade Sati, phase 3" in next(x for x in f["dated"] if x["date"] == "2027-10-20")["what"]


def test_c3_every_plan_is_dated():
    for _, o in rand_runs():
        f = fb(o)
        assert len(f["reviews"]) >= 2 and all(re.match(r"\d{4}-\d\d-\d\d$", d) for d in f["reviews"])
        for e in f["dated"]:
            assert e["date"] > "2026-12-07" and e["do"], e
            assert not re.search(r"\bwill (happen|come|end)\b|guarantee", " ".join(e["do"]).lower())


def test_c4_money_measured_in_money():
    f = fb(t1())
    assert "share of your income you saved" in f["measure"]["main"]
    assert any(t.startswith("Worse:") and "new borrowing" in t for t in f["triggers"])
    assert any("Too much Venus" in t for t in f["triggers"])
    for pr, o in rand_runs():
        keys = [a["key"] for a in o["areas"]]
        if not set(keys) & {"savings_retention", "expenses_losses", "money_income", "debt_loans"}:
            assert fb(o)["measure"]["main"] == "a 0-10 rating for each worry"


def test_c5_score_vs_client_report():
    for pr, o in rand_runs() + [("money not saving, income stuck", t1())]:
        for a in o["areas"]:
            assert bool(a.get("mismatch")) == (a["tone"] == "good" and bool(PR.HARD_WORDS.search(pr))), (pr, a["key"])
    assert t1()["areas"][0]["mismatch"]
    o = PR.reading(T1, ["marriage_timing"], TODAY, "female", "when will I marry", {"relation": "single"})
    assert not any(a.get("mismatch") for a in o["areas"])                # a neutral question is not called hard


def test_c_client_copy():
    import subprocess
    import tempfile
    kr = os.path.join(HERE, "..", "..", "kundli-report")
    out = os.path.join(tempfile.mkdtemp(), "t1.txt")
    subprocess.run(["node", os.path.join(kr, "dist", "make_report.js"), "--name", "T1 Test", "--date", "1988-03-14", "--time", "10:20",
                    "--lat", "26.91", "--lon", "75.79", "--tz", "5.5", "--gender", "female", "--relation", "married", "--work", "job",
                    "--debt", "no", "--today", "2026-12-07", "--problems", "money not saving, income stuck", "--notes",
                    "I spend on shopping and comfort, salary finishes by month end", "--copy", "client", "--format", "text", "--out", out],
                   check=True, capture_output=True)
    p1 = open(out, encoding="utf-8").read().split("# Part 2")[0]
    assert "Dates to re-check your plan" in p1 and "28 January 2027" in p1 and "24 June 2028" in p1
    assert "Stop and get free help first" in p1 and "new borrowing" in p1
    dates_part = p1.split("Dates to re-check your plan")[1].split("\n#")[0]
    assert not re.search(r"dhaiya|sub-period|12th house|briefly steps", dates_part), "jargon in the client dates"
    assert "Chart: supportive · You: hard" in p1


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f()
            print("ok", n)
