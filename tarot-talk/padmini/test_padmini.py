"""Gate tests: python -m pytest tarot-talk/padmini/test_padmini.py (needs pyswisseph; builds the data once)."""
import copy, json, os, subprocess, sys, tempfile
import pytest

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import padmini_build as B  # noqa: E402

# The worked example is a real client's chart, so it lives in the private project files, not in this public repo.
EX = os.environ.get("PADMINI_EXAMPLE", "/mnt/project-files/padmini/examples/ashish_2026-12-20.chains.json")
if not os.path.exists(EX):
    pytest.skip("private worked example not available (set PADMINI_EXAMPLE)", allow_module_level=True)
ARGS = json.load(open(EX))["meta"]["data_args"]


@pytest.fixture(scope="module")
def data():
    out = os.path.join(tempfile.mkdtemp(), "d.json")
    subprocess.check_call([sys.executable, os.path.join(HERE, "padmini_data.py"), *ARGS, "--out", out], stdout=subprocess.DEVNULL)
    return json.load(open(out))


@pytest.fixture
def ch():
    return json.load(open(EX))


def _sec(ch, p):
    return next(s for s in ch["planets"] if s["planet"] == p)


def test_example_passes(data, ch):
    assert B.check(data, ch)[0] == []


def test_data_is_deterministic(data):
    out = os.path.join(tempfile.mkdtemp(), "d2.json")
    subprocess.check_call([sys.executable, os.path.join(HERE, "padmini_data.py"), *ARGS, "--out", out], stdout=subprocess.DEVNULL)
    assert json.load(open(out)) == data


def test_prayer_for_borderline_planet_fails(data, ch):
    _sec(ch, "Venus")["items"][0]["acts"].append({"type": "prayer", "name": "Sri Suktam", "when": "now"})
    assert any("prayer_ok=false" in e for e in B.check(data, ch)[0])


def test_third_prayer_fails(data, ch):
    _sec(ch, "Jupiter")["items"][0]["acts"].append({"type": "prayer", "name": "Guru mantra", "when": "now"})
    assert any("B7" in e for e in B.check(data, ch)[0])


def test_gem_and_daan_fail(data, ch):
    _sec(ch, "Saturn")["items"][0]["acts"] += [{"type": "gem", "name": "blue sapphire", "when": "now"},
                                               {"type": "daan", "name": "mustard oil", "when": "now"}]
    errs = B.check(data, ch)[0]
    assert any("gem offered" in e for e in errs) and any("daan for Saturn" in e for e in errs)


def test_short_chain_fails(data, ch):
    _sec(ch, "Mercury")["items"][0]["helps"] = "it helps"
    assert any("How it helps" in e for e in B.check(data, ch)[0])


def test_missing_finding_fails(data, ch):
    s = _sec(ch, "Mercury"); s["items"] = [it for it in s["items"] if "wealth:retention" not in it.get("covers", [])]
    assert any("wealth:retention" in e for e in B.check(data, ch)[0])


def test_wrong_strength_number_fails(data, ch):
    s = _sec(ch, "Saturn"); s["summary"] = s["summary"].replace("1.58", "1.85")
    assert any("engine S is 1.58" in e for e in B.check(data, ch)[0])


def test_missing_planet_fails(data, ch):
    ch["planets"] = [s for s in ch["planets"] if s["planet"] != "Rahu"]
    assert any(e.startswith("Rahu: no section") for e in B.check(data, ch)[0])


def test_undeclared_personal_fact_fails(data, ch):
    _sec(ch, "Mercury")["items"][0]["solution"] += " Do one tarot reading a day."
    _sec(ch, "Mercury")["items"][0].pop("uses_context", None)
    assert any("not from the chart" in e for e in B.check(data, ch)[0])


def test_context_without_source_fails(data, ch):
    ch["context"] = [{"fact": "runs a business"}]
    assert any("needs 'fact' and 'source'" in e for e in B.check(data, ch)[0])


def test_scaffold_places_every_finding_and_blocks_until_filled(data):
    sk = B.scaffold(data)
    placed = {c for s in sk["planets"] for it in s["items"] for c in it.get("covers", [])} | set(sk["_place_me"])
    assert placed == set(B.coverage_targets(data))
    assert [s["planet"] for s in sk["planets"]] and len(sk["planets"]) == 9
    assert "TODO" not in json.dumps({k: v for k, v in sk.items() if k == "context"})
    assert any("TODO placeholders" in e for e in B.check(data, sk)[0])


def test_connected_layer_is_required_for_new_chains(data):
    """padmini-data 2 (21 Dec 2026): remedy paths, BPHS 24 lord verses and birth shanti must be covered in new reports."""
    assert data["meta"]["tool"].startswith("padmini-data 4") and data["connected"]["remedy_paths"]
    new = B.coverage_targets(data, {"meta": {"data_version": 2}})
    old = B.coverage_targets(data, {})
    assert any(k.startswith("path:") for k in new) and any(k.startswith("lordverse:") for k in new)
    assert not any(k.startswith(("path:", "lordverse:", "shanti:")) for k in old)
    sk = B.scaffold(data)
    assert sk["meta"]["data_version"] == 4
    placed = {c for s in sk["planets"] for it in s["items"] for c in it.get("covers", [])} | set(sk["_place_me"])
    assert set(new) <= placed


def test_every_ranked_remedy_has_time_mark_start_and_procedure(data):
    """Owner, 24 Dec 2026: important time, safe to continue, start muhurta and procedure for each remedy."""
    ch = B.scaffold(data); G = {**B.granth_index(data), **B.view_rows(data)}
    assert set(data["remedy_calendar"]) == set(G)
    text = "\n".join(B.ranked_remedies(data, ch))
    allowed = sum(r["status"] == "allowed" for r in G.values())
    count = lambda s: text.count(f"- **{s}")
    assert count("Safe to continue?**") == count("Important time:**") == len(G)
    assert count("Start muhurta:**") == count("Procedure:**") == allowed
    assert count("Safe to continue?** No, do not start now.") == len(G) - allowed
