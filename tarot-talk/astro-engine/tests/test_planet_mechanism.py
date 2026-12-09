"""Tests for engine/planet_mechanism.py on random charts (no real person's data).

Checks: drishti offsets follow BPHS 26 (7th for all; Mars 4/8, Jupiter 5/9, Saturn 3/10; nodes 5/9 marked common
practice); received aspects are the mirror of cast aspects; conjunctions are symmetric; every period row is inside its
parent and the rows at each level are back to back; health, mind and children are scored but never shown by the
report (checked in the JS gate); the mahadasha a planet runs is never more than 30 years ahead.
"""
import os
import random
import sys
from datetime import datetime, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "engine"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "rules"))

from chart import BirthData  # noqa: E402
from planet_mechanism import mechanism, period_plan, PL, SPECIAL  # noqa: E402
from timeline import Person  # noqa: E402


def charts(n=25, seed=7):
    rnd = random.Random(seed)
    for _ in range(n):
        yield BirthData(rnd.randint(1950, 2010), rnd.randint(1, 12), rnd.randint(1, 28), rnd.randint(0, 23),
                        rnd.randint(0, 59), 5.5, rnd.uniform(8, 34), rnd.uniform(68, 96))


def test_mechanism_and_periods():
    today = datetime(2026, 12, 9, 12)
    for b in charts():
        per = Person(b, today.date().isoformat())
        m = mechanism(b, today, per)["planets"]
        assert set(m) == set(PL)
        for p in PL:
            offs = sorted(c["aspect"] for c in m[p]["casts"])
            assert offs == sorted([7] + SPECIAL.get(p, [])), (p, offs)
            for c in m[p]["casts"]:
                assert c["house"] == (m[p]["house"] + c["aspect"] - 2) % 12 + 1
                assert c["basis"] == ("common practice" if p in ("Rahu", "Ketu") else "BPHS 26")
                for q in c["planets"]:
                    assert any(x["from"] == p for x in m[q]["received"]), (p, q)
            for q in m[p]["joined"]:
                assert p in m[q]["joined"]
            md = m[p]["dashas"]["mahadasha"]
            if md:
                assert md["start"] < (today + timedelta(days=30 * 365.25)).date().isoformat()
        pp = period_plan(b, today, per)
        rows = pp["rows"]
        assert rows[0]["level"] == "mahadasha" and rows[0]["running"]
        ads = [r for r in rows if r["level"] == "antardasha"]
        assert ads[0]["running"] and ads[-1]["end"] == rows[0]["end"], "the table must reach the end of the mahadasha"
        for a, z in zip(ads, ads[1:]):
            assert a["end"] == z["start"]
        for r in rows:
            assert r["start"] < r["end"]
            assert set(r["areas"]) >= {"money_debt", "career_job", "business_loss"}
            if r["level"] == "pratyantar":
                parent = next(a for a in ads if a["lord"] == r["chain"][1] and a["start"] <= r["start"] and r["end"] <= a["end"])
                assert parent
        prs = [r for r in rows if r["level"] == "pratyantar"]
        for a, z in zip(prs, prs[1:]):
            assert a["end"] == z["start"]
        assert sum(r["running"] for r in prs) == 1


if __name__ == "__main__":
    test_mechanism_and_periods()
    print("planet_mechanism: PASS")
