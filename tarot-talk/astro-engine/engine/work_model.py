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

# ---- each catalogue line: the ways it can be worked (practical), and whether its title FIXES one
S, F, C, P, K, J, R, T = "salaried", "fee_practice", "commission", "partnership", "stock_business", "capital_project", "performance", "own_trading"
LINES = {
    # title fixes the model
    "apparel_stock": ([K], True), "apparel_commission": ([C], True), "construction_stock": ([K], True),
    "import_export": ([K], True), "property_broker": ([C], True), "travel": ([C], True),
    "sales_job": ([S], True), "government": ([S], True), "manufacturing": ([K, P], True),   # title is "Small manufacturing unit" (an owned unit); a factory job is engineering/operations
    "lending": ([J], True), "speculation": ([T], True),
    # title names the work only: every realistic way of doing it
    "luxury_goods": ([S, C, K, P], False), "events": ([S, F, P], False), "food": ([S, F, K, P], False),
    "software": ([S, F, P], False), "ai_services": ([S, F, P], False), "digital_marketing": ([S, F, P], False),
    "accounts": ([S, F, P], False), "data_research": ([S, F], False), "teaching": ([S, F], False),
    "logistics": ([S, P, J], False), "engineering": ([S, F, P], False), "agriculture": ([S, K, J], False),
    "medicine": ([S, F, P], False), "nursing_care": ([S, F], False), "law": ([S, F, P], False),
    "defence_police": ([S], False), "sports": ([S, R], False), "performing_arts": ([S, R], False),
    "visual_arts": ([S, F, R], False), "writing_media": ([S, F, R], False), "science": ([S], False),
    "religious": ([S, F], False), "banking_finance": ([S, F], False), "management": ([S, P], False),
    "politics": ([R], False), "mining_energy": ([S, J], False), "chemicals_pharma": ([S, J], False),
    # practical choices, no verse: politics = performance (elected, uncertain pay); science, defence, aviation = salaried
    "aviation_shipping": ([S], False), "operations": ([S, F], False), "astro_tech": ([F, S], False),
}
CAPITAL_MODELS = {"stock_business", "capital_project", "own_trading"}
# What the WORK itself needs whoever owns it (catalogue facts; career_fit's stock flags and CAPITAL set, tested equal):
# a small factory holds stock and needs capital whether one owner or partners run it (review 1, part 3). Only a
# salaried worker is free of them. Ownership (sole, partners) is a separate axis from these needs.
STOCK_LINES = {"apparel_stock", "luxury_goods", "food", "construction_stock", "manufacturing", "import_export", "agriculture"}
CAPITAL_LINES = {"apparel_stock", "luxury_goods", "food", "construction_stock", "manufacturing", "import_export", "agriculture", "mining_energy"}


def models(key: str) -> list:
    return LINES[key][0]


def way(key: str, m: str) -> dict:
    """Exposure of one line done one way: the way's own exposure, plus what the work needs whoever owns it."""
    x = dict(MODELS[m])
    if m != "salaried":
        if key in STOCK_LINES and m in ("stock_business", "partnership", "capital_project"):
            x["stock"] = True
        if key in CAPITAL_LINES and m in ("stock_business", "partnership", "capital_project"):
            x["capital"] = "high" if m != "partnership" else "high (shared)"
    return x


def holds_stock(key: str, m: str) -> bool:
    return way(key, m)["stock"]


def needs_capital(key: str, m: str) -> bool:
    return way(key, m)["capital"].startswith("high")


def fixed_by_title(key: str) -> bool:
    return LINES[key][1]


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
