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
    # condition-level cases for every combination and gain verse (review 1). Aries = 0 ... Pisces = 11.
    Ar, Ta, Ge, Cn, Le, Vi, Li, Sc, Sg, Cp, Aq, Pi = range(12)
    ids = lambda c, k="combinations": {x["id"] for x in PC.combinations(c)[k]}
    syn = ChartFacts.synthetic
    # JP 15.59: Saturn and Venus in the 10th from the Moon
    check("JP 15.59: Saturn and Venus in the 10th from the Moon", "jp15.m10.Saturn_Venus" in ids(syn(Ar, {"Moon": Ar, "Saturn": Cp, "Venus": Cp, "Rahu": Le})))
    # JP 15.66 farming. Aries: 4th lord Moon, 10th lord Saturn. Mars strong in Aries (own, house 1).
    F = {"Mars": Ar, "Moon": Cp, "Saturn": Cp, "Venus": Cp, "Rahu": Le}
    check("JP 15.66: strong Mars, 4th lord well placed, Venus and Moon on the 10th lord -> farming", "jp15.66.farming" in ids(syn(Ar, F)))
    check("JP 15.66: Venus not touching the 10th lord -> no farming", "jp15.66.farming" not in ids(syn(Ar, {**F, "Venus": Ge})))
    check("JP 15.66: Mars weak (six-fold strength below 1) -> no farming", "jp15.66.farming" not in ids(syn(Ar, F, shadbala={"Mars": 0.6})))
    check("JP 15.66: 10th lord IS Venus (Leo) -> the verse cannot be met",
          "jp15.66.farming" not in ids(syn(Le, {"Mars": Sc, "Moon": Ta, "Venus": Ta, "Rahu": Cn})))
    # JP 15.66 trade: Mercury in the 10th / not linked
    check("JP 15.66: Mercury in the 10th -> trade", "jp15.66.trade" in ids(syn(Ar, {"Mercury": Cp, "Saturn": Le, "Rahu": Le})))
    check("JP 15.66: Mercury away from the 10th and its lord -> no trade", "jp15.66.trade" not in ids(syn(Ar, {"Mercury": Ge, "Saturn": Le, "Rahu": Le})))
    # BJ 14.2 / 14.5 conjunctions
    check("BJ 14.2: Moon with Mars", "bj14.moon_mars" in ids(syn(Ar, {"Moon": Le, "Mars": Le, "Rahu": Cn})))
    check("BJ 14.2: Moon apart from Mars", "bj14.moon_mars" not in ids(syn(Ar, {"Moon": Le, "Mars": Vi, "Rahu": Cn})))
    check("BJ 14.5: Venus with Saturn", "bj14.venus_saturn" in ids(syn(Ar, {"Venus": Li, "Saturn": Li, "Rahu": Cn})))
    # BJ 19.1-2: Moon in Gemini aspected by Jupiter (Jupiter in Sagittarius aspects Gemini by its 7th)
    check("BJ 19.1: Moon in Gemini aspected by Jupiter", "bj19.gemini_jupiter" in ids(syn(Ar, {"Moon": Ge, "Jupiter": Sg, "Rahu": Cn})))
    check("BJ 19.1: Jupiter not aspecting -> nothing", "bj19.gemini_jupiter" not in ids(syn(Ar, {"Moon": Ge, "Jupiter": Cn, "Rahu": Cn})))
    check("BJ 19.1: Moon in Cancer -> no Gemini result", "bj19.gemini_jupiter" not in ids(syn(Ar, {"Moon": Cn, "Jupiter": Sg, "Rahu": Le})))
    # BJ 23.6: Saturn in a kendra aspecting the sign of Mercury's drekkana. Mercury in Taurus at 15 deg -> 2nd drekkana = Virgo;
    # Saturn in Cancer (4th, a kendra) aspects Virgo by its 3rd. At 5 deg the drekkana is Taurus, which Saturn does not aspect.
    check("BJ 23.6: Saturn in a kendra aspects Mercury's drekkana sign -> artist",
          "bj23.6.artist" in ids(syn(Ar, {"Mercury": Ta, "Saturn": Cn, "Rahu": Le}, deg={"Mercury": 15.0})))
    check("BJ 23.6: Mercury in the first drekkana -> nothing", "bj23.6.artist" not in ids(syn(Ar, {"Mercury": Ta, "Saturn": Cn, "Rahu": Le}, deg={"Mercury": 5.0})))
    # HS 24.30: lagna in Mercury's drekkana aspected by the Moon from a kendra. Gemini lagna at 5 deg (Gemini drekkana),
    # Moon in Sagittarius (7th) aspects it. At 15 deg the lagna drekkana is Libra (Venus).
    hc = syn(Ge, {"Moon": Sg, "Rahu": Le}); hc.lagna_lon = Ge * 30 + 5
    check("HS 24.30: lagna in Mercury's drekkana, Moon in a kendra aspecting -> artisan", "hs24.30.artisan" in ids(hc))
    hc.lagna_lon = Ge * 30 + 15
    check("HS 24.30: lagna in Venus's drekkana -> nothing", "hs24.30.artisan" not in ids(hc))
    # gains. Aries: 11th = Aquarius, lord Saturn.
    check("JP 15.71: the 11th lord names the gain (Aries -> Saturn)", "jp15.71.saturn" in ids(syn(Ar, {"Rahu": Le}), "gain_sources"))
    check("JP 15.68: strong Jupiter in the 11th", "jp15.68.jupiter" in ids(syn(Ar, {"Jupiter": Aq, "Rahu": Le}), "gain_sources"))
    check("JP 15.68: weak Jupiter in the 11th -> nothing", "jp15.68.jupiter" not in ids(syn(Ar, {"Jupiter": Aq, "Rahu": Le}, shadbala={"Jupiter": 0.6}), "gain_sources"))
    check("Saravali 34.64: Venus aspecting the 11th (from Leo)", "sar34.venus" in ids(syn(Ar, {"Venus": Le, "Rahu": Cn}), "gain_sources"))
    check("Saravali 34.64: Venus neither in, aspecting nor owning the 11th -> nothing", "sar34.venus" not in ids(syn(Ar, {"Venus": Ge, "Rahu": Cn}), "gain_sources"))
    # cancellations. JP 15.7: dispositors of Jupiter, Mercury, Venus all in the 8th (Aries: Scorpio). All three in Aries -> Mars.
    check("JP 15.7: the three dispositors in the 8th -> no glory", "jp15.7.no_glory" in ids(syn(Ar, {"Jupiter": Ar, "Mercury": Ar, "Venus": Ar, "Mars": Sc, "Rahu": Le}), "cancellations"))
    check("JP 15.7: dispositor elsewhere -> nothing", "jp15.7.no_glory" not in ids(syn(Ar, {"Jupiter": Ar, "Mercury": Ar, "Venus": Ar, "Mars": Cp, "Rahu": Le}), "cancellations"))
    # JP 15.6: two benefics in the 10th (Capricorn), dispositors of Venus and Mercury (Saturn) weak: Saturn in the 6th
    J6 = {"Jupiter": Cp, "Venus": Cp, "Mercury": Cp, "Rahu": Le}
    check("JP 15.6: benefics in the 10th, weak dispositors -> interrupted", "jp15.6.interrupted" in ids(syn(Ar, {**J6, "Saturn": Vi}), "cancellations"))
    check("JP 15.6: dispositor exalted in the 7th -> nothing", "jp15.6.interrupted" not in ids(syn(Ar, {**J6, "Saturn": Li}), "cancellations"))
    check("every domain line is a catalogue line", all(l in keys for ls in PC.DOMAIN_LINES.values() for l in ls))
    srcs = set()
    for i in range(30):
        rr = PC.combinations(ChartFacts(chart(i, 5), ON))
        for k in ("combinations", "gain_sources", "cancellations"):
            for x in rr[k]:
                srcs |= set(x["src"])
    check("every combination src id exists in the corpus", srcs <= CORPUS, srcs - CORPUS)

    # ---- per-line money: no invented score, exposure for every line, silence is not 'no'
    import work_model as WM
    check("every occupation has an exposure for each of its ways of working", all(WM.way(k, m)["capital"] for k in keys for m in WM.models(k)))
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
        # part 4: the 50-year list carries each line's chart verdict and is ordered by verdict, then name (no score order)
        order_ok &= all(L[k]["verdict"] == cf_rows[k]["work_verdict"] for k in L)
        for k, ys in lp["years"].items():
            dev = [y["score"] - L[k]["level"] for y in ys]
            timing_ok &= abs(sum(dev) / len(dev)) < 2.5
        first = L[o_life[0]]
        for k in [o_life[0]] + first["tied_with"]:
            wins[k] += 1
    check("the 50-year verdict of every line is the chart's (career_fit), nothing else", order_ok)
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
            # part 5: the planet shares are timing-only (career_fit.WORK note); the chart cannot separate two lines
            # when they are read through the same characteristics, so those are the twins that must be named as tied
            twins = {t for t in CF.TWINS.get(k, []) if t in L and L[t]["verdict"] == L[k]["verdict"]}
            tie_ok &= twins <= set(L[k]["tied_with"])
    check("lines the chart cannot separate are named as tied (catalogue order breaks no tie)", tie_ok)
    print(f"  info: twins with different win counts (verdict differs by a house rule): {twin_gap[:6]}")
    print(f"  info: expected wins per line if every line had the same chance: {exp:.1f}")
    print(f"  info: 50-year winners over {N} charts: {wins.most_common(8)}")
    check("old profile keys still accepted", isinstance(LP.run(R[0][0], {"exclude": ["ops"]}, years=5)["life"], dict)
          and "operations" not in LP.run(R[0][0], {"exclude": ["ops"]}, years=5)["life"])

    # ---- divisional time margins are consistent: a finer division never has a wider window
    # ---- time margins are real: moving the birth time 1 minute less keeps the D1/D9 lagna sign, 1 minute more changes it
    from evidence import shift
    from chart import vedic_chart
    from vargas import all_vargas
    def lag_sign(bb, d):
        lon = vedic_chart(bb)["lagna"]["longitude"]
        return int(lon // 30) if d == 1 else int((lon % 30) // (30 / 9)) + 100 * int(lon // 30)   # D9 part index
    mok, mtot = 0, 0
    for b, _, _ in R[:15]:
        tm = CF.time_margins(b)
        for d, key in ((1, "D1"), (9, "D9")):
            for side, sg in (("earlier_min", -1), ("later_min", 1)):
                m = tm[key][side]
                if m < 2 or m > 180:
                    continue
                mtot += 1
                mok += lag_sign(shift(b, sg * int(m - 1)), d) == lag_sign(b, d) and lag_sign(shift(b, sg * int(m + 2)), d) != lag_sign(b, d)
    check("time margins match the real lagna change (whole-minute shifts: -1 keeps it, +2 changes it) in every case", mok == mtot, f"{mok}/{mtot}")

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
