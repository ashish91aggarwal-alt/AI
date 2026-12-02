import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "engine"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "rules"))
from datetime import datetime
from chart import BirthData
from timeline import timeline, Person
from validate import test_events as run_events, baseline, rectify, EVENT_MAP

B = BirthData(2000, 1, 1, 12, 0, 5.5, 28.6139, 77.2090)
EV = [{"type": "job_start", "date": "2022-06-15"}, {"type": "marriage", "date": "2025-02-15"}]

def test_timeline_shape():
    t = timeline(B, datetime(2026, 12, 2, 12))
    assert "money_debt" in t and t["money_debt"]["now"]
    for d in t.values():
        for r in d["periods"]:
            assert r["start"] < r["end"]

def test_events_ranges():
    r = run_events(B, EV)
    assert 0 <= r["mean_timing_percentile"] <= 100
    assert 0 <= r["direction_hit_rate"] <= 1

def test_baseline_and_rectify():
    bl = baseline(B, EV, n=3)
    assert 0 < bl["p_value_approx"] <= 1
    assert len(rectify(B, EV, 12, 6)) == 5

def test_event_map_areas_exist():
    from problems import PROBLEMS
    for area, pol in EVENT_MAP.values():
        assert area in PROBLEMS and pol in (1, -1)
