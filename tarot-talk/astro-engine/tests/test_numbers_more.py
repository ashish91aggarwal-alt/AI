"""Tests for rules/numbers_more.py (fictional dates)."""
import os, re, sys
from datetime import date
ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "rules"))
from numbers_more import (lo_shu, personal_numbers, compound_meaning, advisable_compounds, compatibility,
                          number_reading, name_harmony, numbers_report)


def test_lo_shu_date_only():
    g = lo_shu(1994, 8, 23, add_core=False)          # digits 2,3,8,1,9,9,4
    assert g["count"][9] == 2 and g["missing"] == [5, 6, 7]
    assert g["grid"][0] == ["4", "99", "2"] and g["grid"][1] == ["3", "-", "-"]
    assert 9 in g["repeated"] and g["repeated"][9]["times"] == 2
    planes = [p["plane"] for p in g["planes_complete"]]
    assert "Mental plane (4-9-2)" in planes and "Thought plane (4-3-8)" in planes
    assert not any("5" in p for p in planes)
    assert g["tier"] == "C" and all(r["cost"] == "free" for r in g["free_remedies_for_missing"])


def test_lo_shu_core_added():
    g = lo_shu(1994, 8, 23)                          # + bhagyank 9, + mulank 5
    assert g["added"] == [("bhagyank", 9), ("mulank", 5)] and g["count"][9] == 3 and 5 in g["present"]
    g2 = lo_shu(2001, 1, 7)                          # single-digit day: mulank not added again
    assert [k for k, _ in g2["added"]] == ["bhagyank"] and 0 not in g2["digits_used"]


def test_personal_numbers():
    p = personal_numbers(8, 23, date(2026, 12, 15))  # 5 + 8 + 1 (2026 -> 10 -> 1) = 14 -> 5
    assert (p["personal_year"], p["personal_month"], p["personal_day"]) == (5, 8, 5)
    assert p["tier"] == "C"


def test_compounds_advisable_only():
    adv = advisable_compounds()
    assert {10, 15, 17, 19, 21, 23, 24, 37} <= set(adv)
    for n in (11, 12, 13, 14, 16, 18, 22, 26, 28, 29, 43, 51, 52, 44, 47):
        c = compound_meaning(n)
        assert not c["advisable"] and c["meaning"] is None, n
    c = compound_meaning(42)                         # 42 = 24 in Cheiro's table
    assert c["advisable"] and c["via"]["same_as"] == 24 and c["ref"].startswith("Cheiro")
    assert not compound_meaning(9)["advisable"] and not compound_meaning(60)["advisable"]


def test_compatibility():
    c = compatibility((1994, 8, 23), (1996, 3, 7))   # mulank 5 vs 7; bhagyank 9 vs 8
    assert c["mulank_pair"]["level"] == "friendly one way"
    assert c["bhagyank_pair"]["level"].startswith("neutral")
    same = compatibility((1990, 3, 3), (1985, 6, 12))   # mulank 3 and 3
    assert same["mulank_pair"]["level"].startswith("at ease")
    for x in (c, same):
        assert not re.search(r"\b(bad|enemy|danger|avoid marriage)\b", str(x), re.I)


def test_number_reading():
    r = number_reading("98765 43210", (1994, 8, 23))
    assert r["total"] == 45 and r["single"] == 9 and r["compound"]["advisable"] and r["verdict"] == "suits you"
    v = number_reading("DL 3C AB 1234", (1990, 1, 4), kind="vehicle")   # 1+2+3+4+3 = 13 -> 4; mulank 4
    assert v["digits"] == "31234" and v["single"] == 4 and v["notes"] and v["compound"]["advisable"] is False
    for x in (r, v):
        s = str(x).lower()
        assert "gem" not in s and "stone" not in s and x["free_remedy"]["cost"] == "free"
        assert "do not pay extra" in x["if_choosing_new"]["text"].lower()


def test_name_optional_only():
    h = name_harmony("Asha Verma", 1994, 8, 23)
    if not h["in_harmony"]:
        assert h["optional_suggestion"].startswith("Optional only")
    rep = numbers_report(1994, 8, 23, date(2026, 12, 15), "Asha Verma")
    assert rep["mulank"] == 5 and rep["bhagyank"] == 9 and rep["birth_day_compound"]["number"] == 23


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f(); print("ok", k)
