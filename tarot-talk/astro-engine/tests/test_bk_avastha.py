"""Bhava Kutuhalam second reading (engine/bk_avastha.py), 21 Dec 2026. Fictional birth data only."""
import os, sys, json, subprocess
ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "engine"))
import bk_avastha as BK

fails = []
def check(n, ok, info=""):
    if not ok: fails.append(f"{n}: {info}")

# 1. the book's own worked example (BK 11.3-4): Sun 7 deg in Mula, Moon in Dhanishta, Gemini lagna, 26 ghatis,
#    name vowel u (3): 19x1x7 + 26 + 23 + 3 = 185 -> 5 = Gamana; 5x5 + 3 = 28 -> 4, +5 = 9 -> 0 = Vicheshta
lon = {"Sun": 240 + 7.5, "Moon": 300.0}
st = BK.shayanadi_core(lon, 70.0, 26, name_vowel=3)
check("example state", st["Sun"]["state"] == "Gamana", st["Sun"])
check("example sub", st["Sun"].get("sub") == "Vicheshta", st["Sun"])
check("remainder 0 is Nidra", BK.STATES[(0 or 12) - 1] == "Nidra")
check("no sub without name", "sub" not in BK.shayanadi_core(lon, 70.0, 26)["Sun"])

# 2. moods (BK 17.1-2) on hand-made positions
rel = {p: {} for p in BK.SEVEN}
rel["Sun"]["Saturn"] = -1; rel["Mars"]["Sun"] = 1; rel["Moon"]["Saturn"] = -1
sign = {"Sun": 0, "Moon": 3, "Mars": 4, "Mercury": 5, "Jupiter": 1, "Venus": 10, "Saturn": 9, "Rahu": 4, "Ketu": 10}
m = BK.garvitadi_core(sign, lagna_sign=0, rel=rel)
check("garvita exalted", "Garvita" in m["Sun"], m["Sun"])
check("garvita moolatrikona", "Garvita" in m["Mercury"], m["Mercury"])        # Virgo is Mercury's moolatrikona and exaltation
check("mudita friend's sign", "Mudita" in m["Mars"], m["Mars"])               # Mars in Leo, Sun a friend
check("lajjita 5th with Rahu", "Lajjita" in m["Mars"], m["Mars"])             # Leo is 5th from Aries, Rahu there
m2 = BK.garvitadi_core(dict(sign, Venus=9), lagna_sign=0, rel=rel)              # Venus joins Saturn in Capricorn (10th)
check("lajjita by company alone (tika 'or')", "Lajjita" in m2["Venus"], m2["Venus"])
check("not lajjita", "Lajjita" not in m["Jupiter"], m["Jupiter"])
check("trishita", "Trishita" in m["Moon"], m["Moon"])                         # Cancer, Saturn (enemy, malefic) aspects by 7th
check("kshudhita needs enemy sign", "Kshudhita" not in m["Sun"])

# 3. coded atom: unknown until attached, so other reports are unchanged
import coded_eval as CE
from chart import BirthData, vedic_chart
b = BirthData(1990, 3, 14, 9, 20, 5.5, 26.9, 75.8)
v = vedic_chart(b)
c = CE.FullChart.from_vedic(v)
check("not attached by default", c.avastha is None)
e = {"domain": "natal", "cond": [{"avastha": ["shayanadi_bk", "Sun", "Shayana"]}]}
check("unknown -> None", CE.evaluate(e, c) is None)
BK.attach(c, b, v)
sun = next(iter(c.avastha["shayanadi_bk"]["Sun"]))
check("attached state", CE.evaluate({"domain": "natal", "cond": [{"avastha": ["shayanadi_bk", "Sun", sun]}]}, c) is True)
import points_more
ps = points_more.special(b)["shayanadi"]["states"]
check("engine BPHS state attached", all(points_more.SHAYANADI.index(ps[p]) == BK.STATES.index(next(iter(c.avastha["shayanadi_bphs"][p])))
      and points_more.SHAYANADI[i].replace("-l", "l").startswith(st) for p in BK.NINE for i, st in enumerate(BK.STATES)), ps)
check("BPHS 45 state rules not live", not any(i.startswith("bphs_45b") for i in CE.coded()))
n45 = [i for i, e in CE.coded(include_held=True).items() if i.startswith("bphs_45b") and e["domain"] == "natal" and CE.evaluate(e, c) is None]
check("BPHS 45 state rules all readable once attached", n45 == [], n45[:5])
check("other state false", CE.evaluate({"domain": "natal", "cond": [{"avastha": ["shayanadi_bk", "Sun",
      next(s for s in BK.STATES if s != sun)]}]}, c) is False)

# 4. second reading runs and keeps the engine's own reading beside it
r = BK.second_reading(b, name_vowel=1)
check("both readings", set(r["shayanadi_bk"]["states"]) >= set(BK.NINE) and "shayanadi_engine" in r, list(r))
check("hits have refs", all(h["ref"] for h in r["rules_holding"]), r["rules_holding"][:2])

# 5. corpus and coded files complete
for f in ("bhava_kutuhalam_a", "bhava_kutuhalam_b", "janma_samudra"):
    out = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "rule_ledger.py"), "--file", f],
                         capture_output=True, text=True).stdout
    check("ledger " + f, "0 missing, 0 schema errors" in out, out[-200:])

if fails:
    print("FAIL\n" + "\n".join(fails)); sys.exit(1)
print("ok test_bk_avastha")
