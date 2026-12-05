"""
Completeness and accuracy scorecard for the life-area model, the remedy catalog and the client plan.
Each line is a measured number, not an opinion. Prediction accuracy is NOT here: blind tests
(claude/jyotish-blind-test-2026-12.md) found no predictive power, and no amount of work on the
model changes that; the scorecard measures what can be checked.

Run: python3 tools/scorecard.py   (the 400-chart JS-vs-Python gate is run separately: node kundli-report/test_model.js)
"""
import json
import os
import random
import sys
from datetime import datetime

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "engine"))
sys.path.insert(0, os.path.join(HERE, "..", "rules"))
sys.path.insert(0, os.path.join(HERE, "..", "tests"))

import remedy_catalog as C          # noqa: E402
import factors as F                 # noqa: E402
import life_plan as LP              # noqa: E402
import problem_reading as PR        # noqa: E402
from test_domain_model import charts, DOMAINS   # noqa: E402


def pct(a, b):
    return round(100.0 * a / b, 1) if b else 0.0


def main(n=40):
    out = {}
    cov = C.coverage()
    out["remedy_catalog_planet_x_dimension"] = cov["pct"]
    out["safe_entry_in_every_planet_dimension_cell"] = cov["safe_both_cells_pct"]
    out["areas_with_research_or_professional_first_step"] = pct(cov["areas_with_research_action"], cov["areas_total"])
    out["entries_graded_with_evidence"] = 100.0 if cov["every_entry_graded"] else 0.0
    research = [v for v in C.EVIDENCE.values() if v["tier"] in "AB"]
    out["research_entries_with_source_link"] = pct(sum(1 for v in research if v["url"]), len(research))

    keys = [k for k in DOMAINS if not k.startswith("_")]
    rng = random.Random(5)
    full = dims = 0
    for b in charts(n, seed=33):
        areas = rng.sample(keys, 3)
        r = PR.reading(b, areas, datetime(2026, 12, 5, 12), rng.choice(["male", "female", None]))
        # every scored question has a reason; the reading has fault cards with remedies; planet remedies live
        # once on the cards (Dec 2026), so per-question lists only need their real-world steps or the plan
        ok = all((a["causes"] or a["tone"] not in ("good", "mixed", "care")) for a in r["areas"]) and \
            bool(r["faults"]) and all(f["remedies"] for f in r["faults"])
        ok = ok and (r["start_with"]["once"] or r["start_with"]["daily"]) and all(m for m in r["must"]) if r["must"] else ok
        full += bool(ok)
        dims += len(r["life_plan"])
    out["readings_with_all_parts"] = pct(full, n)
    out["life_dimensions_covered_per_client"] = pct(dims, n * len(C.DIM_KEYS))
    import life_plan as _LP
    safety_ok = sum(1 for a in keys for line in [_LP._must(a)] if (a != "mental_health" or any("14416" in x for x in line))
                    and (_LP._group(a) != "relations" or any("abusive" in x for x in line)))
    out["safety_lines_where_required"] = pct(safety_ok, len(keys))

    counts = {}
    for f in F.FACTORS:
        counts[f["status"]] = counts.get(f["status"], 0) + 1
    computable = sum(v for k, v in counts.items() if k not in ("outside_astrology", "not_computable"))
    out["classical_factor_registry_built"] = pct(counts.get("built", 0), computable)
    out["classical_factor_registry_built_plus_half_partial"] = pct(counts.get("built", 0) + 0.5 * counts.get("partial", 0), computable)
    out["classical_factors_open"] = {k: v for k, v in counts.items() if k in ("partial", "later", "needs_book")}
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
