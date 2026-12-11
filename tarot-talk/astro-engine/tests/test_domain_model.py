"""Tests for the domain model: safety gates, ranges, coverage, and that areas differ.
Run: python3 tests/test_domain_model.py"""
import re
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
    b = BirthData(1990, 10, 22, 6, 50, 5.5, 28.90, 76.61)          # Libra lagna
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


def test_life_plan(n=25):
    import life_plan as LP
    from domain_model import _context, action_for, domain_reading
    keys_all = [k for k in DOMAINS if not k.startswith("_")]
    rng = random.Random(3)
    dims = []
    cat = {e["id"]: e for e in LP.CAT["planet_entries"]}
    for b in charts(n, seed=21):
        areas = rng.sample(keys_all, 4)
        L = LP.life_plan(b, areas, datetime(2026, 12, 5, 12), rng.choice(["male", "female", None]))
        dims.append(L["dimensions_covered"])
        ctx = _context(b, "2026-12-05")
        for ap in L["areas"]:
            assert ap["do_first"], ap["area"]
            if ap["area"] not in ("luck_fortune", "status_reputation"):          # no study measures "luck"; its first step is honest practical advice
                assert ap["do_first"][0]["tier"] in "ASB", ("first step lacks research or professional basis", ap["area"])
            if ap["area"] == "mental_health":
                assert any("14416" in m for m in ap["must"]), "crisis line must always show"
            if LP._group(ap["area"]) == "relations":
                assert any("abusive" in m for m in ap["must"]), "abuse safety line must show"
            assert all(x["kind"] == "practical" for x in ap["live_by"]), "only practical items in live-by"
            assert all(x["kind"] == "devotional" for x in ap["practice"]) and len(ap["practice"]) <= 2
            ranks = [LP.RANK[x["tier"]] for x in ap["live_by"]]
            assert ranks == sorted(ranks), "evidence order holds in live-by"
            rows = domain_reading(b, ap["area"], datetime(2026, 12, 5, 12), None, ctx)["planets"]
            for x in ap["live_by"] + ap["practice"] + ap["optional"]:
                d = cat[x["id"]]["direction"]
                act = action_for(x["planet"], rows, ctx)[0]
                if d == "calm":
                    assert act.startswith("calm"), ("calm item for a planet not being calmed", x["planet"], act)
                if d == "strengthen":
                    assert act.startswith("strengthen"), ("strengthen item for a planet not to be strengthened", x["planet"], act)
        sw = L["start_with"]
        assert len(sw["steps"]) <= 4 and len(sw["habits"]) <= 5 and len(sw["practices"]) <= 2
    for e in LP.CAT["planet_entries"]:
        import re as _re
        assert not _re.search(r"\b(heart check|blood counts?|liver|kidneys?)\b", e["text"].lower()), ("planet-based medical screening", e["text"])
    print(f"life plan ok on {n} charts x 4 areas: safety lines always shown, evidence order held, directions safe, "
          f"start list capped; median life parts covered {sorted(dims)[len(dims)//2]}/{len(LP.DIM_ORDER)}")


if __name__ == "__main__":
    test_schema()
    test_gates_and_ranges()
    test_review_regressions()
    test_classical_links()
    test_life_plan()


def test_completeness_review():
    """Dec 2026 completeness review: finer areas, more parts of a person, corroboration layer"""
    import remedy_catalog as C
    import problem_reading as PR
    from datetime import datetime
    from domain_model import DOMAINS, domain_reading
    assert len(DOMAINS) >= 60
    for k, d in DOMAINS.items():
        assert d.get("parent") in (None, *DOMAINS), k                     # hierarchy points at real areas
        assert k in C.AREA_ACTIONS, k
        if k not in ("luck_fortune", "status_reputation"):   # no study measures luck or reputation; honest practical advice
            assert any(C.best_tier(x["evidence"]) in "ASB" for x in C.AREA_ACTIONS[k]), k
    assert len(C.DIM_KEYS) >= 40 and all(d in C.LAYER_OF for d in C.DIM_KEYS)
    for d in ["emotions", "values", "skills", "movement", "creativity", "community", "persona", "lineage", "caregiving", "leisure", "legacy"]:
        assert {e["planet"] for e in C.PLANET_ENTRIES if e["dim"] == d and e["direction"] == "both"} >= \
            {"Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"}, d
    for a, word in [("domestic_safety", "181"), ("fraud_cyber", "1930"), ("addiction_recovery", "doctor"), ("grief_loss", "14416")]:
        assert word in C.MANDATORY[a]
    assert PR.resolve("talaq, nasha, scam, upsc, instagram") == \
        ["separation_divorce", "addiction_recovery", "fraud_cyber", "competitive_exams", "public_image_online"]
    b = BirthData(1990, 10, 22, 6, 50, 5.5, 28.90, 76.61)
    t = datetime(2026, 12, 5, 12)
    r = domain_reading(b, "domestic_safety", t)
    assert r["score_mode"] == "safety_only" and "safety" in r["verdict"]
    for a in ("health_physical", "mental_health", "grief_loss", "addiction_recovery"):
        assert domain_reading(b, a, t)["score_mode"] == "care_only", a
    assert PR.resolve("khudkushi") == ["mental_health"]
    r = domain_reading(b, "accidents_safety", t)
    assert r["score_mode"] == "care_only" and "care only" in r["verdict"]
    for a in ["spirituality", "status_reputation", "marital_harmony", "money_income", "purpose_meaning"]:
        r = domain_reading(b, a, t)
        co = r["corroboration"]
        assert 0.85 <= co["capacity"] <= 1.10 and r["confidence"] in ("high", "medium", "low")
        assert abs(r["score"] - max(-1, min(1, r["score_raw"] * co["capacity"]))) < 1e-3      # never flips direction
        assert r["score"] * r["score_raw"] >= 0
        assert co["period"] is None or co["period"]["relation"] in ("same", "friction", "no_friction")
        assert all("factor" not in n for n in co["notes"])                                     # Jaimini notes are never scored


def test_efficiency_round():
    """re-review MUSTs: safety gate, person-level arbiter, both sides, evidence ledger, typed Jaimini"""
    import safety_gate as SG
    import arbiter as AR
    import life_plan as LP
    import problem_reading as PR
    from datetime import datetime
    import jaimini_rules as JR
    from domain_model import domain_reading, _context
    # 1 safety gate reads the client's words before any chart work
    for t in ["I want to die", "mujhe jeena nahi", "khudkushi ka mann", "husband maarta hai"]:
        assert SG.scan(t)["mode"] == "stop", t
    assert SG.scan("got scammed, shared otp")["mode"] == "first"
    assert SG.scan("money and career")["mode"] == "normal"
    assert SG.scan("I am pregnant")["profile"] == {"pregnant": True}
    b = BirthData(1990, 10, 22, 6, 50, 5.5, 28.90, 76.61)
    t = datetime(2026, 12, 5, 12)
    r = PR.reading(b, ["debt_loans"], t, text="debt, i want to die")
    assert r["mode"] == "stop" and not r["areas"] and "112" in r["must"][0]
    r = PR.reading(b, ["fraud_cyber"], t, text="scammed yesterday")
    assert r["must"][0].startswith("Call 1930")
    # 2 arbiter: budget, preference, contraindications, conflicts, stop rules
    lp = LP.life_plan(b, ["debt_loans", "health_physical", "spirituality"], t)
    p = AR.arbitrate(lp, {"preference": "secular", "minutes_per_day": 15, "pregnant": True})
    assert p["daily_minutes"] <= 15 and p["stop_rules"] and p["review_day"] == 30
    allx = p["once"] + p["daily"] + p["weekly"]
    assert not any(AR.is_ritual(x) for x in allx)
    assert not any(re.search(r"\bfast|upvas|vrat", x["text"].lower()) for x in allx)
    assert lp["must"] == p["must"]                                   # safety lines never dropped
    q = AR.arbitrate(lp, {"faith": "christian"})
    assert sum("own tradition" in x["text"] for x in q["once"] + q["daily"] + q["weekly"] + q["later"]) <= 1
    # 3 both sides, 4 ledger, 5 Jaimini as typed notes
    ctx = _context(b, "2026-12-05")
    for a in ["debt_loans", "legal_disputes", "career_job", "marital_harmony", "public_image_online"]:
        r = domain_reading(b, a, t, ctx=ctx)
        assert set(r["sides"]) == {"constructive", "adverse"} and r["sides"]["constructive"]["what"] != "what supports this"
        assert any(x["counted_in"].startswith("not counted again") for x in r["ledger"])
        assert all(n["check"] in ("jaimini", "argala", "kp", "transit") and "factor" not in n for n in r["corroboration"]["notes"])
        assert all(c["check"] != "sav" for c in r["corroboration"]["checks"])          # SAV counted once (house part)
    assert any(n["rule"] == "J1_ak_amk" for n in JR.rules(ctx, "career_job"))


def test_independent_review_fixes():
    """independent review, Dec 2026: safety phrases, false positives, arbiter edge cases"""
    import safety_gate as SG
    import arbiter as AR
    import life_plan as LP
    import problem_reading as PR
    from datetime import datetime
    stop = ["end it all", "no reason to live", "better off dead", "hang myself", "take my life", "overdose", "feel like dying",
            "dont want to live", "cutting myself", "jeene ka mann nahi", "khatam kar dunga", "neend ki goliyan kha lunga",
            "fansi laga lunga", "zeher kha lungi", "jaan de dunga", "marna hai", "मर जाना चाहती हूँ", "he hit me", "slapped me",
            "mujhe marta hai", "maarte hain", "dowry harassment", "मुझे मारते हैं", "pati roz peet-ta hai"]
    for t in stop:
        assert SG.scan(t)["mode"] == "stop", t
    for t in ["cheated on UPI", "loan app harassment", "heart attack", "fainted", "I don't want to die"]:
        assert SG.scan(t)["mode"] == "first" and SG.scan(t)["lines"], t
    for t in ["stroke of luck", "I was not scammed", "I am 12 lakh in debt", "i am 15 years married", "my son is in class 10",
              "binge watch", "not pregnant", "fast decisions"]:
        r = SG.scan(t)
        assert r["mode"] == "normal" and not r["profile"], t
    b = BirthData(1990, 10, 22, 6, 50, 5.5, 28.90, 76.61)
    t = datetime(2026, 12, 5, 12)
    r = PR.reading(b, ["marital_harmony"], t, text="I don't want to die but marriage is hard")
    assert r["mode"] == "first" and r["areas"] and "14416" in r["must"][0]       # line shown, reading not withheld
    lp = LP.life_plan(b, ["debt_loans", "health_physical", "spirituality", "friends_networks"], t)
    assert not AR.is_ritual({"text": "Offer physical help: shifting, repairs", "kind": "practical"})
    assert not AR.is_ritual({"text": "Time outdoors in sport; khadira is Mars's samidh, for a supervised havan only", "kind": "practical"})
    assert AR.is_ritual({"text": "Water a peepal tree on Thursdays (pippala ...)", "kind": "practical"})
    p = AR.arbitrate(lp, {"minutes_per_day": 5})
    assert p["daily"] and p["daily_minutes"] <= 5
    q = AR.arbitrate(lp, {"faith": "Muslim"})
    shown = [x for ap in q["areas"] for x in ap["practice"] + ap["optional"]] + q["daily"] + q["weekly"]
    assert not any(re.search(r"chalisa|stotra|hridayam|lakshmi|sahasranama", x["text"].lower()) for x in shown)
    assert sum("own tradition" in x["text"] for x in q["daily"] + q["later"]) == 1
    assert AR._freq({"role": "area", "text": "Regular sleep, exercise and time in nature"}) == "daily"
    assert AR._freq({"role": "area", "text": "See a lawyer before signing"}) == "once"
    r = PR.reading(b, ["fraud_cyber"], t)
    assert not any("Worth exploring" in x for a in r["areas"] for x in a["live_by"])


def test_second_review_safety_phrases():
    import safety_gate as SG
    import arbiter as AR
    import life_plan as LP
    for t in ["I'm not okay, I want to die", "suside kar lunga", "khudkhushi", "mar jau to accha", "मर जाऊं", "zindagi khatam karni hai",
              "sab khatam kar lena chahta hoon", "mar jana chahta hu", "खुद को खत्म कर लूंगी", "सुसाइड", "kms", "unalive myself",
              "took 20 pills", "pati ne thappad maara", "husband ne gala dabaya", "he forces me"]:
        assert SG.scan(t)["mode"] == "stop", t
    assert SG.scan("my friend wants to die")["stop"] == ["self_harm_other"]
    assert SG.scan("he wants to die and I want to die too")["stop"] == ["self_harm"]
    for t in ["I gave OTP to caller", "account was hacked and money gone", "chest me dard", "bleeding a lot after delivery"]:
        assert SG.scan(t)["mode"] == "first", t
    for t in ["mere pita hai bahut acche", "dahej ke bina shaadi hui", "rapeseed oil business", "kidney beans", "sab khatam kar diya business ne"]:
        r = SG.scan(t)
        assert r["mode"] == "normal" and not r["profile"], t
    b = BirthData(1990, 10, 22, 6, 50, 5.5, 28.90, 76.61)
    lp = LP.life_plan(b, ["health_physical", "debt_loans"], datetime(2026, 12, 5, 12))
    q = AR.arbitrate(lp, {"faith": "muslim"})
    txt = " ".join(x["text"] for ap in q["areas"] for x in ap["do_first"] + ap["live_by"] + ap["practice"]).lower()
    assert "sundays" not in txt and "jaggery for giving" not in txt


def test_lal_kitab_and_fallback():
    import lal_kitab as LKB
    import life_plan as LP
    import arbiter as AR
    assert LKB.coverage()["pct"] >= 99
    banned = r"river|canal|gutter|snake|monkey|deer|cow urine|cremation|private part|nose|widow|untouchable|marry|lead nail|pyre"
    for p, hs in LKB.LK.items():
        for h, items in hs.items():
            for t in items:
                assert not re.search(banned, t.lower()), (p, h, t)
    b = BirthData(1990, 10, 22, 6, 50, 5.5, 28.90, 76.61)
    t = datetime(2026, 12, 5, 12)
    lp = LP.life_plan(b, ["debt_loans", "marital_harmony"], t)
    for ap in lp["areas"]:
        for x in ap["lal_kitab"]:
            assert x["tier"] == "D" and x["action"].startswith("calm") and x["role"] == "pressure"
    p = AR.arbitrate(lp, {})
    fb = p["fallback"]
    assert len(fb["stages"]) == 4 and fb["never"]
    s2 = " ".join(fb["stages"][2]["do"]).lower()
    assert "counsell" in s2                                   # professional help comes before more ritual
    assert not re.search(r"gem|puja for|dosha removal", s2)
    q = AR.arbitrate(lp, {"preference": "secular"})
    assert not any("Lal Kitab" in x for st in q["fallback"]["stages"] for x in st["do"])


def test_persona_and_fault_funnel():
    """Dec 2026: planet persona JSON; fault cards; no remedy printed twice in a reading"""
    import json as _j
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
    import planet_persona as PP
    import problem_reading as PR
    from datetime import datetime
    from scorecard import charts
    data = _j.load(open(os.path.join(os.path.dirname(__file__), "..", "rules", "planet_persona.json"), encoding="utf-8"))
    assert not PP.check()                                              # no two faults of a planet share a remedy
    for p in ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]:
        d = data[p]
        for k in ("role", "metaphor", "images", "drive", "gift", "shadow", "in_charge_of", "worship", "faults"):
            assert d[k], (p, k)
        assert len(d["faults"]) >= 5
        for ft, f in d["faults"].items():
            assert len(set(f["remedies"])) == 3 and f["means"] and f["effects"] and f["your_part"], (p, ft)
    norm = lambda t: re.sub(r"\W+", " ", t.lower()).strip()
    keys = ["money_income", "debt_loans", "career_job", "marital_harmony", "health_physical", "family_harmony"]
    for b in charts(20, seed=7):
        r = PR.reading(b, keys[:4], datetime(2026, 12, 5, 12))
        assert r["faults"], "every reading explains at least one chart fault"
        texts = [x["text"] for f in r["faults"] for x in f["remedies"]] + [f["worship"] for f in r["faults"]]
        texts += [t for a in r["areas"] for t in a["do_first"]]
        texts += r["start_with"]["once"] + r["start_with"]["daily"] + r["start_with"]["weekly"]
        n = [norm(t) for t in texts]
        assert len(n) == len(set(n)), [t for t in set(n) if n.count(t) > 1]
        for f in r["faults"]:
            assert f["facts"] and f["means"] and f["remedies"] and f["in_charge_of"]


def test_persona_remedies_not_alike():
    """no two persona remedies (any planet, any fault) overlap by more than half their words
    (the shared frame of a doctor's check-up does not count: the body parts differ by planet)"""
    import planet_persona as PP
    stop = set("a an the and or of to in for your you on with as at by be is it one each no not any from check ups doctor advises health".split())
    W = lambda t: {w for w in re.findall(r"[a-z]+", t.lower()) if w not in stop}
    items = [(p, ft, t) for p, d in PP.PERSONA.items() for ft, f in d["faults"].items() for t in f["remedies"].values()]
    for i, a in enumerate(items):
        for b in items[i + 1:]:
            A, B = W(a[2]), W(b[2])
            assert len(A & B) / max(1, len(A | B)) < 0.5, (a, b)


def test_fault_review_fixes():
    """independent review of the funnel, Dec 2026: classical detection and safety invariants on random charts"""
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
    import fault_funnel as FF
    import problem_reading as PR
    from datetime import datetime
    from domain_model import _context
    from scorecard import charts
    for b in charts(25, seed=11):
        ctx = _context(b, "2026-12-05")
        P = ctx["P"]
        for p in P:
            types = [t for t, _ in FF.detect(p, ctx)]
            owns = set(P[p].get("owns", []))
            if "hard_lord" in types:
                assert not owns & {1, 5, 9} and P[p]["F"] < 0, (p, owns)
                assert not (p in ("Sun", "Moon") and owns & {6, 8, 12} == {8})
            hard = {h for h in owns & {6, 8, 12} if not (h == 8 and p in ("Sun", "Moon"))}
            if hard and P[p]["house"] in (6, 8, 12) and 1 not in owns:
                assert "hard_lord" not in types and "hidden_house" not in types       # viparita
            for _, fact in FF.detect(p, ctx):
                for m in ("Rahu", "Ketu"):
                    assert f"aspected by {m}" not in fact                             # nodes count by conjunction only
                for m in [q for q in P if P[q].get("role") == "yogakaraka"]:
                    assert f"by {m}" not in fact                                      # a yogakaraka is not an afflicter
        r = PR.reading(b, ["mental_health", "marital_harmony", "children_conception", "money_income"], datetime(2026, 12, 5, 12),
                       text="feeling low", profile={"relation": "single"})
        for a in r["areas"]:
            if a["key"] in ("mental_health", "children_conception"):
                assert not a["causes"] and not a["faults"], a["key"]                  # care-only: no chart blame
        txt = " ".join(x["text"] for f in r["faults"] for x in f["remedies"]).lower()
        assert not re.search(r"sharp|driv|accident|injur", txt)                       # mind question asked
        assert not re.search(r"spouse|partner|wife|husband", txt)                     # not married
        fb = " ".join(" ".join(st["do"]) for st in r["start_with"]["fallback"]["stages"]).lower()
        assert "gold" not in fb


def test_fault_verification_fixes():
    """second review of the funnel: divorce wording, mental-health mapping, node conjunctions, debt, frequency"""
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
    import fault_funnel as FF
    import arbiter as AR
    import problem_reading as PR
    from datetime import datetime
    from domain_model import _context
    from scorecard import charts
    assert PR.resolve("mental health") == ["mental_health"]
    assert AR._freq({"text": "Donate blood if your doctor agrees"}) == "once"
    found_node = False
    for b in charts(25, seed=3):
        ctx = _context(b, "2026-12-05")
        for p in ctx["P"]:
            for m in ("Rahu", "Ketu"):
                if m != p and ctx["sign_of"][m] == ctx["sign_of"][p] and p not in ("Rahu", "Ketu"):
                    found_node = True
                    assert any(f"joined by {m}" in fact for _, fact in FF.detect(p, ctx)), (p, m)
        r = PR.reading(b, ["separation_divorce", "savings_retention"], datetime(2026, 12, 5, 12), profile={"relation": "married"})
        words = " ".join([x["text"] for f in r["faults"] for x in f["remedies"]] +
                         [e for f in r["faults"] for m in f["means"] for e in m["effects"] + [m["your_part"]]]).lower()
        assert not re.search(FF.SPOUSE, words), words
        assert not re.search(FF.DEBT, " ".join(x["text"] for f in r["faults"] for x in f["remedies"]).lower())
        fb = " ".join(" ".join(st["do"]) for st in r["start_with"]["fallback"]["stages"]).lower()
        assert "silver" not in fb and "gold" not in fb
    assert found_node


def test_traditional_layer_kept():
    """Owner rule: classical remedies (Rin Mochan, daan) must stay visible unless the client chose a secular plan."""
    import problem_reading as PR
    from datetime import datetime
    from chart import BirthData
    b = BirthData(1990, 10, 22, 6, 50, 5.5, 28.90, 76.61)
    r = PR.reading(b, ["debt_loans", "money_income"], datetime(2026, 12, 5), "male")
    debt = [a for a in r["areas"] if a["key"] == "debt_loans"][0]
    assert any("Rin Mochan" in x for x in debt["practice"])
    assert all(c.get("daan") for c in r["faults"])
    assert not any(c.get("is_lagna_lord") and "Give " in (c.get("daan") or "") for c in r["faults"])
    s = PR.reading(b, ["debt_loans"], datetime(2026, 12, 5), "male", profile={"preference": "secular"})
    assert not any(a["practice"] for a in s["areas"]) and not any(c.get("daan") for c in s["faults"])


def test_every_built_factor_has_a_report_decision():
    """Owner rule: nothing built may silently stay out of the client report."""
    import factors as F
    built = {f["id"] for f in F.FACTORS if f["status"] == "built"}
    assert not (built - F.IN_REPORT - set(F.NOT_IN_REPORT_ON_PURPOSE))
    assert F.IN_REPORT <= {f["id"] for f in F.FACTORS}


def test_extra_layers():
    """B1-B6: conditional dasha conditions, Kalachakra tables, Tajika, festivals, LK rules."""
    import extra_dashas as XD, festivals as FE
    from datetime import datetime
    # Shodashottari: Sun's hora in Shukla or Moon's hora in Krishna (vedicastrologer.org table; saravali)
    ctx = {"lagna_lon": 5.0, "lons": {"Sun": 100.0, "Moon": 120.0}, "lord_house": {}, "day_birth": True, "shukla": True}
    assert XD.conditions(ctx)["Shodashottari"]                       # Aries 5 deg: Sun's hora, Shukla
    ctx["shukla"] = False
    assert not XD.conditions(ctx)["Shodashottari"]
    for g in (XD.SAVYA1, XD.SAVYA2, XD.APA1, XD.APA2):
        assert sorted(sum(XD.YRS[x] for x in seq) for seq in g) == [83, 85, 86, 100]
    cal = FE.year_calendar(2026, start=datetime(2026, 11, 1), end=datetime(2026, 11, 12))
    assert any(x.get("festival", "").startswith("Diwali") and x["date"] == "2026-11-08" for x in cal)
