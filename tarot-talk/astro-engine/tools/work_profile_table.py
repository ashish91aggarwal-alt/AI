"""Builds rules/work_profile_table.json: the factor families of every planet on N random charts (seed 1).

work_profile places planets, traits and occupations by rank among these charts under ANY configuration (layers on or
off, alternative readings, changed weights), so one table serves every variant and any catalogue: a new occupation
needs no new baseline. Re-run when career_fit.FORMULA_VERSION or work_profile.VERSION changes:
  python3 tools/work_profile_table.py [n_charts]"""
import json, os, sys
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "engine"))
from random_charts import chart  # noqa: E402
import career_fit as CF  # noqa: E402
import work_profile as WP  # noqa: E402

ON = "2026-12-19"


def row(i):
    A, _, _ = WP.families(chart(i, seed=1), ON)
    return [[round(float(v), 4) for v in r] for r in A]


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 1500
    with Pool(os.cpu_count()) as p:
        A = p.map(row, range(n), chunksize=20)
    json.dump({"version": WP.VERSION, "formula": CF.FORMULA_VERSION, "n": n, "seed": 1, "on": ON, "window_min": CF.TIME_WINDOW,
               "planets": list(WP.PLANETS), "columns": list(WP.FAM) + ["debilitated"],
               "note": "random births 1940-2010 worldwide (tools/random_charts.py); one row per chart, one line per planet",
               "A": A}, open(WP.TABLE, "w"), separators=(",", ":"))
    print("rows", n)
