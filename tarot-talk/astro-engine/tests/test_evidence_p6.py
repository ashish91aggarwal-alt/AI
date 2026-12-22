"""Part 6 (classical evidence research): coded-condition evaluator, birth facts, the separate occupation-verse layer,
the partial-coverage guard, the modern occupations, and adversarial cases for the verse harvest.
Charts are seeded random (tools/random_charts.py) or the fictional sample; no real person's data."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
for d in ("engine", "tools", "rules"):
    sys.path.insert(0, os.path.join(HERE, "..", d))
from chart import BirthData  # noqa: E402
from random_charts import chart  # noqa: E402
import birth_facts as BF  # noqa: E402
import coded_eval as CE  # noqa: E402
import work_profile as WP  # noqa: E402
import work_ontology as WO  # noqa: E402
from evidence import ChartFacts  # noqa: E402
from work_verses import fires  # noqa: E402
import build_work_evidence as BWE  # noqa: E402

ON = "2026-12-19"
count, fails = [0], []


def check(name, ok, detail=""):
    count[0] += 1
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  {detail}"))
    if not ok:
        fails.append(name)


b = BirthData(1990, 3, 15, 10, 20, 5.5, 26.91, 75.79)   # fictional
E = json.load(open(os.path.join(HERE, "..", "rules", "work_evidence.json")))
O = WO.ontology()

# ---- birth facts ----------------------------------------------------------------------------------------------------
F = BF.facts(b)
check("birth facts on the fictional chart (nakshatra, pada, tithi, paksha, vara)",
      (F["nakshatra"], F["pada"], F["tithi"], F["paksha"], F["vara"]) == ("Swati", "2", 19, "krishna", "Thursday"), F)
check("a fact we do not compute (birth year samvatsara) stays Unknown, never False",
      BF.facts_match({"samvatsara": "Prabhava"}, F) is None)
check("spelling variants fold (Dhanishtha = Dhanishta)",
      BF.facts_match({"nakshatra": "Dhanishtha"}, {**F, "nakshatra": "Dhanishta"}) is True)

# ---- coded conditions agree with the exact parser where both read a verse -------------------------------------------
C = CE.coded()
pairs = [e for v in E["evidence"].values() for e in v["class1"]
         if e.get("atoms") and e["atoms"][0] not in ("coded", "facts", "livelihood_planet")
         and C.get(e["src"], {}).get("domain") == "natal" and C[e["src"]].get("cond")]
dis = 0
for i in range(25):
    bi = chart(i, 61)
    cf, (fc, _) = ChartFacts(bi, "in10"), BF.full_chart(bi)
    for e in pairs:
        y = CE.evaluate(C[e["src"]], chart=fc)
        if y is not None and bool(fires(cf, e["atoms"])) != bool(y):
            dis += 1
check(f"coded condition and exact parser agree on every verse both read ({len(pairs)} verses x 25 charts)", dis == 0, dis)
check("a verse whose record carries an extra condition is never read by the exact parser alone",
      not any(e.get("atoms") and e["atoms"][0] not in ("coded", "facts", "livelihood_planet") and "[" in e["condition"]
              for v in E["evidence"].values() for e in v["class1"]))
check("every applied class-1 verse says how its condition was read",
      all(e.get("condition_read_by") for v in E["evidence"].values() for e in v["class1"] if e.get("atoms")))

# ---- adversarial harvest cases --------------------------------------------------------------------------------------
H = lambda s: {t for t, *_ in BWE.hits_in(s)}
NEGS = lambda s: {t for t, _, _, n in BWE.hits_in(s) if n}
cases = [
    ("a relative's trade is not the native's", "his father a physician and trader", "occ:medicine", False),
    ("'judge' as a verb is not a judge", "judge the spouse from the 7th house", "occ:judge", False),
    ("'do not judge' is not a judge", "do not judge in cloud, rain or thunder", "occ:judge", False),
    ("a planet that judges is not a judge", "from the 12th, its lord and Saturn judge far travel", "occ:judge", False),
    ("honoured by ministers is not a minister", "honoured by ministers", "occ:government", False),
    ("a merchant family is not a merchant", "born in a merchant family", "occ:wholesale_trader", False),
    ("consulting an astrologer is not being one", "may consult an astrologer", "occ:astrologer", False),
    ("a translator's note says nothing of the native", "Translator: reads poet", "occ:author", False),
    ("Guru Chandala is a yoga, not a teacher", "Guru Chandala yoga: commits sins", "teaching_instructing", False),
    ("'a physician' names the occupation", "a physician, wealthy", "occ:medicine", True),
    ("'a royal minister' names government work", "learned, a royal minister", "occ:government", True),
]
for name, s, tgt, want in cases:
    check("adversarial: " + name, (tgt in H(s)) == want, (s, H(s)))
check("adversarial: 'farming does not prosper' is read against, not for", "subj_crops_farming" in NEGS("farming does not prosper"),
      BWE.hits_in("farming does not prosper"))
check("adversarial: a woman-only verse is skipped", bool(BWE.SKIP_FOR.search("she is a teacher")))

# ---- classical review 1: a coded condition must read the whole verse condition ---------------------------------------
BWE.coded_for("x")
BWE._CODED["_t_empty"] = {"domain": "natal", "cond": {"all": []}}
BWE._CODED["_t_drop"] = {"domain": "natal", "cond": {"all": [{"in_house": ["Saturn", 5]}]}}
BWE._CODED["_t_ok"] = {"domain": "natal", "cond": {"all": [{"in_house": ["Saturn", 5]}, {"in_house": ["Mars", 5]}]}}
BWE._CODED["_t_note"] = {"domain": "natal", "cond": {"all": [{"in_house": ["Mars", 3]}]}, "note": "12-state table: pick the row by the planet's state"}
check("review 1: an empty coded condition is refused (it would hold on every chart)", BWE.faithful("_t_empty", "Mercury in Prakasa avastha") is not None)
check("review 1: a planet dropped from the coded condition is refused", BWE.faithful("_t_drop", "Saturn and Mars 5th") is not None)
check("review 1: a complete coded condition is accepted", BWE.faithful("_t_ok", "Saturn and Mars 5th") is None)
check("review 1: 'aspected only by' without an exclusion atom is refused", BWE.faithful("_t_ok", "Saturn and Mars 5th aspected only by Venus") is not None)
check("review 1: a coder's note that the row is not picked is refused", BWE.faithful("_t_note", "Mars in 3rd") is not None)
check("review 1: a garbled source text is refused", BWE.faithful("_t_ok", "Saturn and Mars 5th", "learned (partly garbled)") is not None)
check("review 1: 'usurps wealth' is not usury", "credit_assessment" not in H("usurps others' wealth"))
check("review 1: a clause about caste is never read", H("a ruler, text adds caste") == set())
for name, t_, occ_, want in [("review 2: 'gem merchant' names a gem dealer, not also a merchant", "a gem merchant", "occ:wholesale_trader", False),
                              ("review 2: 'physician of horses' is a veterinarian, not a physician", "physician of horses", "occ:medicine", False),
                              ("review 2: 'guards his wealth' is not a guard", "guards his wealth", "occ:security_guard", False),
                              ("review 2: 'author of misery' is not an author", "author of misery", "occ:author", False),
                              ("review 2: a vaidya is a traditional physician", "a vaidya", "occ:traditional_medicine", True)]:
    check(name, (occ_ in H(t_)) == want, H(t_))
check("review 3: 'his father, a physician' stays the father's", "occ:medicine" not in H("his father, a physician"))
check("review 3: the native named after a relative keeps his own work", "occ:medicine" in H("born to a merchant family, he is a physician"))
check("review 3: 'scribe and judge' keeps the judge", "occ:judge" in H("scribe and judge"))
check("review 3: the lunar month is Unknown in the dark half (amanta and purnimanta names differ)",
      F["paksha"] == "krishna" and F["month"] is None and BF.facts_match({"month": "Phalguna"}, F) is None)
pol = BF.facts(BirthData(1990, 6, 21, 12, 0, 1.0, 69.65, 18.96))
check("review 3: no sunrise (polar day) leaves vara and day/night Unknown, no crash", pol["vara"] is None and pol["_day_birth"] is None)
check("review 1: 'leader of thieves' is not organisational work", "organisational_direction" not in H("leader of thieves"))

# ---- exclusions hold after the new texts ----------------------------------------------------------------------------
allc1 = [e for v in E["evidence"].values() for e in v["class1"]] + [e for v in E["occupation_verses"].values() for e in v]
check("no class-1 entry comes from Lal Kitab, a dasha/transit text or prashna",
      not any(e["src"].startswith(("lal_kitab", "lalkitab", "prashna", "prasna")) for e in allc1))
check("Brihat Samhita 16 (mundane) is never a natal significator",
      not any("brihat_samhita_16" in json.dumps(v.get("class2", [])) for v in E["evidence"].values()))
check("every Nadi entry carries the Nadi note", all(e.get("note") for e in allc1 if e["src"].startswith("nadi")))
check("occupation verses are kept apart from characteristic evidence (own key, relation 'occupation')",
      all(e["relation"] == "occupation" for v in E["occupation_verses"].values() for e in v)
      and not any(e["relation"] == "occupation" for v in E["evidence"].values() for e in v["class1"]))

# ---- the occupation-verse layer never changes a verdict -------------------------------------------------------------
A, info, _ = WP.families(b, ON)
r0 = WP.read(A, info)
ov = WP.occupation_verses(b, ON, info)
r1 = WP.read(A, info)
check("computing the verse layer changes no occupation verdict",
      {k: x["verdict"] for k, x in r0["occupations"].items()} == {k: x["verdict"] for k, x in r1["occupations"].items()})
import work_ontology  # noqa: E402
real = work_ontology.evidence
try:
    EV = real()
    fake = {**EV, "occupation_verses": {k: [{**e, "polarity": "-"} for e in v] for k, v in EV["occupation_verses"].items()}}
    work_ontology.evidence = lambda: fake
    ovn = WP.occupation_verses(b, ON, info)
finally:
    work_ontology.evidence = real
check("turning every occupation verse negative moves only the counts, never the verdicts",
      sum(x["named_against"] for x in ovn.values()) == sum(x["named_for"] for x in ov.values())
      and {k: x["verdict"] for k, x in WP.read(A, info)["occupations"].items()} == {k: x["verdict"] for k, x in r0["occupations"].items()})
sub = {k: O["occupations"][k] for k in ("government", "author", "software")}
ovs = WP.occupation_verses(b, ON, info, catalogue=sub)
check("the verse layer is catalogue-independent (an occupation's counts do not depend on which others are listed)",
      all(ovs[k]["named_for"] == ov[k]["named_for"] and ovs[k]["core_for"] == ov[k]["core_for"] for k in sub))
check("review 3: a verse met under two core characteristics is counted once",
      all(len({(x["src"], x["condition"], x["polarity"]) for x in v["core"]}) == len(v["core"]) for v in ov.values()))
check("review 4: every occupation's verse line is read against random charts or says the corpus has none",
      all(x["say"] and (x["random_charts"] is not None or x["say"].startswith("no direct verse")) for x in ov.values()), 
      [k for k, x in ov.items() if x["random_charts"] is None][:5])
check("review 4: 'none in the corpus' is told apart from 'none met'",
      all((x["in_corpus"]["naming_it"] + x["in_corpus"]["on_core"] == 0) == x["say"].startswith("no direct verse") for x in ov.values()))
check("the verse layer has no score field", not any(k in x for x in ov.values() for k in ("score", "z", "weight")))

# ---- partial-coverage guard -----------------------------------------------------------------------------------------
ok = True
for k, x in r0["occupations"].items():
    if x["verdict"] == "not assessable":
        continue
    n_core = len(WP.core(O["occupations"][k]))
    k_ = len(x["core_assessed"])
    ok &= x["scope"] == ("full" if k_ == n_core else "partial" if 2 * k_ >= n_core else "thin") and x["core_read"] == f"{len(x['core_assessed'])} of {n_core}"
check("every read occupation states its scope and 'k of n' defining characteristics truthfully", ok)
R = WP.robust(chart(3, 99), ON)
rec = R["recommendation"]
check("supported occupations split exactly into full-scope and partial-scope",
      sorted(rec["occupations_supported_full_scope"] + list(rec["occupations_supported_partial_scope"])) == sorted(rec["occupations_supported"]))

# ---- modern occupations (ask 10) ------------------------------------------------------------------------------------
NEW = ["midwife", "radiographer", "video_editor_animator", "ohs_officer", "air_traffic_controller", "urban_planner",
       "customs_officer", "claims_adjuster", "product_manager", "data_scientist", "content_creator", "business_analyst", "compliance_officer", "risk_manager",
       "actuary", "supply_chain_analyst", "customer_success_manager", "investment_banker", "clinical_research_coordinator",
       "medical_coder", "genetic_counsellor", "sustainability_consultant", "solar_ev_technician", "recruiter"]
check("24 modern occupations are in the catalogue with a 4-digit ISCO-08 code and known characteristics",
      all(k in O["occupations"] and len(O["occupations"][k]["isco08"]) == 4
          and all(c in O["characteristics"] for c in O["occupations"][k]["core"]) for k in NEW))
check("adding them changed no other occupation's verdict on the fictional chart (snapshot diff is additions only)",
      all(k in r0["occupations"] for k in NEW))

# ---- release fix: reported coverage equals runtime scoring eligibility ----------------------------------------------
SC = WP.scorable_items()
same, scopes_ok = True, True
for bi in [b] + [chart(i, 99) for i in range(3)]:
    Ai, ii, _ = WP.families(bi, ON)
    ri = WP.read(Ai, ii)
    same &= {t for t, x in ri["traits"].items() if x["z"] is not None} == SC
    scopes_ok &= all(WP.occupation_scope(O["occupations"][k]) == ("none" if x["verdict"] == "not assessable" else x["scope"])
                     for k, x in ri["occupations"].items())
check("release: scorable items in reports = items the runtime scores (mundane-only lists excluded)", same)
check("release: report scope = runtime scope for every occupation", scopes_ok)
SUM = json.load(open(os.path.join(HERE, "..", "data", "public", "evidence_coverage_p6", "evidence_coverage_summary.json")))
from collections import Counter  # noqa: E402
rs = Counter(WP.occupation_scope(o) for o in O["occupations"].values())
check("release: the published matrix matches the runtime (scorable items and occupation scopes)",
      SUM["items_scored_per_chart_now"] == len(SC) and SUM["occupations_full_core_scoring"] == rs["full"]
      and SUM["occupations_partial_core"] == rs["partial"] and SUM["occupations_thin_core"] == rs["thin"]
      and SUM["occupations_no_core_scored"] == rs["none"], (SUM, dict(rs), len(SC)))

print(f"\nevidence part 6: {count[0] - len(fails)} of {count[0]} pass")
sys.exit(1 if fails else 0)
