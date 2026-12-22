"""Is the Gauquelin test able to find an effect if there is one? (audit part 3, 2026-12-19)

Runs ONLY on the DEVELOPMENT half (sha256(OGID) first hex 0-7), so the held-out half stays untouched. Three checks:
  1. data suitability: how many birth times are rounded to the hour / half hour, birth years, group sizes;
  2. positive control: Gauquelin's own claim (Mars just past rising or culminating, his "plus zones" = sectors 36,1,2,3
     and 9,10,11,12 of 36, for sports champions). If the file shows it, the data CAN carry a planet-position signal;
  3. power: plant a known effect (relabel a fraction of people with the engine's top study line) and see from what
     fraction the year-shuffle test (the same as the held-out H1) detects it.
Output: data/public/empirical_design_check.json (aggregates only).
"""
import csv, hashlib, json, os, random, statistics, sys, collections
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(__file__))
import profession_empirical as PE  # noqa: E402
from random_charts import BirthData  # noqa: E402
import career_fit as CF  # noqa: E402
import swisseph as swe  # noqa: E402

ON = "1990-01-01"


def dev_rows():
    fix = PE._lon_fix()
    out = []
    for r in csv.DictReader(open(os.path.join(PE.HERE, "ogdb-time.csv"), encoding="utf-8"), delimiter=";"):
        if not r["DATE-UT"] or r["OCCU"] not in PE.GROUP or hashlib.sha256(r["OGID"].encode()).hexdigest()[0] >= "8":
            continue
        d, t = r["DATE-UT"].split(" "); y, m, dd = map(int, d.split("-")); hh, mi = map(int, t.split(":")[:2])
        lat, lon = float(r["LAT"]), float(r["LG"])
        lt = r["DATE"].split(" ")[1] if " " in r["DATE"].strip() else ""
        loc_min = lt.split(":")[1] if lt.count(":") >= 1 else ""     # local clock minute; "" when the file has no local time
        out.append((BirthData(y, m, dd, hh, mi, 0.0, lat, fix(r, lat, lon)), PE.GROUP[r["OCCU"]], y, r["CY"], loc_min))
    return out


def mars_sector(b):
    jd = swe.julday(b.year, b.month, b.day, b.hour + b.minute / 60)
    cusps, ascmc = swe.houses(jd, b.lat, b.lon, b"P")
    eps = swe.calc_ut(jd, swe.ECL_NUT)[0][0]
    pos = swe.calc_ut(jd, swe.MARS)[0]
    return int(swe.house_pos(ascmc[2], b.lat, eps, (pos[0], pos[1]), b"G"))


def score(item):
    b, g, y, cy, lm = item
    try:
        pf = CF.planet_fitness(b, ON, 5)
        rel = {w["key"]: w["rel"] for w in CF._lines(b, ON, False, 5)}   # part 4 signature
        return {"g": g, "y": y, "rel": {k: rel[k] for k in PE.LINES}, "mars": mars_sector(b), "lm": lm}
    except Exception as e:  # noqa: BLE001
        return {"err": str(e)[:80]}


def shuffle_test(R, labels, rnd, n=300):
    rank = lambda r, k: PE.rank_of(r["rel"], k)
    obs = statistics.mean(rank(r, labels[i]) for i, r in enumerate(R))
    by_year = collections.defaultdict(list)
    for i, r in enumerate(R):
        by_year[r["y"]].append(i)
    null = []
    for _ in range(n):
        lab = list(labels)
        for idx in by_year.values():
            g = [labels[i] for i in idx]; rnd.shuffle(g)
            for i, gg in zip(idx, g): lab[i] = gg
        null.append(statistics.mean(rank(r, lab[i]) for i, r in enumerate(R)))
    return obs, statistics.mean(null), statistics.pstdev(null), (1 + sum(x <= obs for x in null)) / (1 + n)


if __name__ == "__main__":
    P = dev_rows()
    with Pool(os.cpu_count()) as p:
        R = [r for r in p.map(score, P, chunksize=50) if "err" not in r]
    res = {"half": "development (sha256(OGID)[0] in 0-7)", "people": len(R), "formula": CF.FORMULA_VERSION}
    # 1. suitability
    mins = [r["lm"] for r in R if r["lm"]]
    res["people_with_local_clock_time"] = len(mins)
    res["local_time_on_the_hour"] = round(sum(m == "00" for m in mins) / len(mins), 3)
    res["local_time_on_the_half_hour"] = round(sum(m in ("00", "30") for m in mins) / len(mins), 3)
    res["expected_if_exact"] = {"hour": round(1 / 60, 3), "half_hour": round(2 / 60, 3)}
    ys = sorted(r["y"] for r in R); res["birth_years"] = [ys[0], ys[len(ys) // 2], ys[-1]]
    res["groups"] = dict(collections.Counter(r["g"] for r in R))
    # 2. positive control: Mars in Gauquelin plus zones (sectors 36,1,2,3, 9,10,11,12)
    plus = {36, 1, 2, 3, 9, 10, 11, 12}
    rate = lambda rs: round(sum(r["mars"] in plus for r in rs) / max(1, len(rs)), 4)
    sp = [r for r in R if r["g"] == "sports"]; ot = [r for r in R if r["g"] != "sports"]
    rnd = random.Random(7)
    by_year = collections.defaultdict(list)
    for i, r in enumerate(R):
        by_year[r["y"]].append(i)
    obs = rate(sp); null = []
    for _ in range(1000):
        lab = [None] * len(R)
        for idx in by_year.values():
            g = [R[i]["g"] for i in idx]; rnd.shuffle(g)
            for i, gg in zip(idx, g): lab[i] = gg
        null.append(rate([R[i] for i in range(len(R)) if lab[i] == "sports"]))
    res["positive_control_mars_plus_zones"] = {"sports": obs, "others": rate(ot), "chance_8_of_36": round(8 / 36, 4),
                                               "year_shuffle_null": round(statistics.mean(null), 4),
                                               "z": round((obs - statistics.mean(null)) / statistics.pstdev(null), 2),
                                               "p_one_sided": round((1 + sum(x >= obs for x in null)) / 1001, 4)}
    # 3. power. Review 1 (part 3): planting the engine's own TOP line is an upper bound. Here a planted person gets a
    # line drawn at random from the engine's top 3 of the 10 study lines (a weaker, more realistic signal); 100 plants
    # per level, each judged against one null built once from 300 within-year shuffles of the true labels.
    true = [r["g"] for r in R]
    base = shuffle_test(R, true, random.Random(1), n=300)
    res["engine_on_dev_half"] = {"mean_rank": round(base[0], 4), "null": round(base[1], 4), "z": round((base[0] - base[1]) / base[2], 2)}
    top3 = [sorted(PE.LINES, key=lambda k: (PE.rank_of(r["rel"], k), k))[:3] for r in R]
    power = {}
    for f in (0.005, 0.01, 0.02, 0.05):
        hits = 0
        for rep in range(100):
            rr = random.Random(1000 * rep + int(f * 1000))
            lab = list(true)
            for i in rr.sample(range(len(R)), int(f * len(R))):
                lab[i] = rr.choice(top3[i])
            o = statistics.mean(PE.rank_of(r["rel"], lab[i]) for i, r in enumerate(R))
            hits += (o - base[1]) / base[2] < -1.645
        power[str(f)] = f"{hits}/100 detected (one-sided p<0.05)"
    res["power_planted_top3"] = power
    # 4. exact-looking times only (local minute not :00 or :30): the +-5 min gated factors mean little for rounded times
    ex = [i for i, r in enumerate(R) if r["lm"] and r["lm"] not in ("00", "30")]
    sub = [R[i] for i in ex]
    o = shuffle_test(sub, [r["g"] for r in sub], random.Random(2), n=300)
    res["engine_on_unrounded_times_dev"] = {"people": len(sub), "mean_rank": round(o[0], 4), "null": round(o[1], 4),
                                            "z": round((o[0] - o[1]) / o[2], 2), "p_one_sided": round(o[3], 4)}
    json.dump(res, open(os.path.join(PE.HERE, "empirical_design_check.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))
