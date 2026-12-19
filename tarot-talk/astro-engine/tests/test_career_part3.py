"""Audit part 3 tests (2026-12-19): ways of working, equal money goals for every line, livelihood verses, rank-placed
planets, stable-vs-uncertain recommendations, and adversarial checks that the catalogue's make-up does not change any
line's own reading.   python3 tests/test_career_part3.py
"""
import collections, copy, os, statistics, sys
from multiprocessing import Pool
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for d in ("engine", "rules", "tools"):
    sys.path.insert(0, os.path.join(ROOT, d))
from random_charts import chart  # noqa: E402
from evidence import ChartFacts  # noqa: E402
import career_fit as CF  # noqa: E402
import work_model as WM  # noqa: E402
import profession_money as PM  # noqa: E402
import profession_combos as PC  # noqa: E402
import career_robust as CR  # noqa: E402
import wealth as W  # noqa: E402
import corpus_loader  # noqa: E402

ON = "2026-12-19"
fails, count = [], [0]


def check(name, ok, detail=""):
    count[0] += 1
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  {detail}"))
    if not ok:
        fails.append(name)


def one(i):
    b = chart(i, 41)
    return b, PM.profession_compare(b, ON, debt=(i % 3 == 0)), CF.planet_fitness(b, ON)


if __name__ == "__main__":
    keys = [w[0] for w in CF.WORK]
    CORPUS = {r["id"] for r in corpus_loader.load_all()}
    # ---- ways of working
    check("every line has its ways of working", set(WM.LINES) == set(keys), set(WM.LINES) ^ set(keys))
    check("every way of working is a known model", all(m in WM.MODELS for v, _ in WM.LINES.values() for m in v))
    fixed = [k for k in keys if WM.fixed_by_title(k)]
    check("only lines whose title names a way of working have a single fixed way",
          all(WM.fixed_by_title(k) for k in keys if len(WM.models(k)) == 1 and k not in ("defence_police", "science", "politics", "aviation_shipping")))
    print(f"  info: {len(fixed)} lines have their way of working fixed by their title: {fixed}")
    with Pool(os.cpu_count()) as p:
        R = p.map(one, range(40))
    same, allg, noscore = True, True, True
    for b, cmp_, _ in R:
        ref = None
        for x in cmp_["lines"]:
            g = {d: v["band"] for d, v in x["money"]["goals"].items()}
            ref = ref or g
            same &= g == ref
            allg &= set(g) == set(W.DIMS) | set(W.UNKNOWN_DIMS)
            noscore &= not any(k in x["money"] for k in ("score", "money_index", "rank"))
    check("every line shows the SAME reading for every money goal (no occupation-specific wealth)", same)
    check("every line is shown against every money goal, the two unread ones as Unknown", allg)
    check("no money score per line", noscore)
    check("appreciation and access are always Unknown", all(x["money"]["goals"][d]["band"] == "Unknown" for b, c, _ in R for x in c["lines"] for d in W.UNKNOWN_DIMS))
    # stock / capital belong to the way of working
    bad = []
    for b, cmp_, _ in R:
        cf = {w["key"]: w for w in CF.career_fit(b, ON, debt=True)["work"]}
        for k, w in cf.items():
            if w["verdict"] == "not now" and not WM.only_capital(k):
                bad.append(("capital", k))
            if w["leak"] and not WM.only_stock(k):
                bad.append(("stock", k))
    check("capital and stock demote a line only when every way of doing it needs them", not bad, bad[:5])
    # ---- what the work needs whoever owns it (review 1, part 3)
    check("work_model's stock and capital lines are the catalogue's own", WM.STOCK_LINES == {w[0] for w in CF.WORK if w[4]} and WM.CAPITAL_LINES == CF.CAPITAL,
          (WM.STOCK_LINES ^ {w[0] for w in CF.WORK if w[4]}, WM.CAPITAL_LINES ^ CF.CAPITAL))
    check("a stock line holds stock in every owner way, partnership included",
          all(WM.holds_stock(k, m) for k in WM.STOCK_LINES for m in WM.models(k) if m not in ("salaried", "commission", "fee_practice")))
    check("a capital line needs capital in every owner way that runs the business", all(WM.needs_capital(k, m) for k in WM.CAPITAL_LINES for m in WM.models(k)
          if m in ("stock_business", "partnership", "capital_project")))
    check("speculation is modelled with own capital at risk", WM.needs_capital("speculation", WM.models("speculation")[0]))
    # ---- report tables: the same houses and areas for every line
    sys.path.insert(0, os.path.join(ROOT, "..", "profession-report"))
    import path_report as PR
    check("path report uses the same houses and area weights for every line of work",
          len({tuple(sorted(v)) for v in PR.KEY_HOUSES.values()}) == 1 and len({tuple(sorted(v.items())) for v in PR.AREA_W.values()}) == 1)
    # ---- livelihood verses (BJ 10.2-3 / JP 15.44-50)
    srcs = {s for v in PC.LIVELIHOOD.values() for s in v[0]}
    check("every livelihood verse id exists", srcs <= CORPUS, srcs - CORPUS)
    c = ChartFacts.synthetic(0, {"Rahu": 4})
    it = PC.livelihood_item(c, "Moon", "lagna")
    check("BJ 10.2: Moon as livelihood planet names farming / water products / cloth domains",
          it and set(it["domains"]) == {"agriculture", "luxury"} and "agriculture" in it["lines"])
    check("nodes have no livelihood verse (none in BJ 10.2-3)", PC.livelihood_item(c, "Rahu", "lagna") is None)
    gated = True
    for b, cmp_, _ in R[:15]:
        cf = CF.career_fit(b, ON)
        liv = [x for x in cf["combinations"]["combinations"] if x["id"].startswith("bj10.")]
        kept = [p for p, x in cf["planets"].items() if any(t.startswith("Brihat Jataka 10.1-3: livelihood planet") for t in x["why"])]
        gated &= len(liv) == len([p for p in kept if p in PC.LIVELIHOOD])
    check("the livelihood item appears only when the livelihood planet survives the birth-time check", gated)
    raw = CF._raw(R[1][0], ON)
    check("the livelihood verse is not scored (it names a kind of work; no lift to every line carrying the planet)",
          all(val == 0.0 for d in raw["_planets"].values() for fid, val, *_ in d["factors"] if fid.startswith("livelihood:")))
    # ---- planets placed by rank
    zs = collections.defaultdict(list)
    for _, _, pf in R:
        for p, x in pf.items():
            zs[p].append(x["z"])
    check("each planet's z is centred (|mean| < 0.4 on 40 fresh charts)", all(abs(statistics.mean(v)) < .4 for v in zs.values()),
          {p: round(statistics.mean(v), 2) for p, v in zs.items()})
    # ---- robust recommendation
    ok0, okstable, oksub = True, True, True
    for b, _, _ in R[:8]:
        r0 = CR.robust_recommendation(b, ON, uncertainty_min=0)
        rows = CF.career_fit(b, ON)["work"]          # the rows the report displays (with its +-5 min check)
        ok0 &= r0["first_choice"] == sorted(CF.top_group(rows, 1))
        r = CR.robust_recommendation(b, ON, uncertainty_min=10, step=5)
        okstable &= (r["first_choice"] is None) or all(sorted(CF.top_group(CF.career_fit(CF.shift(b, m) if m else b, ON)["work"], 1)) == r["first_choice"] for m in r["times"])
        oksub &= set(r["stable_good"]) <= {w["key"] for w in rows if w["verdict"] == "good"}
    check("with no uncertainty the robust first choice is the displayed first place", ok0)
    check("a first choice is named only when it is the same at every time in the window", okstable)
    check("'good at every time' lines are rated good in the displayed reading too", oksub)

    # ---- one birth-time check for both reports (review 2, part 3)
    import life_path as LP
    agree = 0
    for b, _, _ in R[:6]:
        lp = LP.run(b, {}, start=2027, years=5)
        rr = CR.robust_recommendation(b, ON, uncertainty_min=15, step=5)
        lp_first_stable = any(v == lp["robust"]["runs"] for v in lp["robust"]["wins"].values())
        agree += lp_first_stable == bool(rr["first_choice"])
    check("the 50-year report's birth-time check and the robust recommendation agree on a stable first choice", agree == 6, f"{agree}/6")
    g = CR.robust_recommendation(R[0][0], ON, uncertainty_min=7, step=5)["times"]
    check("the time grid always includes both ends of the window", -7 in g and 7 in g, g)
    # ---- adversarial: the catalogue's make-up must not change any line's own reading
    b = R[0][0]
    pf = CF.planet_fitness(b, ON)
    base = {w["key"]: (w["verdict"], w["rel"]) for w in CF._lines(pf, False)}
    saved = CF.WORK
    try:
        CF.WORK = list(reversed(saved))
        rev = {w["key"]: (w["verdict"], w["rel"]) for w in CF._lines(pf, False)}
        check("reversing the catalogue order changes no line's verdict or score", rev == base)
        clone = ("zz_clone_of_teaching",) + tuple(next(w for w in saved if w[0] == "teaching")[1:])
        bl = CF._baseline()
        bl["lines"]["zz_clone_of_teaching"] = bl["lines"]["teaching"]
        CF.TWINS["zz_clone_of_teaching"] = ["teaching"]; CF.META["zz_clone_of_teaching"] = CF.META["teaching"]
        WM.LINES["zz_clone_of_teaching"] = WM.LINES["teaching"]
        CF.WORK = list(saved) + [clone]
        withc = {w["key"]: (w["verdict"], w["rel"]) for w in CF._lines(pf, False)}
        check("adding a copy of a line changes no other line's verdict or score", all(withc[k] == base[k] for k in base))
        check("the copy is reported as tied with its original", "teaching" in next(w for w in CF._lines(pf, False) if w["key"] == "zz_clone_of_teaching")["tied_with"])
        CF.WORK = [w for w in saved if w[0] != "medicine"]
        dropped = {w["key"]: (w["verdict"], w["rel"]) for w in CF._lines(pf, False)}
        check("removing a line changes no other line's verdict or score", all(dropped[k] == base[k] for k in dropped))
    finally:
        CF.WORK = saved
        bl = CF._baseline(); bl["lines"].pop("zz_clone_of_teaching", None)
        CF.TWINS.pop("zz_clone_of_teaching", None); CF.META.pop("zz_clone_of_teaching", None); WM.LINES.pop("zz_clone_of_teaching", None)
    print("  info: what the catalogue DOES change is which line comes first and each line's base rate (see the audit doc)")
    # the composition effect itself is measured by tools/catalogue_effect.py (it needs fresh baselines for new lines)

    # ---- adversarial: money never moves the career ranking
    import wealth as WL
    real = WL.wealth
    try:
        WL.wealth = lambda *a, **k: {**real(*a, **k), "ratings": {d: "Weak" for d in W.DIMS}}
        flipped = [x["work_verdict"] for x in PM.profession_compare(b, ON)["lines"]]
    finally:
        WL.wealth = real
    check("wiring check: changing every wealth reading leaves every work verdict as it was", flipped == [x["work_verdict"] for x in PM.profession_compare(b, ON)["lines"]])

    # ---- review 3: the 50-year report honours the intake's window; on-the-hour times default to +-30
    import life_path as LP2
    from career_robust import default_window
    from chart import BirthData
    lp30 = LP2.run(b, {"time_uncertainty_min": 30}, years=2)["robust"]
    check("50-year robustness uses the intake window (+-30 gives 13 grid times)", lp30["uncertainty_min"] == 30 and lp30["runs"] == 13, str(lp30["runs"]))
    check("default window: +-30 for a time on the hour, +-15 otherwise",
          default_window(BirthData(1990, 3, 15, 10, 0, 5.5, 26.91, 75.79)) == 30 and default_window(BirthData(1990, 3, 15, 10, 20, 5.5, 26.91, 75.79)) == 15)

    print(f"\ncareer part 3: {count[0] - len(fails)} of {count[0]} pass")
    sys.exit(1 if fails else 0)
