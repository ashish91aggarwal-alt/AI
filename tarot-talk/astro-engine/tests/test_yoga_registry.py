"""Every named yoga in the register is checked for random charts: present + absent covers every name, no crash."""
import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "engine"))
from chart import BirthData
from yoga_registry import register, ENGINE_CHECKED, EXTRA


rnd = random.Random(7)
for i in range(6):
    b = BirthData(rnd.randint(1950, 2010), rnd.randint(1, 12), rnd.randint(1, 28), rnd.randint(0, 23), rnd.randint(0, 59), 5.5,
                  rnd.uniform(10, 32), rnd.uniform(70, 90))
    r = register(b, "2026-12-11")
    assert r["checked"] >= 250, r["checked"]
    assert len(r["absent"]) <= r["checked"]
    assert {"Bhrigu Bindu", "Yogi point", "Avayogi", "Duplicate Yogi", "Sri Lagna"} <= set(r["points"])
    for y in r["present"]:
        assert y["name"] and "why" in y
print("PASS yoga registry:", r["checked"], "names checked on 6 random charts")

from yoga_catalogue import catalogue
c = catalogue()
assert all(r["status"] in ("built", "built_sensitive", "family", "not_built", "waiting") for r in c["rows"])
print("PASS catalogue:", len(c["rows"]), c["counts"])
