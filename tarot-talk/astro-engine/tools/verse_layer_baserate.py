"""Part 6 statistics check: how often the classical-verse layer finds verses on RANDOM charts (seeded, no real person).
If most charts show verses for most occupations, a count beside an occupation tells a client little. Writes
/tmp/p6/verse_baserate.json and prints, per occupation, the share of random charts with >=1 time-stable verse naming
it and the mean count of time-stable verses on its defining characteristics.
    python3 tools/verse_layer_baserate.py [n_charts] [seed]"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "engine"), HERE]
import numpy as np
import work_profile as WP
from random_charts import chart

N = int(sys.argv[1]) if len(sys.argv) > 1 else 200
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 77
ON = "2026-12-19"
named, core, used = {}, {}, 0
for i in range(N):
    b = chart(i, SEED)
    try:
        A, info, _ = WP.families(b, ON)
        ov = WP.occupation_verses(b, ON, info)
    except Exception:
        continue
    used += 1
    for k, x in ov.items():
        named.setdefault(k, []).append(x["named_for"])
        core.setdefault(k, []).append(x["core_for"])
out = {}
for k in named:
    n, c = np.array(named[k]), np.array(core[k])
    out[k] = {"share_named_ge1": round(float((n > 0).mean()), 3), "mean_named": round(float(n.mean()), 2),
              "share_core_ge1": round(float((c > 0).mean()), 3), "mean_core": round(float(c.mean()), 2),
              "median_named_n": float(np.median(n)), "p95_named": float(np.percentile(n, 95)),
              "median_core_n": float(np.median(c)), "p95_core": float(np.percentile(c, 95)),
              "p90_core": float(np.percentile(c, 90))}
summ = {"charts": used, "seed": SEED,
        "median_share_core_ge1": float(np.median([v["share_core_ge1"] for v in out.values()])),
        "occupations_with_core_verse_on_over_half_of_charts": sum(v["share_core_ge1"] > 0.5 for v in out.values()),
        "mean_total_named_per_chart": round(float(sum(v["mean_named"] for v in out.values())), 2)}
json.dump({"summary": summ, "occupations": out}, open("/tmp/p6/verse_baserate.json", "w"), indent=1)
if len(sys.argv) > 3 and sys.argv[3] == "--write":
    import work_ontology as WO
    json.dump({"note": "time-stable classical verses met per occupation on seeded random charts (no real person); used only "
               "to show where one chart's counts sit, never as a weight", "evidence_version": WO.evidence()["version"],
               "window_min": WP.CF.TIME_WINDOW, "summary": summ, "occupations": out},
              open(os.path.join(HERE, "..", "rules", "verse_layer_baserate.json"), "w"), indent=1)
print(json.dumps(summ, indent=1))
for k, v in sorted(out.items(), key=lambda kv: -kv[1]["share_core_ge1"])[:12]:
    print(k, v)
