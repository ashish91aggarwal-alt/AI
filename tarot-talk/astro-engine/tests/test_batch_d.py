"""Batch D of the remedy handover (Dec 2026): inputs (tried remedies, habits overdone, money control), practical-money
safety, version stamp, consented anonymous outcome store. T1 is a fictional test client. Run: python3 tests/test_batch_d.py"""
import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime

HERE = os.path.dirname(__file__)
ENG = os.path.join(HERE, "..", "engine")
sys.path.insert(0, ENG)
sys.path.insert(0, os.path.join(HERE, "..", "rules"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "kundli-report", "intake"))
import problem_reading as PR                                        # noqa: E402
import plan_safety as PS                                            # noqa: E402
import outcomes as OC                                               # noqa: E402
import intake_to_args as IA                                         # noqa: E402
from chart import BirthData                                         # noqa: E402

T1 = BirthData(1988, 3, 14, 10, 20, 5.5, 26.91, 75.79)
TODAY = datetime(2026, 12, 7, 12)
KR = os.path.join(HERE, "..", "..", "kundli-report")
BASE = ["--date", "1988-03-14", "--time", "10:20", "--lat", "26.91", "--lon", "75.79", "--tz", "5.5", "--gender", "female",
        "--relation", "married", "--debt", "no", "--today", "2026-12-07", "--problems", "money not saving, income stuck"]


def cli(extra, env=None):
    r = subprocess.run([sys.executable, os.path.join(ENG, "problem_reading.py")] + BASE + extra + ["--json"], capture_output=True, text=True,
                       env=dict(os.environ, **(env or {})), check=True)
    return json.loads(r.stdout)


def test_d1_overdo_reaches_balance():
    o = cli(["--overdo", "shopping"])                      # her words say nothing about shopping; the intake tick does
    assert o["balance"]["Venus"]["excess"] == ["shopping"]
    assert not cli([])["balance"]["Venus"]["excess"]


def test_d1_tried_remedies_weighed():
    dec = {"Jupiter": {"action": "calm", "daan_ok": False}, "Venus": {"action": "channel", "excess": ["shopping"]}}
    tr = {t["text"]: t["verdict"] for t in PS.weigh_tried(T1, [{"text": "wear yellow sapphire", "result": "no change"},
                                                              {"text": "donate chana dal on thursday", "result": "no change"},
                                                              {"text": "Hanuman chalisa on tuesday", "result": "helped"},
                                                              {"text": "Shani mantra on saturday", "result": "worse"}],
                                                       ["savings_retention"], TODAY, dec)}
    assert "never suggest gems" in tr["wear yellow sapphire"]
    assert "prayer only" in tr["donate chana dal on thursday"]
    assert "may keep it" in tr["Hanuman chalisa on tuesday"] or "talk it over with Sakshi" in tr["Hanuman chalisa on tuesday"]
    assert "stop it" not in tr["Hanuman chalisa on tuesday"]                # something she says helped is never a bare stop
    assert "felt worse" in tr["Shani mantra on saturday"]
    assert IA._tried("Hanuman Chalisa on Tuesdays - helped\nwore a pukhraj (no change)\nfast on Mondays: felt worse") == [
        ("Hanuman Chalisa on Tuesdays", "helped"), ("wore a pukhraj", "no change"), ("fast on Mondays", "worse")]
    # review D: negations first, whole words, Hinglish and Hindi
    assert IA._tried("Sri Suktam - not much help")[0][1] == "no change"
    assert IA._tried("went to Badrinath - helped")[0][1] == "helped"
    assert IA._tried("Shani mantra - koi fark nahi")[0][1] == "no change"
    assert IA._tried("Hanuman Chalisa - fayda hua")[0][1] == "helped"
    assert [r for _, r in IA._tried("Hanuman Chalisa, helped; Sri Suktam, no change")] == ["helped", "no change"]
    assert PS.PURPOSE["marital_harmony"] == "marital_discord" and PS.PURPOSE["family_harmony"] == "family_peace"


def test_d2_money_safety():
    o = cli([])
    sw = o["start_with"]
    allx = sw["once"] + sw["daily"] + sw["weekly"]
    for x in allx:
        if PS.TRANSFER.search(x):
            assert PS.BUFFER.search(x), x                     # a transfer always sits behind the buffer
    assert PS.NEVER_BORROW in sw["fallback"]["never"]
    txt = json.dumps(sw["fallback"])
    assert "Financial Literacy Centre" in txt and "qualified financial planner" not in txt
    nc = cli(["--money-control", "no"])
    assert PS.MONEY_CONTROL_LINE not in nc["must"]                         # never printed for the client (an abuser may read it)
    assert nc["start_with"]["money_control_note"]
    nsw = nc["start_with"]
    assert not any(PS.TRANSFER.search(x) for x in nsw["once"] + nsw["daily"] + nsw["weekly"])
    assert any("decide on this money yourself" in x["why"] for x in nsw["later"])


def test_d3_version_stamp():
    v = PS.version()
    assert v["engine"] == PS.ENGINE_VERSION and re.match(r"^([0-9a-f]{7,}|unknown)(\+local)?$", v["git"])
    o = cli([])
    assert o["version"]["engine"] == PS.ENGINE_VERSION
    eng = open(os.path.join(KR, "dist", "kundli_engine.js"), encoding="utf-8").read()
    assert "const BUILD_INFO = " in eng and PS.ENGINE_VERSION in eng


def test_d4_outcome_store():
    d = tempfile.mkdtemp()
    os.environ["TT_OUTCOMES_DIR"] = d
    try:
        link = os.path.join(tempfile.mkdtemp(), "link")
        os.symlink(os.path.abspath(os.path.join(HERE, "..")), link)
        for bad in (os.path.join(HERE, ".."), os.path.join(link, "x_outcomes")):     # inside the public repo, also via a symlink
            os.environ["TT_OUTCOMES_DIR"] = bad
            try:
                OC.store_dir(); assert False, "store inside the repo was allowed: " + bad
            except RuntimeError:
                pass
        assert not os.path.exists(os.path.join(HERE, "..", "x_outcomes"))
        os.environ["TT_OUTCOMES_DIR"] = d
        o = cli(["--consent-outcomes", "yes"], {"TT_OUTCOMES_DIR": d})
        assert re.match(r"^TT-[A-Z2-9]{6}$", o["plan_code"])
        rec = json.loads(open(os.path.join(d, "plans.jsonl")).read().splitlines()[0])
        flat = json.dumps(rec)
        assert not re.search(r"1988|10:20|26\.91|75\.79|T1 Test|shopping and comfort", flat), flat       # no birth details, no words
        assert {"lagna", "moon", "md", "ad", "areas", "remedies"} <= set(rec["pattern"])
        assert "plan_code" not in cli([], {"TT_OUTCOMES_DIR": d})                                       # no consent, no code
        c = IA.checkin({"Plan code": o["plan_code"].lower(), "Day of check-in": "30", "Scores on day 1 (0-10, one per worry)": "7, 6",
                        "Scores now (0-10, one per worry)": "5, 5", "Days you did your steps (since you started)": "24",
                        "Anonymous numbers": "You may use these scores"})
        assert c["code"] == o["plan_code"] and c["done"] == 0.8
        assert IA.checkin({"Plan code": "TT-X", "Scores on day 1 (0-10, one per worry)": "7"}) is None             # no consent
        assert not OC.record_checkin(c["code"], c["day"], c["before"], c["after"], c["done"], c["measure"])   # consent is explicit
        OC.record_checkin(c["code"], c["day"], c["before"], c["after"], c["done"], c["measure"], consent=True)
        s = OC.summary()
        assert s and all(v["n"] == 1 and v["mean_change"] == -1.5 for v in s.values()), s
    finally:
        os.environ.pop("TT_OUTCOMES_DIR", None)


def test_d_client_copy():
    d = tempfile.mkdtemp()
    out = os.path.join(d, "t1.txt")
    subprocess.run(["node", os.path.join(KR, "dist", "make_report.js"), "--name", "T1 Test", "--work", "job",
                    "--notes", "salary finishes by month end", "--money-control", "no", "--consent-outcomes", "yes",
                    "--tried", "wear yellow sapphire|no change", "--format", "text", "--out", out] + BASE,
                   check=True, capture_output=True, env=dict(os.environ, TT_OUTCOMES_DIR=d))
    t = open(out, encoding="utf-8").read()
    g = open(out.replace(".txt", " (Sakshi guide).txt"), encoding="utf-8").read()
    p1 = t.split("# Part 2")[0]
    assert "Women Helpline 181" not in p1 and "someone else decides" not in p1          # her answer never printed for the client
    assert "Your plan code: TT-" in p1 and "Report version " + PS.ENGINE_VERSION in p1
    assert "Report version" in g and "already tried" in g and "never suggest gems" in g and "someone else decides their money" in g
    assert "qualified adviser" not in t + g and "qualified financial planner" not in t + g


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f()
            print("ok", n)
