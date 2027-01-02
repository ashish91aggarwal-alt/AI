"""Checks for engine/money_rules.py on a made-up birth (no client data)."""
import os
import sys
from datetime import date, datetime

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "engine"), os.path.join(HERE, "..", "rules")]
import money_rules as M  # noqa: E402
from chart import BirthData  # noqa: E402

BIRTH = BirthData(2000, 1, 1, 12, 0, 5.5, 28.61, 77.21)
SAV = [26, 28, 30, 25, 42, 36, 21, 27, 30, 24, 22, 26]
TODAY = datetime(2026, 12, 24)


@pytest.fixture(scope="module")
def out():
    return M.build(BIRTH, SAV, TODAY, until=2030)


def test_a_rule_counts_only_when_every_part_holds(out):
    assert out["tests"]
    for t in out["tests"]:
        assert t["met"] == all(ok for _, ok in t["parts"])
        assert isinstance(t["stable"], bool) and t["ref"]


def test_bindu_rows_add_up(out):
    b = out["bindus"]
    assert sum(b["houses"]) == sum(SAV)
    assert sum(b["groups"].values()) == sum(b["quarters"].values()) == sum(SAV)
    assert b["quarters"][b["quarter"]] == max(b["quarters"].values())
    row = next(r for r in b["rows"] if r["ref"] == "Prasna Marga 32.61")
    assert row["value"] == sum(b["houses"][h - 1] for h in (2, 4, 9, 10, 11))


def test_solar_months_join_up_and_follow_the_points(out):
    ms = out["months"]
    assert len({m["sign"] for m in ms}) == 12
    for a, b in zip(ms, ms[1:]):
        assert a["end"] == b["start"]
    for m in ms:
        if m["points"] > 30:
            assert m["tone"] == "+" and m["ref"] == "BPHS 72.29"
        if m["points"] in (26, 27):
            assert m["tone"] == "-"


def test_repay_days_are_saturdays_with_a_movable_sign(out):
    assert out["repay_days"]
    for r in out["repay_days"]:
        assert date.fromisoformat(r["date"]).weekday() == 5
        assert r["lagna"] in ("Aries", "Cancer", "Libra", "Capricorn")


def test_store_days_keep_the_verse(out):
    assert out["store_days"]
    for r in out["store_days"]:
        assert date.fromisoformat(r["date"]).weekday() in (0, 2, 3, 4)
        assert r["star"] in M.SAVE_STARS and r["lagna"] in ("Taurus", "Leo", "Scorpio", "Aquarius")
        assert r["tithi"].split()[1] not in M.RIKTA


def test_periods_run_on_without_a_gap(out):
    ps = out["periods"]
    for a, b in zip(ps, ps[1:]):
        assert a["end"] == b["start"]


def test_every_verse_cited_is_in_the_corpus(out):
    import glob
    import json
    refs = " ".join(open(p, encoding="utf-8").read() for p in glob.glob(os.path.join(HERE, "..", "rules", "corpus", "*.json")))
    for r in out["tests"] + out["bindus"]["rows"]:
        assert json.dumps(r["ref"], ensure_ascii=False)[1:-1] in refs, r["ref"]
