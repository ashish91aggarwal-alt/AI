"""Held-out profession test (audit part 2, item 10). Pre-registered in tools/profession_heldout_prereg.md.

  python3 tools/profession_heldout.py            -> data/public/profession_heldout.json (aggregates only)
Scores ONLY the held-out half (sha256(OGID) first hex digit 8-f). Do not re-run after changing the engine to get a
better number; a new engine version needs a new pre-registration and a fresh split salt.
"""
import csv, hashlib, json, os, random, statistics, sys, collections
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(__file__))
import profession_empirical as PE  # noqa: E402  (sets sys.path, GROUP, LINES)
from random_charts import BirthData  # noqa: E402
import career_fit as CF  # noqa: E402
import profession_combos as PC  # noqa: E402

ON, WINDOW, SHUFFLES = "1990-01-01", 5, 1000


def heldout():
    fix = PE._lon_fix()
    out = []
    for r in csv.DictReader(open(os.path.join(PE.HERE, "ogdb-time.csv"), encoding="utf-8"), delimiter=";"):
        if not r["DATE-UT"] or r["OCCU"] not in PE.GROUP:
            continue
        if hashlib.sha256(r["OGID"].encode()).hexdigest()[0] < "8":
            continue                      # development half: never scored here
        d, t = r["DATE-UT"].split(" ")
        y, m, dd = map(int, d.split("-")); hh, mi = map(int, t.split(":")[:2])
        lat, lon = float(r["LAT"]), float(r["LG"])
        out.append((BirthData(y, m, dd, hh, mi, 0.0, lat, fix(r, lat, lon)), PE.GROUP[r["OCCU"]], y, r["CY"]))
    return out


def score(item):
    b, g, y, cy = item
    try:
        pf = CF.planet_fitness(b, ON, WINDOW)
        rel = {w["key"]: w["rel"] for w in CF._lines(b, ON, False, WINDOW)}   # part 4 signature
        sc = PC.stable_combinations(b, ON, WINDOW)
        named = sorted({k for x in sc["combinations"] for k in x["lines"]} & set(PE.LINES))
        return {"g": g, "y": y, "cy": cy, "rel": {k: rel[k] for k in PE.LINES}, "named": named, "cancel": len(sc["cancellations"])}
    except Exception as e:  # noqa: BLE001
        return {"err": str(e)[:80]}


def main():
    P = heldout()
    with Pool(os.cpu_count()) as p:
        R = p.map(score, P, chunksize=50)
    errs = sum("err" in r for r in R); R = [r for r in R if "err" not in r]
    rank = lambda r, k: PE.rank_of(r["rel"], k)
    h1 = statistics.mean(rank(r, r["g"]) for r in R)
    h2 = statistics.mean(r["g"] in r["named"] for r in R)
    by_year = collections.defaultdict(list)
    for i, r in enumerate(R):
        by_year[r["y"]].append(i)
    def null(cells, seed):
        rnd = random.Random(seed)
        a1, a2, al = [], [], collections.defaultdict(list)
        for _ in range(SHUFFLES):
            lab = [None] * len(R)
            for idx in cells.values():
                g = [R[i]["g"] for i in idx]; rnd.shuffle(g)
                for i, gg in zip(idx, g): lab[i] = gg
            a1.append(statistics.mean(rank(r, lab[i]) for i, r in enumerate(R)))
            a2.append(statistics.mean(lab[i] in r["named"] for i, r in enumerate(R)))
            for k in PE.LINES:
                mem = [i for i in range(len(R)) if lab[i] == k]
                if mem:
                    al[k].append(sum(k in R[i]["named"] for i in mem) / len(mem))
        return a1, a2, al
    n1, n2, nl = null(by_year, 20261219)
    by_cy = collections.defaultdict(list)                 # amendment 1: shuffle within (country, year)
    for i, r in enumerate(R):
        by_cy[(r["cy"], r["y"])].append(i)
    m1, m2, _ = null(by_cy, 20261220)
    p1 = (1 + sum(x <= h1 for x in n1)) / (1 + SHUFFLES)     # lower rank is better
    p2 = (1 + sum(x >= h2 for x in n2)) / (1 + SHUFFLES)
    p1b = (1 + sum(x <= h1 for x in m1)) / (1 + SHUFFLES)
    p2b = (1 + sum(x >= h2 for x in m2)) / (1 + SHUFFLES)
    z = lambda v, xs: round((v - statistics.mean(xs)) / (statistics.pstdev(xs) or 1e-9), 2)
    per = {}
    for k in PE.LINES:
        mem = [r for r in R if r["g"] == k]
        if not mem:
            per[k] = {"n": 0}; continue
        rate = sum(k in r["named"] for r in mem) / len(mem)
        per[k] = {"n": len(mem), "named_rate": round(rate, 4), "null_rate": round(statistics.mean(nl[k]), 4),
                  "p_one_sided": round((1 + sum(x >= rate for x in nl[k])) / (1 + len(nl[k])), 4),
                  "mean_rank": round(statistics.mean(rank(r, k) for r in mem), 3)}
    res = {"prereg": "tools/profession_heldout_prereg.md", "formula": CF.FORMULA_VERSION, "half": "held-out (sha256(OGID)[0] in 8-f)",
           "people": len(R), "errors": errs, "shuffles": SHUFFLES,
           "H1_mean_rank_true_line": round(h1, 4), "H1_null_mean": round(statistics.mean(n1), 4), "H1_null_sd": round(statistics.pstdev(n1), 4),
           "H1_p_one_sided": round(p1, 4),
           "H2_share_named": round(h2, 4), "H2_null_mean": round(statistics.mean(n2), 4), "H2_null_sd": round(statistics.pstdev(n2), 4),
           "H2_p_one_sided": round(p2, 4),
           "H1_z": z(h1, n1), "H1_direction": "worse than chance" if h1 > statistics.mean(n1) else "better than chance",
           "H2_z": z(h2, n2),
           "H1b_country_year_null_mean": round(statistics.mean(m1), 4), "H1b_z": z(h1, m1), "H1b_p_one_sided": round(p1b, 4),
           "H2b_country_year_null_mean": round(statistics.mean(m2), 4), "H2b_z": z(h2, m2), "H2b_p_one_sided": round(p2b, 4),
           "H3_people_with_cancellation": sum(r["cancel"] > 0 for r in R),
           "share_with_any_named_study_line": round(statistics.mean(bool(r["named"]) for r in R), 4),
           "per_line": per,
           "wealth": "unknown: no public dataset links timed births to wealth"}
    out = os.path.join(PE.HERE, "profession_heldout.json")
    runs = json.load(open(out)) if os.path.exists(out) else {}
    runs = runs if "runs" in runs else {"runs": [runs] if runs else []}
    runs["runs"].append(res)                            # every run is kept, never overwritten
    json.dump(runs, open(out, "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
