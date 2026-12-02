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
check("root-planet remedy beats off-target one", e1["score_out_of_100"] > e2["score_out_of_100"], (e1["score_out_of_100"], e2["score_out_of_100"]))
e3 = evaluate(b, "Yellow sapphire ring index finger", "karz debt", t)
check("gem of harmful planet scores negative", e3["score_out_of_100"] < 0, e3["score_out_of_100"])
e4 = evaluate(b, "Emerald ring little finger", "business", t)
e5 = evaluate(b, "Jade ring little finger", "business", t)
check("substitute weaker than main gem", e5["score_out_of_100"] < e4["score_out_of_100"])
for e in (e1, e2, e3, e4, e5):
    check("score in range", -100 <= e["score_out_of_100"] <= 100)
print("FAILURES:" if fails else "ALL CHECKS PASSED")
for f in fails: print(" -", f)
sys.exit(1 if fails else 0)
