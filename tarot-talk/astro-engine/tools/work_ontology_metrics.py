"""Part 5 metrics: before/after coverage of the work ontology, evidence classes, verse firing, separability within
industries, base rates, robustness and layer dependence (seeded random charts, seed 77; no real person).

  python3 tools/work_ontology_metrics.py [n_charts] [part4_ontology.json]   -> data/public/work_ontology_p5_metrics.json
The part 4 ontology file (git show 36ba3a7:tarot-talk/astro-engine/rules/work_ontology.json) gives the 'before' column."""
import json, os, sys
from collections import Counter, defaultdict
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "engine")]
import numpy as np  # noqa: E402
from random_charts import chart  # noqa: E402
import work_profile as WP  # noqa: E402
import work_ontology as WO  # noqa: E402

ON = "2026-12-19"
OUT = os.path.join(HERE, "..", "data", "public", "work_ontology_p5_metrics.json")


def one(i):
    b = chart(i, seed=77)
    A, info, _ = WP.families(b, ON)
    r0 = WP.read(A, info)
    r_nomod = WP.read(A, info, WP.Config(layers=frozenset({"in10"})))
    vs = WP.verses_on_chart(b, ON, info)
    R = WP.robust(b, ON, 15)
    rec = R["recommendation"]
    T = r0["traits"]
    dis = sum(1 for t, v in vs.items() for x in v if x["time_stable"] and t in T and
              ((x["polarity"] == "+" and T[t]["verdict"] == "avoid") or (x["polarity"] == "-" and T[t]["verdict"] == "good")))
    agree = sum(1 for t, v in vs.items() for x in v if x["time_stable"] and t in T and
                ((x["polarity"] == "+" and T[t]["verdict"] == "good") or (x["polarity"] == "-" and T[t]["verdict"] == "avoid")))
    fired = [(t, x["src"], x["condition"]) for t, v in vs.items() for x in v if x["time_stable"]]
    return {"occ": {k: x["verdict"] for k, x in r0["occupations"].items()},
            "occ_nomod": {k: x["verdict"] for k, x in r_nomod["occupations"].items()},
            "traits": {k: x["verdict"] for k, x in T.items()},
            "fired": fired, "dis": dis, "agree": agree,
            "supported": rec["occupations_supported"], "dep": list(rec["depends_on_layer"]),
            "supported_traits": rec["traits_supported"]}


def main(n, p4path):
    O, E = WO.ontology(), WO.evidence()["evidence"]
    out = {"n_charts": n, "seed": 77, "on": ON}
    # ---- before
    if p4path and os.path.exists(p4path):
        P4 = json.load(open(p4path))
        out["before"] = {"traits": len(P4["traits"]), "occupations": len(P4["occupations"]),
                         "traits_with_modern_only": sorted(k for k, x in P4["traits"].items() if x.get("modern_significators")),
                         "audit": {k: v["kind"] for k, v in O["audit_part4"].items()},
                         "axes_covered": "none: one flat list (no axes)"}
    # ---- after: ontology
    ax = defaultdict(Counter)
    for k, x in O["characteristics"].items():
        ax[x["axis"]][E[k]["best_class"]] += 1
    ax["subject"] = Counter(E[k]["best_class"] for k in O["subjects"])
    sig_def = {t for t in O["traits"] if WO.significators(t, True)}
    sig_cls = {t for t in O["traits"] if WO.significators(t, False)}
    out["after"] = {"axes": len(O["axes"]), "characteristics": len(O["characteristics"]), "subjects": len(O["subjects"]),
                    "industries": len(O["industries"]), "occupations": len(O["occupations"]),
                    "best_class_by_axis": {a: dict(sorted(c.items())) for a, c in ax.items()},
                    "best_class_total": dict(sorted(Counter(e["best_class"] for e in E.values()).items())),
                    "readable_through_planets_default": len(sig_def), "readable_classical_only": len(sig_cls),
                    "of_traits": len(O["traits"]),
                    "class1_listed": sum(len(e["class1"]) for e in E.values()),
                    "class1_applicable": sum(1 for e in E.values() for x in e["class1"] if x["atoms"] is not None),
                    "class1_not_applied_reasons": dict(Counter(x.get("not_applied_because") for e in E.values() for x in e["class1"] if x["atoms"] is None)),
                    "class2_entries": sum(len(e["class2"]) for e in E.values()),
                    "class2_mundane_entries": sum(1 for e in E.values() for x in e["class2"] if x.get("mundane"))}
    occ = O["occupations"]
    core_read = {k: sum(1 for c in o["core"] if c in sig_def) / len(o["core"]) for k, o in occ.items()}
    out["after"]["occupation_core_readable_share_mean"] = round(float(np.mean(list(core_read.values()))), 3)
    out["after"]["occupations_no_core_readable"] = sorted(k for k, v in core_read.items() if v == 0)
    out["after"]["occupations_all_core_readable"] = len([k for k, v in core_read.items() if v == 1])
    # within-industry separability by significator sets of the readable core
    by = defaultdict(list)
    for k, o in occ.items():
        by[o["isic5"]].append(k)
    sigset = {k: frozenset(p for c in o["core"] for p in WO.significators(c, True)) for k, o in occ.items()}
    pairs = [(a, b) for ks in by.values() for i, a in enumerate(ks) for b in ks[i + 1:]]
    out["after"]["same_industry_pairs"] = len(pairs)
    out["after"]["same_industry_pairs_same_planets"] = sorted(f"{a}/{b}" for a, b in pairs if sigset[a] == sigset[b] and sigset[a])
    # ---- charts
    with Pool(os.cpu_count()) as p:
        R = p.map(one, range(n), chunksize=2)
    diff = Counter()
    for a, b in pairs:
        diff[(a, b)] = sum(r["occ"][a] != r["occ"][b] for r in R if "not assessable" not in (r["occ"][a], r["occ"][b]))
    out["charts"] = {
        "same_industry_pairs_differing_on_some_chart": round(sum(1 for v in diff.values() if v) / len(pairs), 3),
        "same_industry_pair_difference_rate_mean": round(float(np.mean([v / n for v in diff.values()])), 3),
        "healthcare_pairs": {f"{a}/{b}": round(diff[(a, b)] / n, 3) for a, b in pairs if occ[a]["isic5"] == "R" and
                             {a, b} <= {"medicine", "surgeon", "nursing_care", "hospital_admin", "pharmacist", "lab_technologist", "paramedic"}},
        "verses_fired_per_chart_mean": round(float(np.mean([len(r["fired"]) for r in R])), 2),
        "verse_fire_rate": None,
        "verse_disagreements_per_chart_mean": round(float(np.mean([r["dis"] for r in R])), 2),
        "verse_agreements_per_chart_mean": round(float(np.mean([r["agree"] for r in R])), 2),
        "occupation_verdicts_default": dict(Counter(v for r in R for v in r["occ"].values())),
        "occupation_verdicts_modern_off": dict(Counter(v for r in R for v in r["occ_nomod"].values())),
        "charts_with_supported_occupation_pm15": round(sum(1 for r in R if r["supported"]) / n, 3),
        "supported_occupations_median_pm15": float(np.median([len(r["supported"]) for r in R])),
        "charts_with_supported_occupation_free_of_layer_pm15": round(sum(1 for r in R if set(r["supported"]) - set(r["dep"])) / n, 3),
        "supported_traits_median_pm15": float(np.median([len(r["supported_traits"]) for r in R])),
    }
    vf = Counter(f for r in R for f in set(r["fired"]))
    rates = [c / n for c in vf.values()]
    out["charts"]["verse_fire_rate"] = {"distinct_verses_seen": len(vf), "median": round(float(np.median(rates)), 3) if rates else None,
                                        "max": round(max(rates), 3) if rates else None}
    br = WP.base_rates()
    g = {k: v["good"] for k, v in br.items() if v["good"] is not None and not occ[k]["never"]}
    npl = {k: len(sigset[k] | frozenset(p for t in occ[k]["traits"] for p in WO.significators(t, True))) for k in g}
    out["base_rates"] = {"good_min": min(g.values()), "good_max": max(g.values()), "n": len(g),
                         "corr_with_planets_behind": round(float(np.corrcoef(list(g.values()), [npl[k] for k in g])[0, 1]), 3),
                         "not_readable": sorted(k for k, v in br.items() if v["good"] is None)}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(out, open(OUT, "w"), indent=1)
    print(json.dumps(out, indent=1)[:6000])


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 150, sys.argv[2] if len(sys.argv) > 2 else "/tmp/work_ontology_p4.json")
