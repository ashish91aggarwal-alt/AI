"""Problem solver tests."""
import os, sys, random
from datetime import datetime
ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "engine")); sys.path.insert(0, os.path.join(ROOT, "rules"))
from chart import BirthData
from solver import solve, solver_report
from problems import detect_problem, PROBLEMS
import weights as W
fails = []
def check(n, ok, info=""):
    if not ok: fails.append(f"{n}: {info}")
# detection: English / Hindi / Hinglish
for text, exp in [("shaadi mein deri", "marriage_delay"), ("naukri nahi mil rahi", "career_job"),
                  ("कर्ज बहुत है", "money_debt"), ("court case chal raha hai", "legal_dispute"),
                  ("videsh jana hai visa", "foreign_travel"), ("bahut tension aur anxiety", "mental_peace"),
                  ("santan nahi ho rahi", "children"), ("ghar kharidna hai", "property_home")]:
    got = detect_problem(text)
    check(f"detect {text}", got and got[0] == exp, got)
check("solver weights sum 1", abs(sum(W.SOLVER.values()) - 1) < 1e-9)
random.seed(4)
today = datetime(2026, 12, 2, 12)
for n in range(12):
    b = BirthData(random.randint(1960, 2005), random.randint(1, 12), random.randint(1, 28),
                  random.randint(0, 23), random.randint(0, 59), 5.5, random.uniform(10, 32), random.uniform(70, 90))
    pid = list(PROBLEMS)[n % len(PROBLEMS)]
    res = solve(b, pid, today, gender=random.choice(["female", "male", None]))
    plan = res["remedy_plan"]
    check("impact sums to 100", abs(sum(i["impact_pct"] for i in plan) - 100) < 0.6, sum(i["impact_pct"] for i in plan))
    check("practical action present", any(i["kind"] == "practical" for i in plan))
    check("sorted by impact", [i["impact_pct"] for i in plan] == sorted([i["impact_pct"] for i in plan], reverse=True))
    blockers = {x["planet"] for x in res["blocking_planets"]}
    for i in plan:
        check("no gem for a blocker", not (i["kind"] == "gem" and i["planet"] in blockers), i)
        check("tier valid", i["tier"] in W.TIER, i)
        if pid == "health":
            check("no fasting for health", i["kind"] != "fast", i)
    check("at most one homa", sum(i["kind"] == "homa" for i in plan) <= 1)
    check("core daily load sane", res["core_daily_minutes"] <= 120, res["core_daily_minutes"])
    txt = solver_report(res).lower()
    check("no death words", not any(w in txt for w in [" death", "मृत्यु", " die "]))
    for k, v in res["factors"].items():
        check("factor contribution = value x weight", abs(v["contribution"] - round(v["value"] * v["weight"], 3)) < 0.002, (k, v))
print("FAILURES:" if fails else "ALL CHECKS PASSED")
for f in fails[:20]: print(" -", f)
sys.exit(1 if fails else 0)
