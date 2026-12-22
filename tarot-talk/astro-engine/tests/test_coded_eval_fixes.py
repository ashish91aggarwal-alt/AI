"""Two coded_eval bugs found by the sacred-report review (22 Dec 2026)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "engine"))
import coded_eval as CE
from chart import BirthData, vedic_chart


def _chart():
    return CE.FullChart.from_vedic(vedic_chart(BirthData(1990, 6, 15, 10, 30, 5.5, 28.61, 77.21)))


def test_empty_condition_is_unknown():
    c = _chart()
    assert CE.evaluate({"domain": "natal", "cond": {"all": []}}, c) is None
    assert CE.evaluate({"domain": "natal", "cond": []}, c) is None


def test_lal_kitab_house_is_checked_with_extra_cond():
    c = _chart()
    p = "Saturn"; h = c.house(p); other = h % 12 + 1
    always = {"any": [{"in_house": [p, h]}, {"not": {"in_house": [p, h]}}]}
    assert CE.evaluate({"domain": "lal_kitab", "planet": p, "house": other, "cond": [always]}, c) is False
    assert CE.evaluate({"domain": "lal_kitab", "planet": p, "house": h}, c) is True


if __name__ == "__main__":
    test_empty_condition_is_unknown(); test_lal_kitab_house_is_checked_with_extra_cond(); print("ok test_coded_eval_fixes")
