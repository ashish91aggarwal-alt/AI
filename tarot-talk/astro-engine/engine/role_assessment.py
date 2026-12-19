"""Role assessment: professional fit and the wealth lifecycle for any role and working arrangement (19 Dec 2026).

Reuses, does not replace: work_profile (planets -> characteristics -> occupation fit, robustness over birth time and
readings), wealth (chart money rules, each fact once), career_fit.work_structure (chart reading of employment / own
practice / partnership / own capital), profession_combos (gain verses naming a domain), work_model (practical
exposure of each way of working) and daily.dasha_at (periods).

What this module adds
  * roles: a catalogue occupation, or a NEW role described by its duties, subjects, environments, industry and ways of
    working. Free-text duties are matched to the ontology with every miss and ambiguity reported; nothing is silently
    replaced by a neighbouring role. A name that is neither listed nor described is "absent", never "adverse".
  * fit: each essential duty is favourable / neutral / adverse / conflicting / unknown. A minimum coverage rule, fixed
    BEFORE any result is seen (MIN_COVERAGE below), withholds or caps the verdict when essential duties are unknown.
  * suitability: 15 named aspects (aptitude ... growth), each read from named characteristics or marked unknown.
  * wealth: 12 dimensions. Chart-wide evidence (the same for every role) is kept apart from role-specific chart
    evidence (gain verses whose domain is one of the role's duties or subjects; the chart's reading of the working
    arrangement) and from practical exposure (capital, stock, credit, income type: business facts, never astrology).
    When no role-specific evidence separates two roles on a dimension, the comparison says so and withholds.
  * interactions: planets that support earning AND appear in outflow, leakage or debt evidence; houses involved.
  * timing: natal reading kept apart from periods (Vimshottari maha/antar), each period linked to the dimensions and
    duties its lord takes part in. Birth-time sensitivity of every conclusion.
  * trace: chart fact -> rule (reference, corpus ids) -> layer -> our mapping -> inference -> limitation.

Never: a money amount, a salary, a household surplus, a return, a guarantee, budgeting advice, a ranking by score.
Predictive accuracy: NOT established (held-out Gauquelin test: career ranking no better than chance).
"""
from __future__ import annotations

import re
from datetime import datetime, timedelta

import work_profile as WP
import work_ontology as WO
import work_model as WM
from evidence import band, net, shift

VERSION = "2026-12-19.ra1"
PLANETS = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu")

# ---------------------------------------------------------------------------------------------------- coverage rule
# Fixed before results were looked at. A role is defined by its essential (core) duties. A verdict that rests on
# fewer than half of them is a verdict on a different job, so it is withheld; a verdict on half or more but not all is
# capped below the top level; only a role read on every essential duty, stable over the birth-time window and the
# alternative readings, can be "supported". Subjects and environments never make up for a missing duty.
MIN_COVERAGE = {"withhold_below": 0.5, "full": 1.0,
                "why": "a role is its essential duties; a minority of them describes another job, so no verdict below half; "
                       "the top level needs every essential duty read and the verdict stable over birth time and readings"}
CONFIDENCE_RULE = ("high: every essential duty read, none split, verdict stable over birth time and readings; medium: one "
                   "of those fails; low: duties missing and stability unknown or failing. Confidence in the reading, "
                   "not in any outcome (predictive accuracy not established)")
# A free-text duty matches a characteristic only if at least half of its meaningful words occur in that
# characteristic's label or definition: below half, most of what the duty says is not in the characteristic.
WORD_MATCH_MIN = 0.5
FIT_LEVELS = ("supported", "conditionally supported", "neutral", "conflicting", "not supported", "withheld", "excluded by policy")

# --------------------------------------------------------------------------------------------- suitability aspects
# characteristic ids from rules/work_ontology.json; an aspect with none listed has no basis in the ontology
SUIT = {
    "natural aptitude": {"from": "role", "note": "the role's own fit verdict over its essential duties"},
    "competence and mastery": {"traits": ["complex_problem_solving", "memory", "updating_knowledge"]},
    "learning": {"traits": ["learning_agility", "verbal_comprehension", "written_comprehension"]},
    "execution": {"traits": ["endurance_persistence", "self_direction", "project_management"]},
    "communication": {"traits": ["oral_expression", "written_expression", "explaining_information"]},
    "negotiation": {"traits": ["negotiation", "persuasion", "pricing_dealmaking"]},
    "decision-making": {"traits": ["judgement_decisions", "critical_thinking"]},
    "leadership": {"traits": ["people_supervision", "organisational_direction", "team_building"]},
    "management": {"traits": ["scheduling_coordination", "budgeting_cost_control", "strategic_planning"]},
    "risk handling": {"traits": ["stress_tolerance", "problem_sensitivity"]},
    "stability": {"from": "robust", "note": "whether the role's verdict holds over the birth-time window and readings"},
    "longevity": {"traits": [], "note": "no characteristic or verse in the engine speaks of how long a career lasts"},
    "recognition": {"traits": [], "note": "no characteristic in the ontology measures recognition; fame verses are not mapped to work"},
    "authority": {"traits": ["public_authority", "command_forces", "adjudication_enforcement"]},
    "growth": {"from": "timing", "note": "read from the periods ahead (see timing), not from the natal chart alone"},
}

# ------------------------------------------------------------------------------------------- 12 wealth dimensions
# Each wealth.py item goes to exactly one dimension (by id prefix). Our mapping, layer "interpretation".
W12 = ("earning capacity", "income continuity", "outflow", "retention", "leakage", "debt", "accumulation",
       "asset creation", "appreciation", "preservation", "accessibility", "sustainability")
ITEM_DIM = [("earn.", "earning capacity"), ("surp.l12", "outflow"), ("surp.malefic_in_12", "outflow"),
            ("surp.", "retention"), ("prot.", "leakage"), ("debt.", "debt"), ("ret.", "accumulation"),
            ("acr.", "asset creation"), ("apr.", "preservation")]
HOUSES = {"earning capacity": [10, 11, 2], "income continuity": [], "outflow": [12], "retention": [11, 12],
          "leakage": [8, 6], "debt": [6], "accumulation": [2], "asset creation": [4], "appreciation": [],
          "preservation": [4], "accessibility": [], "sustainability": []}
NO_RULE = {
    "income continuity": "no verse we hold speaks of how steady income is; only the working arrangement (salary vs fees vs margin) "
                         "differs, and that is a practical fact",
    "appreciation": "no verse we hold speaks of assets rising in value",
    "accessibility": "no verse we hold speaks of how easily wealth can be drawn on",
    "sustainability": "no single rule; read as which dimensions hold over the birth-time window and the periods ahead",
}
DIM_QUESTION = {
    "earning capacity": "support for earning", "income continuity": "how steady the income is",
    "outflow": "necessary spending (12th house); unexpected expenses are read under leakage (8th house), not counted twice",
    "retention": "whether a surplus can remain after ordinary life (11th against 12th)", "leakage": "loss, fraud, defaults, unrecovered money",
    "debt": "debt creation, repayment and recurrence", "accumulation": "recurring surplus building up (2nd house, Jupiter)",
    "asset creation": "turning earnings into land, home, vehicles (4th)", "appreciation": "long-term rise in asset value",
    "preservation": "keeping assets for future needs (4th)", "accessibility": "using accumulated wealth when needed",
    "sustainability": "lasting financial independence across periods"}
NEVER_KNOWN = ["salary or income amount", "actual household surplus", "future returns", "size or odds of a loss",
               "existing debts and savings", "guaranteed protection against losses"]

# arrangement families asked for, and the exposure model each uses (work_model.MODELS; practical facts)
ARRANGEMENTS = {"salaried": "salaried", "independent specialist": "fee_practice", "consultancy": "fee_practice",
                "management services": "fee_practice", "brokerage": "commission", "partnership": "partnership",
                "entrepreneurship / ownership with stock": "stock_business", "manufacturing / capital project": "capital_project",
                "trading on own account": "own_trading", "performance / gig": "performance"}
STRUCT_OF = {m: WM.MODELS[m]["structure"] for m in WM.MODELS}


def _dim_of(item_id: str) -> str:
    for p, d in ITEM_DIM:
        if item_id.startswith(p):
            return d
    raise KeyError(item_id)


def _planets_in(text: str) -> set:
    return {p for p in PLANETS if re.search(r"\b" + p + r"\b", text)}


# ---------------------------------------------------------------------------------------------------------- roles
def _norm(s):
    return re.sub(r"[^a-z ]", " ", s.lower()).split()


def match_duty(text: str) -> dict:
    """A free-text duty -> characteristic id. Exact id or label first; else word overlap with label + definition.
    Returns matched / ambiguous (top candidates tie) / missing; never a silent best guess."""
    C = WO.ontology()["characteristics"]
    t = text.strip().lower().replace(" ", "_")
    if t in C:
        return {"input": text, "status": "matched", "id": t}
    for k, c in C.items():
        if c.get("label", "").lower() == text.strip().lower():
            return {"input": text, "status": "matched", "id": k}
    stop = {"and", "or", "the", "of", "to", "a", "an", "in", "for", "with", "on", "work", "working"}
    q = {w for w in _norm(text) if w not in stop and len(w) > 2}
    if not q:
        return {"input": text, "status": "missing", "candidates": []}
    sc = []
    for k, c in C.items():
        if k.startswith(("arr_", "exp_")):
            continue
        words = set(_norm(c.get("label", "") + " " + c.get("definition", "") + " " + k.replace("_", " ")))
        hit = len(q & words)
        if hit:
            sc.append((hit / len(q), k))
    sc.sort(key=lambda x: (-x[0], x[1]))
    if not sc or sc[0][0] < WORD_MATCH_MIN:
        return {"input": text, "status": "missing", "candidates": [k for _, k in sc[:3]]}
    top = [k for s, k in sc if s == sc[0][0]]
    if len(top) > 1:
        return {"input": text, "status": "ambiguous", "candidates": top[:5]}
    return {"input": text, "status": "matched_by_words", "id": top[0], "score": round(sc[0][0], 2)}


def describe_role(spec: dict) -> dict:
    """A role outside the catalogue, defined by what it does. spec: name, duties (ids or free text), subjects,
    environments, industry (ISIC letter, optional), ways (work_model models). Returns a catalogue-shaped entry plus the
    matching report; unresolved duties stay unresolved (they count as unknown essential duties)."""
    O = WO.ontology()
    m = [match_duty(d) for d in spec.get("duties", [])]
    core = []
    for x in m:
        if x.get("id") and x["id"] not in core:
            core.append(x["id"])
    unresolved, seen_u = [], set()
    for x in m:
        if not x.get("id") and " ".join(x["input"].lower().split()) not in seen_u:     # a duty repeated is one duty
            seen_u.add(" ".join(x["input"].lower().split()))
            unresolved.append(x)
    subj = [s for s in spec.get("subjects", []) if s in O["subjects"]]
    env = [e for e in spec.get("environments", []) if e in O["characteristics"]]
    bad = [s for s in spec.get("subjects", []) if s not in O["subjects"]] + [e for e in spec.get("environments", []) if e not in O["characteristics"]]
    wl = [ARRANGEMENTS.get(str(w).strip().lower(), str(w).strip().lower()) for w in spec.get("ways", [])]   # owner's labels or model keys
    ways = list(dict.fromkeys(w for w in wl if w in WM.MODELS))
    badw = [w for w, m in zip(spec.get("ways", []), wl) if m not in WM.MODELS]
    return {"key": "custom:" + re.sub(r"[^a-z0-9]+", "_", spec.get("name", "role").lower()).strip("_"),
            "en": spec.get("name", "unnamed role"), "core": core, "subjects": subj, "environments": env,
            "traits": core + [s for s in subj if s not in core] + [e for e in env if e not in core],
            "ways": ways or ["salaried"], "industry": spec.get("industry"), "never": False,
            "goods": bool(spec.get("goods")), "capital_heavy": bool(spec.get("capital_heavy")),
            "n_essential": len(m), "unresolved_duties": unresolved, "duty_matches": m,
            "invalid_inputs": bad + badw, "ways_assumed": not ways,
            "source": "described by its duties (not in the catalogue); no verdict is borrowed from any listed role"}


def resolve(name_or_spec) -> dict:
    """Catalogue key, alias, or a spec dict -> role entry; an unknown name -> status 'absent'."""
    if isinstance(name_or_spec, dict):
        r = describe_role(name_or_spec)
        r["status"] = "described"
        return r
    try:
        try:
            k = WO.canonical(name_or_spec)
        except KeyError:
            k = WO.canonical(str(name_or_spec).strip().lower())
    except KeyError:
        return {"key": str(name_or_spec), "status": "absent",
                "say": "not in the catalogue: describe its duties, subjects, environments and ways of working to assess it; "
                       "no listed role is substituted"}
    o = WO.ontology()["occupations"][k]
    return {"key": k, "en": o["en"], "core": WO.core(o), "subjects": o.get("subjects", []), "environments": o.get("environments", []),
            "traits": o["traits"], "ways": o["ways"], "industry": o.get("isic5"), "never": o.get("never", False),
            "goods": o.get("goods", False), "capital_heavy": o.get("capital_heavy", False), "n_essential": len(WO.core(o)),
            "unresolved_duties": [], "status": "listed", "source": "catalogue (rules/work_ontology.json)"}


def _cat(roles):
    return {r["key"]: {"en": r["en"], "core": r["core"], "traits": r["traits"], "ways": r["ways"],
                       "never": r["never"], "goods": r["goods"], "capital_heavy": r["capital_heavy"]}
            for r in roles if r.get("status") != "absent" and r["traits"]}


# ---------------------------------------------------------------------------------------------------- chart-wide
def chart_wide(b, on: str, window: int = 5) -> dict:
    """The 12 wealth dimensions from the chart alone: the same for every role. Each item once, with its trace."""
    from wealth import wealth
    w = wealth(b, on, window=0)
    items = {}
    for d, its in w["evidence"].items():
        for i in its:
            items[i["id"]] = i                      # dedupe by rule id
    by = {d: [] for d in W12}
    for i in sorted(items.values(), key=lambda x: x["id"]):
        by[_dim_of(i["id"])].append(i)

    def rate(by_):
        out = {}
        for d in W12:
            if d in NO_RULE and not by_[d]:
                out[d] = "Unknown"
            elif d == "debt":
                risk = [i for i in by_[d] if i["sign"] < 0]
                helpx = [i for i in by_[d] if i["sign"] > 0]
                out[d] = ("No indication" if not by_[d] else "risk " + band(risk, "High", "Medium", "Low", cut=2).replace("No indication", "none")
                          + " / repayment " + band(helpx, "Strong", "Mixed", "Weak").replace("No indication", "none"))
            else:
                out[d] = band(by_[d])
        return out
    bands = rate(by)
    # birth-time sensitivity of each dimension
    shifted = {}
    for m in (-window, window) if window else ():
        ww = wealth(shift(b, m), on, window=0)
        bb = {d: [] for d in W12}
        seen = set()
        for its in ww["evidence"].values():
            for i in its:
                if i["id"] not in seen:
                    seen.add(i["id"])
                    bb[_dim_of(i["id"])].append(i)
        shifted[m] = rate(bb)
    stable = {d: all(s[d] == bands[d] for s in shifted.values()) for d in W12}
    trace = {d: [{"chart_fact": i["text"], "rule": i.get("ref"), "corpus_ids": i.get("src", []), "layer": i["layer"],
                  "mapping": f"wealth.py '{i['dim']}' item -> '{d}' (our mapping)", "inference": {1: "supports", -1: "against", 0: "neutral"}[i["sign"]],
                  "weight": i["weight"], "planets": sorted(_planets_in(i["text"])),
                  "limitation": "a tendency in the texts; amounts and odds unknown; not tested on outcomes"} for i in by[d]] for d in W12}
    # interactions: the same planet supporting earning and named in outflow / leakage / debt evidence
    earn_p = {p for i in by["earning capacity"] if i["sign"] > 0 for p in _planets_in(i["text"])}
    inter = []
    for d in ("outflow", "leakage", "debt", "retention"):
        for i in by[d]:
            if i["sign"] < 0:
                for p in sorted(_planets_in(i["text"]) & earn_p):
                    inter.append({"planet": p, "supports": "earning capacity", "also_in": d, "item": i["text"], "rule": i.get("ref")})
    for d in W12:
        if d in NO_RULE and not by[d]:
            trace[d] = []
    states = {d: ("unknown" if bands[d] == "Unknown" else "no indication" if bands[d] == "No indication" else
                  "conflicting" if any(i["sign"] > 0 for i in by[d]) and any(i["sign"] < 0 for i in by[d]) else
                  "favourable" if net(by[d]) > 0 else "adverse" if net(by[d]) < 0 else "neutral") for d in W12}
    if "debt" in states and by["debt"]:
        states["debt"] = "adverse" if any(i["sign"] < 0 for i in by["debt"]) and not any(i["sign"] > 0 for i in by["debt"]) else states["debt"]
    held = [d for d in W12 if stable[d] and states[d] == "favourable"]
    weak = [d for d in W12 if stable[d] and states[d] == "adverse"]
    sustain = {"derived_from": "the other dimensions (no own rule; derived interpretation, adds no evidence)",
               "holding_for": held, "holding_against": weak,
               "changing_with_birth_time": [d for d in W12 if not stable[d]],
               "say": ("no dimension holds favourably over the birth-time window" if not held else
                       "favourable and stable: " + ", ".join(held)) + ("; adverse and stable: " + ", ".join(weak) if weak else "")}
    return {"bands": bands, "state": states, "stable_in_window": stable, "window_min": window, "trace": trace,
            "sustainability_view": sustain,
            "houses": HOUSES, "question": DIM_QUESTION, "no_rule": NO_RULE, "interactions": inter,
            "interaction_limits": ("planets are read from each item's text; %d of %d items name no planet (house or count rules) and "
                                   "cannot show up as a shared planet; an item that lists planets as a class (for example the hora rule) "
                                   "links every planet it lists" % (sum(1 for d in W12 for x in trace[d] if not x["planets"]),
                                                                     sum(len(trace[d]) for d in W12))),
            "earning_vs_keeping": w["earning_vs_wealth"], "relative": w.get("relative"),
            "scope": "chart-wide: identical for every role and arrangement", "never_known": NEVER_KNOWN}


# --------------------------------------------------------------------------------------------------------- fit
def _duty_state(t, T):
    x = T.get(t)
    if x is None or x["verdict"] == "not assessable":
        return "unknown"
    if x.get("split"):
        return "conflicting"
    return {"good": "favourable", "okay": "neutral", "avoid": "adverse", "never": "excluded by policy"}.get(x["verdict"], "neutral")


def fit(role: dict, R0: dict, RB: dict | None) -> dict:
    """R0 = work_profile.read() over a catalogue holding the role; RB = robust() over the same catalogue."""
    T = R0["traits"]
    o = R0["occupations"].get(role["key"])
    duties = [{"duty": t, "label": WO.ontology()["characteristics"].get(t, {}).get("label", t), "state": _duty_state(t, T),
               "planets": sorted((T.get(t) or {}).get("significators", {}))} for t in role["core"]]
    duties += [{"duty": x["input"], "label": x["input"], "state": "unknown",
                "why": "not matched to any characteristic (" + x["status"] + ("; candidates: " + ", ".join(x.get("candidates", [])) if x.get("candidates") else "") + ")"}
               for x in role.get("unresolved_duties", [])]
    n = len(duties)
    k = sum(1 for d in duties if d["state"] != "unknown")
    cov = k / n if n else 0.0
    st = {s: sum(1 for d in duties if d["state"] == s) for s in ("favourable", "neutral", "adverse", "conflicting", "unknown")}
    rb = (RB or {}).get("occupations", {}).get(role["key"]) if RB else None
    stable = bool(rb and rb["stable"])
    v = (o or {}).get("verdict")
    reasons = []
    if role.get("never") or v == "never":
        level = "excluded by policy"
        reasons.append("the owner's policy excludes advice on this work (speculation / lending)")
    elif n == 0 or cov < MIN_COVERAGE["withhold_below"] or o is None or v == "not assessable":
        level = "withheld"
        reasons.append(f"read on {k} of {n} essential duties: below the minimum of half (rule fixed before results)")
    elif st["favourable"] and st["adverse"]:
        level = "conflicting"
        reasons.append(f"essential duties favourable: {st['favourable']}; adverse: {st['adverse']}")
    elif v == "good" and not st["favourable"]:
        # the engine's 'good' can come from subjects or environments; they never stand in for an essential duty
        level = "neutral"
        reasons.append("no essential duty is favourable (favourable %d, neutral %d, adverse %d, conflicting %d); the engine's "
                       "'good' rests on subjects or environments, which never stand in for a duty"
                       % (st["favourable"], st["neutral"], st["adverse"], st["conflicting"]))
    elif v == "avoid" and not st["adverse"]:
        level = "neutral"
        reasons.append("no essential duty is adverse (favourable %d, neutral %d, adverse %d, conflicting %d); the engine's "
                       "'avoid' rests on subjects or environments, which never stand in for a duty"
                       % (st["favourable"], st["neutral"], st["adverse"], st["conflicting"]))
    elif v == "good":
        if cov >= MIN_COVERAGE["full"] and stable and not st["conflicting"]:
            level = "supported"
            reasons.append("every essential duty read; verdict holds at every birth time and reading tried")
        else:
            level = "conditionally supported"
            if cov < 1:
                reasons.append(f"{st['unknown']} of {n} essential duties unknown: capped below 'supported'")
            if st["conflicting"]:
                reasons.append(f"{st['conflicting']} essential duties have evidence both ways: capped below 'supported'")
            if not stable:
                reasons.append("verdict changes with birth time or reading: " + ", ".join((rb or {}).get("breaks_on", []) or ["not checked"]))
    elif v == "avoid":
        level = "not supported"
        reasons.append("the duties that can be read point against this work (favourable %d, neutral %d, adverse %d, conflicting %d)"
                       % (st["favourable"], st["neutral"], st["adverse"], st["conflicting"]))
    else:
        level = "neutral"
        reasons.append("the engine's verdict over the duties read is middling (favourable %d, neutral %d, adverse %d, conflicting %d)"
                       % (st["favourable"], st["neutral"], st["adverse"], st["conflicting"]))
    conf = ("not rated" if level in ("withheld", "excluded by policy") else
            "high" if cov >= 1 and stable and not st["conflicting"] else
            "low" if cov < 1 and (rb is None or not stable) else "medium")
    return {"level": level, "engine_verdict": v, "coverage": f"{k} of {n} essential duties",
            "confidence": conf, "confidence_rule": CONFIDENCE_RULE, "coverage_share": round(cov, 2),
            "duties": duties, "counts": st, "stable": stable if rb else None,
            "breaks_on": (rb or {}).get("breaks_on", []), "share_same": (rb or {}).get("share_same"),
            "reasons": reasons, "rule": MIN_COVERAGE["why"]}


def suitability(role: dict, R0: dict, RB: dict | None, timing: dict | None) -> dict:
    T = R0["traits"]
    out = {}
    for name, s in SUIT.items():
        if s.get("from") == "role":
            out[name] = {"state": None, "note": s["note"]}
            continue
        if s.get("from") == "robust":
            rb = (RB or {}).get("occupations", {}).get(role["key"]) if RB else None
            out[name] = {"state": "unknown" if not rb else "stable" if rb["stable"] else "depends on birth time or reading",
                         "note": s["note"]}
            continue
        if s.get("from") == "timing":
            out[name] = {"state": "see timing", "note": s["note"]}
            continue
        if not s["traits"]:
            out[name] = {"state": "unknown", "note": s["note"]}
            continue
        per = {t: _duty_state(t, T) for t in s["traits"]}
        known = [v for v in per.values() if v != "unknown"]
        # presence, not counts (no weights): any conflicting characteristic, or for and against together -> conflicting
        fav, adv = "favourable" in known, "adverse" in known
        state = ("unknown" if not known else "conflicting" if "conflicting" in known or (fav and adv) else
                 "favourable" if fav else "adverse" if adv else "neutral")
        rel = "essential" if set(s["traits"]) & set(role["core"]) else "not essential to this role"
        out[name] = {"state": state, "by_characteristic": per, "relevance": rel,
                     "scope": "chart-wide (the same characteristics for every role); relevance is role-specific"}
    return out


# ---------------------------------------------------------------------------------------------------- arrangements
def exposure(role: dict, model: str) -> dict:
    """Practical exposure of the role done this way (business facts, never astrology), per wealth dimension."""
    x = dict(WM.MODELS[model])
    owned = model in WM.OWNED
    if owned and role.get("goods"):
        x["stock"] = True
    if owned and role.get("capital_heavy"):
        x["capital"] = "high" if model != "partnership" else "high (shared)"
    env = set(role.get("environments", [])) | set(role.get("traits", []))
    d = {"income continuity": {"salary": "regular by arrangement", "fees": "varies with clients", "commission": "varies with deals",
                               "profit share": "varies with the business", "margin": "varies with sales", "irregular": "irregular"}[x["income"]],
         "leakage": [], "debt": [], "outflow": [], "accessibility": []}
    if x["gives_credit"]:
        d["leakage"].append("credit given to customers: defaults and unrecovered money possible")
    if x["stock"]:
        d["leakage"].append("stock held: spoilage, theft or unsold goods possible")
    if x["capital"].startswith("high"):
        d["leakage"].append("own capital invested: existing savings can be lost")
        d["debt"].append("capital usually borrowed or committed")
        d["outflow"].append("fixed running costs of the business")
        d["accessibility"].append("money tied up in the business is not freely available")
    if x["capital"] == "shared" or x["capital"] == "high (shared)":
        d["debt"].append("joint liability with partners")
    if model == "own_trading":
        d["leakage"].append("market position: trading losses possible")
    return {"model": model, "structure": x["structure"], "ownership": x["ownership"], "capital": x["capital"],
            "stock": x["stock"], "gives_credit": x["gives_credit"], "income": x["income"],
            "delivery": "digital" if "env_online" in env else "physical or unspecified",
            "operations": "international" if "env_cross_border" in env else "domestic or unspecified",
            "capital_intensity": "capital-intensive" if x["capital"].startswith("high") else "capital-light",
            "by_dimension": d, "layer": "practical (the same for every chart)"}


def role_specific_wealth(role: dict, combos: dict, structure: dict, model: str) -> dict:
    """Chart evidence that differs by role or arrangement: gain verses whose named domain is one of the role's duties or
    subjects (Jataka Parijata 15, Saravali 34; domain -> role is our mapping), and the chart's reading of the
    arrangement (career_fit.work_structure). Nothing else in the engine separates roles on money."""
    tr = set(role["traits"])
    gains = [{"id": g["id"], "rule": g["src"], "text": g["text"], "domains": sorted(set(g["domains"]) & tr)}
             for g in combos.get("gain_sources", []) if set(g["domains"]) & tr]
    s = STRUCT_OF[model]
    return {"earning capacity": {"gain_verses": gains, "layer": "interpretation (verse names a domain; domain -> role is ours)",
                                 "state": "favourable" if gains else "no role-specific evidence"},
            "arrangement": {"structure": s, "chart_reading": structure["ratings"].get(s),
                            "stable": structure.get("time_stable", {}).get(s),
                            "rules": [i.get("ref") for i in structure.get("evidence", {}).get(s, [])],
                            "layer": "classical structure rules (Brihat Jataka 23.17 and others, career_fit.work_structure)"}}


# --------------------------------------------------------------------------------------------------------- timing
def timing(b, on: str, CW: dict, R0: dict, roles: list, years: int = 20, uncertainty_min: int = 0) -> dict:
    """Maha/antar periods from `on` for `years`, each lord linked to the dimensions whose evidence names it and to the
    roles whose essential duties it signifies. Natal reading untouched; this is interpretation (a period brings out
    its lord's natal results, Vimshottari/BPHS); not tested on outcomes."""
    from daily import dasha_at
    from timeline import Person
    per = Person(b, on)
    t0 = datetime.fromisoformat(on)
    seen, rows = set(), []
    t = t0
    end = datetime(t0.year + years, t0.month, min(t0.day, 28))
    while t < end and len(rows) < 60:
        ch = dasha_at(per.moon_lon, b.utc(), t, 2)
        key = (ch[0]["lord"], ch[1]["lord"], ch[1]["start"].date())
        if key not in seen:
            seen.add(key)
            rows.append({"maha": ch[0]["lord"], "antar": ch[1]["lord"], "start": str(max(ch[1]["start"], t0).date()), "end": str(ch[1]["end"].date())})
        t = ch[1]["end"] + timedelta(days=1)
    # birth-time sensitivity of the period dates: the same periods at -u and +u minutes
    shift_days, order_changes = 0, False
    if uncertainty_min:
        for dm in (-uncertainty_min, uncertainty_min):
            b2 = shift(b, dm)
            p2 = Person(b2, on)
            for r in rows:
                mid = datetime.fromisoformat(r["start"]) + (datetime.fromisoformat(r["end"]) - datetime.fromisoformat(r["start"])) / 2
                ch2 = dasha_at(p2.moon_lon, b2.utc(), mid, 2)
                if (ch2[0]["lord"], ch2[1]["lord"]) == (r["maha"], r["antar"]):
                    e2 = ch2[1]["end"].date()
                    shift_days = max(shift_days, abs((e2 - datetime.fromisoformat(r["end"]).date()).days))
                else:
                    order_changes = True
    tr = CW["trace"]
    P = R0["planets"]

    def links(p):
        dims = {}
        for d in W12:
            s = [x["inference"] for x in tr[d] if p in x["planets"]]
            if s:
                dims[d] = "mixed" if len(set(s)) > 1 else s[0]
        rl = {}
        for r in roles:
            ds = [t for t in r["core"] if p in (R0["traits"].get(t) or {}).get("significators", {})]
            if ds:
                rl[r["key"]] = ds
        return {"wealth_dimensions": dims, "roles_by_essential_duty": rl, "planet_verdict": (P.get(p) or {}).get("verdict")}
    for r in rows:
        r["maha_links"] = links(r["maha"])
        r["antar_links"] = links(r["antar"])
    return {"periods": rows, "date_shift_days": (None if not uncertainty_min else shift_days),
            "period_order_changes": (None if not uncertainty_min else order_changes),
            "date_note": ("period dates are for the given birth time; within +-%d min their end dates move by up to %d days"
                          % (uncertainty_min, shift_days) + ("; at the edges of the window some periods fall in a different order, "
                          "so their dates are not reliable" if order_changes else "")) if uncertainty_min else
                         "period dates are for the given birth time; no birth-time window given",
            "natal_vs_period": "the natal reading (fit, wealth bands) never changes with the period; a period "
            "only shows which of those natal results its lord takes part in", "layer": "interpretation; not tested on outcomes"}


# -------------------------------------------------------------------------------------------------------- compare
def assess(b, on: str, roles_in: list, uncertainty_min: int | None = None, years: int = 20, robust_check: bool = True) -> dict:
    """Assess and compare roles (catalogue keys, aliases or spec dicts). Order of input never changes any result."""
    import career_fit as CF
    import profession_combos as PC
    from career_robust import default_window
    u = default_window(b) if uncertainty_min is None else uncertainty_min
    import json as _json
    roles, seen, renamed = [], {}, []
    for x in sorted(roles_in, key=lambda z: _json.dumps(z, sort_keys=True) if isinstance(z, dict) else "0" + str(z)):
        r = resolve(x)
        sig = (_json.dumps({**x, "name": " ".join(str(x.get("name", "")).lower().split())}, sort_keys=True)
               if isinstance(x, dict) else r["key"])
        if r["key"] in seen:
            if isinstance(x, dict) and sig not in seen[r["key"]]:
                # a different role under the same name: kept, under a numbered key, and reported
                seen[r["key"]].add(sig)
                old = r["key"]
                r["key"] = f"{old}#{len(seen[old])}"
                renamed.append({"name": r["en"], "key": r["key"], "say": "another role with the same name but different duties; kept separately"})
                roles.append(r)
            continue                        # the same role again: ignored
        seen[r["key"]] = {sig}
        roles.append(r)
    roles.sort(key=lambda r: r["key"])
    absent = [r for r in roles if r["status"] == "absent"]
    live = [r for r in roles if r["status"] != "absent"]
    cat = _cat(live)
    A, info, _ = WP.families(b, on)
    R0 = WP.read(A, info, catalogue=cat) if cat else {**WP.read(A, info), "occupations": {}}
    RB = WP.robust(b, on, u, catalogue=cat) if (robust_check and cat) else None
    CW = chart_wide(b, on, window=u)
    combos = PC.stable_combinations(b, on)
    st = CF.work_structure(b, on)
    TM = timing(b, on, CW, R0, live, years, uncertainty_min=u)
    out = {}
    for r in live:
        f = fit(r, R0, RB)
        arrs = {}
        for label, m in ARRANGEMENTS.items():
            if m not in r["ways"]:
                continue
            arrs[label] = {"exposure": exposure(r, m), "chart": role_specific_wealth(r, combos, st, m)}
        gains = role_specific_wealth(r, combos, st, r["ways"][0])["earning capacity"]["gain_verses"]
        wl = {}
        for d in W12:
            pe = {lab: a["exposure"]["by_dimension"].get(d) for lab, a in arrs.items() if a["exposure"]["by_dimension"].get(d)}
            rsc = gains if d == "earning capacity" else []
            wl[d] = {"question": DIM_QUESTION[d],
                     "chart_wide": {"band": CW["bands"][d], "state": CW["state"][d], "stable": CW["stable_in_window"][d]},
                     "role_specific_chart": rsc,
                     "role_specific_state": ("favourable" if rsc else "no role-specific evidence"),
                     "practical_exposure_by_arrangement": pe,
                     "unknown_without_real_inputs": NEVER_KNOWN if d in ("earning capacity", "retention", "accumulation", "appreciation", "leakage") else []}
        grow = [{"period": f"{x['maha']}/{x['antar']}", "start": x["start"], "end": x["end"],
                 "lords_on_essential_duties": sorted({p for p, L in ((x["maha"], x["maha_links"]), (x["antar"], x["antar_links"]))
                                                      if r["key"] in L["roles_by_essential_duty"]}),
                 "lord_verdicts": {x["maha"]: x["maha_links"]["planet_verdict"], x["antar"]: x["antar_links"]["planet_verdict"]}}
                for x in TM["periods"]]
        grow = [g for g in grow if g["lords_on_essential_duties"]]
        sens = ([f"fit changes with {', '.join(f['breaks_on'])}"] if f.get("stable") is False else []) + \
               ([f"fit not checked over birth time or readings"] if f.get("stable") is None else []) + \
               [f"{d} band changes within +-{u} min" for d in W12 if not CW["stable_in_window"][d]] + \
               ([f"period dates move by up to {TM['date_shift_days']} days within +-{u} min of birth time"]
                if TM.get("date_shift_days") else []) + \
               ([f"the order of periods changes within +-{u} min of birth time"] if TM.get("period_order_changes") else [])
        out[r["key"]] = {"role": {k: r.get(k) for k in ("key", "en", "status", "source", "industry", "core", "subjects", "environments",
                                                          "ways", "unresolved_duties", "invalid_inputs", "ways_assumed", "duty_matches")},
                         "fit": f, "suitability": suitability(r, R0, RB, TM), "arrangements": arrs, "wealth": wl,
                         "timing": {"periods_touching_essential_duties": grow,
                                    "say": ("no period lord in the next %d years signifies this role's essential duties" % years) if not grow else
                                           "%d periods have a lord that signifies one of its essential duties" % len(grow)},
                         "sensitivity": sens or ["no material conclusion changes within the birth-time window or readings tried"]}
    cmp_ = compare(out, CW)
    return {"version": VERSION, "on": on, "uncertainty_min": u, "roles": out,
            "absent": [{"key": r["key"], "say": r["say"]} for r in absent], "renamed": renamed,
            "chart_wide": CW, "timing": TM, "comparison": cmp_, "coverage_rule": MIN_COVERAGE,
            "never_known": NEVER_KNOWN,
            "status": "symbolic reading of tendencies; not a financial forecast; predictive accuracy not established; "
                      "repeated runs under related assumptions measure sensitivity, not accuracy"}


def compare(out: dict, CW: dict) -> dict:
    """What actually separates the roles, dimension by dimension; ties and withheld distinctions stated."""
    keys = sorted(out)
    dims = {}
    for d in W12:
        sig = {}
        for k in keys:
            rs = out[k]["wealth"][d]["role_specific_chart"]
            sig[k] = tuple(sorted(g["id"] for g in rs))
        if len(set(sig.values())) > 1:
            dims[d] = {"differs": True, "why": "role-specific chart evidence differs: " + "; ".join(
                f"{k}: {', '.join(v) or 'none'}" for k, v in sig.items())}
        else:
            pe = {k: tuple(sorted({e for v in out[k]["wealth"][d]["practical_exposure_by_arrangement"].values()
                                   for e in (v if isinstance(v, list) else [v])})) for k in keys}
            dims[d] = {"differs": False,
                       "why": ("no role-specific chart evidence separates these roles on this dimension; the chart-wide reading ("
                               + CW["bands"][d] + ") applies to every one of them and is not comparative evidence"),
                       "practical_differs": len(set(pe.values())) > 1,
                       "practical_note": "differences in exposure come from the working arrangements, not the chart" if len(set(pe.values())) > 1 else None}
    fitl = {k: out[k]["fit"]["level"] for k in keys}
    groups = {}
    for k, v in fitl.items():
        groups.setdefault(v, []).append(k)
    trade = []
    vul = [d for d in ("retention", "leakage", "debt", "accumulation") if CW["state"][d] in ("adverse", "conflicting")]
    if CW["state"]["earning capacity"] in ("favourable",) and vul:
        trade.append("earning capacity is favourable while " + ", ".join(vul) + " is adverse or conflicting: income may come more easily "
                     "than it stays (chart-wide, true for every role)")
    gainers = [k for k in keys if dims["earning capacity"]["differs"] and out[k]["wealth"]["earning capacity"]["role_specific_chart"]]
    heavy = [k for k in keys if any(a["exposure"]["capital_intensity"] == "capital-intensive" for a in out[k]["arrangements"].values())]
    for k in gainers:
        if k in heavy:
            light = sorted(lab for lab, a in out[k]["arrangements"].items() if a["exposure"]["capital_intensity"] != "capital-intensive")
            trade.append(f"{k}: a gain verse names its domain (earning), but its capital-intensive arrangements carry capital, debt and "
                         "leakage exposure; " + (("arrangements without that exposure: " + ", ".join(light)) if light else
                                                 "every arrangement listed for it is capital-intensive"))
    rec = {}
    for k in keys:
        f = out[k]["fit"]
        lvl = f["level"]
        if lvl in ("withheld",):
            rec[k] = {"say": "withhold judgement", "why": f["reasons"]}
        elif lvl in ("not supported", "excluded by policy"):
            rec[k] = {"say": "not recommended", "why": f["reasons"]}
        elif lvl == "conflicting":
            rec[k] = {"say": "withhold judgement", "why": f["reasons"]}
        elif lvl == "supported":
            rec[k] = {"say": "can be recommended on fit", "why": f["reasons"] + (["but " + t for t in trade[:1]] if trade else [])}
        elif lvl == "conditionally supported":
            rec[k] = {"say": "consider, with the stated conditions", "why": f["reasons"]}
        else:
            rec[k] = {"say": "no preference either way", "why": f["reasons"]}
    return {"fit_groups": groups, "dimensions": dims, "tradeoffs": trade, "recommendation": rec,
            "no_winner": "roles are grouped, never ranked by a score; ties and withheld judgements are allowed"}
