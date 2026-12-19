"""Career, work-structure and wealth readings: neutrality, consistency, birth-time handling, no double counting,
real citations, and regression (audit 2026-12-19). Charts are seeded random births, never a real person.

  python3 tests/test_career_wealth.py
"""
import collections
import copy
import glob
import json
import os
import statistics
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "tools"))
from random_charts import chart, BirthData  # noqa: E402
import work_model as WM  # noqa: E402
import career_fit as CF  # noqa: E402
from wealth import wealth, DIMS, evidence as wealth_evidence  # noqa: E402
from evidence import ChartFacts, LAYERS, shift  # noqa: E402

ON = "2026-12-19"
N = int(os.environ.get("CW_N", "160"))
assert N >= 160, "the neutrality thresholds are set for 160+ charts; smaller samples fail by chance"
fails = []


def check(name, ok, info=""):
    if not ok:
        fails.append(f"{name}: {info}")
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  {info}"))


def corpus_refs():
    refs = set()
    for f in glob.glob(os.path.join(ROOT, "rules", "corpus", "*.json")):
        try:
            d = json.load(open(f))
        except Exception:  # noqa: BLE001
            continue
        for r in d if isinstance(d, list) else d.get("rules", []):
            if r.get("ref"):
                refs.add(r["ref"])
    return refs


REFS = corpus_refs()
charts = [chart(i, seed=0) for i in range(N)]       # seed 0: not the baseline's seed (1)
CFs = [CF.career_fit(b, ON, debt=bool(i % 2)) for i, b in enumerate(charts)]
WLs = [wealth(b, ON) for b in charts]

# 1. reproducibility
check("same input gives the same career output", json.dumps(CF.career_fit(charts[3], ON), sort_keys=True, default=str) ==
      json.dumps(CF.career_fit(charts[3], ON), sort_keys=True, default=str))
check("same input gives the same wealth output", json.dumps(wealth(charts[3], ON), sort_keys=True) == json.dumps(wealth(charts[3], ON), sort_keys=True))

# 2. baselines present and current (wealth/structure places; work_profile's random-chart table)
import work_profile as WP
import numpy as np
check("career baseline matches the formula version", CF._baseline() is not None, "run tools/career_baseline.py")
try:
    WP.table(); tab_ok = True
except RuntimeError:
    tab_ok = False
check("work_profile table matches the formula and profile versions", tab_ok, "run tools/work_profile_table.py")

# 3. catalogue: occupations are mapped onto traits; planet shares are only equal shares of the trait significators
check("planet shares are equal shares of the trait significators (sum 1; 0 when nothing in the line names a planet)",
      all(abs(sum(w[3].values()) - 1) < .01 or not w[3] for w in CF.WORK))
check("every occupation has function, industry, environment and traits", all({"function", "industry", "environment", "traits"} <= set(CF.META[w[0]]) for w in CF.WORK))
need = {"medicine", "law", "defence_police", "sports", "performing_arts", "visual_arts", "writing_media", "science", "religious",
        "banking_finance", "management", "software", "teaching", "government"}
check("catalogue covers major professions", need <= {w[0] for w in CF.WORK}, need - {w[0] for w in CF.WORK})
check("catalogue keys unique", len({w[0] for w in CF.WORK}) == len(CF.WORK))

# 4. neutrality: no planet or occupation favoured by construction
zs = collections.defaultdict(list); rels = collections.defaultdict(list); top1 = collections.Counter(); good = collections.Counter()
for cf in CFs:
    for p, x in cf["planets"].items():
        zs[p].append(x["z"])
    for w in cf["work"]:
        if w["verdict"] != "not assessable":
            rels[w["key"]].append(w["rel"])
        good[w["key"]] += w["verdict"] == "good"
    top1[max(cf["work"], key=lambda w: w["rel"])["key"]] += 1
pm = {p: statistics.mean(v) for p, v in zs.items()}
check("each planet's mean z near 0 on fresh charts", all(abs(m) < .25 for m in pm.values()), pm)
lm = {k: statistics.mean(v) for k, v in rels.items()}
check("each occupation's mean placed score near 0", all(abs(m) < .3 for m in lm.values()), {k: round(m, 2) for k, m in lm.items() if abs(m) >= .3})
print(f"  info: highest placed score per chart (not a recommendation; shown only for comparison with part 3): {top1.most_common(3)}")
gr = {k: good[k] / N for k in good}
NA = {k for k, o in WP.read(*WP.families(chart(0, seed=1), ON)[:2])["occupations"].items() if o["verdict"] == "not assessable"}
print(f"  info: occupations the corpus cannot read at all (no core characteristic with a planet): {sorted(NA)}")
check("every assessable occupation can be 'good' and none is 'good' for most charts", all(.03 <= gr.get(w[0], 0) <= .6 for w in CF.WORK if not w[5] and w[0] not in NA),
      {k: round(v, 2) for k, v in gr.items() if not .03 <= v <= .6})

# flat chart: every planet exactly at its median among random charts -> no occupation stands out
T = WP.table()
med = np.median(WP.fit(T, WP.DEFAULT), axis=0)
A = np.zeros((9, len(WP.FAM) + 1)); A[:, 3] = med
flat = WP.read(A, {}, WP.DEFAULT)
fz = {k: x["z"] for k, x in flat["occupations"].items() if x["z"] is not None}
check("flat chart: every occupation 'okay' and within 0.3 of the others", max(fz.values()) - min(fz.values()) < .3
      and {x["verdict"] for x in flat["occupations"].values() if x["verdict"] not in ("never", "not assessable")} == {"okay"}, fz)

# 5. conclusions follow chart differences: raising one planet raises exactly the traits and occupations that use it
from work_ontology import significators
for p in ("Mercury", "Saturn", "Venus", "Rahu"):
    up = A.copy(); up[WP.PLANETS.index(p), 3] += .5
    r2 = WP.read(up, {}, WP.DEFAULT)
    uses_t = {t for t in flat["traits"] if p in significators(t)}
    tr_ok = all((r2["traits"][t]["z"] > flat["traits"][t]["z"]) == (t in uses_t) for t in flat["traits"] if flat["traits"][t]["z"] is not None)
    uses = {k for k, o in __import__("work_ontology").ontology()["occupations"].items() if set(o["traits"]) & uses_t}
    oc_ok = all((r2["occupations"][k]["z"] > flat["occupations"][k]["z"]) == (k in uses) for k in fz)
    check(f"monotone in {p} (traits and occupations that use it rise, no other moves)", tr_ok and oc_ok)

# 6. rules A-D and self-consistency (failures are collected, not raised)
ad = []
for cf in CFs:
    pfx = cf["planets"]
    failed = {p for p in pfx if CF._failed(pfx[p])}
    for w in cf["work"]:
        if w["verdict"] in ("avoid", "never") and not w["reasons"]:
            ad.append(("no reason", w["key"]))
        if w["verdict"] == "good" and failed & set(w["planets"]):
            ad.append(("A: failed planet behind a good occupation", w["key"]))
        if w["layer"] != {"never": "policy"}.get(w["verdict"], "chart"):
            ad.append(("layer", w["key"], w["layer"]))
        if w["verdict"] not in ("never", "not assessable") and w["verdict"] != w["chart_verdict"]:
            ad.append(("B/D: a way of working changed the verdict", w["key"]))
check("rules A-D hold on every chart", not ad, ad[:5])
d0 = {w["key"]: w["verdict"] for w in CF.career_fit(charts[2], ON, debt=False)["work"]}
d1 = {w["key"]: w["verdict"] for w in CF.career_fit(charts[2], ON, debt=True)["work"]}
check("the debt flag moves no occupation's verdict (it adds cautions to capital ways)", d0 == d1)

# 7. birth-time handling
ok = True
for b, cf in zip(charts, CFs):
    for p, x in cf["planets"].items():
        for d in x["dropped"]:
            ok &= not any(t.startswith(d) for t in x["why"][:-1] if not t.startswith("not used"))
check("dropped (time-unstable) factors are not scored", ok)
lag_change = [i for i, b in enumerate(charts) if len({CF._raw_cached(shift(b, m), ON)["_lagna"] for m in (-5, 0, 5)}) > 1]
check("lagna change within the window is reported", all(any("lagna changes" in n for n in CFs[i]["notes"]) for i in lag_change), lag_change[:5])
st = sum(all(w.get("time_stable", True) for w in cf["work"][:3]) for cf in CFs) / N
print(f"  info: top-3 verdicts unchanged at +-5 min in {st:.0%} of charts")
check("every line carries a time_stable flag", all("time_stable" in w for cf in CFs for w in cf["work"]))

# 8. wealth: one fact, one dimension (keyed on the underlying chart fact, not the item id); real citations; layers
ids_ok, dims_ok, ref_bad, layer_bad, nofact = True, True, set(), set(), set()
for wl in WLs:
    items = [i for d in DIMS for i in wl["evidence"][d]]
    ids_ok &= len({(i["id"], i["fact"]) for i in items}) == len(items)
    fd = collections.defaultdict(set)
    for i in items:
        if not i.get("fact"):
            nofact.add(i["id"])
        fd[i.get("fact")].add(i["dim"])
        if i["ref"] and i["ref"] not in REFS:
            ref_bad.add(i["ref"])
        if i["layer"] not in LAYERS or (i["layer"] == "classical" and not i["ref"]):
            layer_bad.add(i["id"])
    dims_ok &= all(len(v) == 1 for v in fd.values())
    # a fact read by two items in one dimension is allowed only when they are the two sides of a contested pair
    cnt = collections.Counter(i["fact"] for i in items)
    for f, n in cnt.items():
        if n > 1:
            dims_ok &= len({i.get("contested") for i in items if i["fact"] == f}) == 1 and all(i.get("contested") for i in items if i["fact"] == f)
fact_dim = collections.defaultdict(set)
for wl in WLs:
    for d in DIMS:
        for i in wl["evidence"][d]:
            fact_dim[i["id"]].add(d)
check("wealth: every item names its chart fact", not nofact, nofact)
check("wealth: one chart fact, one dimension, read once (contested pairs excepted)", dims_ok)
check("wealth: no fact counted twice in one chart", ids_ok)
check("wealth: every item id belongs to exactly one dimension", all(len(v) == 1 for v in fact_dim.values()), {k: v for k, v in fact_dim.items() if len(v) > 1})
check("wealth and structure: every cited ref exists in the corpus", not ref_bad, ref_bad)
check("wealth: every item has a valid layer", not layer_bad, layer_bad)
sref = set()
for cf in CFs:
    for m, items in cf["structure"]["evidence"].items():
        for i in items:
            if i["ref"] and i["ref"] not in REFS:
                sref.add(i["ref"])
check("structure: every cited ref exists in the corpus", not sref, sref)

# 9. earning is not wealth: the dimensions vary independently
en = [wl["net"]["earning"] for wl in WLs]; rn = [wl["net"]["retention"] for wl in WLs]
corr = statistics.correlation(en, rn)
check("earning and retention are not the same measure (|r| < 0.6)", abs(corr) < .6, corr)
check("some charts earn better than they keep, and some the reverse",
      any("stronger than keeping" in wl["earning_vs_wealth"] for wl in WLs) and any("keeping looks stronger" in wl["earning_vs_wealth"] for wl in WLs))
for d in DIMS:
    c = collections.Counter(wl["ratings"][d] for wl in WLs)
    check(f"wealth '{d}' takes more than one value", len(c) > 1, c)
    print(f"  info: {d} {dict(c)}")
check("wealth places each dimension among random charts", all(wl["relative"] for wl in WLs))
for d in DIMS:
    above = sum(wl["relative"][d][0] == "above most charts" for wl in WLs) / N
    below = sum(wl["relative"][d][0] == "below most charts" for wl in WLs) / N
    check(f"relative '{d}' is not lopsided", above <= .5 and below <= .5, (round(above, 2), round(below, 2)))
check("amounts are always unknown", all("income amount" in wl["unknown"] for wl in WLs))

# 10. contradictory texts are shown, not hidden
con = [wl for wl in WLs if "surp.l12_in_6_8" in wl["contested"]]
check("12th lord in 6/8 shows both texts with opposite signs", all({i["sign"] for i in wl["evidence"]["surplus"] if i.get("contested")} == {1, -1} for wl in con) and len(con) > 0, len(con))

# 11. known answers, computed here from raw longitudes with our own lord table (independent of evidence.ChartFacts)
from chart import vedic_chart  # noqa: E402
LORD = ["Mars", "Venus", "Mercury", "Moon", "Sun", "Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Saturn", "Jupiter"]
EXALT_SIGN = {"Sun": 0, "Moon": 1, "Mars": 9, "Mercury": 5, "Jupiter": 3, "Venus": 11, "Saturn": 6}


def raw(b):
    v = vedic_chart(b)
    asc = int(v["lagna"]["longitude"] // 30)
    sg = {p["name"]: int(p["longitude"] // 30) for p in v["planets"]}
    lord = lambda h: LORD[(asc + h - 1) % 12]
    house = lambda p: (sg[p] - asc) % 12 + 1
    return asc, sg, lord, house


def expected_items(b, c_sav):
    """Expected sign of four rules, from first principles."""
    asc, sg, lord, house = raw(b)
    out = {}
    l2, l11 = lord(2), lord(11)
    h = house(l2)
    if asc == 0 and h == 12 and sg[l2] == EXALT_SIGN.get(l2):
        out["ret.l2_place"] = 1
    else:
        out["ret.l2_place"] = 1 if h in (1, 2, 4, 5, 7, 9, 10) else -1 if h in (6, 8, 12) else None
    sv = lambda hh: c_sav[(asc + hh - 1) % 12]
    out["surp.sav_10_11_12"] = 1 if (sv(11) > sv(10) and sv(12) < sv(11) and sv(1) > sv(12)) else -1 if sv(12) > sv(11) else None
    lon = {p["name"]: p["longitude"] for p in vedic_chart(b)["planets"]}
    mal = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}
    ben = {"Jupiter", "Venus"} | ({"Mercury"} if not any(sg[q] == sg["Mercury"] for q in mal) else set()) \
        | ({"Moon"} if 84 <= (lon["Moon"] - lon["Sun"]) % 360 <= 276 else set())
    l10 = lord(10)
    with_ben = any(q != l10 and sg[q] == sg[l10] for q in ben)
    out["earn.l10_place"] = 1 if (house(l10) in (1, 4, 5, 7, 9, 10, 3, 11) or with_ben) else -1 if house(l10) in (6, 8, 12) else None
    lit = l2 != l11 and house(l2) == 11 and house(l11) == 2
    tog = l2 != l11 and sg[l2] == sg[l11] and house(l2) in (1, 4, 5, 7, 9, 10)
    out["dhana_classical"] = lit or tog
    return out


def known_answer_failures(wls, bs):
    bad = []
    for b, wl in zip(bs, wls):
        from analysis import analyse
        sav = analyse(b, ON)["ashtakavarga"]["sav"]
        exp = expected_items(b, sav)
        got = {i["id"]: i for d in DIMS for i in wl["evidence"][d]}
        for k in ("ret.l2_place", "surp.sav_10_11_12", "earn.l10_place"):
            g = got.get(k)
            if (g["sign"] if g else None) != exp[k]:
                bad.append((k, str(b)[:40]))
        g = got.get("earn.dhana_2_11")
        if exp["dhana_classical"] != bool(g and g["layer"] == "classical"):
            bad.append(("earn.dhana_2_11", str(b)[:40]))
    return bad


bad = known_answer_failures(WLs[:60], charts[:60])
check("known answers: 2nd lord, 10th lord, Ashtakavarga 10-11-12, BPHS 13.4 (independent lord table)", not bad, bad[:4])

# mutation check: with every house lord shifted by one house, the known-answer test must fail
_orig = ChartFacts.lord
ChartFacts.lord = lambda self, h: _orig(self, h % 12 + 1)
try:
    mut = [wealth(b, ON, window=0) for b in charts[:30]]
finally:
    ChartFacts.lord = _orig
check("mutation: a wrong lord table is caught", len(known_answer_failures(mut, charts[:30])) > 5)

# Leo / Aquarius: one planet rules the 2nd and 11th, so no dhana pair can be claimed from the verse
la = [(b, wl) for b, wl in zip(charts, WLs) if raw(b)[0] in (4, 10)]
check("Leo/Aquarius: no classical 2nd-11th dhana yoga", all(not any(i["id"] == "earn.dhana_2_11" and i["layer"] == "classical" for i in wl["evidence"]["earning"]) for b, wl in la), len(la))
# Aries: Saturn rules the 10th and 11th, read once in earning
ar = [wl for b, wl in zip(charts, WLs) if raw(b)[0] == 0]
check("Aries: Saturn's placement read once in earning", all(not any(i["id"].startswith("earn.l11") for i in wl["evidence"]["earning"]) for wl in ar), len(ar))
# no evidence is never reassurance
check("no debt-creation evidence gives 'No indication', not 'Low'", all(wl["ratings"]["debt_creation"] != "Low" or wl["evidence"]["debt_creation"] for wl in WLs)
      and all(wl["ratings"]["debt_creation"] == "No indication" for wl in WLs if not wl["evidence"]["debt_creation"]))
check("structure: only a mode with positive evidence can lead", all(cf["structure"]["lead"] is None or cf["structure"]["net"][cf["structure"]["lead"]] > 0 for cf in CFs))
print(f"  info: no clear work-structure preference in {sum(cf['structure']['no_clear_preference'] for cf in CFs)} of {N} charts")

# rule fidelity: a 'classical' label only when the verse's own conditions hold (review 2026-12-19, objection 1)
fid = []
for b, wl in zip(charts, WLs):
    c = ChartFacts(b, ON)
    for i in [i for d in DIMS for i in wl["evidence"][d]]:
        if i["layer"] != "classical":
            continue
        if i["id"] == "earn.dhana_2_11":
            l2, l11 = c.lord(2), c.lord(11)
            ok_ = l2 != l11 and ((c.sign[l2] == c.sign[l11] and c.house[l2] in {1, 4, 5, 7, 9, 10}) or (c.house[l2] == 11 and c.house[l11] == 2))
            fid += [] if ok_ else [i["id"]]
        if i["id"] == "earn.l11_place" and i["sign"] < 0:
            fid += [] if any(q in c.malefic for q in c.with_(c.lord(11))) else [i["id"]]
        if i["id"] in ("surp.l12_place.viparita", "prot.viparita_8", "debt.l6_place"):
            q = {"surp": c.lord(12), "prot": c.lord(8), "debt": c.lord(6)}[i["id"].split(".")[0]]
            fid += [] if c.alone(q) else [i["id"]]
        if i["id"] == "debt.l6_place":
            fid += [] if c.house[c.lord(6)] in (8, 12) else [i["id"] + " in 6th"]
check("classical labels only where the verse's conditions hold", not fid, collections.Counter(fid))

# strength used for work does not depend on functional nature (review objection 4)
from analysis import analyse  # noqa: E402
r = analyse(charts[5], ON); v = r["chart"]; lons = {p["name"]: p["longitude"] for p in v["planets"]}
same = True
for p, d in r["planets"].items():
    a1 = CF._capacity(p, d, r, v, lons)[0]
    d2 = dict(d); d2["F"] = -d["F"]
    r2 = copy.deepcopy(r); r2["planets"][p]["F"] = -d["F"]
    same &= abs(CF._capacity(p, d2, r2, v, lons)[0] - a1) < 1e-12
check("work capacity is independent of functional nature", same)

# identical planet mixes are declared, not hidden
check("occupations with identical traits are declared as twins",
      all(set(CF.TWINS[k]) == {x for x in CF.META if sorted(CF.META[x]["traits"]) == sorted(CF.META[k]["traits"]) and x != k} for k in CF.META))

# 12. structure: separate from work type, ordered, time-checked; reuse of the wealth reading is labelled
check("structure items that reuse the wealth reading say so", all(i["fact"].startswith("wealth:") == i["id"].startswith(("st.cap_retention", "st.cap_protection", "st.cap_debt"))
      for cf in CFs for items in cf["structure"]["evidence"].values() for i in items))
check("structure answers four separate modes", all(set(cf["structure"]["ratings"]) == set(CF.STRUCT) for cf in CFs))
sc = collections.Counter(cf["structure"]["lead"] or "none" for cf in CFs)
check("no single mode wins for most charts", max(v for k, v in sc.items() if k != "none") / N < .6, sc)
print(f"  info: first mode {dict(sc)}")

# 12b. round 3: a planet ruling two money houses is read once per house, and says so; more verse-condition checks
dual_bad, fid3 = [], []
for b_, wl in zip(charts, WLs):
    c = ChartFacts(b_, ON)
    seen = collections.defaultdict(set)
    for d in DIMS:
        for i in wl["evidence"][d]:
            f = i["fact"]
            if f.startswith("lord") and "@" in f and f[4:f.index("@")].isdigit():
                seen[(c.lord(int(f[4:f.index("@")])), f.split("@")[1])].add((d, bool(i.get("dual_lord"))))
            if i["layer"] == "classical":
                if i["id"] in ("debt.dhana_spoiled", "ast.4th_links"):
                    fid3.append(i["id"])
                if i["id"] == "surp.l11_l12":
                    l11, l12 = c.lord(11), c.lord(12)
                    if not (c.sign[l11] == c.sign[l12] or (c.aspects_sign(l11, c.sign[l12]) and c.aspects_sign(l12, c.sign[l11]))):
                        fid3.append(i["id"])
                if i["id"] == "ast.l4_place" and i["sign"] > 0 and c.house[c.lord(4)] in (6, 8, 12):
                    fid3.append(i["id"])
    for k, v in seen.items():
        if len({d for d, _ in v}) > 1 and not all(x for _, x in v):
            dual_bad.append(k)
check("a lord's placement read in two dimensions is labelled dual_lord", not dual_bad, dual_bad[:5])
check("round-3 verse conditions: classical labels hold", not fid3, collections.Counter(fid3))
try:
    CF.career_fit(BirthData(1980, 6, 1, 12, 0, 1.0, 69.6, 18.9), ON)
    polar = False
except ValueError:
    polar = True
check("polar births are refused with a clear message, not a crash", polar)

# 13. regression snapshot for one fictional chart
snap_path = os.path.join(ROOT, "tests", "data", "career_wealth_snapshot.json")
b = BirthData(1990, 3, 15, 10, 20, 5.5, 26.91, 75.79)     # fictional sample used across the repo
from wealth import WEALTH_VERSION  # noqa: E402
cur = {"formula": CF.FORMULA_VERSION + "/" + WEALTH_VERSION + "/" + WP.VERSION,
       "verdicts": {w["key"]: w["verdict"] for w in CF.career_fit(b, ON)["work"]},
       "wealth": wealth(b, ON)["ratings"], "structure": CF.work_structure(b, ON)["ratings"]}
check("regression snapshot file exists (write it with CW_WRITE_SNAPSHOT=1 only after review)", os.path.exists(snap_path) or bool(os.environ.get("CW_WRITE_SNAPSHOT")))
if os.environ.get("CW_WRITE_SNAPSHOT"):
    os.makedirs(os.path.dirname(snap_path), exist_ok=True)
    json.dump(cur, open(snap_path, "w"), indent=1, sort_keys=True)
    print("  snapshot written")
old = json.load(open(snap_path)) if os.path.exists(snap_path) else {"formula": None}
check("regression snapshot is for the current formula (re-write it with CW_WRITE_SNAPSHOT=1 only after review)", old["formula"] == cur["formula"], old["formula"])
check("regression: fictional chart unchanged", old == cur, {k: (old["verdicts"].get(k), v) for k, v in cur["verdicts"].items() if old["verdicts"].get(k) != v})

print("\ncareer & wealth:", "PASS" if not fails else f"{len(fails)} FAIL")
sys.exit(1 if fails else 0)
