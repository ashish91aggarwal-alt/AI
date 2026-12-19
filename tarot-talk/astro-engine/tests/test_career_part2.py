"""Tests for the career/wealth audit, part 2 (2026-12-19): profession combinations, per-line money, the rebuilt
50-year model, divisional time margins, unknown dimensions.

  python3 tests/test_career_part2.py          (about 1-2 minutes)
"""
import collections
import os
import sys
from multiprocessing import Pool

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "engine"))
sys.path.insert(0, os.path.join(ROOT, "rules"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from random_charts import chart  # noqa: E402
from evidence import ChartFacts  # noqa: E402
import career_fit as CF  # noqa: E402
import profession_combos as PC  # noqa: E402
import profession_money as PM  # noqa: E402
import life_path as LP  # noqa: E402
import wealth as W  # noqa: E402
import corpus_loader  # noqa: E402

ON = "2026-12-19"
N = 60
fails, count = [], [0]


def check(name, ok, detail=""):
    count[0] += 1
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  {detail}"))
    if not ok:
        fails.append(name)


def one(i):
    b = chart(i, 11)
    lp = LP.run(b, {}, start=2027, years=30)
    cmp_ = PM.profession_compare(b, ON)
    return b, lp, cmp_


if __name__ == "__main__":
    CORPUS = {r["id"] for r in corpus_loader.load_all()}
    keys = [w[0] for w in CF.WORK]

    # ---- combinations: every cited id exists; every line in the domain map exists
    cc = ChartFacts.synthetic(0, {"Moon": 0, "Mars": 9, "Mercury": 9, "Sun": 1, "Jupiter": 1, "Venus": 1, "Saturn": 1, "Rahu": 2})
    r = PC.combinations(cc)
    check("JP 15.57: Mars and Mercury in the 10th from the Moon -> 'living by science'", any(x["id"] == "jp15.m10.Mars_Mercury" for x in r["combinations"]))
    cc2 = ChartFacts.synthetic(0, {"Moon": 0, "Mars": 9, "Mercury": 1, "Sun": 1, "Jupiter": 1, "Venus": 1, "Saturn": 1, "Rahu": 2})
    check("JP 15.57: Mars alone there -> no pair combination", not any(x["id"].startswith("jp15.m10") for x in PC.combinations(cc2)["combinations"]))
    check("every domain line is a catalogue line", all(l in keys for ls in PC.DOMAIN_LINES.values() for l in ls))
    srcs = set()
    for i in range(30):
        rr = PC.combinations(ChartFacts(chart(i, 5), ON))
        for k in ("combinations", "gain_sources", "cancellations"):
            for x in rr[k]:
                srcs |= set(x["src"])
    check("every combination src id exists in the corpus", srcs <= CORPUS, srcs - CORPUS)

    # ---- per-line money: no invented score, exposure for every line, silence is not 'no'
    check("every catalogue line has a money exposure", set(PM.EXPOSURE) == set(keys), set(PM.EXPOSURE) ^ set(keys))
    with Pool(os.cpu_count()) as p:
        R = p.map(one, range(N))
    bad_keys, bad_rel, bad_silent = [], [], []
    for b, lp, cmp_ in R:
        for x in cmp_["lines"]:
            m = x["money"]
            if any(k in m for k in ("score", "money_index", "rank")):
                bad_keys.append(x["key"])
            if not set(m["relevant"]) <= set(W.DIMS):
                bad_rel.append(x["key"])
            if not m["gain_source"]["named"] and "texts silent" not in m["gain_source"]["say"]:
                bad_silent.append(x["key"])
    check("no money score per line", not bad_keys, bad_keys[:5])
    check("relevant readings are real wealth dimensions", not bad_rel, bad_rel[:5])
    check("no verse naming a gain source reads as 'texts silent', never 'no'", not bad_silent)
    w0 = W.wealth(R[0][0], ON)
    check("asset appreciation and access are always Unknown", all(w0["ratings"][d] == "Unknown" for d in W.UNKNOWN_DIMS))

    # ---- rebuilt 50-year model: chart decides between lines, timing only within a line
    order_ok, timing_ok, wins = True, True, collections.Counter()
    for b, lp, cmp_ in R:
        L = lp["life"]
        o_life = sorted(L, key=lambda k: L[k]["rank_key"])
        cf_rows = {x["key"]: x for x in cmp_["lines"]}
        o_cf = sorted(cf_rows, key=lambda k: (LP.TIER[cf_rows[k]["work_verdict"]], -cf_rows[k]["work_rel"]))
        order_ok &= o_life[:5] == o_cf[:5]
        for k, ys in lp["years"].items():
            dev = [y["score"] - L[k]["level"] for y in ys]
            timing_ok &= abs(sum(dev) / len(dev)) < 2.5
        first = L[o_life[0]]
        for k in [o_life[0]] + first["tied_with"]:
            wins[k] += 1
    check("the 50-year ranking between lines is the chart ranking (career_fit), nothing else", order_ok)
    check("timing moves years within a line, averaging out over the line's own span", timing_ok)
    exp = N / len(keys)
    twin_gap = [(k, t, wins[k], wins[t]) for k, ts in CF.TWINS.items() for t in ts if wins[k] != wins[t]
                and not ({k, t} & {x[0] for x in CF.WORK if x[5]})]
    # twins can still differ when a house rule (stock in the 12th, capital) changes one twin's verdict; report, test the order
    WTS = {x[0]: x[3] for x in CF.WORK}
    tie_ok = True
    for b, lp, cmp_ in R:
        L = lp["life"]
        for k in L:
            same = {t for t in L if t != k and L[t]["rank_key"][:2] == L[k]["rank_key"][:2] and WTS[t] == WTS[k]}
            tie_ok &= same == set(L[k]["tied_with"])
    check("lines the chart cannot separate are named as tied (catalogue order breaks no tie)", tie_ok)
    print(f"  info: twins with different win counts (verdict differs by a house rule): {twin_gap[:6]}")
    print(f"  info: expected wins per line if every line had the same chance: {exp:.1f}")
    print(f"  info: 50-year winners over {N} charts: {wins.most_common(8)}")
    check("old profile keys still accepted", isinstance(LP.run(R[0][0], {"exclude": ["ops"]}, years=5)["life"], dict)
          and "operations" not in LP.run(R[0][0], {"exclude": ["ops"]}, years=5)["life"])

    # ---- divisional time margins are consistent: a finer division never has a wider window
    tm = CF.time_margins(R[0][0])
    tot = {k: v["earlier_min"] + v["later_min"] for k, v in tm.items()}
    check("time margins shrink with finer divisions (D1 >= D2 >= D9 >= D10)", tot["D1"] >= tot["D2"] >= tot["D9"] >= tot["D10"], tot)

    # ---- bias of the combination layer: how often each line is named
    named = collections.Counter()
    for b, lp, cmp_ in R:
        for x in cmp_["lines"]:
            if x["combos"]:
                named[x["key"]] += 1
    print(f"  info: lines named by a stable combination (of {N} charts): {named.most_common(10)}")
    never = [k for k in keys if named[k] == 0]
    print(f"  info: lines no combination ever names in this sample: {len(never)} of {len(keys)}")

    print(f"\ncareer part 2: {count[0] - len(fails)} of {count[0]} pass")
    sys.exit(1 if fails else 0)
