"""Does career_fit pick out real professions better than chance? Test on public timed births (audit 2026-12-19).

Data: Open Gauquelin Database (data/public/ogdb-time.csv): 24,539 civil-register birth times with occupation,
mostly French/Italian/German/Belgian/Dutch/US notables born 1800s-1950s.
Mapping (our choice, fixed before looking at results): 10 occupation groups -> 10 career_fit lines.
Metric: for each person, rank the 10 lines by career_fit's relative score; record the rank of the person's true line
(1 = top, 5.5 = chance). Null: shuffle occupations among people born in the same year (removes slow-planet / birth-year
confounds), 200 times. Also per line: how often its own group puts it in the top 3, vs the shuffled rate.
Output (aggregates only): data/public/profession_results.json.
  python3 tools/profession_empirical.py [max_people] [window_min]
"""
import csv, json, os, random, statistics, sys, collections
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(__file__))
from random_charts import BirthData  # noqa: E402  (sets sys.path)
import career_fit as CF  # noqa: E402

HERE = os.path.join(os.path.dirname(__file__), "..", "data", "public")
SPORT = {"cyclist", "football-player", "athletics-competitor", "boxer", "american-football-player", "basketball-player", "rugby-union-player",
         "rugby-player", "tennis-player", "rugby-league-player", "motor-sports-competitor", "skier", "swimmer", "fencer", "sportsperson", "golfer",
         "rower", "baseball-player", "field-hockey-player", "weightlifter", "gymnast", "wrestler", "equestrian", "basque-pelota-player",
         "sport-shooter", "handball-player", "mountaineer", "billard-player", "sport-sailer", "winter-sports-practitioner", "figure-skater",
         "volleyball-player", "canoeist", "judoka", "bowler", "diver", "table-tennis-player", "bobsledder", "modern-pentathlete"}
GROUP = {**{o: "sports" for o in SPORT},
         "military-personnel": "defence_police", "physician": "medicine", "politician": "politics",
         "painter": "visual_arts", "artist": "visual_arts", "sculptor": "visual_arts", "cartoonist": "visual_arts",
         "actor": "performing_arts", "musician": "performing_arts", "singer": "performing_arts", "opera-singer": "performing_arts",
         "composer": "performing_arts", "conductor": "performing_arts", "dancer": "performing_arts",
         "scientist": "science", "mathematician": "science",
         "writer": "writing_media", "novelist": "writing_media", "poet": "writing_media", "journalist": "writing_media", "fictional-writer": "writing_media",
         "catholic-priest": "religious", "religious-leader": "religious", "executive": "management"}
LINES = sorted(set(GROUP.values()))
WINDOW = 5


def _lon_fix():
    try:
        import geonamescache
    except ImportError:
        return lambda r, lat, lon: lon
    idx = collections.defaultdict(list)
    for c in geonamescache.GeonamesCache(min_city_population=500).get_cities().values():
        idx[(c["name"].lower(), c["countrycode"])].append(c)
    def fix(r, lat, lon):   # some rows carry west-positive longitudes; trust the town's known position when it disagrees
        hits = [c for c in idx.get((r["PLACE"].strip().lower().title().lower(), r["CY"]), []) if abs(c["latitude"] - lat) < 1.5]
        if hits and abs(hits[0]["longitude"] - lon) > 1.0 and abs(hits[0]["longitude"] + lon) < 1.0:
            return -lon
        return lon
    return fix


def people(limit):
    fix = _lon_fix()
    rows = [r for r in csv.DictReader(open(os.path.join(HERE, "ogdb-time.csv"), encoding="utf-8"), delimiter=";")
            if r["DATE-UT"] and r["OCCU"] in GROUP]
    random.Random(3).shuffle(rows)
    out = []
    for r in rows[:limit]:
        d, t = r["DATE-UT"].split(" ")
        y, m, dd = map(int, d.split("-")); hh, mi = map(int, t.split(":")[:2])
        lat, lon = float(r["LAT"]), float(r["LG"])
        out.append((BirthData(y, m, dd, hh, mi, 0.0, lat, fix(r, lat, lon)), GROUP[r["OCCU"]], y))
    return out


def score(item):
    b, g, y = item
    try:
        pf = CF.planet_fitness(b, "1990-01-01", WINDOW)
        rel = {w["key"]: w["rel"] for w in CF._lines(b, "1990-01-01", False, WINDOW)}   # part 4 signature
        return {"g": g, "y": y, "rel": {k: rel[k] for k in LINES}}
    except Exception as e:  # noqa: BLE001
        return {"err": str(e)[:80]}


def rank_of(rel, k):
    return 1 + sum(1 for x in LINES if rel[x] > rel[k])


if __name__ == "__main__":
    lim = int(sys.argv[1]) if len(sys.argv) > 1 else 100000
    WINDOW = int(sys.argv[2]) if len(sys.argv) > 2 else WINDOW
    P = people(lim)
    with Pool(os.cpu_count()) as p:
        R = [r for r in p.map(score, P, chunksize=50) if "err" not in r]
    real = statistics.mean(rank_of(r["rel"], r["g"]) for r in R)
    by_year = collections.defaultdict(list)
    for i, r in enumerate(R):
        by_year[r["y"]].append(i)
    rnd = random.Random(11); null = []; null_top3 = collections.defaultdict(list)
    for _ in range(200):
        lab = [None] * len(R)
        for idx in by_year.values():
            g = [R[i]["g"] for i in idx]; rnd.shuffle(g)
            for i, gg in zip(idx, g): lab[i] = gg
        null.append(statistics.mean(rank_of(r["rel"], lab[i]) for i, r in enumerate(R)))
        for k in LINES:
            mem = [i for i in range(len(R)) if lab[i] == k]
            null_top3[k].append(sum(rank_of(R[i]["rel"], k) <= 3 for i in mem) / max(1, len(mem)))
    mu, sd = statistics.mean(null), statistics.pstdev(null)
    per = {}
    for k in LINES:
        mem = [r for r in R if r["g"] == k]
        if not mem:       # e.g. Catholic priests: no UT time or coordinates in the file
            per[k] = {"n": 0, "note": "no usable births"}; continue
        t3 = sum(rank_of(r["rel"], k) <= 3 for r in mem) / max(1, len(mem))
        m0, s0 = statistics.mean(null_top3[k]), statistics.pstdev(null_top3[k]) or 1e-9
        per[k] = {"n": len(mem), "top3_rate": round(t3, 4), "null_top3": round(m0, 4), "z": round((t3 - m0) / s0, 2)}
    res = {"formula": CF.FORMULA_VERSION, "window_min": WINDOW, "people": len(R), "lines": LINES,
           "mean_rank_true_line": round(real, 4), "null_mean": round(mu, 4), "null_sd": round(sd, 4), "z": round((real - mu) / sd, 2),
           "twins": {k: CF.TWINS[k] for k in LINES if CF.TWINS[k]}, "note": "ties share the better rank; lower rank = better; z < -2 would mean better than chance. 10 per-line tests: expect about 0.5 |z|>2 by chance.",
           "per_line": per}
    json.dump(res, open(os.path.join(HERE, "profession_results.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))
