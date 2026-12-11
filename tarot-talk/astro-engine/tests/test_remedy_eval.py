"""Remedy evaluator tests (owner's chart as fixture)."""
import os, sys
from datetime import datetime
ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "engine")); sys.path.insert(0, os.path.join(ROOT, "rules"))
from chart import BirthData
from remedy_eval import evaluate, parse
import remedy_ontology as O
fails = []
def check(n, ok, info=""):
    if not ok: fails.append(f"{n}: {info}")
for table in (O.SUBSTANCE, O.RECIPIENT, O.TREE):
    for k, (v, tier, src) in table.items():
        check("weights sum 1", abs(sum(v.values()) - 1) < 1e-9, k)
        check("tier valid", tier in ("A", "B", "C"), k)
p = parse("Jade in gold ring")
check("gold is setting not remedy", p["gems"] == ["jade"] and "gold" not in p["substances"], p)
p = parse("Feed jaggery to bull on every tuesday")
check("parse feed", "feed" in p["actions"] and "jaggery" in p["substances"] and "bull" in p["recipients"] and "Mars" in p["days"], p)
b = BirthData(2000, 1, 1, 12, 0, 5.5, 28.6139, 77.2090)
t = datetime(2026, 12, 2, 12)
e1 = evaluate(b, "Donate chana dal and turmeric on thursday", "karz debt", t)
e2 = evaluate(b, "Feed jaggery to bull on every tuesday", "karz debt", t)
# The root blocker comes from the chart, so the test asks the engine which planet it is
# and checks that a remedy aimed at it beats both off-target remedies.
ROOT_REMEDY = {"Saturn": "Donate black sesame and mustard oil on saturday", "Jupiter": "Donate chana dal and turmeric on thursday",
               "Mars": "Feed jaggery to bull on every tuesday", "Sun": "Donate wheat and jaggery on sunday",
               "Moon": "Donate rice and milk on monday", "Mercury": "Feed green grass to cow on wednesday",
               "Venus": "Donate white sweets and curd on friday", "Rahu": "Donate black blanket on saturday",
               "Ketu": "Feed dogs on saturday"}
root = e1["root_blocker_for_purpose"]
er = evaluate(b, ROOT_REMEDY[root], "karz debt", t)
check("root-planet remedy addresses the root", er["addresses_root_blocker"], er)
check("root-planet remedy beats off-target ones", er["score_out_of_100"] > max(e1["score_out_of_100"], e2["score_out_of_100"]),
      (root, er["score_out_of_100"], e1["score_out_of_100"], e2["score_out_of_100"]))
# A gem's score must follow its planet's benefit: harmful planet -> negative, helpful -> not negative.
GEMS = {"Sun": "Ruby ring ring finger", "Moon": "Pearl ring little finger", "Mars": "Red coral ring ring finger",
        "Jupiter": "Yellow sapphire ring index finger", "Venus": "Diamond ring", "Saturn": "Blue sapphire ring middle finger",
        "Mercury": "Emerald ring little finger"}
harmful = 0
for pl, txt in GEMS.items():
    e = evaluate(b, txt, "karz debt", t)
    ben = e["per_planet_benefit"].get(pl, 0)
    if ben < -0.3:
        harmful += 1
        check("gem of harmful planet scores negative", e["score_out_of_100"] < 0, (pl, e["score_out_of_100"]))
    if ben > 0.3:
        check("gem of helpful planet not negative", e["score_out_of_100"] >= 0, (pl, e["score_out_of_100"]))
check("fixture has at least one harmful gem", harmful > 0)
e3 = evaluate(b, "Yellow sapphire ring index finger", "karz debt", t)
e4 = evaluate(b, "Emerald ring little finger", "business", t)
e5 = evaluate(b, "Jade ring little finger", "business", t)
check("substitute weaker than main gem (either sign)", abs(e5["score_out_of_100"]) < abs(e4["score_out_of_100"]),
      (e5["score_out_of_100"], e4["score_out_of_100"]))
for e in (e1, e2, e3, e4, e5):
    check("score in range", -100 <= e["score_out_of_100"] <= 100)
print("FAILURES:" if fails else "ALL CHECKS PASSED")
for f in fails: print(" -", f)
sys.exit(1 if fails else 0)
