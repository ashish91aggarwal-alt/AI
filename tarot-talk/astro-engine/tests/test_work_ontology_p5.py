"""Part 5 (2026-12-19): the occupational ontology is astrology-free and complete on the 17 axes; its astrological evidence
is classified 1-4 and checked against the verse texts; conditional verses apply only where their condition holds;
functions in one field are read separately. Seeded random charts only (tools/random_charts.py); no real person's data."""
import json, os, re, sys
HERE = os.path.dirname(__file__)
sys.path[:0] = [os.path.join(HERE, "..", "engine"), os.path.join(HERE, "..", "tools"), os.path.join(HERE, "..", "rules")]
from random_charts import chart  # noqa: E402
import work_profile as WP  # noqa: E402
import work_ontology as WO  # noqa: E402
import work_verses as WV  # noqa: E402
import corpus_loader  # noqa: E402
import build_work_ontology as BO  # noqa: E402
import profession_combos as PC  # noqa: E402
from evidence import ChartFacts  # noqa: E402

ON = "2026-12-19"
count, fails = [0], []


def check(name, ok, detail=""):
    count[0] += 1
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  {detail}"))
    if not ok:
        fails.append(name)


O, E = WO.ontology(), WO.evidence()["evidence"]
RAW = json.load(open(WO.PATH, encoding="utf-8"))
CORPUS = {r["id"]: r for r in corpus_loader.load_all()}

# ---- 1. the ontology itself
check("rules/work_ontology.json is exactly what tools/build_work_ontology.py builds", RAW == json.loads(json.dumps(BO.build())))
ASKED = ["cognitive", "analytical", "technical", "financial", "operational", "communication", "interpersonal", "decision", "leadership",
         "creativity", "commercial", "risk", "environment", "demands", "independence", "arrangement", "exposure"]
check("the 17 axes the owner listed are all present (plus knowledge, added after review 1), each with characteristics",
      [a for a in O["axes"] if a != "knowledge"] == ASKED and "knowledge" in O["axes"]
      and all(any(x["axis"] == a for x in O["characteristics"].values()) for a in O["axes"]))
astro = re.compile(r"\b(Sun|Moon|Mars|Mercury|Jupiter|Venus|Saturn|Rahu|Ketu|lagna|nakshatra|dasha|navamsa|zodiac|horoscope|planet\w*|"
                   r"Aries|Taurus|Gemini|Cancer|Leo|Virgo|Libra|Scorpio|Sagittarius|Capricorn|Aquarius|Pisces)\b")
txt = json.dumps({k: RAW[k] for k in ("axes", "characteristics", "subjects", "industries", "occupations")}, ensure_ascii=False)
check("no planet, sign or other astrological word appears in the occupational descriptions", not astro.search(txt), astro.findall(txt)[:5])
check("each characteristic has one axis, one kind and at least one framework reference",
      all(x["kind"] in ("ability", "activity", "context", "style", "skill", "knowledge", "credential", "arrangement", "exposure") and x["refs"] for x in O["characteristics"].values()))
check("subjects are kept apart from characteristics (no shared ids)", not set(O["subjects"]) & set(O["characteristics"]))
check("every occupation carries an ISCO-08 code and an ISIC Rev. 5 section",
      all(re.fullmatch(r"\d{4}", o["isco08"]) and o["isic5"] in O["industries"] for o in O["occupations"].values()))
check("every occupation has at least one core characteristic and no arrangement or exposure in it",
      all(o["core"] and all(O["characteristics"][c]["axis"] not in WO.WAY_AXES for c in o["core"]) for o in O["occupations"].values()))
check("every part 4 trait is audited and points only at ids that exist (or an ISIC section)",
      set(RAW["audit_part4"]) == {"state_service", "trade", "agriculture", "learning", "arts", "metals_weapons", "medicine", "luxury", "manual_work",
                                  "writing_speech", "mines", "foreign", "science", "technology", "leadership", "organising", "care", "land_property"}
      and all(n in O["traits"] or n.startswith("industry ") and n.split()[1] in O["industries"] for a in RAW["audit_part4"].values() for n in a["now"]))
by_ind = {}
for k, o in O["occupations"].items():
    by_ind.setdefault(o["isic5"], []).append(k)
same_core = [(a, b) for ks in by_ind.values() for i, a in enumerate(ks) for b in ks[i + 1:]
             if sorted(O["occupations"][a]["core"]) == sorted(O["occupations"][b]["core"])]
check("no two occupations in one industry have the same core characteristics (functions are separable)", not same_core, same_core)
check("at least five healthcare functions are separate occupations",
      {"medicine", "surgeon", "nursing_care", "pharmacist", "hospital_admin", "medical_rep", "lab_technologist"} <= set(by_ind["R"]) | set(by_ind["G"]))
check("part 4 keys and their aliases still resolve", all(WO.canonical(k) == k for k in ("apparel", "medicine", "sales", "speculation"))
      and WO.canonical("property_broker") == "real_estate")

# ---- 2. evidence classes are honest
check("every characteristic and subject has an evidence entry with a class 1-4", set(E) == set(O["characteristics"]) | set(O["subjects"])
      and all(e["best_class"] in (1, 2, 3, 4) for e in E.values()))
miss = []
for t, e in E.items():
    for x in e["class2"]:
        r = CORPUS.get(x["src"])
        body = (r["content"] + " " + r["for"]).lower() if r else ""
        for w in re.split(r",\s*| and ", x["words"].lower()):
            w = w.strip()
            if w and w not in body and not (w.endswith("s") and w[:-1] in body):
                miss.append((t, x["src"], w))
check("every class-2 entry quotes words that are in its verse (checked against the corpus text)", not miss, miss[:8])
CASTE = {"brihat_jataka_a_2_8", "phaladeepika_a_2_27", "hora_sara_a_2_15", "jataka_parijata_2_21", "prashna_tantra_1_12"}
cited = {x["src"] for e in E.values() for k in ("class1", "class2") for x in e[k]}
check("no caste (varna) verse is used for any characteristic", not (cited & CASTE), cited & CASTE)
check("class 3 (modern convention) is used only where the part 4 modern layer named a planet",
      all(x["note"].startswith("modern") for e in E.values() for x in e["class3"]))
nothing = [t for t, e in E.items() if e["best_class"] == 4]
check("class-4 characteristics have no planet at all (nothing invented)", all(not WO.significators(t, True) for t in nothing))
check("class-1 entries cite corpus ids that exist", all(x["src"] in CORPUS for e in E.values() for x in e["class1"]))
liv = {(t, x["words"]) for t, e in E.items() for x in e["class1"] if x["shape"] == "livelihood verse"}
check("livelihood entries come word for word from profession_combos.LIVELIHOOD_WORDS (one source)",
      liv == {(t, w) for _, (src, ws) in PC.LIVELIHOOD_WORDS.items() for w, t in ws.items()})

# ---- 3. conditions are parsed exactly or not at all
P = WV.parse
check("parser reads the common shapes", P("Mars in 10th house") == [["house", "Mars", 10, "lagna"]]
      and P("Moon in Taurus/Libra aspected by Jupiter") == [["sign", "Moon", [1, 6]], ["aspected_by", "Moon", "Jupiter"]]
      and P("Mars and Mercury together in the 9th") == [["together", ["Mars", "Mercury"]], ["house", "Mars", 9, "lagna"]]
      and P("Sun, Mars, Mercury together in the 10th from the Moon") == [["together", ["Sun", "Mars", "Mercury"]], ["house", "Sun", 10, "Moon"]]
      and P("Moon-Venus-Saturn") == [["together", ["Moon", "Venus", "Saturn"]]])
check("parser refuses anything it does not read exactly",
      all(P(x) is None for x in ("Sun in 2nd: with malefic", "Mars in 13th", "Moon in 4th, 5th", "Waning Moon in lagna", "Sun aspected by Sun",
                                 "10th lord with Saturn", "Mars and Mars together")))
c = ChartFacts.synthetic(0, {"Moon": 6, "Jupiter": 1, "Mars": 9, "Mercury": 9})       # Jupiter in Taurus casts 5/7/9 on Virgo, Scorpio, Capricorn: not Libra
check("aspect atom follows graha drishti (Jupiter 5/7/9)", WV.fires(c, [["aspected_by", "Moon", "Jupiter"]]) is False
      and WV.fires(ChartFacts.synthetic(0, {"Moon": 6, "Jupiter": 0}), [["aspected_by", "Moon", "Jupiter"]]) is True)
check("conjunction-in-house atom holds only when all are together in that house",
      WV.fires(c, [["together", ["Mars", "Mercury"]], ["house", "Mars", 10, "lagna"]]) is True
      and WV.fires(c, [["together", ["Mars", "Moon"]]]) is False)
check("an unparsed verse is never applied", WV.fires(c, None) is None)
bad_apply = [x for e in E.values() for x in e["class1"] if x["atoms"] is not None and x.get("not_applied_because")]
check("no verse is both applied and marked not applied", not bad_apply)

# ---- 4. the engine: verses are shown, never scored; core rule; separability on charts
b = chart(5, seed=99)
r = WP.assess(b, ON)
real = WP.verses_on_chart
try:
    WP.verses_on_chart = lambda *a, **k: {t: [{"src": "x", "condition": "x", "polarity": "-", "relation": "work", "words": "x",
                                               "time_stable": True, "layer": "x"}] for t in O["traits"]}
    fake = WP.assess(b, ON)
finally:
    WP.verses_on_chart = real
check("replacing every verse with a negative one changes no verdict (verses are shown, not scored)",
      {k: x["verdict"] for k, x in fake["occupations"].items()} == {k: x["verdict"] for k, x in r["occupations"].items()}
      and {k: x["verdict"] for k, x in fake["traits"].items()} == {k: x["verdict"] for k, x in r["traits"].items()})
fired_ok = True
cs = [ChartFacts(b, ON), ChartFacts(WP.shift(b, -5), ON), ChartFacts(WP.shift(b, 5), ON)]
for t, vs in r["verses"].items():
    for v in vs:
        x = next(y for y in E[t]["class1"] if y["src"] == v["src"] and y["condition"] == v["condition"])
        if x["atoms"][0] in ("coded", "facts"):      # part 6: coded conditions, checked here with the evaluator directly
            import coded_eval as CE, birth_facts as BF
            e = CE.coded()[x["atoms"][1]]
            fx = [BF.full_chart(y) for y in (b, WP.shift(b, -5), WP.shift(b, 5))]
            rs = [CE.evaluate(e, chart=fc) if x["atoms"][0] == "coded" else BF.facts_match(e["cond"], F) for fc, F in fx]
            fired_ok &= bool(rs[0]) and v["time_stable"] == all(y is True for y in rs)
        elif x["atoms"][0] != "livelihood_planet":
            fired_ok &= WV.fires(cs[0], x["atoms"]) and v["time_stable"] == all(WV.fires(cc, x["atoms"]) for cc in cs)
check("every verse listed as fired meets its condition on the chart, and 'time_stable' means it holds at -5/0/+5 min", fired_ok)
A, info, _ = WP.families(b, ON)
cat = {"only_subjects": {"core": ["data_analysis"], "traits": ["data_analysis", "subj_gems_jewellery"], "ways": ["salaried"]}}
rr = WP.read(A, info, WP.Config(layers=frozenset({"in10"})), catalogue=cat)
check("an occupation whose core cannot be read is 'not assessable' even when its subject can be",
      rr["occupations"]["only_subjects"]["verdict"] == "not assessable" and rr["traits"]["subj_gems_jewellery"]["z"] is not None)
H = ["medicine", "surgeon", "nursing_care", "hospital_admin", "medical_rep", "pharmacist"]
diff, n = 0, 0
for i in range(20):
    Ai, ii, _ = WP.families(chart(i, seed=99), ON)
    ri = WP.read(Ai, ii)
    vs = {k: ri["occupations"][k]["verdict"] for k in H}
    diff += len(set(vs.values())) > 1
    n += 1
check("healthcare functions get different verdicts on most charts (not one verdict for the whole field)", diff >= n * .6, f"{diff}/{n}")
cov = {k: o for k, o in r["occupations"].items()}
check("every assessed occupation reports which of its core characteristics could not be read",
      all("core_not_assessable" in o for o in cov.values() if o["verdict"] not in ("not assessable",)))
check("trait readings carry their evidence class and axis", all("evidence_class" in x for x in r["traits"].values()))

# --- review 1 additions
import work_model as WM  # noqa: E402
WMAP = O["way_map"]
check("every way of working maps to ICSE-18 arrangement and exposure ids that exist, consistent with work_model.MODELS",
      set(WMAP) == set(WM.MODELS) and all(all(a in O["characteristics"] for a in v) for v in WMAP.values())
      and all(("exp_inventory" in WMAP[w]) == m["stock"] and ("exp_credit_given" in WMAP[w]) == m["gives_credit"]
              and ("exp_no_capital" in WMAP[w]) == (m["capital"] == "none") and ("exp_shared_capital" in WMAP[w]) == (m["capital"] == "shared")
              for w, m in WM.MODELS.items()))
check("occupation descriptions are graded: core = importance 5, also = importance 3, no item twice",
      all(all(o["importance"][c] == 5 for c in o["core"]) and all(o["importance"][c] == 3 for c in o["also"] if c not in o["core"])
          and not set(o["core"]) & set(o["also"]) for o in O["occupations"].values()))
check("knowledge areas and 'also' items are real ids and are not part of the scored traits",
      all(set(o["knowledge"]) <= set(O["characteristics"]) and not set(o["knowledge"]) & set(o["traits"])
          and not (set(o["also"]) - set(o["core"])) & set(o["traits"]) for o in O["occupations"].values()))
check("broader links point to occupations in the catalogue and never to themselves",
      all(o["broader"] in (None, *O["occupations"]) and o["broader"] != k for k, o in O["occupations"].items()))
check("the function is the occupation itself, not its first characteristic", all(o["function"] == o["en"] for o in O["occupations"].values()))
check("knowledge axis is present and astrology-free", sum(x["axis"] == "knowledge" for x in O["characteristics"].values()) >= 30)
SP = O["occupations"]
check("same industry, different functions: the new finance and IT functions have distinct cores",
      len({tuple(sorted(SP[k]["core"])) for k in ("underwriter", "fund_manager", "debt_collector", "bank_teller", "insurance_agent", "financial_analyst")}) == 6
      and len({tuple(sorted(SP[k]["core"])) for k in ("software", "qa_tester", "data_engineer", "devops_engineer", "network_engineer", "systems_admin")}) == 6)

# --- review 2 (classical) additions
EV = json.load(open(os.path.join(HERE, "..", "rules", "work_evidence.json"), encoding="utf-8"))["evidence"]
APPLIED = [(t, c) for t, x in EV.items() for c in x["class1"] if c["atoms"] is not None and c["shape"] == "verse"]
check("temperament words (brave, courageous, valour, intelligent, soft-spoken) never count as work evidence",
      not [c for t, c in APPLIED if re.search(r"brave|courag|valou?r|intelligen|intellect|soft-spoken|sweet-spoken", c["matched"], re.I)])
check("verses whose clause has its own condition before the colon, or whose results change by house, are not applied",
      not [c for t, c in APPLIED if c["src"] in ("bhrigu_sutras_3_28", "hora_sara_b_23_9", "hora_sara_b_23_11")])
check("'no warrior stands before him' is not read as a statement about the native's work",
      not [c for t, c in APPLIED if c["src"] == "chamatkar_chintamani_7_6" and c["target"] == "physical_danger"])
sig = WO.classical_significators()
check("Brihat Samhita 16 (mundane) is shown but never a natal significator or class-2 support",
      all(not x["class2"] or x["best_class"] != 2 or any(not y["mundane"] for y in x["class2"]) for x in EV.values())
      and not any(src.startswith("brihat_samhita") for t in sig for p in sig[t] for src in sig[t][p]))
check("livelihood words found only in Jataka Parijata cite Jataka Parijata",
      all((c["src"].startswith("jataka_parijata")) == (c["words"] in PC.LIVELIHOOD_JP_ONLY)
          for x in EV.values() for c in x["class1"] if c["shape"] == "livelihood verse"))

# --- review 3 (architecture) additions
TR = WO.ontology()["traits"]
ids = set()
for d in (PC.G15_68, PC.G15_71):
    ids |= {x for v in d.values() for x in v}
ids |= {x for _, v in PC.SAR34.values() for x in v} | {x for _, w in PC.LIVELIHOOD_WORDS.values() for x in w.values()} | set(WP.POLICY_TRAITS)
check("every id named by hand in profession_combos and POLICY_TRAITS exists in the ontology (a rename cannot fail silently)",
      ids <= set(TR), sorted(ids - set(TR)))
check("evidence keys equal ontology characteristics + subjects (checked at load)",
      set(WO.evidence()["evidence"]) == set(O["characteristics"]) | set(O["subjects"]))
RB = WP.robust(chart(3, seed=7), "2026-12-19", 0)
check("an occupation that cannot be read in any cell is never reported 'stable'",
      all(not x["stable"] for x in RB["occupations"].values() if x["verdicts"] == ["not assessable"])
      and set(RB["recommendation"]["occupations_not_assessable"]) == {k for k, x in RB["occupations"].items() if x["not_assessable"]})

P4_NEVER = {"lending", "speculation"}    # part 4 house rule: no lending or speculation advice, kept
check("part 4 'never' lines (lending, speculation) are still never advised", all(O["occupations"][k]["never"] for k in P4_NEVER))

print(f"\nwork ontology part 5: {count[0] - len(fails)} of {count[0]} pass")
sys.exit(1 if fails else 0)
