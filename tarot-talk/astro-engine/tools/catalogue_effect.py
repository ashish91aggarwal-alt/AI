"""How much does the make-up of the catalogue decide which line comes first? (audit part 3, 2026-12-19)

Adds five new Venus-led lines with planet mixes the catalogue does not have (Venus+Sun, +Mars, +Jupiter, +Saturn,
+Rahu), gives each its own rank baseline from 1,500 random charts (seed 1, as the real baseline), and counts on 300
other charts (seed 51) how often a Venus-led line comes first, and how often each planet is the strongest work planet.
The work planet never reads the catalogue, so its share must not move; the first line's planet share does.
Output: data/public/catalogue_effect.json
"""
import sys as _sys
if __name__ == "__main__":
    _sys.exit("part 3 tool, obsolete since part 4: occupations are read one by one from traits, so the catalogue cannot shift any reading (tests/test_work_profile.py checks it on alternative catalogues). Its last output is kept in data/public/catalogue_effect.json.")

import collections, json, os, sys
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(__file__))
from random_charts import chart  # noqa: E402
import career_fit as CF  # noqa: E402
import work_model as WM  # noqa: E402

ON = "2026-12-19"
NEW = {f"zz_venus_{q.lower()}": {"Venus": .6, q: .4} for q in ("Sun", "Mars", "Jupiter", "Saturn", "Rahu")}


def pz(args):
    i, seed = args
    return {p: x for p, x in CF.planet_fitness(chart(i, seed), ON).items()}


if __name__ == "__main__":
    with Pool(os.cpu_count()) as p:
        B = p.map(pz, [(i, 1) for i in range(1500)], chunksize=20)
        T = p.map(pz, [(i, 51) for i in range(300)], chunksize=20)
    bl = CF._baseline()
    for k, w in NEW.items():
        raw = sorted(sum(pf[q]["z"] * x for q, x in w.items()) for pf in B)
        bl["lines"][k] = {"mean": sum(raw) / len(raw), "sd": (sum((r - sum(raw) / len(raw)) ** 2 for r in raw) / len(raw)) ** .5,
                          "q": [raw[min(len(raw) - 1, int(len(raw) * j / 400))] for j in range(1, 400)]}
        CF.TWINS[k] = []; CF.META[k] = {"function": "test", "industry": "test", "basis": "test"}; WM.LINES[k] = (["salaried"], False)

    def shares(work):
        CF.WORK = work
        lead = collections.Counter()
        for pf in T:
            rows = CF._lines(pf, False)
            g = CF.top_group(rows, 1)
            for k in g:
                lead[next(iter(next(r for r in rows if r["key"] == k)["planets"]))] += 1 / len(g)
        return {p: round(v / len(T), 3) for p, v in lead.most_common()}
    saved = list(CF.WORK)
    before = shares(saved)
    after = shares(saved + [(k, k, k, w, False, False) for k, w in NEW.items()])
    planet = collections.Counter(max(pf, key=lambda p: pf[p]["z"]) for pf in T)
    res = {"charts": len(T), "first_line_led_by_planet_before": before, "after_adding_5_venus_lines": after,
           "work_planet_share_unchanged_by_catalogue": {p: round(v / len(T), 3) for p, v in planet.most_common()}}
    json.dump(res, open(os.path.join(os.path.dirname(__file__), "..", "data", "public", "catalogue_effect.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))
