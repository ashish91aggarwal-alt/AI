"""Tests for the domain model: safety gates, ranges, coverage, and that areas differ.
Run: python3 tests/test_domain_model.py"""
import os
import random
import sys
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "engine"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "rules"))
from domain_model import DOMAINS, PLANETS, all_domains, DUSTHANA   # noqa: E402
from chart import BirthData                                         # noqa: E402

GEM = {p: PLANETS[p]["remedies"]["gem"] for p in PLANETS}


def charts(n, seed=7):
    rng = random.Random(seed)
    for _ in range(n):
        yield BirthData(rng.randint(1950, 2005), rng.randint(1, 12), rng.randint(1, 28),
                        rng.randint(0, 23), rng.randint(0, 59), 5.5,
                        round(rng.uniform(8, 32), 2), round(rng.uniform(68, 92), 2))


def test_schema():
    keys = {"en", "hi", "houses", "karakas", "remedies", "practical", "polarity"}
    for k, d in DOMAINS.items():
        assert keys <= set(d), k
        for h in list(d["houses"]["primary"]) + list(d["houses"]["secondary"]):
            assert 1 <= int(h) <= 12, (k, h)
        assert set(d["karakas"]) <= set(PLANETS), k
        if d.get("varga"):
            assert d["varga"][0] in {"D1", "D2", "D3", "D4", "D7", "D9", "D10", "D12", "D16", "D20", "D24", "D30"}, k
    for p, v in PLANETS.items():
        for axis in ("classification", "correspondences", "body", "dignity", "motion", "multiplication",
                     "karakatva", "karma", "remedies", "src"):
            assert axis in v, (p, axis)
    print(f"schema ok: {len(DOMAINS)} domains, {len(PLANETS)} planets")


def test_gates_and_ranges(n=60):
    gems = daan = items = 0
    spread = []
    for b in charts(n):
        res = all_domains(b, datetime(2026, 12, 5, 12), gender=random.choice(["male", "female", None]))
        scores = [x["score"] for x in res]
        assert all(-1.0 <= s <= 1.0 for s in scores)
        spread.append(max(scores) - min(scores))
        for x in res:
            rows = x["planets"]
            assert x["plan"]["items"], x["domain"]
            assert any(i["kind"] == "practical" for i in x["plan"]["items"]), x["domain"]
            if DOMAINS[x["domain"]].get("sensitive"):
                assert x["sensitive"]
            for i in x["plan"]["items"]:
                items += 1
                p = i["planet"]
                if i["kind"] == "gem":
                    gems += 1
                    v = rows[p]
                    assert v["F"] > 0, ("gem for non-benefic", p, x["domain"])
                    assert not v["maraka"] and not (set(v["owns"]) & DUSTHANA) and v["house"] not in DUSTHANA, ("gem gate", p)
                if i["kind"] == "daan":
                    daan += 1
                    assert rows[p]["F"] <= 0, ("daan for a helping planet", p, x["domain"])
    assert min(spread) > 0.1, "areas should not all score the same"
    print(f"gates ok on {n} random charts x {len(DOMAINS)} areas: {items} remedy items, "
          f"{gems} gem suggestions (all gated), {daan} daan items (all for calming); "
          f"median score spread across areas {sorted(spread)[len(spread)//2]:.2f}")


if __name__ == "__main__":
    test_schema()
    test_gates_and_ranges()
