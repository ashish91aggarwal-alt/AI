"""Builds rules/career_baseline.json: how the wealth goals and work structures are spread over random charts.

Part 4: planets, traits and occupations are no longer placed from this file; work_profile places them from
rules/work_profile_table.json (tools/work_profile_table.py), under any configuration and for any catalogue.

career_fit ranks a chart's planets and lines against these spreads, so no planet or line wins because of how the
scoring is built (audit 2026-12-19). Re-run whenever career_fit.FORMULA_VERSION changes:
  python3 tools/career_baseline.py [n_charts]
The random charts use a different seed (1) from the neutrality test charts (seed 0)."""
import json, os, statistics, sys
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(__file__))
from random_charts import chart  # noqa: E402
import career_fit as CF  # noqa: E402

ON = "2026-12-19"


import wealth as WL  # noqa: E402
from evidence import ChartFacts, net  # noqa: E402


def fit(i):
    b = chart(i, seed=1)
    c = ChartFacts(b, ON)
    E = WL.evidence(c)
    w = {d: net([x for x in E if x["dim"] == d]) for d in WL.DIMS}
    return {}, w


WD = None


def struct(args):
    i, w = args
    c = ChartFacts(chart(i, seed=1), ON)
    rel = {d: WL.relative(w[d], WD[d]) for d in WL.DIMS}
    S = CF.structure_evidence(c, {"relative": rel})
    return {m: net([x for x in S if x["dim"] == m]) for m in CF.STRUCT}


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
    with Pool(os.cpu_count()) as p:
        RR = p.map(fit, range(n), chunksize=20)
    R = [r[0] for r in RR]
    WD = {d: sorted(r[1][d] for r in RR) for d in WL.DIMS}
    with Pool(os.cpu_count()) as p:
        SS = p.map(struct, [(i, RR[i][1]) for i in range(n)], chunksize=20)
    out = {"version": CF.FORMULA_VERSION, "wealth_version": WL.WEALTH_VERSION,
           "wealth": WD,
           "structure": {m: sorted(r[m] for r in SS) for m in CF.STRUCT}, "n": n, "on": ON, "seed": 1, "window_min": CF.TIME_WINDOW,
           "note": "random births 1940-2010 worldwide; see tools/random_charts.py"}
    json.dump(out, open(CF.BASELINE, "w"), indent=1)
    print("wealth and structure places written")
