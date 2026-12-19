"""career_fit: every verdict follows the same rules on any chart (no 'avoid Venus work' next to a Venus suggestion)."""
import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "engine"))
from chart import BirthData
import work_model as WM
from career_fit import career_fit, _failed

random.seed(7)
for i in range(15):
    b = BirthData(random.randint(1950, 2005), random.randint(1, 12), random.randint(1, 28), random.randint(0, 23), random.randint(0, 59), 5.5,
                  random.uniform(9, 32), random.uniform(70, 90))
    cf = career_fit(b, "2026-12-11", debt=bool(i % 2))
    pf = cf["planets"]
    for w in cf["work"]:
        bad = [p for p, x in w["planets"].items() if x >= .3 and _failed(pf[p])]
        if bad and not w["never"]:
            assert w["verdict"] == "avoid", (w["key"], bad, w["verdict"])
        if w["verdict"] in ("avoid", "not now", "never"):
            assert w["reasons"], ("no reason", w["key"])
        # part 3: the stock rule belongs to the way of working; it demotes the line only when every way holds stock
        leak = any(x >= .4 and pf[p]["house"] == 12 for p, x in w["planets"].items()) and not w["never"]
        if leak and WM.only_stock(w["key"]):
            assert w["verdict"] == "avoid", ("stock leak", w["key"])
        elif leak and any(WM.MODELS[m]["stock"] for m in WM.models(w["key"])):
            assert w["model_cautions"], ("stock caution missing", w["key"])
    # the same failed planet never leads a line rated good or okay
    failed = {p for p in pf if _failed(pf[p])}
    for w in cf["work"]:
        if w["verdict"] in ("good", "okay"):
            assert not (failed & {p for p, x in w["planets"].items() if x >= .3}), w["key"]
print("career_fit: PASS")
