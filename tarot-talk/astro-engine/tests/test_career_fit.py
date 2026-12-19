"""career_fit (part 4): every verdict follows the same rules on any chart (no 'avoid Venus work' next to a Venus suggestion)."""
import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "engine"))
from chart import BirthData
from career_fit import career_fit, _failed

random.seed(7)
for i in range(15):
    b = BirthData(random.randint(1950, 2005), random.randint(1, 12), random.randint(1, 28), random.randint(0, 23), random.randint(0, 59), 5.5,
                  random.uniform(9, 32), random.uniform(70, 90))
    cf = career_fit(b, "2026-12-11", debt=bool(i % 2))
    pf = cf["planets"]
    failed = {p for p in pf if _failed(pf[p])}
    for w in cf["work"]:
        # rule A: work that runs through a failed planet is never rated good
        if w["verdict"] == "good":
            assert not (failed & set(w["planets"])), (w["key"], failed & set(w["planets"]))
        if w["verdict"] in ("avoid", "never"):
            assert w["reasons"], ("no reason", w["key"])
        # rules B and D: ways of working add cautions, they never change the verdict
        assert w["verdict"] in ("good", "okay", "avoid", "never", "not assessable"), w["verdict"]
        assert w["verdict"] in ("never", "not assessable") or w["verdict"] == w["chart_verdict"], (w["key"], w["verdict"], w["chart_verdict"])
        if w["verdict"] == "not assessable":
            assert w["chart_verdict"] is None and w["reasons"], w["key"]
        leak = [p for p in w["planets"] if pf[p]["house"] == 12]
        if leak and any(x["stock"] for x in w["way_detail"]) and not w["never"]:
            assert any("stock" in c["text"] for c in w["model_cautions"]), ("stock caution missing", w["key"])
print("career_fit: PASS")
