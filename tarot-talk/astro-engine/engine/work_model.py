"""Occupation, industry, function, way of working, ownership, capital and income: kept apart (audit part 3, 2026-12-19).

Before part 3, each line of work carried ONE fixed money exposure (profession_money.EXPOSURE). That tied an occupation
to a business model: "food" was always a capital business with stock, "medicine" always fees, "agriculture" always
irregular income. In life a cook can be salaried, a doctor salaried, a farmer a labourer. So:

  * the OCCUPATION (what the work is: industry + function) is what the chart's planets are read for (career_fit);
  * the WAY OF WORKING (business model) decides money exposure: capital, stock, credit given, how income arrives,
    structure and ownership. It is a practical fact, the same for every chart, never astrology;
  * the chart speaks to the way of working only through work_structure (Brihat Jataka 23.17 and the other structure
    rules) and through the wealth readings, which are the SAME for every occupation.

A few catalogue lines name their way of working in their title ("with stock", "commission", "job"). For those the
model is fixed by the definition (`fixed`), and that is flagged so nobody reads it as a chart finding.

The money goals (earning, surplus, protection, debt, retention, asset creation/preservation, and the two the texts
do not cover) are read once per chart. Every occupation is shown against every goal: a salaried nurse can build
or lose a house as much as a builder can. A model only changes which goals it puts under more strain (EMPHASIS,
our practical mapping), never the chart's reading of them.
"""
from __future__ import annotations

# ---- business models: practical facts, the same for every chart (layer "practical")
MODELS = {
    "salaried":       {"structure": "employment",       "ownership": "employee", "capital": "none", "stock": False, "gives_credit": False, "income": "salary"},
    "fee_practice":   {"structure": "own_practice",     "ownership": "owner",    "capital": "low",  "stock": False, "gives_credit": False, "income": "fees"},
    "commission":     {"structure": "own_practice",     "ownership": "owner",    "capital": "low",  "stock": False, "gives_credit": False, "income": "commission"},
    "partnership":    {"structure": "partnership",      "ownership": "co-owner", "capital": "shared", "stock": False, "gives_credit": False, "income": "profit share"},
    "stock_business": {"structure": "capital_business", "ownership": "owner",    "capital": "high", "stock": True,  "gives_credit": True,  "income": "margin"},
    "capital_project":{"structure": "capital_business", "ownership": "owner",    "capital": "high", "stock": False, "gives_credit": True,  "income": "margin"},
    "performance":    {"structure": "own_practice",     "ownership": "self",     "capital": "low",  "stock": False, "gives_credit": False, "income": "irregular"},
    "own_trading":    {"structure": "capital_business", "ownership": "owner",    "capital": "high", "stock": False, "gives_credit": False, "income": "irregular"},
}
# which money goals a model strains MORE (shown as emphasis; every goal is always shown). Our practical mapping.
EMPHASIS = {
    "salaried": [],
    "fee_practice": ["protection"],
    "commission": ["protection"],
    "partnership": ["debt_creation", "debt_recovery"],
    "stock_business": ["protection", "debt_creation", "debt_recovery", "retention"],
    "capital_project": ["protection", "debt_creation", "debt_recovery", "retention"],
    "performance": ["protection", "surplus"],
    "own_trading": ["protection", "debt_creation", "retention", "surplus"],
}

# ---- each occupation: the ways it can be worked, whether it deals in goods (stock when owned) and whether owning it
# needs heavy capital. Since the redesign (2026-12-19, part 4) these live in rules/work_ontology.json; no occupation
# title fixes a way of working any more (apparel_stock/apparel_commission are one occupation, "apparel", with both ways).
S, F, C, P, K, J, R, T = "salaried", "fee_practice", "commission", "partnership", "stock_business", "capital_project", "performance", "own_trading"
OWNED = ("stock_business", "partnership", "capital_project")


def _ont():
    from work_ontology import ontology
    return ontology()


def _k(key):
    from work_ontology import canonical
    return canonical(key)


def __getattr__(name):   # STOCK_LINES / CAPITAL_LINES / LINES kept for older readers, built from the ontology
    if name not in ("STOCK_LINES", "CAPITAL_LINES", "LINES"):
        raise AttributeError(name)
    O = _ont()["occupations"]
    if name == "STOCK_LINES":
        return {k for k, o in O.items() if o["goods"]}
    if name == "CAPITAL_LINES":
        return {k for k, o in O.items() if o["capital_heavy"]}
    if name == "LINES":
        return {k: (o["ways"], False) for k, o in O.items()}
    raise AttributeError(name)


def models(key: str) -> list:
    return list(_ont()["occupations"][_k(key)]["ways"])


def way(key: str, m: str) -> dict:
    """Exposure of one line done one way: the way's own exposure, plus what the work needs whoever owns it."""
    x = dict(MODELS[m])
    o = _ont()["occupations"][_k(key)]
    if m in OWNED:
        if o["goods"]:
            x["stock"] = True
        if o["capital_heavy"]:
            x["capital"] = "high" if m != "partnership" else "high (shared)"
    return x


def holds_stock(key: str, m: str) -> bool:
    return way(key, m)["stock"]


def needs_capital(key: str, m: str) -> bool:
    return way(key, m)["capital"].startswith("high")


def fixed_by_title(key: str) -> bool:
    """Always False since the redesign: no occupation's name fixes its way of working (kept for older callers)."""
    return False


def only_capital(key: str) -> bool:
    """True when every way of doing this line needs own capital (so a capital block applies to the line itself)."""
    return all(needs_capital(key, m) for m in models(key))


def only_stock(key: str) -> bool:
    return all(holds_stock(key, m) for m in models(key))


def decompose(key: str, meta: dict) -> dict:
    """Occupation, industry, function, and each way of working with its own exposure; nothing here reads the chart."""
    return {"occupation": key, "industry": meta.get("industry"), "function": meta.get("function"),
            "ways": [{"model": m, **way(key, m), "strains_more": EMPHASIS[m]} for m in models(key)],
            "model_fixed_by_title": fixed_by_title(key), "layer": "practical"}
