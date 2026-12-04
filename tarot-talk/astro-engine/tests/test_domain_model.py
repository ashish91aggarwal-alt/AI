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


def test_review_regressions():
    """regressions from the Dec 2026 outside review"""
    from domain_model import _context, domain_reading, action_for, relevance, karaka_quality, DOMAINS as DD
    b = BirthData(1990, 10, 22, 6, 50, 5.5, 28.79, 76.13)          # Libra lagna
    today = datetime(2026, 12, 5, 12)
    ctx = _context(b, "2026-12-05")
    P = ctx["P"]
    assert P["Saturn"]["role"] == "yogakaraka", "T02 Saturn is yogakaraka for Libra (owns 4 and 5)"
    r = domain_reading(b, "marital_harmony", today, "male", ctx)
    assert not action_for("Venus", r["planets"], ctx)[0].startswith("calm"), "T01 lagna lord never calmed"
    # T05: a malefic linked to the 12th must not raise the expenses score
    e = domain_reading(b, "expenses_losses", today, "male", ctx)
    for p, v in e["planets"].items():
        if p in ("Sun", "Mars", "Saturn") and v["q"] < 0 and v["r_lordship"] > 0:
            assert v["c"] <= 0, ("T05 harmful 12th influence turned favourable", p)
    # T10: nodes never get a gem
    for k in DD:
        rr = domain_reading(b, k, today, "male", ctx)
        assert not any(i["kind"] == "gem" and i["planet"] in ("Rahu", "Ketu") for i in rr["plan"]["items"])
        assert rr["plan"]["items"][0]["kind"] == "practical", "T18 practical step first"
    # T12: D1 as varga adds nothing extra
    comp, why = relevance("Mercury", ctx, DD["speech_communication"])
    assert not any(w.startswith("D1 ") for w in why), "T12 D1 double count"
    # T16: female marriage reading keeps Venus as karaka
    comp, why = relevance("Venus", ctx, DD["marriage_timing"], "female")
    assert comp["karaka"] > 0, "T16 Venus kept for women"
    # T11: Moon just before and just after new moon judged about the same
    c2 = dict(ctx); lons = dict(ctx["lons"])
    lons["Moon"] = (lons["Sun"] + 359) % 360; c2["lons"] = lons; a = karaka_quality("Moon", c2)[0]
    lons["Moon"] = (lons["Sun"] + 1) % 360; b2 = karaka_quality("Moon", c2)[0]
    assert abs(a - b2) < 0.02, ("T11 Moon discontinuity", a, b2)
    print("review regressions ok (T01 T02 T05 T10 T11 T12 T16 T18)")


def test_classical_links():
    import classical_links as CL
    from domain_model import _context, domain_reading
    # badhaka house by lagna type
    for asc, bh in ((0, 11), (1, 9), (2, 7)):
        ctx = {"asc": asc, "sign_of": {p: 0 for p in CL.SEVEN + ["Rahu", "Ketu"]},
               "P": {p: {"S": 1.0, "house": 1, "dignity": "", "strength_notes": []} for p in CL.SEVEN}}
        b_ = [x for x in CL.patterns(ctx) if x["name"] == "Badhaka lord"][0]
        assert b_["houses"] == [bh], (asc, b_)
    # viparita never formed by a lagna lord, and spoiled by a trikona lord sitting with it
    n_vip = 0
    for b in charts(40, seed=11):
        ctx = _context(b, "2026-12-05")
        for p in ctx["patterns"]:
            if p["name"].startswith("Viparita raja yoga"):
                n_vip += 1
                l = p["members"][0]
                assert 1 not in ctx["P"][l]["owns"]
        st = ctx["stability"]
        r = domain_reading(b, "career_job", datetime(2026, 12, 5, 12), None, ctx)
        if "D10" in st["unstable_vargas"]:
            assert r["varga_note"] and not any(w.startswith("D10") for v in r["planets"].values() for w in v["why_relevant"])
        m = domain_reading(b, "children_wellbeing", datetime(2026, 12, 5, 12), None, ctx)
        assert not any(p["name"] == "Dhana yoga" for p in m["patterns"]), "dhana stays in money areas"
    print(f"classical links ok (badhaka houses, viparita gate on {n_vip} cases, unstable vargas dropped, dhana scoped)")


if __name__ == "__main__":
    test_schema()
    test_gates_and_ranges()
    test_review_regressions()
    test_classical_links()
