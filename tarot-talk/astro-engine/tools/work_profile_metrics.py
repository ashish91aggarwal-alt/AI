"""Measures the part 4 work assessment on unseen random charts (seed 77; the table uses seed 1):
stability of conclusions at +-5/15/30 min, ablation of every switchable layer, sensitivity to every alternative reading
and weight change, base rates per trait and occupation. Writes data/public/work_profile_metrics.json.
  python3 tools/work_profile_metrics.py [n_charts]"""
import collections, json, os, statistics, sys
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "engine"))
from random_charts import chart  # noqa: E402
import work_profile as WP  # noqa: E402

ON = "2026-12-19"
WINDOWS = (5, 15, 30)


def one(i):
    b = chart(i, seed=77)
    A, info, _ = WP.families(b, ON)
    base = WP.read(A, info)
    out = {"old_keys_note": "", "base": {k: {kk: x["verdict"] for kk, x in base[k].items()} for k in ("planets", "traits", "occupations")},
           "top_planet": max(base["planets"], key=lambda p: base["planets"][p]["z"]), "abl": {}, "sens": {}, "rob": {}}
    for L in WP.LAYERS:
        r = WP.read(A, info, WP.Config(layers=WP.DEFAULT_LAYERS ^ {L}))
        out["abl"][L] = {k: {kk: x["verdict"] for kk, x in r[k].items()} for k in ("planets", "traits", "occupations")}
    for c in WP.INTERPRETATIONS + WP.WEIGHTS:
        r = WP.read(A, info, c)
        out["sens"][c.name()] = {k: {kk: x["verdict"] for kk, x in r[k].items()} for k in ("planets", "traits", "occupations")}
    for u in WINDOWS:
        R = WP.robust(b, ON, u)
        Rt = WP.robust(b, ON, u, variants=())          # birth time only, for comparison with part 3 (time only)
        out["rob"][u] = {"rec": R["recommendation"], "rec_time_only": Rt["recommendation"],
                         "occ_stable": sum(x["stable"] for x in R["occupations"].values()) / len(R["occupations"]),
                         "occ_time_stable": sum("birth time" not in " ".join(x["breaks_on"]) for x in R["occupations"].values()) / len(R["occupations"]),
                         "trait_stable": sum(x["stable"] for x in R["traits"].values()) / len(R["traits"])}
    return out


def changed(a, b):
    keys = [k for k in a if a[k] != "not assessable" or b.get(k) != "not assessable"]
    return sum(a[k] != b[k] for k in keys) / max(1, len(keys))


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 150
    with Pool(os.cpu_count()) as p:
        R = p.map(one, range(n), chunksize=4)
    res = {"n": n, "seed": 77, "on": ON}
    res["ablation"] = {L: {k: round(statistics.mean(changed(r["base"][k], r["abl"][L][k]) for r in R), 3) for k in ("planets", "traits", "occupations")}
                       for L in WP.LAYERS}
    res["sensitivity"] = {v: {k: round(statistics.mean(changed(r["base"][k], r["sens"][v][k]) for r in R), 3) for k in ("planets", "traits", "occupations")}
                          for v in R[0]["sens"]}
    st = {}
    for u in WINDOWS:
        rr = [r["rob"][u] for r in R]
        st[u] = {"charts_with_a_supported_trait": round(sum(bool(x["rec"]["traits_supported"]) for x in rr) / n, 3),
                 "charts_with_a_supported_occupation": round(sum(bool(x["rec"]["occupations_supported"]) for x in rr) / n, 3),
                 "median_supported_traits": statistics.median(len(x["rec"]["traits_supported"]) for x in rr),
                 "median_supported_occupations": statistics.median(len(x["rec"]["occupations_supported"]) for x in rr),
                 "time_only_charts_with_a_supported_occupation": round(sum(bool(x["rec_time_only"]["occupations_supported"]) for x in rr) / n, 3),
                 "time_only_median_supported_occupations": statistics.median(len(x["rec_time_only"]["occupations_supported"]) for x in rr),
                 "charts_with_a_stable_work_planet": round(sum(bool(x["rec"]["work_planets"]) for x in rr) / n, 3),
                 "occupation_verdict_stable_all_cells": round(statistics.mean(x["occ_stable"] for x in rr), 3),
                 "occupation_verdict_stable_over_time_only": round(statistics.mean(x["occ_time_stable"] for x in rr), 3),
                 "trait_verdict_stable_all_cells": round(statistics.mean(x["trait_stable"] for x in rr), 3)}
    res["stability"] = st
    good_t, good_o = collections.Counter(), collections.Counter()
    for r in R:
        for k, v in r["base"]["traits"].items():
            good_t[k] += v == "good"
        for k, v in r["base"]["occupations"].items():
            good_o[k] += v == "good"
    res["trait_good_share"] = {k: round(v / n, 3) for k, v in sorted(good_t.items())}
    occ = {k: round(v / n, 3) for k, v in good_o.items() if k not in ("lending", "speculation")}
    res["occupation_good_share_range"] = [min(occ.values()), max(occ.values())]
    res["occupation_good_share"] = occ
    tp = collections.Counter(r["top_planet"] for r in R)
    res["top_planet"] = dict(tp.most_common())
    os.makedirs(os.path.join(os.path.dirname(__file__), "..", "data", "public"), exist_ok=True)
    json.dump(res, open(os.path.join(os.path.dirname(__file__), "..", "data", "public", "work_profile_metrics.json"), "w"), indent=1)
    print(json.dumps({k: res[k] for k in ("ablation", "stability", "occupation_good_share_range", "top_planet")}, indent=1))
    print(json.dumps(res["sensitivity"], indent=1))
