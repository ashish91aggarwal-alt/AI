"""Money reading per line of work, and the side-by-side profession comparison (audit part 2, 2026-12-19).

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

# capital: none / low / high; credit: sells on credit to others; income: salary / fees / margin / irregular
# modes: structures the line can take (E employment, O own practice, P partnership, C own capital business)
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
    cap, credit, income, modes = EXPOSURE[key]
    import career_fit as CF
    stock = next(w[4] for w in CF.WORK if w[0] == key)
    return {"capital": cap, "stock": stock, "gives_credit": credit, "income": income,
            "structures": [MODE[m] for m in modes], "layer": "practical",
            "note": "how this line of work handles money; the same for every chart"}


def relevant_dims(key: str) -> list:
    """Which wealth readings this line's money handling leans on (our mapping; layer interpretation)."""
    e = exposure(key)
    dims = ["earning", "surplus", "retention"]
    if e["capital"] == "high" or e["stock"]:
        dims += ["protection", "debt_creation"]
    if e["gives_credit"] or e["capital"] == "high":
        dims += ["debt_recovery"]
    if key in PROPERTY_LINES:
        dims += ["asset_creation", "asset_preservation"]
    if e["income"] == "irregular":
        dims += ["protection"] if "protection" not in dims else []
    return dims


def line_money(key: str, w: dict, combos: dict) -> dict:
    """w = wealth(b, on); combos = profession_combos.stable_combinations(b, on)."""
    rel = w.get("relative") or {}
    named = [g for g in combos["gain_sources"] if key in g["lines"]]
    return {"exposure": exposure(key),
            "relevant": {d: {"band": w["ratings"][d], "relative": (rel.get(d) or ["unknown"])[0],
                             "time_stable": w["time_check"]["stable"].get(d)} for d in relevant_dims(key)},
            "relevant_layer": "interpretation (which readings a line leans on is our mapping from its money handling)",
            # gain verses name DOMAINS (royal service, ornaments...); reaching a line is our DOMAIN_LINES mapping. Some lines
            # can never be reached by any gain verse we hold, others often are: that asymmetry is the mapping's, not the
            # chart's, so it is labelled and never used to rank lines (review 2026-12-19).
            "gain_source": ({"named": True, "layer": "interpretation (verse names a domain; domain -> line is our mapping)",
                             "by": [{"id": g["id"], "src": g["src"], "text": g["text"], "domains": g["domains"], "strength": g["strength"]} for g in named]}
                            if named else {"named": False, "by": [], "layer": "interpretation",
                                           "say": ("texts silent: no gain verse we hold covers this kind of work at all" if key not in GAIN_LINES
                                                   else "texts silent: the gain verses that cover this kind of work do not apply to this chart")}),
            "unknown": ["income amount", "margins", "market conditions", "capital available", "existing debts beyond the intake"]}


def profession_compare(b, on: str, debt: bool = False, cf: dict | None = None, w: dict | None = None) -> dict:
    """Every line of work with industry, function, structure, ownership, exposure and chart readings kept apart."""
    import career_fit as CF
    from wealth import wealth
    cf = cf or CF.career_fit(b, on, debt=debt)
    w = w or wealth(b, on)
    st = cf["structure"]
    combos = cf["combinations"]
    rows = []
    for x in cf["work"]:
        m = line_money(x["key"], w, combos)
        allowed = m["exposure"]["structures"]
        fit_modes = [s for s in st["order"] if s in allowed]
        conflicts = list(x.get("conflicts", []))
        if x["verdict"] == "good" and st["lead"] and st["lead"] not in allowed:
            conflicts.append(f"the chart leans to {st['lead'].replace('_', ' ')}, which this line does not offer; it can still be done as "
                             + " or ".join(a.replace("_", " ") for a in allowed))
        if x["verdict"] == "good" and m["exposure"]["capital"] == "high" and st["ratings"].get("capital_business") == "Against":
            conflicts.append("rated good as work, but the own-capital reading is against: " + (
                "do it without own capital, or not now" if set(allowed) - {"capital_business"} else "this line needs own capital, so not now"))
        if x["verdict"] == "good" and not fit_modes:
            conflicts.append("rated good as work, but the chart shows no clear preference among the ways this line can be done")
        rows.append({"key": x["key"], "name": x["en"], "industry": x.get("industry"), "function": x.get("function"),
                     "work_verdict": x["verdict"], "work_rel": x.get("rel"), "time_stable": x.get("time_stable"),
                     "structures_allowed": allowed, "structures_the_chart_supports": fit_modes,
                     "ownership": "owner" if set(allowed) <= {"own_practice", "capital_business", "partnership"} else
                                  "employee" if allowed == ["employment"] else "either",
                     "money": m, "combos": x.get("combos", []), "conflicts": conflicts, "same_planets_as": x.get("same_planets_as")})
    return {"lines": rows, "structure": {"lead": st["lead"], "order": st["order"], "ratings": st["ratings"]},
            "wealth": {"ratings": w["ratings"], "relative": w["relative"], "earning_vs_wealth": w["earning_vs_wealth"]},
            "rule": "no money score per line: the texts give none; compare exposure and the readings it leans on",
            "status": "guidance, not a forecast; predictive accuracy not established"}
