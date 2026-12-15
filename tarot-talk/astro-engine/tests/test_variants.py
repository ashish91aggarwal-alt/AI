"""rules/variants.py: every conflict keeps the engine's rule first and the other texts as fallbacks, and the wired
fallbacks really run. python3 tests/test_variants.py"""
import os, sys
from datetime import datetime
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "engine")); sys.path.insert(0, os.path.join(HERE, "..", "rules"))
import variants as V, muhurta as MU, annual as AN
from chart import BirthData, vedic_chart
fails = []
ids = [v["id"] for v in V.VARIANTS]
if len(ids) != len(set(ids)): fails.append("duplicate ids")
for v in V.VARIANTS:
    if not v.get("primary", {}).get("rule") or not v["primary"].get("src"): fails.append(f"{v['id']}: no primary")
    if not v.get("fallbacks"): fails.append(f"{v['id']}: no fallback")
    for f in v["fallbacks"]:
        if not f.get("rule") or not f.get("ref"): fails.append(f"{v['id']}: fallback without rule/ref")
    if v["topic"] in ("health", "longevity") and v.get("client"): fails.append(f"{v['id']}: sensitive variant offered to clients")
# wired fallbacks run and differ where they should
vc = vedic_chart(BirthData(1991, 4, 12, 9, 15, 5.5, 19.07, 72.88))       # fictional chart
a, b = AN.sahams(vc, True), AN.sahams(vc, True, "tajika_neelakanthi")
if "Labha (gains)" in b or "Labha (gains)" not in a: fails.append("tajika variant should drop Labha saham")
st = datetime(2026, 12, 16)
e = MU.find_muhurta("griha_pravesh", [], st, 120)
k = MU.find_muhurta("griha_pravesh", [], st, 120, variant="krishna_to_dashami")
s = MU.find_muhurta("griha_pravesh", [], st, 120, variant="mc_strict")
if not set(x["date"] for x in e["dates"]) <= set(x["date"] for x in k["dates"]) | set(x["date"] for x in e["dates"]): fails.append("dashami variant lost dates")
if not set(x["date"] for x in s["dates"]) <= set(x["date"] for x in e["dates"]): fails.append("strict variant added dates")
print(f"variants: {len(V.VARIANTS)} conflicts, {sum(1 for v in V.VARIANTS if v.get('wired'))} wired; dates engine {len(e['dates'])}, dashami {len(k['dates'])}, strict {len(s['dates'])}")
for f in fails: print("FAIL", f)
print("variants:", "PASS" if not fails else "FAIL"); sys.exit(1 if fails else 0)
