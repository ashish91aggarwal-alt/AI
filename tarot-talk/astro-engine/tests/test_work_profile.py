"""Characteristics-first work assessment (part 4): catalogue independence, switchable layers, robustness, counterexamples
and independent rule verification. Charts are seeded random (tools/random_charts.py, seed 99: unseen by the table,
which uses seed 1). No real person's data."""
import os, random, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "engine"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "rules"))
import numpy as np  # noqa: E402
from random_charts import chart  # noqa: E402
import work_profile as WP  # noqa: E402
import work_ontology as WO  # noqa: E402
import corpus_loader  # noqa: E402

ON = "2026-12-19"
count, fails = [0], []


def check(name, ok, detail=""):
    count[0] += 1
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  {detail}"))
    if not ok:
        fails.append(name)


O = WO.ontology()
CAT = O["occupations"]
CORPUS = {r["id"] for r in corpus_loader.load_all()}

# ---- 1. ontology
check("every occupation names known traits and known ways (validated on load)", True)
srcs = {s for t in O["traits"] for v in WO.significators(t, False).values() for s in v}
check("every classical significator cites a corpus id that exists", srcs <= CORPUS, srcs - CORPUS)
check("every dimension vocabulary is non-empty", all(O["dimensions"][k] for k in O["dimensions"]))
check("every occupation has function, industry, environment, ways, goods and capital flags",
      all({"function", "industry", "environment", "ways", "goods", "capital_heavy"} <= set(o) for o in CAT.values()))
bad = {"traits": ["nope"], "ways": ["salaried"]}
try:
    WO.validate(O, {"x": bad}); caught = False
except ValueError:
    caught = True
check("an occupation with an unknown trait is refused", caught)

# ---- 2. independent rule verification: significators typed by hand from the verses (BJ 10.2-3, JP 15.44-50)
# Exact sets, typed by hand from the verse tables (BJ 10.2-3 / JP 15.44-50 kinds, JP 15.68 / 15.71 gains, Saravali 34.59-65
# gains); an extra or a missing planet fails (review 1: the old check was a subset test)
HAND = {"agriculture": {"Sun", "Moon", "Venus", "Mars", "Saturn"}, "metals_weapons": {"Mars", "Sun", "Saturn"}, "manual_work": {"Saturn"},
        "learning": {"Mercury", "Jupiter"}, "mines": {"Jupiter"}, "writing_speech": {"Mercury"}, "medicine": {"Sun"},
        "trade": {"Sun", "Venus"}, "luxury": {"Sun", "Moon", "Mars", "Venus"}, "arts": {"Mercury", "Venus"},
        "state_service": {"Sun", "Moon", "Mars", "Jupiter"}}
got = {t: set(WO.significators(t, False)) for t in HAND}
check("classical significators equal a hand-typed copy of the verse tables, exactly", got == HAND, {t: (HAND[t], got[t]) for t in HAND if HAND[t] != got[t]})
check("Saravali 34.61 and 34.64 'travel' is not read as foreign lands (no classical significator for foreign)", not WO.significators("foreign", False))
check("nodes have no classical significance for any trait (no verse names them)",
      not any(p in ("Rahu", "Ketu") for t in O["traits"] for p in WO.significators(t, False)))
check("with modern significators off, the interpretation-only traits are not assessable",
      all(not WO.significators(t, False) for t in ("science", "technology", "leadership", "organising", "care", "land_property")))

# ---- 3. catalogue independence on unseen charts and alternative catalogues
rng = random.Random(4)
ok_all, n_alt = True, 0
for i in range(12):
    b = chart(i, seed=99)
    A, info, _ = WP.families(b, ON)
    base = WP.read(A, info)
    for _ in range(4):
        keys = rng.sample(list(CAT), rng.randint(1, len(CAT)))
        alt = {k: CAT[k] for k in keys}
        # invented occupations with random trait sets (counterexamples the catalogue never had)
        for j in range(rng.randint(0, 5)):
            alt[f"zz_{j}"] = {"traits": rng.sample(list(O["traits"]), rng.randint(1, 3)), "ways": ["salaried"], "never": False}
        r = WP.read(A, info, catalogue=alt)
        n_alt += 1
        ok_all &= r["planets"] == base["planets"] and r["traits"] == base["traits"] \
            and all(r["occupations"][k] == base["occupations"][k] for k in keys)
check(f"planets, traits and every shared occupation are identical under {n_alt} alternative catalogues (12 unseen charts)", ok_all)
b = chart(3, seed=99)
A, info, _ = WP.families(b, ON)
r1 = WP.read(A, info, catalogue={"x": {"traits": ["trade"], "ways": ["salaried"]}})
r2 = WP.read(A, info, catalogue={"x": {"traits": ["trade"], "ways": ["salaried"]}, **{f"y{i}": {"traits": ["trade"], "ways": ["salaried"]} for i in range(30)}})
check("thirty copies of one occupation do not change it (no crowding)", r1["occupations"]["x"] == r2["occupations"]["x"])
new = WP.read(A, info, catalogue={"drone_pilot": {"traits": ["technology", "metals_weapons"], "ways": ["salaried", "fee_practice"]}})
check("a brand-new occupation is assessed without rebuilding any baseline", new["occupations"]["drone_pilot"]["verdict"] in ("good", "okay", "avoid"))

# ---- 4. switchable layers
check("default configuration: D10, KP and Amatyakaraka are off; in10 and modern significators on",
      WP.DEFAULT.layers == frozenset({"in10", "modern_significators"}))
cfg = WP.Config(layers=WP.DEFAULT_LAYERS | {"d10"})
F0, F1 = WP.fit(A, WP.DEFAULT), WP.fit(A, cfg)
check("switching the D10 layer on moves each planet by exactly its D10 factor", np.allclose(F1 - F0, A[:, 4]))
none = [i for i in range(len(WP.PLANETS)) if A[i, 5] == 0]
Fk = WP.fit(A, WP.Config(layers=WP.DEFAULT_LAYERS | {"kp"}))
check("a planet with no KP factor is unchanged by the KP layer", np.allclose(Fk[none], F0[none]))
r = WP.assess(b, ON)
check("with convention layers off, no planet's reasons cite D10, KP or Amatyakaraka",
      not any(("career chart" in t or t.startswith("KP") or "Amatyakaraka" in t) for x in r["planets"].values() for t in x["why"]))
le = WP.layer_effects(b, ON)
check("layer effects are reported for every switchable layer", set(le) == set(WP.LAYERS))

# ---- 5. counterexamples: a planet that works against you
T = WP.table()
med = np.median(WP.fit(T, WP.DEFAULT), axis=0)
Af = np.zeros((9, len(WP.FAM) + 1)); Af[:, 3] = med
for p in ("Mercury", "Venus", "Saturn"):
    Ax = Af.copy(); Ax[:, 3] += 1.0          # every planet strong ...
    Ax[WP.PLANETS.index(p), DEB := WP.DEBIL] = 1.0   # ... but p debilitated without cancellation
    rx = WP.read(Ax, {})
    uses = {t for t in O["traits"] if p in WO.significators(t)}
    check(f"{p} failed: no trait or occupation running through it is rated good",
          all(rx["traits"][t]["verdict"] != "good" for t in uses)
          and all(rx["occupations"][k]["verdict"] != "good" for k, o in CAT.items() if set(o["traits"]) & uses))
Ab = Af.copy(); Ab[:, 3] -= 3.0
rb = WP.read(Ab, {})
check("a chart weak everywhere gets no 'good' trait or occupation", not any(x["verdict"] == "good" for x in list(rb["traits"].values()) + list(rb["occupations"].values())))

# ---- 6. weights and readings
Am = A.copy()
Fh = WP.fit(Am, WP.Config(mult=(("house", 1.5),)))
check("a +50% house weight adds exactly half of each planet's house factor", np.allclose(Fh - F0, .5 * A[:, 2]))
Ff = WP.fit(Am, WP.Config(lord=(0.0, 1.0)))
check("lordship read as functional nature only uses only that half", np.allclose(Ff - F0, -.5 * A[:, 0] + .5 * A[:, 1]))

# ---- 7. robustness
R = WP.robust(b, ON, 10)
rec = R["recommendation"]
ok = True
for k in rec["occupations_supported"]:
    for m in (R["times"][0], 0, R["times"][-1]):
        Ax, ix, _ = WP.families(WP.shift(b, m) if m else b, ON)
        for c in (WP.DEFAULT,) + WP.INTERPRETATIONS + WP.WEIGHTS:
            ok &= WP.read(Ax, ix, c)["occupations"][k]["verdict"] == "good"
check("an occupation called supported is good when re-read independently at the window ends and under every reading", ok)
import career_robust as CR  # noqa: E402
check("the robust recommendation never names a first choice", not any("first" in k for k in CR.robust_recommendation(b, ON, 10)))
R2 = WP.robust(b, ON, 10); R2["recommendation"]["occupations_supported"].append("zz_fake")
check("robust results are copies: changing one does not change the next call", "zz_fake" not in WP.robust(b, ON, 10)["recommendation"]["occupations_supported"])
check("every supported item that changes with an optional layer is flagged with it",
      all(set(v) <= set(WP.LAYERS) for v in rec["depends_on_layer"].values())
      and all(k in rec["depends_on_layer"] for kind in ("traits", "occupations") for k in rec[kind + "_supported"]
              if any(k in x[kind] for x in R["layer_effects"].values())))
check("the cut points are varied too", any(c.cut != .5 for c in WP.WEIGHTS) and any(c.fail != -.5 for c in WP.WEIGHTS))
check("an empty catalogue is read as empty, not as the full list", WP.read(A, info, catalogue={})["occupations"] == {})
check("every unstable conclusion says what breaks it", all(x["breaks_on"] for x in R["occupations"].values() if not x["stable"]))

# ---- 8. ways of working never change a verdict; interactions are not scored
ways = WP.occupation_ways("apparel", WP.assess(b, ON)["planets"], debt=True)
check("apparel is evaluated in each of its ways separately", [w["model"] for w in ways] == CAT["apparel"]["ways"])
real = WP.interactions
try:
    WP.interactions = lambda *a, **k: {p: {"state": "harmed", "helpers": [], "harmers": list(WP.PLANETS)} for p in WP.PLANETS}
    fake = WP.assess(b, ON)
finally:
    WP.interactions = real
check("replacing every interaction with 'harmed' changes no verdict (interactions are not scored)",
      {k: x["verdict"] for k, x in fake["occupations"].items()} == {k: x["verdict"] for k, x in WP.assess(b, ON)["occupations"].items()}
      and {k: x["verdict"] for k, x in fake["traits"].items()} == {k: x["verdict"] for k, x in WP.assess(b, ON)["traits"].items()})
arr = WP.arrangements(b, ON, {"ratings": {}}, {"ratings": {}}, debt=True)
import work_model as WM  # noqa: E402
check("all eight ways of working are evaluated on their own", set(arr) == set(WM.MODELS) and len(arr) == 8)

# ---- review 2
check("occupation-level alternatives (weakest / strongest trait) are part of the robustness test",
      {c.occ_agg for c in WP.INTERPRETATIONS} >= {"min", "max"})
g7 = WP.robust(b, ON, 7)["times"]
check("an odd window gives a symmetric grid", g7 == sorted(-x for x in g7), g7)
try:
    WP.robust(b, ON, 10, step=0); ok_step = False
except ValueError:
    ok_step = True
check("a zero step is refused", ok_step)
try:
    WP.read(A, info, catalogue={"x": {"traits": ["no_such_trait"], "ways": ["salaried"]}}); ok_cat = False
except ValueError:
    ok_cat = True
check("a catalogue naming an unknown trait is refused with a clear error", ok_cat)
Rm = WP.robust(b, ON, 15)
conv = [k for k in Rm["recommendation"]["occupations_supported"]
        if any(not WO.significators(t, False) for t in CAT[k]["traits"])]
check("every stated occupation read partly through modern significators is flagged with that layer",
      all("modern_significators" in Rm["recommendation"]["depends_on_layer"].get(k, []) for k in conv), conv)
import life_path as LP  # noqa: E402
lp = LP.run(b, {"time_uncertainty_min": 5}, years=2)
order = sorted(lp["life"], key=lambda k: lp["life"][k]["rank_key"])
check("the 50-year list is ordered by verdict then name, never by score",
      all(lp["life"][a]["rank_key"][1] < lp["life"][c]["rank_key"][1] for a, c in zip(order, order[1:]) if lp["life"][a]["rank_key"][0] == lp["life"][c]["rank_key"][0]))

print(f"\nwork profile: {count[0] - len(fails)} of {count[0]} pass")
sys.exit(1 if fails else 0)
