"""Granth remedies, weighed (engine/granth_remedies.py) and the padmini gate that makes them the solution (owner, 23 Dec 2026).
Fictional placements only."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
for p in ("engine", "rules", "../padmini"):
    sys.path.insert(0, os.path.join(HERE, "..", p))
import corpus_loader as CL  # noqa: E402
import granth_remedies as G  # noqa: E402
import padmini_build as B  # noqa: E402

HOUSE = {p: i + 1 for i, p in enumerate(G.NINE)}
OWNS = {p: [] for p in G.NINE}


def bal(**k):
    d = {p: {"need": 0.0, "prayer_ok": False, "daan_ok": False, "borderline": False} for p in G.NINE}
    for p, v in k.items():
        d[p].update(v)
    return d


def weigh(b=None, faults=None, period=("Jupiter", "Mercury"), house=None, owns=None):
    return G.weigh(house or HOUSE, b or bal(Mars={"need": 3.0, "prayer_ok": True}), faults or {}, period, owns or OWNS)


def test_every_corpus_row_is_the_books_own_text_and_verse():
    by = {r["id"]: r for r in CL.load_all()}
    rows = [x for v in weigh().values() for x in v if x["src"] == "corpus"]
    assert len(rows) > 20
    assert not any("retelling" in x["ref"] for v in weigh().values() for x in v)
    for x in rows:
        r = by[x["id"]]
        assert x["step"] in r["content"] and r["advise"] and not CL.gate_hits(r)
        assert x["ref"].split(",")[0].split(" (")[0] in r["ref"]


def test_weight_is_its_parts_and_need_raises_it():
    a, b = weigh(), weigh(bal(Mars={"need": 0.0, "prayer_ok": True}))
    for x in a["Mars"]:
        q = x["parts"]
        assert abs(x["weight"] - 100 * q["call"] * q["source"] * q["fit"] * q["agree"] / 1.2) <= 0.51 and 0 <= x["weight"] <= 100
    assert a["Mars"][0]["weight"] > b["Mars"][0]["weight"]
    assert [x["weight"] for x in a["Mars"]] == sorted((x["weight"] for x in a["Mars"]), reverse=True)


def test_balance_decides_allowed_never_the_weight():
    r = weigh()
    assert all(x["status"] == "held" and x["held_why"] for x in r["Saturn"] if x["kind"] in ("prayer", "vow", "daan"))
    assert any(x["status"] == "allowed" for x in r["Mars"] if x["kind"] == "prayer")
    assert all(x["status"] == "held" for v in r.values() for x in v if x["kind"] == "daan")


def test_lal_kitab_only_for_the_house_the_planet_sits_in():
    sat4 = weigh(house=dict(HOUSE, Saturn=4))["Saturn"]
    sat7 = weigh(house=dict(HOUSE, Saturn=7))["Saturn"]
    assert any(x["id"] == "lal_kitab_1941_a_saturn_27" for x in sat4) and not any(x["id"] == "lal_kitab_1941_a_saturn_27" for x in sat7)


def test_period_remedy_is_weaker_when_the_verse_condition_fails():
    get = lambda o: next(x for x in weigh(owns=dict(OWNS, Mercury=o))["Mercury"] if x["id"] == "bphs_w5b_56_19")  # noqa: E731
    assert get([9, 12])["parts"]["fit"] == 0.5 and get([2, 5])["parts"]["fit"] == 1.0
    assert not any(x["id"].startswith("bphs_w5b") for v in weigh(period=None).values() for x in v)


def _gate(**item):
    data = {"cards": {p: {"granth_remedies": v} for p, v in weigh().items()}}
    it = {"kind": "problem", "title": "t", "solution": "", "acts": [], **item}
    return [e for e in B.check_granth(data, {"planets": [{"planet": "Mars", "items": [it]}]})]


def test_gate_refuses_a_habit_as_the_solution():
    errs = _gate(solution="Move a fixed share to a savings account each month.", acts=[{"type": "money", "name": "savings", "when": "now"}])
    assert any("needs 'granth'" in e for e in errs) and any("no granth remedy 'id'" in e for e in errs)


def test_gate_wants_the_verse_the_right_weight_and_the_heaviest():
    top = weigh()["Mars"][0]
    act = [{"type": top["kind"], "id": top["id"], "name": "Mars mantra", "when": "now"}]
    good = f"Worship Mars (Yajnavalkya Smriti 1.300-301, weight {top['weight']})."
    assert _gate(granth=[top["id"]], acts=act, solution=good) == []
    assert any("does not name the verse" in e for e in _gate(granth=[top["id"]], acts=act, solution="Worship Mars."))
    assert any("weight 99" in e for e in _gate(granth=[top["id"]], acts=act, solution=good.replace(str(top["weight"]), "99")))
    assert any("heaviest allowed" in e for e in _gate(granth_none="the books give nothing that fits this one", solution="none"))


def test_gate_refuses_a_held_remedy_and_hiding_the_hold():
    s = next(x for x in weigh()["Saturn"] if x["id"] == "navagraha_stotras_saturn_26")
    e = _gate(granth=[s["id"]], solution="Recite it (Padma Purana Uttara Khanda 33.28-38).", acts=[{"type": "prayer", "id": s["id"], "planet": "Saturn", "name": "x", "when": "now"}])
    assert any("does not say so" in x for x in e) and any("holds back" in x for x in e)
