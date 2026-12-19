"""Money reading per line of work, and the side-by-side profession comparison (audit part 2; rebuilt in part 3).

PART 3 FINDING (measured on 150 random charts): no line of work gets a chart wealth reading of its own. Every line
shows the same bands for the same goals; before part 3, lines only showed different SUBSETS of that one reading (5
distinct subsets, chosen by a fixed business model per line). The only line-specific chart item is a gain verse
naming a domain (Jataka Parijata 15.68/15.71, Saravali 34), and reaching a line from it is our mapping. So the engine
cannot say that one occupation will make a given person richer than another: that question has no basis in the texts
we hold, and the comparison says so. Part 3 therefore shows EVERY money goal for EVERY line, and moves exposure from
the occupation to the way of working (engine/work_model.py).

What differs between lines of work is NOT the chart: it is how each line handles money. A salaried job and a stock
business expose the same chart to different risks. So, per line:

  exposure      how the line handles money (capital, stock, credit given, how income arrives, ways it can be run).
                Business-model facts, the same for every chart, layer "practical". Never astrology.
  relevant      which of the chart's wealth readings matter for that exposure (our mapping, layer "interpretation"),
                each shown with its band and its place among random charts, exactly as wealth.py gives it.
  gain_source   whether a verse names this chart's gains through this line's domain (Jataka Parijata 15.68, 15.71;
                Saravali 34.58-64, via profession_combos.gain_sources). If no verse does: "texts silent", never "no".
  unknown       amounts, margins, market conditions: always unknown.

There is no money score per line. The texts give no occupation-specific wealth weights, so none are invented; a
reader compares lines by their exposure and by which chart readings that exposure leans on.

profession_compare() lays every line out with its parts kept apart: industry, job function, employment structure
(work_structure), ownership (which structures the line allows), financial exposure, and the chart readings.
"""
from __future__ import annotations

from profession_combos import GAIN_LINES
import work_model as WM

# capital: none / low / high; credit: sells on credit to others; income: salary / fees / margin / irregular
# modes: structures the line can take (E employment, O own practice, P partnership, C own capital business)
# LEGACY (part 2): one fixed exposure per line. Part 3 reads exposure per way of working (work_model.py); kept for
# old callers only, nothing in the engine reads it now.
EXPOSURE = {
    "apparel_stock": ("high", True, "margin", "OPC"), "apparel_commission": ("low", False, "fees", "EOP"),
    "luxury_goods": ("high", True, "margin", "OPC"), "events": ("low", False, "fees", "EOP"),
    "food": ("high", False, "margin", "EOPC"), "software": ("low", False, "salary", "EOP"),
    "ai_services": ("low", False, "fees", "EOP"), "digital_marketing": ("low", False, "fees", "EOP"),
    "accounts": ("none", False, "fees", "EOP"), "data_research": ("none", False, "salary", "EO"),
    "astro_tech": ("low", False, "fees", "O"), "teaching": ("none", False, "salary", "EO"),
    "operations": ("none", False, "salary", "E"), "property_broker": ("low", False, "fees", "EOP"),
    "construction_stock": ("high", True, "margin", "PC"), "manufacturing": ("high", True, "margin", "PC"),
    "logistics": ("high", True, "fees", "EPC"), "travel": ("low", False, "fees", "EOP"),
    "import_export": ("high", True, "margin", "PC"), "engineering": ("low", False, "salary", "EOP"),
    "government": ("none", False, "salary", "E"), "sales_job": ("none", False, "salary", "E"),
    "agriculture": ("high", False, "irregular", "OPC"), "lending": ("high", True, "margin", "C"),
    "speculation": ("high", False, "irregular", "O"), "medicine": ("low", False, "fees", "EOP"),
    "nursing_care": ("none", False, "salary", "EO"), "law": ("low", False, "fees", "EOP"),
    "defence_police": ("none", False, "salary", "E"), "sports": ("none", False, "irregular", "EO"),
    "performing_arts": ("none", False, "irregular", "EO"), "visual_arts": ("low", False, "fees", "EO"),
    "writing_media": ("none", False, "fees", "EO"), "science": ("none", False, "salary", "E"),
    "religious": ("none", False, "fees", "EO"), "banking_finance": ("none", False, "salary", "EO"),
    "management": ("none", False, "salary", "E"), "politics": ("low", False, "irregular", "O"),
    "mining_energy": ("high", False, "margin", "EC"), "chemicals_pharma": ("high", True, "margin", "EC"),
    "aviation_shipping": ("none", False, "salary", "E"),
}
MODE = {"E": "employment", "O": "own_practice", "P": "partnership", "C": "capital_business"}
PROPERTY_LINES = {"property_broker", "construction_stock", "agriculture"}


def exposure(key: str) -> dict:
    """Legacy (part 2) single exposure for a line: its first way of working. New callers use ways(key)."""
    m = WM.models(key)[0]
    import career_fit as CF
    stock = next(w[4] for w in CF.WORK if w[0] == key)
    x = WM.MODELS[m]
    return {"capital": x["capital"], "stock": x["stock"] or (stock and WM.only_stock(key)), "gives_credit": x["gives_credit"],
            "income": x["income"], "structures": sorted({WM.MODELS[k]["structure"] for k in WM.models(key)}), "layer": "practical",
            "note": "legacy: the first way of working of this line; see 'ways' for all of them"}


def relevant_dims(key: str) -> list:
    """Part 3: every goal the chart can read, for every line (no subset per occupation)."""
    from wealth import DIMS
    return list(DIMS)


def line_money(key: str, w: dict, combos: dict, structure: dict | None = None) -> dict:
    """w = wealth(b, on); combos = profession_combos.stable_combinations(b, on); structure = career_fit work_structure."""
    from wealth import DIMS, UNKNOWN_DIMS
    rel = w.get("relative") or {}
    named = [g for g in combos["gain_sources"] if key in g["lines"]]
    goals = {d: {"band": w["ratings"][d], "relative": (rel.get(d) or ["unknown"])[0],
                 "time_stable": w["time_check"]["stable"].get(d)} for d in DIMS}
    goals.update({d: {"band": "Unknown", "why": UNKNOWN_DIMS[d]} for d in UNKNOWN_DIMS})
    ways = []
    for m in WM.models(key):
        x = WM.MODELS[m]
        r = (structure or {}).get("ratings", {}).get(x["structure"])
        ways.append({"model": m, **x, "chart_on_this_structure": r, "strains_more": WM.EMPHASIS[m],
                     "strained_goals_now": {d: goals[d]["band"] for d in WM.EMPHASIS[m]}})
    return {"goals": goals,
            "goals_note": "the same chart reading for every line of work: the texts give no occupation-specific wealth rules",
            "ways": ways, "model_fixed_by_title": WM.fixed_by_title(key),
            "exposure": exposure(key),
            "relevant": {d: goals[d] for d in DIMS},
            "relevant_layer": "part 3: all goals shown for every line",
            # gain verses name DOMAINS (royal service, ornaments...); reaching a line is our DOMAIN_LINES mapping. Some lines
            # can never be reached by any gain verse we hold, others often are: that asymmetry is the mapping's, not the
            # chart's, so it is labelled and never used to rank lines (review 2026-12-19).
            "gain_source": ({"named": True, "layer": "interpretation (verse names a domain; domain -> line is our mapping)",
                             "by": [{"id": g["id"], "src": g["src"], "text": g["text"], "domains": g["domains"], "strength": g["strength"]} for g in named]}
                            if named else {"named": False, "by": [], "layer": "interpretation",
                                           "say": ("texts silent: no gain verse we hold covers this kind of work at all" if key not in GAIN_LINES
                                                   else "texts silent: the gain verses that cover this kind of work do not apply to this chart")}),
            "cannot_answer": ["which occupation makes this person richer than another (no source rule)",
                              "maximum earning potential or amounts", "income amount", "margins", "market conditions",
                              "capital available", "existing debts beyond the intake"],
            "unknown": ["income amount", "margins", "market conditions", "capital available", "existing debts beyond the intake"]}


def profession_compare(b, on: str, debt: bool = False, cf: dict | None = None, w: dict | None = None) -> dict:
    """Every line of work with occupation, industry, function, ways of working (structure, ownership, capital, income)
    and the chart readings kept apart."""
    import career_fit as CF
    from wealth import wealth
    cf = cf or CF.career_fit(b, on, debt=debt)
    w = w or wealth(b, on)
    st = cf["structure"]
    combos = cf["combinations"]
    rows = []
    for x in cf["work"]:
        m = line_money(x["key"], w, combos, st)
        allowed = sorted({way["structure"] for way in m["ways"]})
        fit_modes = [s for s in st["order"] if s in allowed]
        conflicts = list(x.get("conflicts", []))
        if x["verdict"] == "good" and st["lead"] and st["lead"] not in allowed:
            conflicts.append(f"the chart leans to {st['lead'].replace('_', ' ')}, which this line does not offer; it can still be done as "
                             + " or ".join(a.replace("_", " ") for a in allowed))
        cap_ways = [way["model"] for way in m["ways"] if way["model"] in WM.CAPITAL_MODELS]
        if x["verdict"] == "good" and cap_ways and st["ratings"].get("capital_business") == "Against":
            conflicts.append("rated good as work, but the own-capital reading is against: " + (
                "do it in a way that needs no own capital, or not now" if len(cap_ways) < len(m["ways"]) else "this line needs own capital, so not now"))
        notes = ["the chart shows no clear preference among the ways this line can be done"] if not fit_modes else []
        notes += [c["text"] + " (applies to: " + ", ".join(c["models"]) + ")" for c in x.get("model_cautions", [])]
        rows.append({"key": x["key"], "name": x["en"], "occupation": x["key"], "industry": x.get("industry"), "function": x.get("function"),
                     "work_verdict": x["verdict"], "work_rel": x.get("rel"), "time_stable": x.get("time_stable"),
                     "ways": m["ways"], "model_fixed_by_title": m["model_fixed_by_title"],
                     "structures_allowed": allowed, "structures_the_chart_supports": fit_modes,
                     "ownership": sorted({way["ownership"] for way in m["ways"]}),
                     "capital": sorted({way["capital"] for way in m["ways"]}), "income": sorted({way["income"] for way in m["ways"]}),
                     "money": m, "combos": x.get("combos", []), "conflicts": conflicts, "notes": notes, "base_rate": x.get("base_rate"),
                     "same_planets_as": x.get("same_planets_as")})
    return {"lines": rows, "structure": {"lead": st["lead"], "order": st["order"], "ratings": st["ratings"]},
            "wealth": {"ratings": w["ratings"], "relative": w["relative"], "earning_vs_wealth": w["earning_vs_wealth"]},
            "rule": "no money score per line: the texts give none. Every money goal is the same chart reading for every line; "
                    "lines differ only in the ways they can be worked (practical) and in domain-level gain verses (mapping)",
            "cannot_answer": "which occupation will make this person wealthier: no source rule supports an answer",
            "status": "guidance, not a forecast; predictive accuracy not established"}
