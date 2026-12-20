"""Tests for engine/life_story.py (17 Dec 2026). Fictional chart and story only."""
import os, sys
ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "engine"))
from chart import BirthData
import life_story as LS

fails = []
def check(n, ok, info=""):
    if not ok: fails.append(f"{n}: {info}")

b = BirthData(1990, 3, 14, 9, 20, 5.5, 26.9, 75.8)
ev = LS.parse_story("2015-2019 | partnership business | jewellery shop | closed, debt\nnonsense line\n2021 | job | accounts | ok")
check("parse", len(ev) == 2 and ev[0]["from"] == 2015 and ev[0]["to"] == 2019, ev)
r = LS.read(b, "2015-2019 | partnership business | jewellery shop | closed, debt", "2026-12-17", debt=True)
check("past", len(r["past"]) == 1 and r["past"][0]["period"])
check("jobs", r["jobs"]["pick"] and all(j["roles"] for j in r["jobs"]["pick"]))
check("no speculation", not any("trading" in j["line"].lower() or "lending" in j["line"].lower() for j in r["jobs"]["pick"]))
check("who", r["who"]["who"] and r["who"]["channel"])
check("dates ordered", [d["start"] for d in r["dates"]] == sorted(d["start"] for d in r["dates"]) and r["dates"][0]["end"] > "2026-12-17")
words = " ".join(d["en"] for d in r["dates"]).lower() + " " + r["who"]["who"].lower()
check("no guarantee words", not any(w in words for w in ("will surely", "guarantee", "definitely", "death", "disease")))
print("FAIL" if fails else "PASS", len(fails))
for f in fails: print(" ", f)
sys.exit(1 if fails else 0)
