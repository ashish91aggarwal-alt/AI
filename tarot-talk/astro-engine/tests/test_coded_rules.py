"""Tests for the full rule coding (engine/coded_eval.py, engine/coded_weigh.py), 17 Dec 2026.
Fictional birth data only."""
import os, sys, json, subprocess
ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "engine"))
from chart import BirthData, vedic_chart
import coded_eval as ce, coded_weigh as cw

fails = []
def check(n, ok, info=""):
    if not ok: fails.append(f"{n}: {info}")

# 1. every corpus rule is coded, no schema errors
out = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "rule_ledger.py")], capture_output=True, text=True).stdout
check("ledger", "38280 of 38280" in out or "(100.0%), schema errors 0" in out, out[-200:])

# 2. nadiamsa count: Vasudha is the 1st in a movable sign at 0 deg, in a fixed sign at 29d48', in a dual sign at 15 deg
check("vasudha movable", ce.nadiamsa_no(0 * 30 + 0.05) == 1)
check("vasudha fixed", ce.nadiamsa_no(1 * 30 + 29.9) == 1)
check("vasudha dual", ce.nadiamsa_no(2 * 30 + 15.05) == 1)
check("indra fixed", ce.nadiamsa_no(4 * 30 + 8.1) == ce.nadi_index()["Indra"])

# 3. atoms
c = ce.FullChart.from_vedic(vedic_chart(BirthData(1990, 3, 14, 9, 20, 5.5, 26.9, 75.8)), female=True, day_birth=True)
moon_nak = ce._nak(c.lon["Moon"])
check("in_nakshatra", ce.holds(c, [{"in_nakshatra": ["Moon", moon_nak]}]))
check("not", not ce.holds(c, [{"not": {"in_nakshatra": ["Moon", moon_nak]}}]))
check("female", ce.holds(c, [{"female": True}]))
check("karaka atma", ce.holds(c, [{"karaka": ["atma", c.karakas()[0]]}]))
d = c.lon["Sun"] % 30
check("degree_range", ce.holds(c, [{"degree_range": ["Sun", d - 0.01, d + 0.01]}]))
try:
    ce.holds(c, [{"in_varga": ["D150", "Lagna", "NoSuchName"]}]); check("unknown raises", False)
except ce.Unknown:
    pass

# 4. every chart rule gives True / False / None without crashing, and most are evaluable
n = unk = 0
for i, e in ce.coded(include_held=True).items():
    if e["domain"] in ce.CHART_DOMAINS:
        n += 1
        r = ce.evaluate(e, c)
        check("tri-state " + i, r in (True, False, None))
        unk += r is None
check("evaluable share", unk / n < 0.05, f"{unk}/{n} unknown")

# 5. conflict -> fallback, nothing dropped
r = cw.read_chart(c)
both = [k for k, v in r["traits"].items() if v.get("fallback")]
for k in both:
    v = r["traits"][k]
    check("fallback kept " + k, v["fallback"]["ids"] and v["primary"] and v["tone"] != v["fallback"]["tone"])
check("axes", "money" in r["axes"] and r["axes"]["money"]["lead"] in "+-")

# 6. weights: tier A outranks tier C at the same coder weight
check("tier order", cw.TIER_W["A"] > cw.TIER_W["B"] > cw.TIER_W["C"])

# 7. report pack: per-planet lines never repeat across planets; period rows exist; nudge capped at 0.3
import report_pack as RP, datetime
v = vedic_chart(BirthData(1990, 3, 14, 9, 20, 5.5, 26.9, 75.8))
x = RP._coded(v, "female", True, datetime.date(2026, 12, 17))
seen = [l["en"] for p in x["planets"].values() for l in p["lines"]]
check("no repeat across planets", len(seen) == len(set(seen)), seen)
check("periods", len(x["periods"]) >= 2)
check("no banned theme", not any("marri" in l.lower() or "child" in l.lower() for r in x["periods"] for l in [q["en"] for q in r["lines"]]))

print("FAIL" if fails else "PASS", len(fails))
for f in fails[:20]: print(" ", f)
sys.exit(1 if fails else 0)
