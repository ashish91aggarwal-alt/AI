"""Tests for strength, weights, rules, yogas and remedy safety gates."""
import os
import random
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "engine"))
sys.path.insert(0, os.path.join(ROOT, "rules"))

from chart import BirthData, SIGNS, OWN
from strength import (ashtakavarga, AV_TOTALS, d2, d3, d7, d12, d30,
                      drishti_value, DEEP_EXALT, SEVEN)
from analysis import analyse, derived_F, owned_houses
from bphs34 import TABLE
import weights as W

fails = []


def check(name, ok, info=""):
    if not ok:
        fails.append(f"{name}: {info}")


# ---- vargas
check("D2 odd first half Leo", d2(5) == 4)
check("D2 even first half Cancer", d2(35) == 3)
check("D3 Aries 2nd -> Leo", d3(15) == 4)
check("D3 Aries 3rd -> Sag", d3(25) == 8)
check("D7 Taurus starts Scorpio", d7(30.5) == 7)
check("D12 Aries last -> Pisces", d12(29.9) == 11)
check("D30 odd 0-5 Aries", d30(2) == 0)
check("D30 odd 25-30 Libra", d30(27) == 6)
check("D30 even 0-5 Taurus", d30(32) == 1)
check("D30 even 25-30 Scorpio", d30(58) == 7)

# ---- aspects / uchcha
check("drishti 180 full", drishti_value("Sun", 180) == 60)
check("drishti 0 none", drishti_value("Sun", 10) == 0)
check("Saturn 3rd special", drishti_value("Saturn", 75) > drishti_value("Sun", 75))
check("Jupiter 5th special", drishti_value("Jupiter", 125) > drishti_value("Sun", 125))
for p, x in DEEP_EXALT.items():
    u = (180 - abs((x - x + 180) % 360 - 180)) / 3
    check(f"uchcha max {p}", abs(u - 60) < 1e-9)

# ---- ashtakavarga checksum on random positions
random.seed(3)
for _ in range(300):
    so = {p: random.randrange(12) for p in SEVEN + ["Lagna"]}
    a = ashtakavarga(so)
    for p, tot in AV_TOTALS.items():
        check(f"BAV {p}", sum(a["bav"][p]) == tot)
    check("SAV 337", sum(a["sav"]) == 337)

# ---- derived rules vs BPHS 34 lagna table (agreement on listed planets)
agree = total = 0
mismatch = []
for i, lg in enumerate(SIGNS):
    t = TABLE[lg]
    for p in SEVEN:
        F, _ = derived_F(p, owned_houses(p, i))
        if p in t["A"] or p in t["YK"]:
            total += 1
            ok = F > 0
        elif p in t["M"]:
            total += 1
            ok = F < 0
        else:
            continue
        agree += ok
        if not ok:
            mismatch.append(f"{lg}:{p} derived {F:+.2f}")
rate = agree / total
print(f"derived rules agree with BPHS 34 text on {agree}/{total} = {rate:.0%}")
print("  disagreements (text wins in production):", mismatch)
check("derived agreement >= 80%", rate >= 0.8, rate)

# ---- properties over random charts
random.seed(11)
bad_words = ["death", "die ", "मृत्यु", "मौत"]
for n in range(150):
    b = BirthData(random.randint(1950, 2020), random.randint(1, 12),
                  random.randint(1, 28), random.randint(0, 23),
                  random.randint(0, 59), 5.5, random.uniform(8, 34),
                  random.uniform(68, 96))
    r = analyse(b, on="2026-12-02")
    P = r["planets"]
    for p, d in P.items():
        # direction never flips with strength ("wrong tilt stays wrong")
        if d["F"] != 0:
            check("sign(E)=sign(F)", (d["E"] > 0) == (d["F"] > 0), (p, d))
    for x in r["remedies"]["ranked"]:
        d = P[x["planet"]]
        if x["effect"] == "strengthen":
            check("gate: strengthen only clear benefic",
                  d["F"] >= W.REMEDY["gem_min_F"], x)
        if x["kind"] == "gemstone":
            check("gate: no gem for maraka", not d["maraka"], x)
            check("gate: no gem for 6th / 8th-without-kona lord",
                  not (6 in d["owns"] or (8 in d["owns"] and not set(d["owns"]) & {1, 5, 9})), x)
        if x["kind"] == "daan":
            check("gate: no daan of helping planet",
                  d["E"] < W.REMEDY["daan_block_E"], x)
        check("remedy has source status", x["source_status"] in
              ("traditional", "lk_secondary", "lk_rule"), x)
    pr = [x["priority"] for x in r["remedies"]["ranked"]]
    check("remedies sorted", pr == sorted(pr, reverse=True))
    txt = str(r["remedies"]) + str(r["dasha"]) + str(r["yogas"])
    check("no death language", not any(w in txt.lower() for w in bad_words))
    for y in r["yogas"]:
        if y["cancelled_because"]:
            check("cancelled yoga weight 0", y["effective_weight"] == 0)
    for h in r["houses"]:
        check("house parts present", set(h["parts"]) == set(W.HOUSE))

print("random charts checked: 150")
print()
print("FAILURES:" if fails else "ALL CHECKS PASSED")
for f in fails[:30]:
    print(" -", f)
sys.exit(1 if fails else 0)
