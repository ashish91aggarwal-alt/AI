"""Role assessment (engine/role_assessment.py): fit by essential duties with a fixed coverage rule, 12 wealth
dimensions kept chart-wide unless role-specific evidence exists, arrangements, timing, sensitivity.
Acceptance cases 1-7 from the owner's request, plus invariants on varied charts.
Charts are seeded random (tools/random_charts.py) or the fictional sample; no real person's data."""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
for d in ("engine", "tools", "rules"):
    sys.path.insert(0, os.path.join(HERE, "..", d))
sys.path.insert(0, os.path.join(HERE, "..", "..", "profession-report"))
from chart import BirthData  # noqa: E402
from random_charts import chart  # noqa: E402
import role_assessment as RA  # noqa: E402
import role_report as RR  # noqa: E402

ON = "2026-12-19"
count, fails = [0], []


def check(name, ok, detail=""):
    count[0] += 1
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  {detail}"))
    if not ok:
        fails.append(name)


b = BirthData(1990, 3, 15, 10, 20, 5.5, 26.91, 75.79)   # fictional
FAV = ["software_development", "written_expression"]      # good, not split on the fictional chart
UNREAD = ["memory", "sustained_attention", "technical_design"]  # 'not assessable' on the fictional chart

# ---- case 1: two of five essential duties favourable, three unknown -> cannot be strongly favourable
spec1 = {"name": "Case one role", "duties": FAV + UNREAD, "ways": ["salaried"]}
R1 = RA.assess(b, ON, [spec1], uncertainty_min=5)
f1 = R1["roles"]["custom:case_one_role"]["fit"]
check("c1 coverage is 2 of 5", f1["coverage"] == "2 of 5 essential duties", f1["coverage"])
check("c1 favourable count 2, unknown 3", f1["counts"]["favourable"] == 2 and f1["counts"]["unknown"] == 3, f1["counts"])
check("c1 level withheld (below half read)", f1["level"] == "withheld", f1["level"])
check("c1 recommendation withholds", R1["comparison"]["recommendation"]["custom:case_one_role"]["say"] == "withhold judgement")
spec1b = {"name": "Case one b", "duties": FAV + ["memory", "an unmatchable zzqx duty", "another qqzz thing"], "ways": ["salaried"]}
f1b = RA.assess(b, ON, [spec1b], uncertainty_min=5)["roles"]["custom:case_one_b"]["fit"]
check("c1 free-text unmatched duties count as unknown", f1b["counts"]["unknown"] == 3 and f1b["level"] == "withheld", (f1b["counts"], f1b["level"]))
spec1c = {"name": "Case one c", "duties": FAV + ["memory"], "ways": ["salaried"]}
f1c = RA.assess(b, ON, [spec1c], uncertainty_min=5)["roles"]["custom:case_one_c"]["fit"]
check("c1 2 of 3 read caps at conditionally supported", f1c["level"] == "conditionally supported", f1c["level"])

# ---- case 2: unlisted role in a listed role's industry, different duties -> its own verdict
spec2 = {"name": "Technical writer", "industry": "K", "duties": ["written_expression", "languages_translation", "verbal_comprehension"],
         "ways": ["salaried", "fee_practice"]}
A2 = RA.assess(b, ON, ["software", spec2], uncertainty_min=5)
B2 = RA.assess(b, ON, [spec2], uncertainty_min=5)
tw, sw = A2["roles"]["custom:technical_writer"], A2["roles"]["software"]
check("c2 duties are its own", tw["role"]["core"] == spec2["duties"], tw["role"]["core"])
check("c2 no duty borrowed from the listed role", not (set(tw["role"]["core"]) - set(spec2["duties"])))
check("c2 fit identical with or without the listed role present",
      json.dumps(tw["fit"], sort_keys=True) == json.dumps(B2["roles"]["custom:technical_writer"]["fit"], sort_keys=True))
check("c2 source says nothing borrowed", "no verdict is borrowed" in tw["role"]["source"])
check("c2 its duties differ from software's so its duty list differs", [d["duty"] for d in tw["fit"]["duties"]] != [d["duty"] for d in sw["fit"]["duties"]])
check("c2 ambiguous duty text is not silently resolved",
      RA.match_duty("negotiate with clients")["status"] in ("ambiguous", "missing"), RA.match_duty("negotiate with clients"))
check("c2 an absent name is absent, not substituted", any(a["key"] == "prompt_whisperer_x" for a in
      RA.assess(b, ON, ["prompt_whisperer_x"], robust_check=False)["absent"]))

# ---- case 3: strong earning with weak accumulation -> both visible (seeded chart 3, seed 7)
c3 = chart(3, 7)
R3 = RA.assess(c3, ON, ["software", "shopkeeper"], uncertainty_min=5, robust_check=False)
st3 = R3["chart_wide"]["state"]
check("c3 earning favourable", st3["earning capacity"] == "favourable", st3)
check("c3 accumulation adverse", st3["accumulation"] == "adverse", st3)
for k, r in R3["roles"].items():
    check(f"c3 {k} shows both earning and accumulation states",
          r["wealth"]["earning capacity"]["chart_wide"]["state"] == "favourable" and r["wealth"]["accumulation"]["chart_wide"]["state"] == "adverse")
check("c3 trade-off stated", any("accumulation" in t for t in R3["comparison"]["tradeoffs"]), R3["comparison"]["tradeoffs"])
md3 = RR.md(R3)
check("c3 report names both", "earning capacity" in md3 and "accumulation" in md3 and "income may come more easily than it stays" in md3)

# ---- case 4: same duties under employment and ownership -> only justified exposure differs
base4 = {"duties": ["selling", "buying_sourcing", "people_supervision"]}
E4 = RA.assess(b, ON, [{**base4, "name": "Shop role", "ways": ["salaried"]}], uncertainty_min=5)["roles"]["custom:shop_role"]
O4 = RA.assess(b, ON, [{**base4, "name": "Shop role", "ways": ["stock_business"]}], uncertainty_min=5)["roles"]["custom:shop_role"]
check("c4 fit identical", json.dumps(E4["fit"], sort_keys=True) == json.dumps(O4["fit"], sort_keys=True))
check("c4 chart-wide wealth identical", all(E4["wealth"][d]["chart_wide"] == O4["wealth"][d]["chart_wide"] for d in RA.W12))
ee, oe = E4["arrangements"]["salaried"]["exposure"], O4["arrangements"]["entrepreneurship / ownership with stock"]["exposure"]
check("c4 salaried carries no stock/debt exposure", not ee["by_dimension"].get("debt") and not ee["by_dimension"].get("leakage"), ee)
check("c4 ownership with stock carries debt or leakage exposure", bool(oe["by_dimension"].get("debt") or oe["by_dimension"].get("leakage")), oe)
both = RA.assess(b, ON, [{**base4, "name": "Shop role", "ways": ["salaried", "stock_business"]}], uncertainty_min=5)["roles"]["custom:shop_role"]
check("c4 both arrangements listed for one role", set(both["arrangements"]) == {"salaried", "entrepreneurship / ownership with stock"})
check("c4 arrangements not offered are not invented", "brokerage" not in both["arrangements"])

# ---- case 5: duplicates and reordering cannot inflate confidence or change verdicts
roles5 = ["software", "religious", "medicine"]
X = RA.assess(b, ON, roles5, uncertainty_min=5)
Y = RA.assess(b, ON, list(reversed(roles5)) + ["software", "medicine"], uncertainty_min=5)
check("c5 role results identical under reorder + duplicates", json.dumps(X["roles"], sort_keys=True) == json.dumps(Y["roles"], sort_keys=True))
check("c5 comparison identical", json.dumps(X["comparison"], sort_keys=True) == json.dumps(Y["comparison"], sort_keys=True))
s5 = {"name": "Dup role", "duties": FAV + ["memory"], "ways": ["salaried"]}
s5d = {"name": "Dup role", "duties": ["memory"] + FAV + FAV + ["Software development"], "ways": ["salaried", "salaried"]}
P = RA.assess(b, ON, [s5], uncertainty_min=5)["roles"]["custom:dup_role"]["fit"]
Q = RA.assess(b, ON, [s5d], uncertainty_min=5)["roles"]["custom:dup_role"]["fit"]
check("c5 duplicated duties do not change coverage", P["coverage"] == Q["coverage"], (P["coverage"], Q["coverage"]))
check("c5 duplicated duties do not change level", P["level"] == Q["level"])
s5u = {"name": "Dup u", "duties": FAV + ["zzqx unmatched", "ZZQX unmatched", "zzqx  unmatched"]}
fu = RA.assess(b, ON, [s5u], uncertainty_min=5, robust_check=False)["roles"]["custom:dup_u"]["fit"]
check("c5 a repeated unmatched duty counts once", fu["coverage"].endswith(" of 3 essential duties"), fu["coverage"])

# ---- case 6: birth-time change affects a material conclusion -> flagged (seeded chart 4, seed 7, +-15 min)
c6 = chart(4, 7)
R6 = RA.assess(c6, ON, ["software", "primary_teacher"], uncertainty_min=15)
unst = [d for d in RA.W12 if not R6["chart_wide"]["stable_in_window"][d]]
check("c6 some wealth bands change within +-15 min", len(unst) >= 1, unst)
for k, r in R6["roles"].items():
    check(f"c6 {k} sensitivity names them", all(any(d in s for s in r["sensitivity"]) for d in unst), r["sensitivity"])
md6 = RR.md(R6)
check("c6 report flags birth-time dependency", "15 min" in md6 and unst[0] in md6)
R6s = RA.assess(c6, ON, ["software"], uncertainty_min=0, robust_check=False)
check("c6 with no window nothing is flagged unstable", all(R6s["chart_wide"]["stable_in_window"].values()))

# ---- case 7: no role-specific wealth evidence -> distinctions withheld
probe = RA.assess(b, ON, ["software", "religious", "medicine", "wholesale_trader", "primary_teacher", "nursing_care", "law"], uncertainty_min=5, robust_check=False)
none_ = [k for k, r in probe["roles"].items() if not r["wealth"]["earning capacity"]["role_specific_chart"]]
check("c7 at least two roles without role-specific evidence", len(none_) >= 2, none_)
R7 = RA.assess(b, ON, none_, uncertainty_min=5, robust_check=False)
check("c7 no dimension claims a difference", not any(v["differs"] for v in R7["comparison"]["dimensions"].values()))
check("c7 each dimension says the chart-wide reading is not comparative",
      all("not comparative evidence" in v["why"] for v in R7["comparison"]["dimensions"].values()))
check("c7 role_specific_state says no evidence", all(r["wealth"][d]["role_specific_state"] == "no role-specific evidence"
                                                     for r in R7["roles"].values() for d in RA.W12))
check("c7 only earning ever carries role-specific chart evidence",
      all(not r["wealth"][d]["role_specific_chart"] for r in probe["roles"].values() for d in RA.W12 if d != "earning capacity"))

# ---- invariants on varied charts and occupations
OCC = ["software", "primary_teacher", "nursing_care", "shopkeeper", "law", "agriculture", "performing_arts", "wholesale_trader", "speculation"]
for i in range(5):
    c = chart(i, 23)
    R = RA.assess(c, ON, OCC[i:i + 5], uncertainty_min=5, robust_check=(i < 2))
    check(f"v{i} every input role is listed (no silent absence)", not R["absent"] and len(R["roles"]) == 5, R["absent"])
    for k, r in R["roles"].items():
        f = r["fit"]
        check(f"v{i} {k} level in FIT_LEVELS", f["level"] in RA.FIT_LEVELS)
        check(f"v{i} {k} supported only with full coverage and stable",
              f["level"] != "supported" or (f["coverage_share"] == 1.0 and f["stable"] is True))
        check(f"v{i} {k} a positive level needs a favourable essential duty",
              f["level"] not in ("supported", "conditionally supported") or f["counts"]["favourable"] >= 1, f["counts"])
        check(f"v{i} {k} 'supported' never with a split duty", f["level"] != "supported" or not f["counts"]["conflicting"])
        check(f"v{i} {k} below half read is withheld or excluded",
              f["coverage_share"] >= 0.5 or f["level"] in ("withheld", "excluded by policy"))
        check(f"v{i} {k} unknown duties carry no planets",
              all(not d.get("planets") for d in f["duties"] if d["state"] == "unknown"))
        check(f"v{i} {k} all 12 dimensions present", set(r["wealth"]) == set(RA.W12))
        for d in RA.NO_RULE:
            check(f"v{i} {k} {d} has no rule and stays unknown", r["wealth"][d]["chart_wide"]["state"] in ("unknown", "no rule"),
                  r["wealth"][d]["chart_wide"])
    txt = RR.md(R)
    check(f"v{i} no money amounts or currency in the report", not re.search(r"(₹|\bRs\.?\s?\d|\$\d|\b\d+\s?(lakh|crore)\b)", txt))
    check(f"v{i} no ranks or scores in comparison", "rank" not in json.dumps(R["comparison"]["fit_groups"]))

check("policy-excluded work is excluded, never ranked", RA.assess(b, ON, ["speculation"], uncertainty_min=5, robust_check=False)
      ["roles"]["speculation"]["fit"]["level"] == "excluded by policy")

# suitability aspects agree with the duty table (no aspect reads favourable when its characteristic is split)
for k, r in X["roles"].items():
    for a, v in r["suitability"].items():
        per = v.get("by_characteristic") or {}
        if "conflicting" in per.values():
            check(f"suitability {k} {a} conflicting when a characteristic is split", v["state"] == "conflicting", (v["state"], per))

# review fixes (independent review, 19 Dec 2026)
c101 = chart(2, 101)
f101 = RA.assess(c101, ON, ["software"], uncertainty_min=5)["roles"]["software"]["fit"]
check("r1 no favourable essential duty -> not a positive level (subjects/environments never stand in)",
      f101["level"] not in ("supported", "conditionally supported"), (f101["level"], f101["counts"]))
side = {"name": "Side traits", "duties": ["oral_expression"], "subjects": ["subj_information_data", "subj_animals"],
        "environments": ["env_outdoor", "env_public_office"]}
fs = RA.assess(b, ON, [side], uncertainty_min=5, robust_check=False)["roles"]["custom:side_traits"]["fit"]
check("r1 favourable subjects/environments cannot lift a split duty", fs["level"] not in ("supported", "conditionally supported"), (fs["level"], fs["counts"]))
nr = RA.assess(b, ON, ["software"], uncertainty_min=5, robust_check=False)["roles"]["software"]["sensitivity"]
check("r2 no robustness check -> says not checked, never 'nothing changes'",
      any("not checked" in x for x in nr) and not any("no material conclusion" in x for x in nr), nr)
check("r3 period dates carry their birth-time shift", R6["timing"]["date_shift_days"] is not None and "move by" in R6["timing"]["date_note"])
check("r3 shifting period dates are flagged in sensitivity", R6["timing"]["date_shift_days"] == 0 or
      all(any("period dates move" in x for x in r["sensitivity"]) for r in R6["roles"].values()))
a1 = {"name": "Analyst", "duties": ["data_analysis"]}
a2 = {"name": "Analyst", "duties": ["selling", "buying_sourcing"], "ways": ["stock_business"]}
N1 = RA.assess(b, ON, [a1, a2], uncertainty_min=5, robust_check=False)
N2 = RA.assess(b, ON, [a2, a1, a1], uncertainty_min=5, robust_check=False)
check("r4 two different roles with one name are both kept", len(N1["roles"]) == 2 and N1["renamed"], list(N1["roles"]))
check("r4 and the result does not depend on input order", json.dumps(N1["roles"], sort_keys=True) == json.dumps(N2["roles"], sort_keys=True))
wm = RA.assess(b, ON, [{"name": "Word match", "duties": ["diagnose illness"]}], uncertainty_min=5, robust_check=False)
dm = wm["roles"]["custom:word_match"]["role"]["duty_matches"]
check("r5 the text-to-characteristic reading is kept in the output", dm and dm[0]["input"] == "diagnose illness")
if dm and dm[0].get("id") and dm[0]["status"] == "matched_by_words":
    check("r5 and shown in the report", "diagnose illness' read as" in RR.md(wm))
lab = RA.describe_role({"name": "x", "duties": ["selling"], "ways": ["consultancy", "brokerage"]})
check("r6 the owner's arrangement labels are accepted as ways", lab["ways"] == ["fee_practice", "commission"] and not lab["invalid_inputs"], lab["ways"])
check("r6 catalogue names are case-insensitive", RA.resolve("SOFTWARE")["status"] == "listed")
check("r6 confidence present and rule stated", f101.get("confidence") in ("high", "medium", "low", "not rated") and f101.get("confidence_rule"))

tm = RA.assess(chart(3, 3), ON, ["software"], robust_check=False)
txt = json.dumps(tm["roles"]["software"]["sensitivity"]) + tm["timing"]["date_note"]
check("r7 no sentinel number leaks into the text", "9999" not in txt and "period) days" not in txt, txt)
check("r7 a change of period order is stated when it happens", not tm["timing"]["period_order_changes"] or "order of periods changes" in txt)
N3 = RA.assess(b, ON, [{**a1, "name": "ANALYST"}, a1], uncertainty_min=5, robust_check=False)
check("r8 a name differing only in case is the same role", len(N3["roles"]) == 1 and not N3["renamed"], list(N3["roles"]))
check("r8 model keys are case-insensitive", RA.describe_role({"name": "y", "duties": ["selling"], "ways": ["Fee_Practice"]})["ways"] == ["fee_practice"])
check("r8 renamed roles are told apart in report headings", "(custom:analyst#2)" in RR.md(N1))

# absent vs adverse are different things
RA_ = RA.assess(b, ON, ["software", "no_such_role_zz"], uncertainty_min=5, robust_check=False)
check("absent role kept apart from assessed roles", "no_such_role_zz" not in RA_["roles"] and RA_["absent"])
check("absent role has no level", "level" not in RA_["absent"][0])
check("adverse role is 'not supported', not absent",
      all(r["fit"]["level"] != "absent" for r in RA_["roles"].values()))

# trace: every chart-wide item carries fact, rule, mapping, inference and limitation
tr = [x for v in RA.chart_wide(b, ON, 5)["trace"].values() for x in v]
check("trace non-empty", len(tr) > 0)
check("trace fields complete", all(all(x.get(f) for f in ("chart_fact", "rule", "mapping", "inference", "limitation", "layer")) for x in tr),
      [x for x in tr if not all(x.get(f) for f in ("chart_fact", "rule", "mapping", "inference", "limitation", "layer"))][:1])
check("each wealth item mapped once", len({(x["chart_fact"], x["rule"]) for x in tr}) == len(tr))

print(f"\n{count[0] - len(fails)}/{count[0]} passed")
sys.exit(1 if fails else 0)
