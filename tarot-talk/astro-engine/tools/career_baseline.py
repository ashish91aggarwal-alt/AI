"""Builds rules/career_baseline.json: how each planet's work fitness and each line of work are spread over random charts.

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
    pf, _ = CF._fitness(b, ON, CF.TIME_WINDOW)
    c = ChartFacts(b, ON)
    E = WL.evidence(c)
    w = {d: net([x for x in E if x["dim"] == d]) for d in WL.DIMS}
    return {p: x["fit"] for p, x in pf.items()}, w


WD = None


def verdicts(i):
    rows = CF._lines(CF.planet_fitness(chart(i, seed=1), ON), False)
    g = CF.top_group(rows, 1)
    return {"top": {k: 1 / len(g) for k in g}, "verdict": {r["key"]: r["verdict"] for r in rows}}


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
    planets = {}
    for q in R[0]:
        xs = sorted(r[q] for r in R)
        # part 3: planets are also placed by rank (Venus's long upper tail made it the top planet 1.9x as often as Rahu)
        planets[q] = {"mean": round(statistics.mean(xs), 4), "sd": round(statistics.pstdev(xs), 4),
                      "q": [round(xs[min(len(xs) - 1, int(len(xs) * j / 400))], 4) for j in range(1, 400)]}
    lines = {}
    for key, _en, _hi, wts, *_ in CF.WORK:
        raw = [sum(CF._normal_score(r[q], planets[q]) * x for q, x in wts.items()) for r in R]
        raw.sort()
        lines[key] = {"mean": round(statistics.mean(raw), 4), "sd": round(statistics.pstdev(raw), 4),
                      # 399 cut points (every 0.25%): career_fit places a chart by rank, not by mean/sd (skewed lines)
                      "q": [round(raw[min(len(raw) - 1, int(len(raw) * j / 400))], 4) for j in range(1, 400)]}
    out = {"version": CF.FORMULA_VERSION, "wealth_version": WL.WEALTH_VERSION,
           "wealth": WD,
           "structure": {m: sorted(r[m] for r in SS) for m in CF.STRUCT}, "n": n, "on": ON, "seed": 1, "window_min": CF.TIME_WINDOW,
           "note": "random births 1940-2010 worldwide; see tools/random_charts.py", "planets": planets, "lines": lines}
    json.dump(out, open(CF.BASELINE, "w"), indent=1)
    # second pass, with the new baseline in force: how often each line comes first (ties shared), is 'good' or 'avoid'
    # on random charts. Shown beside a client's result so a line's own base rate is never mistaken for the chart's
    # message (review 2: the catalogue itself makes some lines top far more often than others).
    CF._baseline.cache_clear()
    with Pool(os.cpu_count()) as p:
        VV = p.map(verdicts, range(n), chunksize=20)
    rates = {}
    for key, *_ in CF.WORK:
        rates[key] = {"top": round(sum(v["top"].get(key, 0) for v in VV) / n, 4),
                      "good": round(sum(v["verdict"][key] == "good" for v in VV) / n, 4),
                      "avoid": round(sum(v["verdict"][key] == "avoid" for v in VV) / n, 4)}
    out["line_rates"] = rates
    json.dump(out, open(CF.BASELINE, "w"), indent=1)
    print("planets", {q: (v["mean"], v["sd"]) for q, v in planets.items()})
