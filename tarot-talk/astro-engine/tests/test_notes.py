"""Tests for rules adopted from the teacher's notes."""
import os, sys, random
ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "engine")); sys.path.insert(0, os.path.join(ROOT, "rules"))
from chart import BirthData, vedic_chart, NAKSHATRAS, NAK_SPAN, SIGNS
import notes_layer as NL
from analysis import analyse
from matching import match
from teacher_notes import ADOPTED, WEIGHT
fails = []
def check(n, ok, info=""):
    if not ok: fails.append(f"{n}: {info}")
# badhaka
check("Aries badhaka 11th Saturn", NL.badhaka_lord(0) == (11, "Saturn"))
check("Taurus badhaka 9th Saturn", NL.badhaka_lord(1) == (9, "Saturn"))
check("Gemini badhaka 7th Jupiter", NL.badhaka_lord(2) == (7, "Jupiter"))
# pushkara
check("Aries 21 pushkara nav+bhaga", NL.pushkara(21.0) == {"pushkara_navamsa": True, "pushkara_bhaga": True})
check("Taurus 8 pushkara nav", NL.pushkara(38.0)["pushkara_navamsa"])
check("Gemini 18 pushkara nav", NL.pushkara(78.0)["pushkara_navamsa"])
check("Cancer 1 pushkara nav", NL.pushkara(91.0)["pushkara_navamsa"])
check("Aries 5 not pushkara", not NL.pushkara(5.0)["pushkara_navamsa"])
# Aanandadi: cells from the teacher's table (weekday, nakshatra, yoga)
def nk_lon(name): return NAKSHATRAS.index(name) * NAK_SPAN + 1
cells = [(0, "Ashwini", "Aananda"), (3, "Hasta", "Aananda"), (3, "Uttara Phalguni", "Vardhamana"),
         (6, "Swati", "Siddhi"), (1, "Rohini", "Vardhamana"), (2, "Pushya", "Vardhamana"),
         (4, "Anuradha", "Aananda"), (5, "Uttara Ashadha", "Aananda"), (0, "Bharani", "Kaladanda")]
for wd, nk, exp in cells:
    got = [y["yoga"] for y in NL.panchang_yogas(wd, nk_lon(nk), 0.0, 3) if "Aanandadi" in y["yoga"]][0]
    check(f"aanandadi {wd} {nk}", got.startswith(exp), got)
check("amrit siddhi Thursday Pushya", any(y["yoga"] == "Amrit siddhi" for y in NL.panchang_yogas(4, nk_lon("Pushya"), 0, 3)))
check("yamaghanta Sunday Magha", any(y["yoga"] == "Yamaghanta" for y in NL.panchang_yogas(0, nk_lon("Magha"), 0, 3)))
check("ravi yoga 4th", any(y["yoga"] == "Ravi yoga" for y in NL.panchang_yogas(0, 3 * NAK_SPAN + 1, 1.0, 3)))
check("jwalamukhi Mula pratipada", any(y["yoga"] == "Jwalamukhi" for y in NL.panchang_yogas(0, nk_lon("Mula"), 0, 1)))
# sensitive points: lagna 5 Aries -> 8th sign Scorpio 1st decanate -> Mars
check("22nd drekkana", NL.sensitive_points({"lagna": {"longitude": 5.0}, "planets": [{"name": "Moon", "longitude": 0.5}]})["22nd_drekkana_lord"] == "Mars")
# random charts: neecha bhanga never magnifies harm; gem never for badhaka; direction never flips
random.seed(9)
for _ in range(80):
    b = BirthData(random.randint(1950, 2020), random.randint(1, 12), random.randint(1, 28),
                  random.randint(0, 23), random.randint(0, 59), 5.5, random.uniform(8, 34), random.uniform(68, 96))
    r = analyse(b, "2026-12-02")
    for p, d in r["planets"].items():
        if d["F"]:
            check("direction kept", (d["E"] > 0) == (d["F"] > 0), (p, d["F"], d["E"]))
        if d.get("neecha_bhanga") and d["F"] < 0:
            check("nb softens malefic", any("neecha bhanga" in x for x in d["strength_notes"]))
    for x in r["remedies"]["ranked"]:
        if x["kind"] == "gemstone":
            check("no gem for badhaka", not r["planets"][x["planet"]].get("badhaka"), x)
    rin = NL.lk_rin(r["planets"])
    for x in rin:
        check("rin has agreement label", x["agreement"] in ("agreed by 2+ sources", "core agreed; lists differ", "single source"))
# matching: manglik from venus present, moon AV check in range
b1 = BirthData(2000, 1, 1, 12, 0, 5.5, 28.61, 77.21); b2 = BirthData(2001, 6, 15, 8, 30, 5.5, 19.07, 72.88)
m = match(vedic_chart(b1), vedic_chart(b2))
check("manglik venus key", "from_venus" in m["manglik_boy"])
mc = m["moon_ashtakavarga_check"]
check("moon AV range", 0 <= mc["girl_moon_in_boy_moonAV"] <= 8 and 0 <= mc["boy_moon_in_girl_moonAV"] <= 8)
# every adopted rule has a valid tier
for rid, tier, what, src in ADOPTED:
    check("tier valid", tier in WEIGHT, rid)
print(f"adopted rules: {len(ADOPTED)}")
print("FAILURES:" if fails else "ALL CHECKS PASSED")
for f in fails[:20]: print(" -", f)
sys.exit(1 if fails else 0)
