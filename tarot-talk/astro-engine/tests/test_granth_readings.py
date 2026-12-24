"""Granth readings and the ten other sides of a chart (engine/granth_readings.py, granth_remedies.views). Sample chart: 1 Jan 2000, noon, Delhi."""
import os, sys
import pytest
HERE = os.path.dirname(os.path.abspath(__file__))
for p in ("engine", "rules", "../padmini"):
    sys.path.insert(0, os.path.join(HERE, "..", p))
import granth_readings as GD  # noqa: E402
import granth_remedies as G  # noqa: E402
import nakshatra_lore as NL  # noqa: E402
from chart import BirthData  # noqa: E402

BAL = {p: {"need": 1.0, "prayer_ok": p != "Saturn", "daan_ok": False, "borderline": False} for p in G.NINE}


@pytest.fixture(scope="module")
def out():
    return GD.read(BirthData(2000, 1, 1, 12, 0, 5.5, 28.61, 77.21), None, "Jupiter", "Mercury")


def _views(**k):
    by = G.weigh({p: i + 1 for i, p in enumerate(G.NINE)}, BAL, {}, ("Jupiter", "Mercury"), {p: [] for p in G.NINE})
    return G.views(by, BAL, **k)


def test_every_row_has_verse_text_weight_and_nothing_private(out):
    rows = [x for p in out["planets"].values() for x in p["rows"]] + out["lagna"] + out["combinations"] + out["period"]
    assert len(rows) > 50
    for r in rows:
        assert r["ref"] and r["text"] and r["cause"] and 0 < r["weight"] <= 100
        assert not GD.CUT.search(r["text"]), r["text"]
    assert GD.summary(out)["total"] == len(rows)


def test_a_cut_clause_never_turns_the_meaning_round():
    text, cut = GD._clean("Without spouse, children and wealth")
    assert cut and "wealth" not in (text or "").lower()
    text, cut = GD._clean("Rich, ailments, generous")
    assert cut and "Rich" in text and "generous" in text and "ailment" not in text


def test_accident_and_maraka_clauses_are_cut():
    assert GD._clean("Fickle, accidents in water, argumentative") == ("Fickle, argumentative", True)
    assert "maraka" not in GD._clean("Hard periods; planets with maraka lords in the 2nd")[0]


def test_star_days_follow_the_nine_star_rule_of_the_verse():
    rows = NL.navatara(13)["rows"]
    step = _views(tara=rows)["birth_day"]["rows"][0]["step"]
    third = next(r for r in rows if r["tara_no"] == 3)["nakshatras"]
    assert third[0] in step and f"first third of {third[1]}" in step and third[2] not in step


def test_transit_worship_follows_the_balance():
    v = _views(adverse=["Jupiter", "Saturn"])["gochar"]["rows"]
    st = {r["id"]: r["status"] for r in v}
    assert st["view:gochar:worship:Jupiter"] == "allowed" and st["view:gochar:worship:Saturn"] == "held"
    assert all(r["ref"].startswith("Prasna Marga 22.") for r in v)
    assert _views()["gochar"]["none"]


def test_pitri_rin_step_only_when_the_sign_is_there_and_gifts_are_held():
    assert _views()["lal_kitab"]["rows"] == []
    r = _views(rins=["Pitri rin (ancestors)"])["lal_kitab"]["rows"][0]
    assert r["status"] == "held" and r["ref"] == "Lal Kitab 1952 p.135" and r["parts"]["source"] == 0.7


def test_sides_without_a_remedy_say_so():
    v = _views()
    for k in ("combinations", "divisional", "jaimini", "birth_day"):
        assert v[k]["none"] and not v[k]["rows"]


def test_the_gate_wants_every_side_and_verses_that_are_named():
    import padmini_build as B
    row = {"id": "x1", "ref": "BPHS 24.13", "text": "t", "weight": 50}
    data = {"meta": {"data_version": 4}, "cards": {p: {"granth_remedies": []} for p in G.NINE},
            "granth_readings": {"planets": {p: {"rows": []} for p in G.NINE} | {"Sun": {"rows": [row]}}, "lagna": [], "combinations": [], "period": [], "views": {}, "view_remedies": {}}}
    item = {"kind": "strength", "title": "t", "notice": "a b c d e f", "cause": "a b c d e f", "rule": "Phaladeepika 6.4 says a b c d", "verses": ["x1"]}
    err = B.check_readings(data, {"planets": [{"planet": "Sun", "items": []}], "views": [{"view": "lagna", "items": [item]}]})
    assert any("granth_says" in e for e in err)
    assert any("view 'gochar' has no item" in e for e in err) and not any("view 'lagna' has no item" in e for e in err)
    assert any("does not name BPHS 24.13" in e for e in err)


def test_ranked_list_is_every_remedy_by_score_with_its_issues():
    import padmini_build as B
    row = lambda i, w, kind="prayer", st="allowed": {"id": i, "step": f"step {i}", "ref": "BPHS 1.1", "weight": w, "kind": kind, "status": st, "held_why": "not now"}
    cards = {p: {"granth_remedies": []} for p in G.NINE}
    cards["Mars"]["granth_remedies"] = [row("a", 80), row("b", 60), row("g", 70, "daan", "held")]
    cards["Ketu"]["granth_remedies"] = [row("k", 30)]
    it = lambda t: {"kind": "problem", "title": t, "granth": ["a"], "acts": [{"id": "a", "when": "now"}]}
    o = [x for x in B.ranked_remedies({"cards": cards}, {"planets": [{"planet": "Mars", "items": [it("first")]}, {"planet": "Sun", "items": [it("second")]}]}) if x.startswith("| ") and x[2].isdigit()]
    assert [x.split(" | ")[2] for x in o] == ["80", "70", "60", "30"]
    assert "First (Mars) • Second (Sun)" in o[0] and "In your plan now" in o[0]
    assert "Same issues as no. 1" in o[1] and "Held back: not now" in o[1] and "a swap, not an extra" in o[2]
    assert "No problem in this report needs it" in o[3]


def test_life_span_parentage_and_childlessness_never_reach_a_client():
    """24 Dec 2026: these came through on a second chart"""
    for t in ("Life 30 or 32", "Life of 20 to 32 years", "Text claims a father other than the husband", "No offspring", "Insanity", "Robber",
              "The father passes away young", "Son is hostile toward the native", "Loss of kin, family distress"):
        assert not GD._clean(t)[0] or t.startswith("Loss"), t
    assert "kin" not in GD._clean("Loss of kin, family distress")[0]
    assert GD.SORTS.search("Benefic in 6th): rivals subdued") and not GD.SORTS.search("Rich (in old age), kind")


def test_a_pressing_planet_is_never_said_to_help():
    """24 Dec 2026: a calmed planet with light pressure was held with 'it already helps this chart'"""
    base = {"borderline": False, "flags": [], "why": []}
    assert "helps" not in G._held({**base, "action": "calm"})
    assert "life areas" in G._held({**base, "action": "protect", "flags": ["cross_area_block"]})
    assert G._held({**base, "action": "strengthen", "flags": ["friend_enemy"], "why": ["x; the larger need keeps the prayer"]}).startswith("x;")
    assert "already helps" in G._held({**base, "action": "protect"})


def test_a_womans_report_says_spouse_and_hides_sons_and_unweighed_acts():
    r = GD._for_her({"text": "Wealth through wife", "cause": "female: True; Mars in the 4th house"})
    assert r["text"] == "Wealth through spouse" and r["cause"].startswith("a verse for women")
    assert GD._clean("Wealthy, has sons")[0] == "Wealthy"
    assert GD.ACT_REF.search("Lal Kitab 1941, p.322 Rahu-Sun remedy") and not GD.ACT_REF.search("Lal Kitab 1941, Rahu in house 3")
