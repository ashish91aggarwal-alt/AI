"""Seeded random birth charts for neutrality, sensitivity and regression tests (no real person).

Births 1940-2010, any day and minute, latitude -45..60, longitude -120..140, UTC clock (tz 0)."""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "engine"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "rules"))
from chart import BirthData  # noqa: E402


def chart(i: int, seed: int = 0) -> BirthData:
    r = random.Random(i * 7919 + seed)
    return BirthData(r.randint(1940, 2010), r.randint(1, 12), r.randint(1, 28), r.randint(0, 23), r.randint(0, 59), 0.0,
                     round(r.uniform(-45, 60), 3), round(r.uniform(-120, 140), 3))
