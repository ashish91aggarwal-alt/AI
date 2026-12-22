"""Tests for engine/remedy_path.py (18 Dec 2026). Fictional chart only."""
import os, sys, json
ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "engine"))
from chart import BirthData
import remedy_path as RP
import remedy_path_report as RR

fails = []
def check(n, ok, info=""):
    if not ok: fails.append(f"{n}: {info}")

b = BirthData(1990, 3, 14, 9, 20, 5.5, 26.9, 75.8)
d = RP.build(b, "2026-12-17")
check("sections", all(k in d for k in ("foresee", "wealth", "health")), list(d))
paths = d["foresee"] + d["wealth"] + d["health"]
need = ("chart", "mechanism", "channel", "steps", "expect", "check", "fallback")
for p in paths:
    check("fields " + p["planet"], all(p.get(k) for k in need), [k for k in need if not p.get(k)])
    check("mode " + p["planet"], p["mode"] in ("build", "settle"), p["mode"])
check("health care-only", all(any("doctor" in s["text"].lower() for s in p["steps"]) for p in d["health"]))
for p in d["foresee"]:
    w = p.get("window") or {}
    if w.get("start_remedy") and w.get("start"):
        check("remedy before window", w["start_remedy"] <= w["start"], w)
text = json.dumps({k: v for k, v in d.items() if k != "note"}).lower()
for bad in ("gemstone", "wear a ", "guarantee", "will surely", "death", "disease", "borrow money for", "loan for"):
    check("banned " + bad, bad not in text)
html = RR.render("Test Person", d, "2026-12-17")
check("week glance short", "Your week at a glance" in html and "give without keeping score" not in html.split("Your week at a glance")[1].split("</ul>")[0])
print("FAIL" if fails else "PASS", len(fails))
for f in fails: print(" ", f)
sys.exit(1 if fails else 0)
