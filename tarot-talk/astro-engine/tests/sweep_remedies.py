"""60-random-chart sweep for the remedy plan (handover gate). Prints counts; exits 1 on a hard fail.
Hard (must be 0): gem suggested; planet-based medical line; one-time task in Daily; Debt area when debt=no;
                  a top pressure or pressing period lord with no card (when under the card cap); pressure card with daan.
Hard since Batch B: plans with more than 2 prayers (B7). Hard since Batch C: every plan has dated reviews (C3).
Run: python3 tests/sweep_remedies.py [n]"""
import os
import random
import re
import sys
from collections import Counter
from datetime import datetime

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "engine"))
sys.path.insert(0, os.path.join(HERE, "..", "rules"))
import problem_reading as PR                                        # noqa: E402
from chart import BirthData                                         # noqa: E402

MEDICAL = r"check-?ups?|health check|screening|\b(kidneys?|liver|hormones?|dental|teeth)\b"
ONCE_WORDS = r"\b(a will|your will|nominee|nomination|health check|check-?ups?|insurance cover|term insurance)\b"
GEM = r"\b(wear|gemstone|ruby|pearl|coral|emerald|yellow sapphire|diamond|blue sapphire|hessonite|cat's eye)\b"
PROBLEMS = ["money not saving, income stuck", "debt, money", "job, promotion", "shaadi", "married life, in-laws", "health, stress",
            "business loss", "children", "court case", "abroad, visa", "sleep, overthinking", "property", "salary finishes by month end",
            "money", "savings", "debt", "health, stress", "career"]   # wider mix after a crash found on 8 Dec (pressure card with no prayer)


def main(n=60, seed=2026):
    rng = random.Random(seed)
    today = datetime(2026, 12, 7, 12)
    hard, info = Counter(), Counter()
    examples = []
    for i in range(n):
        b = BirthData(rng.randint(1955, 2005), rng.randint(1, 12), rng.randint(1, 28), rng.randint(0, 23), rng.randint(0, 59),
                      5.5, round(rng.uniform(9, 31), 2), round(rng.uniform(69, 91), 2))
        prob, debt = rng.choice(PROBLEMS), rng.choice(["yes", "no"])
        rel = rng.choice(["single", "married", "committed"])
        keys = PR.resolve(prob, rel, debt)
        if not keys:
            info["no area (debt-only question with debt=no)"] += 1
            continue
        prof = {"minutes_per_day": 20, "budget": "small", "preference": rng.choice(["both", "secular", "devotional"]),
                "faith": "hindu", "relation": rel, "debt": debt}
        out = PR.reading(b, keys, today, rng.choice(["male", "female"]), prob, prof)
        if out.get("mode") == "stop":
            info["safety stop"] += 1
            continue
        sw = out["start_with"]
        plan = " ".join(sw["once"] + sw["daily"] + sw["weekly"]).lower()
        cards = " ".join(x["text"] for c in out["faults"] for x in c["remedies"]).lower()
        if re.search(GEM, plan) and not re.search(r"\bno .*gem|do not wear", plan):
            hard["gem in plan"] += 1
        tagged = " ".join(x for x in sw["once"] + sw["daily"] + sw["weekly"] if re.search(r"\(\w+ card\)", x)).lower()
        if re.search(MEDICAL, cards + " " + tagged):           # area steps (a doctor for a health question) are not planet-based
            hard["planet medical line"] += 1; examples.append((i, "medical", re.search(MEDICAL, cards + " " + tagged).group(0)))
        elif re.search(MEDICAL, plan):
            info["area-level medical step (allowed)"] += 1
        if re.search(ONCE_WORDS, " ".join(sw["daily"]).lower()):
            hard["one-time task in daily"] += 1; examples.append((i, "daily", sw["daily"]))
        if debt == "no" and "debt_loans" in [a["key"] for a in out["areas"]]:
            hard["debt area with debt=no"] += 1
        carded = {c["planet"] for c in out["faults"]}
        ctx = PR._context(b, today.date().isoformat())
        for k in keys:
            r = PR.domain_reading(b, k, today, None, ctx)
            if r.get("score_mode") != "scored" or len(out["faults"]) >= 6:
                continue
            need = {r["drivers"][0]["planet"]} if r["drivers"] else set()
            need |= {p for p in r["running_dasha"][:2] if p in r["planets"] and r["planets"][p]["c"] < -0.15}
            if need - carded:
                hard["pressure planet without card"] += 1; examples.append((i, "uncarded", k, need - carded))
        for c in out["faults"]:
            d = c.get("balance") or {}
            if d.get("action") == "calm" and d.get("dose") == "practice+weekly" and not d.get("own_lord"):
                info["full-dose calmed cards"] += 1
                info["  ... with daan"] += bool(c.get("daan"))
            if c.get("kind") == "pressure":
                info["pressure cards added"] += 1
                if c.get("daan"):
                    hard["pressure card with daan"] += 1
        prac = [x for x in sw["weekly"] + sw["daily"] if re.search(r"prayer|stotra|mantra|aarti|chalisa|suktam|sahasranama|worship", x.lower())]
        info["plans"] += 1
        if len(prac) > 2:
            hard["plan with more than 2 prayers (B7)"] += 1; examples.append((i, "prayers", prac))
        f = sw.get("fallback") or {}
        if not (f.get("reviews") and all(re.match(r"\d{4}-\d\d-\d\d$", d) for d in f["reviews"])):
            hard["plan without dated reviews (C3)"] += 1
        info["dated phase triggers"] += len(f.get("dated") or [])
    if info["full-dose calmed cards"] >= 5 and info["  ... with daan"] == 0 and not any("secular" in str(k) for k in info):
        hard["daan has vanished (full-dose calmed cards with no daan)"] += 1      # review round 1: guard the traditional layer
    print("HARD:", dict(hard) or "none")
    print("INFO:", dict(info))
    for e in examples[:8]:
        print("  e.g.", e)
    return 1 if hard else 0


if __name__ == "__main__":
    sys.exit(main(int(sys.argv[1]) if len(sys.argv) > 1 else 60))
