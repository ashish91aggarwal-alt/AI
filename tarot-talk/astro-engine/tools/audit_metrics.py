"""Reproduce the before/after table of AUDIT_CAREER_WEALTH_2026-12-19.md, section 3.

usage: python3 tools/audit_metrics.py [engine_dir] [n_charts]      (defaults: this repo's engine/, 300)

Charts: births drawn by random.Random(i) for i in 0..n-1 (1940-2010, lat -45..60, lon -120..140, UT), the same
generator used to measure the engine before the audit, so old and new code are compared on the same charts.
Entropy is in nats (natural log); its maximum is ln(number of lines). Run it on an old checkout's engine/ to get the
"before" column (old engines crash on some pre-1960 births in life_path only; career_fit is unaffected).
"""
import sys as _sys
if __name__ == "__main__":
    _sys.exit("part 1-3 tool, obsolete since part 4: it measured which line comes FIRST, and part 4 no longer names a first choice. Use tools/work_profile_metrics.py.")

import collections
import json
import math
import os
import random
import sys
from datetime import datetime, timedelta

ENG = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "engine"))
N = int(sys.argv[2]) if len(sys.argv) > 2 else 300
sys.path.insert(0, ENG)
sys.path.insert(0, os.path.join(ENG, "..", "rules"))
from chart import BirthData  # noqa: E402
import career_fit as CF  # noqa: E402
from analysis import analyse  # noqa: E402
ON = "2026-12-11"


def rb(i):
    r = random.Random(i)
    return BirthData(r.randint(1940, 2010), r.randint(1, 12), r.randint(1, 28), r.randint(0, 23), r.randint(0, 59), 0.0,
                     r.uniform(-45, 60), r.uniform(-120, 140))


def shift(b, m):
    t = datetime(b.year, b.month, b.day, b.hour, b.minute) + timedelta(minutes=m)
    return BirthData(t.year, t.month, t.day, t.hour, t.minute, b.tz_hours, b.lat, b.lon)


def one(i):
    b = rb(i)
    cf = CF.career_fit(b, ON)
    t = [x["key"] for x in cf["work"][:3]]
    an = analyse(b, ON)["planets"]
    fit = {p: x.get("fit", 0) for p, x in cf["planets"].items()}
    grp = CF.top_group(cf["work"], 1) if hasattr(CF, "top_group") else [t[0]]
    out = {"top": t, "group": grp, "contra": [p for p in fit if an[p]["F"] < 0 and fit[p] >= 1.0],
           "gm": sum(1 for w in cf["work"] if w["verdict"] == "good" and an[w["main"]]["F"] < 0),
           "verd": dict(collections.Counter(x["verdict"] for x in cf["work"])),
           "mix": tuple(sorted(cf["work"][0]["planets"].items()))}
    ts = {}
    for m in (5, 15):
        a = [x["key"] for x in CF.career_fit(shift(b, -m), ON)["work"][:3]]
        c = [x["key"] for x in CF.career_fit(shift(b, m), ON)["work"][:3]]
        ts[m] = (a[0] == t[0] == c[0], set(a) == set(t) == set(c))
    out["ts"] = ts
    try:
        from wealth import wealth
        out["contrast"] = wealth(b, ON)["earning_vs_wealth"].split(":")[0]
    except ImportError:
        out["contrast"] = None
    return out


if __name__ == "__main__":
    from multiprocessing import Pool
    with Pool(4) as p:
        R = p.map(one, range(N))
    c1 = collections.Counter(r["top"][0] for r in R)
    cg = collections.Counter(k for r in R for k in r["group"])   # a tie is a shared win
    never = [x[0] for x in CF.WORK if x[0] not in cg and not x[5]]
    H = -sum(v / N * math.log(v / N) for v in c1.values())
    V = collections.Counter()
    for r in R:
        V.update(r["verd"])
    tot = sum(V.values())
    res = {"engine": ENG, "n": N, "top1": c1.most_common(), "entropy_nats": round(H, 2), "entropy_max_nats": round(math.log(len(CF.WORK)), 2),
           "distinct_top_lines": len(c1),
           "lines_never_first_when_ties_shared": never, "max_share_vs_uniform": round(max(cg.values()) / N * len(CF.WORK), 2), "distinct_top_mixes": len({r["mix"] for r in R}),
           "share_functional_malefic_fit_ge_1": round(sum(1 for r in R if r["contra"]) / N, 3),
           "good_lines_led_by_functional_malefic": round(sum(r["gm"] for r in R) / N, 2),
           "top1_stable": {m: round(sum(r["ts"][m][0] for r in R) / N, 3) for m in (5, 15)},
           "top3_set_stable": {m: round(sum(r["ts"][m][1] for r in R) / N, 3) for m in (5, 15)},
           "verdict_share": {k: round(v / tot, 3) for k, v in V.items()},
           "earning_vs_keeping": dict(collections.Counter(r["contrast"] for r in R))}
    print(json.dumps(res, indent=1))
