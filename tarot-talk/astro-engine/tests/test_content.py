import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "engine"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "rules"))
from datetime import datetime
from reels import weekly, script, DISCLAIMER_EN
from remedy_answer import answer, safe

def test_weekly_script_has_disclaimer_and_12_rashi():
    w = weekly(datetime(2026, 12, 7)); s = script(w)
    assert DISCLAIMER_EN in s and len(w["rashi"]) == 12 and len(w["days"]) == 7

def test_no_prediction_words():
    s = script(weekly(datetime(2026, 12, 7))).lower()
    for bad in ("will happen", "guaranteed", "definitely"):
        assert bad not in s

def test_safety_filter():
    items = [{"kind": "lal_kitab", "what": "offer milk to snake", "how": ""}, {"kind": "mantra", "what": "Om", "how": ""},
             {"kind": "lal_kitab", "what": "pour rum in running water", "how": ""}, {"kind": "gem", "what": "yellow sapphire", "how": ""}]
    assert [x["what"] for x in safe(items)] == ["Om"]

def test_answer_has_disclaimer():
    a = answer("shaadi nahi ho rahi")
    assert "not guaranteed" in a and "PRACTICAL" in a
