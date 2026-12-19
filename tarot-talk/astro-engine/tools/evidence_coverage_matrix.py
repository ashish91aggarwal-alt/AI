"""Part 6 deliverable: the evidence coverage matrix, before (part 5, the committed work_evidence.json at HEAD or a
file given) and after (rules/work_evidence.json now). Writes CSV + markdown.

    python3 tools/evidence_coverage_matrix.py <part5_evidence.json> <out_dir>

Per characteristic / subject: previous best class, class-1 verses listed and applicable before and now, the verses new
in part 6 with exact references, which of them are read through a coded condition or birth facts, whether the item
can be read per chart for scoring (class 2/3 significator; unchanged by design: verses are never scored), and whether
it is still unsupported. Per occupation: each defining (core) characteristic's evidence, those with no assessable
evidence, and the scope label. No chart is used."""
import csv, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "engine")]
import work_ontology as WO
import work_profile as WP
SCORABLE = WP.scorable_items()        # release fix: the runtime's own eligibility (no mundane-only significators)
MODERN = "modern_significators" in WP.DEFAULT.layers

old = json.load(open(sys.argv[1]))
new = json.load(open(os.path.join(HERE, "..", "rules", "work_evidence.json")))
out = sys.argv[2]
os.makedirs(out, exist_ok=True)
O = WO.ontology()
CL = {"1": "direct verse (condition)", "2": "signification list", "3": "modern convention", "4": "no evidence"}


def key(e):
    return (e["src"], e.get("condition"), e.get("matched"))


rows = []
for t in sorted(set(old["evidence"]) | set(new["evidence"])):
    o, n = old["evidence"].get(t, {}), new["evidence"][t]
    ok = {key(e) for e in o.get("class1", [])}
    fresh = [e for e in n["class1"] if key(e) not in ok]
    fresh_app = [e for e in fresh if e.get("atoms")]
    coded = [e for e in n["class1"] if e.get("atoms") and e["atoms"][0] in ("coded", "facts")]
    sig_old = bool([x for x in o.get("class2", []) if not x.get("mundane")] or (MODERN and o.get("class3")))
    sig_new = t in SCORABLE
    pos = [e for e in n["class1"] if e.get("atoms") and e["polarity"] == "+"]
    rows.append({
        "item": t, "label": (O["characteristics"].get(t) or O["subjects"].get(t) or {}).get("en", t),
        "prev_class": o.get("best_class"), "new_class": n["best_class"],
        "prev_verses": len(o.get("class1", [])), "prev_applicable": sum(1 for e in o.get("class1", []) if e.get("atoms")),
        "new_verses": len(n["class1"]), "new_applicable": sum(1 for e in n["class1"] if e.get("atoms")),
        "newly_found": len(fresh), "newly_applicable": len(fresh_app),
        "coded_or_facts_conditions": len(coded),
        "new_refs": "; ".join(sorted({e["ref"] for e in fresh_app}))[:900],
        "per_chart_scoring": "yes" if sig_new else "no",
        "per_chart_scoring_prev": "yes" if sig_old else "no",
        "verse_layer_only": "yes" if (not sig_new and pos) else "no",
        "unsupported": "yes" if n["best_class"] == 4 else "no",
        "mundane_only": "yes" if n.get("mundane_only") else "no",
    })
F = list(rows[0])
with open(os.path.join(out, "evidence_coverage_characteristics.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, F); w.writeheader(); w.writerows(rows)
R = {r["item"]: r

     for r in rows}
occ = []
for k, o in sorted(O["occupations"].items()):
    core = WO.core(o) if hasattr(WO, "core") else o["core"]
    noev = [c for c in core if R[c]["unsupported"] == "yes"]
    noscore = [c for c in core if R[c]["per_chart_scoring"] == "no"]
    vonly = [c for c in core if R[c]["verse_layer_only"] == "yes"]
    named = new.get("occupation_verses", {}).get(k, [])
    occ.append({"occupation": k, "label": o["en"], "isco08": o["isco08"], "core": " ".join(core), "n_core": len(core),
                "core_scored_per_chart": len(core) - len(noscore),
                "scope_if_read": WP.occupation_scope(o),
                "core_no_evidence_at_all": " ".join(noev), "core_verse_layer_only": " ".join(vonly),
                "core_not_scored": " ".join(noscore),
                "verses_naming_it": len(named), "verses_naming_it_applicable": sum(1 for e in named if e.get("atoms"))})
with open(os.path.join(out, "evidence_coverage_occupations.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, list(occ[0])); w.writeheader(); w.writerows(occ)

# review 4 (statistics): split the class-1 change by where the text came from, and count verses refused by the gate
import glob, subprocess
NEW_READ = {"phaladeepika_c", "bphs_karakamsa", "jaimini_sutras_1"}
FILE = {}
for f in glob.glob(os.path.join(HERE, "..", "rules", "corpus", "*.json")):
    d = json.load(open(f))
    for r in (d["rules"] if isinstance(d, dict) else d):
        FILE[r["id"]] = os.path.basename(f)[:-5]
on_main = set(subprocess.run(["git", "ls-files", "rules/corpus"], cwd=os.path.join(HERE, ".."), capture_output=True,
                             text=True).stdout.split())
on_main = {os.path.basename(x)[:-5] for x in on_main}
def origin(src):
    f = FILE.get(src, "")
    return "read this round" if f in NEW_READ else "on main before" if f in on_main else "already read, merged from the corpus branch"
allnew = [e for v in new["evidence"].values() for e in v["class1"]]
by_origin = {}
for e in allnew:
    o_ = by_origin.setdefault(origin(e["src"]), {"listed": 0, "testable": 0, "refused_by_gate": 0})
    o_["listed"] += 1
    o_["testable"] += bool(e.get("atoms"))
    o_["refused_by_gate"] += (e.get("not_applied_because") or "").startswith("condition read only in part")
S = lambda f: sum(1 for r in rows if f(r))
summ = {
    "items": len(rows),
    "best_class_prev": old["summary"], "best_class_now": new["summary"],
    "class1_listed_prev": sum(r["prev_verses"] for r in rows), "class1_listed_now": sum(r["new_verses"] for r in rows),
    "class1_applicable_prev": sum(r["prev_applicable"] for r in rows), "class1_applicable_now": sum(r["new_applicable"] for r in rows),
    "items_with_applicable_verse_prev": S(lambda r: r["prev_applicable"] > 0), "items_with_applicable_verse_now": S(lambda r: r["new_applicable"] > 0),
    "items_moved_out_of_class4": S(lambda r: r["prev_class"] == 4 and r["new_class"] != 4),
    "items_scored_per_chart_prev": S(lambda r: r["per_chart_scoring_prev"] == "yes"), "items_scored_per_chart_now": S(lambda r: r["per_chart_scoring"] == "yes"),
    "items_still_unsupported": S(lambda r: r["unsupported"] == "yes"),
    "occupations": len(occ), "occupations_full_core_scoring": sum(1 for o in occ if o["scope_if_read"] == "full"),
    "occupations_partial_core": sum(1 for o in occ if o["scope_if_read"] == "partial"),
    "occupations_thin_core": sum(1 for o in occ if o["scope_if_read"] == "thin"),
    "occupations_no_core_scored": sum(1 for o in occ if o["scope_if_read"] == "none"),
    "occupations_named_by_a_verse": sum(1 for o in occ if o["verses_naming_it"]),
    "occupation_verses_listed": sum(o["verses_naming_it"] for o in occ),
    "occupation_verses_applicable": sum(o["verses_naming_it_applicable"] for o in occ),
    "class1_by_origin": by_origin,
    "testable_share_prev": round(sum(r["prev_applicable"] for r in rows) / max(1, sum(r["prev_verses"] for r in rows)), 3),
    "testable_share_now": round(sum(r["new_applicable"] for r in rows) / max(1, sum(r["new_verses"] for r in rows)), 3),
    "refused_by_faithfulness_gate": sum(v["refused_by_gate"] for v in by_origin.values()),
    "items_whose_listed_count_fell": [r["item"] for r in rows if r["new_verses"] < r["prev_verses"]],
}
json.dump(summ, open(os.path.join(out, "evidence_coverage_summary.json"), "w"), indent=1)

md = ["# Evidence coverage matrix (part 6, 19 Dec 2026)", "",
      "Classes: 1 direct verse with a condition (shown, never scored); 2 classical signification list (scored per chart as "
      "a significator); 3 modern convention (switchable, scored); 4 no evidence. 'Best class' is the strongest class an "
      "item has. Verses are never scored, so per-chart scoring coverage changes only through classes 2/3.", "",
      "## Summary", "", "| measure | part 5 | part 6 |", "|---|---|---|"]
for a, bk, cname in (("best class 1/2/3/4", None, None),):
    pass
md.append(f"| best class 1 / 2 / 3 / 4 | {'/'.join(str(old['summary'][c]) for c in '1234')} | {'/'.join(str(new['summary'][c]) for c in '1234')} |")
for lab, p, n in (("class-1 verses listed", "class1_listed_prev", "class1_listed_now"),
                  ("class-1 verses whose condition we can test", "class1_applicable_prev", "class1_applicable_now"),
                  ("items with at least one testable verse", "items_with_applicable_verse_prev", "items_with_applicable_verse_now"),
                  ("items scored per chart (runtime: class 2 natal lists, class 3 with the modern layer)", "items_scored_per_chart_prev", "items_scored_per_chart_now")):
    md.append(f"| {lab} | {summ[p]} | {summ[n]} |")
md += ["", f"- Items moved out of 'no evidence': {summ['items_moved_out_of_class4']}; still unsupported: {summ['items_still_unsupported']} of {summ['items']}.",
       f"- Occupations ({summ['occupations']}): every core item scored per chart {summ['occupations_full_core_scoring']}; "
       f"half or more of the core {summ['occupations_partial_core']}; under half {summ['occupations_thin_core']}; none of the core {summ['occupations_no_core_scored']}.",
       f"- Verses naming an occupation outright: {summ['occupation_verses_listed']} ({summ['occupation_verses_applicable']} testable), "
       f"for {summ['occupations_named_by_a_verse']} occupations.",
       f"- Testable share of listed verses: {summ['testable_share_prev']} before, {summ['testable_share_now']} now; "
       f"{summ['refused_by_faithfulness_gate']} verses refused because the coded condition reads only part of the verse.",
       "- Where the class-1 verses come from (listed / testable / refused by the gate): " + "; ".join(
           f"{k}: {v['listed']} / {v['testable']} / {v['refused_by_gate']}" for k, v in by_origin.items()) + ". Most of the rise is "
       "repository coverage (texts already read and coded on the corpus branch, merged now), not new reading.",
       "- Items whose listed count fell (stricter word filters: verb 'judge', relatives, caste, editorial notes): "
       + ", ".join(summ["items_whose_listed_count_fell"]) + ".",
       "- A condition that exists is not validated or predictive. Per-chart scoring is unchanged (classes 2/3 only).", "",
       "## Characteristics and subjects", "",
       "| item | class before -> now | verses before (testable) | now (testable) | new testable | coded/facts | scored per chart | unsupported | new references (sample) |",
       "|---|---|---|---|---|---|---|---|---|"]
for r in rows:
    md.append(f"| {r['item']} | {r['prev_class']} -> {r['new_class']} | {r['prev_verses']} ({r['prev_applicable']}) | {r['new_verses']} ({r['new_applicable']}) | "
              f"{r['newly_applicable']} | {r['coded_or_facts_conditions']} | {r['per_chart_scoring']} | {r['unsupported']} | {r['new_refs'][:160]} |")
md += ["", "## Occupations with insufficient core coverage", "",
       "| occupation | ISCO-08 | scope | core scored | no evidence at all | verse layer only | verses naming it (testable) |", "|---|---|---|---|---|---|---|"]
for o in occ:
    if o["scope_if_read"] != "full":
        md.append(f"| {o['occupation']} | {o['isco08']} | {o['scope_if_read']} | {o['core_scored_per_chart']} of {o['n_core']} | {o['core_no_evidence_at_all'] or '-'} | "
                  f"{o['core_verse_layer_only'] or '-'} | {o['verses_naming_it']} ({o['verses_naming_it_applicable']}) |")
open(os.path.join(out, "EVIDENCE_COVERAGE_MATRIX.md"), "w").write("\n".join(md) + "\n")
print(json.dumps(summ, indent=1))
