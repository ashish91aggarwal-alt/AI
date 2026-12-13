"""
Conflict and completeness gate for remedies (owner, 12 Dec 2026: "how will we know the rules don't conflict?").

Run: python3 tests/test_remedy_conflicts.py   (from astro-engine/)
Fails if any rule pair contradicts on random charts, or a remedy surface skips the balance engine.
Prints the completeness score against the reference checklist (rules/remedy_checklist.py).
"""
import os, re, sys, random
from datetime import datetime
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "engine"), os.path.join(HERE, "..", "rules")]
from chart import BirthData
import problem_reading as PR, balance as BAL, domain_model as DM
import remedy_universe as RU, remedy_systems as RS, vastu16 as V16
from remedy_checklist import CHECKLIST

N = int(os.environ.get("N_CHARTS", "40"))
KS = ["money_income", "debt_loans", "career_job", "business", "marriage" if "marriage" in DM.DOMAINS else "career_job"]
fails = []

# 1. rule-pair conflicts on random charts
random.seed(12)
t = datetime(2026, 12, 12)
for n in range(N):
    b = BirthData(random.randint(1950, 2010), random.randint(1, 12), random.randint(1, 28), random.randint(0, 23),
                  random.randint(0, 59), 5.5, random.uniform(8, 32), random.uniform(70, 90))
    ctx = PR._context(b, t.date().isoformat())
    R = {k: PR.domain_reading(b, k, t, None, ctx) for k in KS}
    dec = BAL.decide(ctx, R, "", t, None, b)
    for p, x in dec.items():
        if x["daan_ok"] and x["action"] != "calm":
            fails.append(f"chart {n} {p}: daan allowed for a planet that is not being calmed")
        if x["daan_ok"] and x.get("own_lord"):
            fails.append(f"chart {n} {p}: daan allowed for the lord of the asked area")
        a, gem_ok, daan_ok = DM.action_for(p, ctx["P"], ctx)
        A = "calm" if a.startswith("calm") else "build" if a.startswith("strengthen") else "leave"
        B = "calm" if x["action"] == "calm" else "build" if x["action"] == "strengthen" else "leave"
        if {A, B} == {"calm", "build"}:
            fails.append(f"chart {n} {p}: domain_model says {a}, balance says {x['action']}")
        if daan_ok and not a.startswith("calm"):
            fails.append(f"chart {n} {p}: domain_model allows daan while not calming")

# 2. table-level conflicts
for p, d in RU.PLANET.items():
    if "(OUT)" not in d["gem"]:
        fails.append(f"remedy_universe {p}: gem not marked OUT")
for k, (free, out, tier) in RU.DOSHA.items():
    if re.search(r"curse|shrap|danger|death", " ".join(free), re.I):
        fails.append(f"dosha {k}: fear words in the free remedy")
for s in RS.SYSTEMS:
    if s[4] == "in" and s[2] == "X":
        fails.append(f"system {s[0]}: marked in but tier X")

# 3. every report surface takes its remedy action from the balance engine
src = open(os.path.join(HERE, "..", "..", "profession-report", "path_report.py")).read()
if "BAL.decide" not in src or "free_line(" in src:
    fails.append("path_report: remedy surface does not go through balance.decide")

# 4. completeness against the reference checklist
have = [c for c in CHECKLIST if c[2]]
print(f"completeness: {len(have)} of {len(CHECKLIST)} reference remedy items are in the engine")
for c in CHECKLIST:
    if not c[2]:
        print("  missing:", c[0], "-", c[1])

if fails:
    print("FAIL", len(fails)); [print(" ", f) for f in fails[:30]]; sys.exit(1)
print(f"PASS: no rule conflicts on {N} random charts; tables and report surface consistent")

# 5. batch F: end-to-end audit of real readings (every remedy line vs the chart's balance decision)
import remedy_audit as RA
AREAS = [["debt_loans", "career_job"], ["marriage_timing"], ["health_physical"], ["business"], ["children_conception"],
         ["legal_disputes"], ["mental_health"], ["property_home"], ["savings_retention"], ["family_harmony"]]
random.seed(99); bad2 = []
for n in range(int(os.environ.get("N_READINGS", "20"))):
    b = BirthData(random.randint(1950, 2008), random.randint(1, 12), random.randint(1, 28), random.randint(0, 23),
                  random.randint(0, 59), 5.5, random.uniform(8, 32), random.uniform(70, 90))
    r = PR.reading(b, AREAS[n % len(AREAS)], t, random.choice([None, "male", "female"]),
                   ["", "I get angry very fast and I took loans", "I over-shop and love perfume", "I overthink", "I am a workaholic"][n % 5])
    bad2 += [f"reading {n}: {v}" for v in RA.audit(r, {"pregnant": n % 3 == 0})]
if bad2:
    print("FAIL end-to-end", len(bad2)); [print(" ", v) for v in bad2[:20]]; sys.exit(1)
print("PASS end-to-end: every remedy line in", os.environ.get("N_READINGS", "20"), "readings obeys the balance decision")
