"""
VALIDATION HARNESS - the only honest source of confidence.

For known life events (type + date) it measures:
  1. timing hit: percentile of the event month among all months +-8 years
     by the area's activation score (100 = the system's single most active month)
  2. direction hit: does the sign of the direction score match the event
     (marriage +, loss -) ?
  3. baseline: the same test on the same person with RANDOM birth times
     (same date). If the real chart does not beat random charts clearly,
     the rules are not adding information.
  4. birth-time sensitivity / rectification: which birth time in +-N minutes
     explains the events best (classical 'lost horoscopy' idea).
  5. calibration: tries weight sets and keeps the one that maximises held-out
     hits across many people (needs a dataset of people + events).
"""
from __future__ import annotations

import random
import statistics
from datetime import datetime, timedelta

from chart import BirthData
from timeline import Person
import weights as W

EVENT_MAP = {   # event type -> (area, expected direction)
    "marriage": ("marriage_delay", +1), "divorce": ("marriage_delay", -1),
    "job_start": ("career_job", +1), "promotion": ("career_job", +1), "job_loss": ("career_job", -1),
    "business_start": ("business_loss", +1), "business_loss": ("business_loss", -1),
    "debt": ("money_debt", -1), "windfall": ("money_debt", +1),
    "child_birth": ("children", +1), "property_buy": ("property_home", +1),
    "foreign_move": ("foreign_travel", +1), "degree": ("education", +1),
    "illness": ("health", -1), "court_case": ("legal_dispute", -1),
}


def month_iter(center: datetime, years=8):
    d = datetime(center.year - years, center.month, 15)
    end = datetime(center.year + years, center.month, 15)
    while d <= end:
        yield d
        d = (d.replace(day=1) + timedelta(days=32)).replace(day=15)


def test_events(b: BirthData, events: list, person: Person | None = None, w=None) -> dict:
    per = person or Person(b)
    rows = []
    for ev in events:
        area, pol = EVENT_MAP[ev["type"]]
        when = datetime.fromisoformat(ev["date"])
        act_ev, dir_ev = per.score(area, when, w)
        acts = [per.score(area, m, w)[0] for m in month_iter(when)]
        pct = 100.0 * sum(a <= act_ev for a in acts) / len(acts)
        rows.append({"event": ev["type"], "date": ev["date"], "area": area,
                     "timing_percentile": round(pct, 1), "direction_score": round(dir_ev, 3),
                     "direction_hit": None if pol == 0 else (dir_ev > 0) == (pol > 0)})
    mean_pct = statistics.mean(r["timing_percentile"] for r in rows) if rows else 0
    dr = [r["direction_hit"] for r in rows if r["direction_hit"] is not None]
    dir_rate = sum(dr) / len(dr) if dr else 0
    return {"events": rows, "mean_timing_percentile": round(mean_pct, 1),
            "direction_hit_rate": round(dir_rate, 2)}


def baseline(b: BirthData, events: list, n=20, seed=1) -> dict:
    """Same events, random birth times on the same day (changes lagna and houses)."""
    rnd = random.Random(seed)
    real = test_events(b, events)
    scores = []
    for _ in range(n):
        h, m = rnd.randint(0, 23), rnd.randint(0, 59)
        fake = BirthData(b.year, b.month, b.day, h, m, b.tz_hours, b.lat, b.lon)
        scores.append(test_events(fake, events)["mean_timing_percentile"])
    beat = sum(s >= real["mean_timing_percentile"] for s in scores)
    return {"real_mean_percentile": real["mean_timing_percentile"],
            "random_mean_percentile": round(statistics.mean(scores), 1),
            "random_times_scoring_as_high_or_higher": f"{beat}/{n}",
            "p_value_approx": round((beat + 1) / (n + 1), 3), "real": real}


def rectify(b: BirthData, events: list, minutes=60, step=6) -> list:
    out = []
    base = datetime(b.year, b.month, b.day, b.hour, b.minute)
    for k in range(-minutes, minutes + 1, step):
        t = base + timedelta(minutes=k)
        bb = BirthData(t.year, t.month, t.day, t.hour, t.minute, b.tz_hours, b.lat, b.lon)
        r = test_events(bb, events)
        out.append({"time": t.strftime("%H:%M"), "mean_percentile": r["mean_timing_percentile"],
                    "direction_hit_rate": r["direction_hit_rate"]})
    return sorted(out, key=lambda x: -x["mean_percentile"])


def calibrate(dataset: list, grid=None) -> dict:
    """dataset: [{'birth': BirthData, 'events': [...]}, ...]. Leave-one-person-out:
    choose weights on the others, score on the held-out person."""
    grid = grid or [
        {"levels": (0.5, 0.3, 0.2), "dasha": 0.6, "double_transit": 0.25, "slow_transit": 0.15},
        {"levels": (0.4, 0.4, 0.2), "dasha": 0.6, "double_transit": 0.25, "slow_transit": 0.15},
        {"levels": (0.3, 0.4, 0.3), "dasha": 0.5, "double_transit": 0.3, "slow_transit": 0.2},
        {"levels": (0.5, 0.3, 0.2), "dasha": 0.8, "double_transit": 0.1, "slow_transit": 0.1},
        {"levels": (0.6, 0.3, 0.1), "dasha": 0.4, "double_transit": 0.4, "slow_transit": 0.2},
    ]
    persons = [(Person(d["birth"]), d) for d in dataset]
    table = [[test_events(d["birth"], d["events"], p, w)["mean_timing_percentile"] for w in grid]
             for p, d in persons]
    held = []
    for i in range(len(persons)):
        others = [j for j in range(len(persons)) if j != i] or [i]
        best = max(range(len(grid)), key=lambda g: statistics.mean(table[j][g] for j in others))
        held.append(table[i][best])
    best_all = max(range(len(grid)), key=lambda g: statistics.mean(r[g] for r in table))
    return {"held_out_mean_percentile": round(statistics.mean(held), 1),
            "best_weights": grid[best_all], "per_weight_mean": [round(statistics.mean(r[g] for r in table), 1)
                                                                for g in range(len(grid))]}
