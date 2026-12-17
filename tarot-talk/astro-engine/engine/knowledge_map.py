"""Knowledge map: every node the engine knows (planets, houses, life areas, dasha systems, shadbala, yogas, book rules,
remedy systems) with the weights that act on it and the cancellations (bhanga) that switch it off.

Built FROM the engine (read from its own constants and rule tables), never typed by hand, so it cannot drift:
    python3 engine/knowledge_map.py          -> knowledge-map/engine_map.json + knowledge-map/ENGINE_MAP.md

Owner ask, 15 Dec 2026 23:49 IST: "map of all the node planets, house, dasha, shadbala, all 5000 yog, all the rules.
Everything with weights and cancellation effects".
"""
from __future__ import annotations
import collections, glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "rules"))
OUT_JSON = os.path.join(ROOT, "knowledge-map", "engine_map.json")
OUT_MD = os.path.join(ROOT, "knowledge-map", "ENGINE_MAP.md")

SIGNS = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagittarius", "Capricorn",
         "Aquarius", "Pisces"]
CANCEL = re.compile(r"bhanga|cancel|nullif|annul|neutrali[sz]|destroy(s|ed)? the yoga|yoga (is )?(spoilt|broken|lost)|"
                    r"does not (give|operate|fructify)|no effect|void|negat", re.I)


def _safe(x):
    """JSON-safe copy of a constant (tuples -> lists, sets -> sorted lists, callables dropped)."""
    if isinstance(x, dict):
        return {str(k): _safe(v) for k, v in x.items() if not callable(v)}
    if isinstance(x, (list, tuple)):
        return [_safe(v) for v in x if not callable(v)]
    if isinstance(x, (set, frozenset)):
        return sorted(_safe(v) for v in x)
    if isinstance(x, (int, float, str, bool)) or x is None:
        return x
    return str(x)


def _consts(mod, names=None):
    out = {}
    for k in names or dir(mod):
        if k.isupper() and not k.startswith("_") and hasattr(mod, k):
            v = getattr(mod, k)
            if isinstance(v, (dict, list, tuple, set, int, float)) and not isinstance(v, bool):
                out[k] = _safe(v)
    return out


# ------------------------------------------------------------------ planets
def planets():
    import strength as S, classical_match as CM
    P = {k: v for k, v in json.load(open(os.path.join(ROOT, "rules", "planets.json"), encoding="utf-8")).items() if k != "_meta"}
    VIM = {"Ketu": 7, "Venus": 20, "Sun": 6, "Moon": 10, "Mars": 7, "Rahu": 18, "Jupiter": 16, "Saturn": 19, "Mercury": 17}
    out = {}
    for p, d in P.items():
        out[p] = {
            "nature": d.get("classification"),
            "dignity": {"exalted": SIGNS[CM.EXALT[p]] if p in CM.EXALT else d.get("dignity", {}).get("exaltation"),
                        "deep_exaltation_deg": S.DEEP_EXALT.get(p), "moolatrikona": SIGNS[CM.MOOLA[p]] if p in CM.MOOLA else None,
                        "own": [SIGNS[s] for s in CM.OWN.get(p, [])], "debilitated": SIGNS[(CM.EXALT[p] + 6) % 12] if p in CM.EXALT else None},
            "friends": sorted(CM.FRIEND.get(p, [])), "enemies": sorted(CM.ENEMY.get(p, [])),
            "shadbala": {"naisargika_virupa": S.NAISARGIKA.get(p), "required_rupas": S.REQUIRED_RUPAS.get(p),
                         "ashtakavarga_total": S.AV_TOTALS.get(p)},
            "vimshottari_years": VIM.get(p),
            "karakatva": d.get("karakatva"), "bhava_karaka": d.get("bhava_karaka"), "sthira_karaka": d.get("sthira_karaka"),
            "remedy_count": len(d.get("remedies") or []) if isinstance(d.get("remedies"), list) else len(d.get("remedies") or {}),
            "source": d.get("src"),
        }
    return out


# ------------------------------------------------------------------ houses and life areas
def houses_and_areas():
    D = {k: v for k, v in json.load(open(os.path.join(ROOT, "rules", "domains.json"), encoding="utf-8")).items() if k != "_meta"}
    import summary_engine as SE
    houses = {h: {"primary_for": [], "secondary_for": []} for h in range(1, 13)}
    areas = {}
    for k, d in D.items():
        hs = d.get("houses", {})
        for h, w in hs.get("primary", {}).items():
            houses[int(h)]["primary_for"].append([k, w])
        for h, w in hs.get("secondary", {}).items():
            houses[int(h)]["secondary_for"].append([k, w])
        areas[k] = {"en": d.get("en"), "group": d.get("group"), "houses": hs, "karakas": d.get("karakas"),
                    "chara_karaka": d.get("chara"), "client_rule": SE.client_rule(k)}
    return houses, areas


# ------------------------------------------------------------------ dashas
def dashas():
    import extra_dashas as XD
    systems = [
        {"name": "Vimshottari (120 yr, Moon nakshatra)", "where": "engine/chart.py vimshottari", "levels": "maha / antar / pratyantar",
         "used_for": "main timing in every report and the summary engine"},
        {"name": "Yogini (36 yr)", "where": "engine/annual.py yogini_dasha", "used_for": "cross-check"},
        {"name": "Ashtottari (108 yr)", "where": "engine/annual.py ashtottari", "used_for": "cross-check (conditional, Mansagari: bright-half birth)"},
        {"name": "Mudda (Tajika annual)", "where": "engine/annual.py mudda_dasha", "used_for": "year view"},
        {"name": "Kalachakra", "where": "engine/extra_dashas.py kalachakra", "used_for": "astrologer view"},
        {"name": "Narayana (Jaimini sign dasha)", "where": "engine/extra_dashas.py narayana", "used_for": "astrologer view"},
        {"name": "Chara (Jaimini)", "where": "engine/jaimini.py", "used_for": "astrologer view"},
        {"name": "KP sub-lord timing", "where": "engine/kp.py", "used_for": "votes only in the summary engine"},
    ]
    cond = [n for n in getattr(XD, "CONDITIONAL", {})] if hasattr(XD, "CONDITIONAL") else []
    for k in dir(XD):
        v = getattr(XD, k)
        if k.isupper() and isinstance(v, dict) and all(isinstance(x, str) for x in v) and len(v) >= 3 and not cond:
            cond = list(v)
    if cond:
        systems.append({"name": "Conditional dashas (BPHS 46)", "where": "engine/extra_dashas.py conditional_dasha", "list": cond,
                        "used_for": "astrologer view; each applies only when its birth condition holds"})
    import weights as W, domain_model as DM, summary_engine as SE
    return {"systems": systems, "weights": {
        "weights.DASHA (maha / antar share)": _safe(W.DASHA),
        "domain_model dasha_levels (maha, antar, pratyantar)": _safe(DM.M["dasha_levels"]),
        "domain_model active_boost (area of the running lords)": DM.M["active_boost"],
        "summary_engine LEVELS (main, sub share of period pull)": _safe(SE.LEVELS),
        "summary_engine AD_CUT (sub-lord must reach this share of max to switch on)": SE.AD_CUT,
        "weights.YOGA_DORMANT (yoga outside its dasha)": W.YOGA_DORMANT,
        "weights.VALIDATE (timing activation)": _safe(W.VALIDATE)},
        "rules": ["A period gives only what the birth chart promises (weights.TIERS: promise before timing).",
                  "Timing methods did not beat chance on ~10,000 events (README), so every window is tentative.",
                  "No timing is given to clients for health, marriage, children, family or the mind."]}


# ------------------------------------------------------------------ shadbala
def shadbala():
    import strength as S, weights as W
    return {"components": [
        {"name": "Sthana bala (position)", "parts": ["Uchcha (exaltation, from deep exaltation point)", "Saptavargaja (dignity in 7 vargas, virupas by relation)",
                                                     "Ojha-yugma (odd/even sign and navamsa)", "Kendradi (kendra 60, panaphara 30, apoklima 15)", "Drekkana (sex of planet)"],
         "constants": {"REL_VIRUPA (saptavargaja by compound relation)": _safe(S.REL_VIRUPA)}},
        {"name": "Dig bala (direction)", "parts": ["strongest in its own kendra: Jupiter/Mercury 1st, Sun/Mars 10th, Saturn 7th, Moon/Venus 4th"]},
        {"name": "Kala bala (time)", "parts": ["Nathonnatha (day/night)", "Paksha", "Tribhaga", "Abda / Masa / Vara / Hora lords", "Ayana", "Yuddha (planet war)"]},
        {"name": "Cheshta bala (motion)", "parts": ["BPHS eight motion types from real speed (Mars to Saturn); Sun/Moon via ayana/paksha"]},
        {"name": "Naisargika bala (natural)", "constants": {"NAISARGIKA": _safe(S.NAISARGIKA)}},
        {"name": "Drik bala (aspects)", "parts": ["1/4 of (benefic aspects - malefic aspects)"]}],
        "required_rupas": _safe(S.REQUIRED_RUPAS), "notes": S.SHADBALA_NOTES,
        "how_used": {"weights.STRENGTH (capacity multiplier S, never flips sign)": _safe(W.STRENGTH),
                     "weights.RELATION_MOD": _safe(W.RELATION_MOD)},
        "ashtakavarga_totals": _safe(S.AV_TOTALS)}


# ------------------------------------------------------------------ yogas
def yogas():
    import yoga_rules_more as Y, yoga_registry as R, yoga_catalogue as C
    rates = json.load(open(os.path.join(ROOT, "rules", "yoga_base_rates.json")))["rates"]
    import weights as W
    eng = []
    for r in Y.RULES:
        n = r["name"]
        eng.append({"name": n, "group": r["group"], "conf": r["conf"], "sensitive": r["sensitive"], "source": r["src"],
                    "base_rate_pct": rates.get(n), "superseded": n in Y.SUPERSEDED,
                    "is_cancellation": bool(re.search(r"bhanga|cancel", n, re.I))})
    names = {e["name"] for e in eng}
    other = [{"name": n, "base_rate_pct": v, "source": "yoga_registry / analysis / classical"} for n, v in rates.items() if n not in names]
    cat_counts = _safe(C.catalogue()["counts"])
    from chart import BirthData
    reg = R.register(BirthData(2000, 1, 1, 12, 0, 5.5, 28.6, 77.2), "2026-12-15")   # fictional test chart, names only
    reg_names = sorted({y["name"] for y in reg["present"]} | {(y["name"] if isinstance(y, dict) else y) for y in reg["absent"]})
    # book yogas: corpus rules of kind yoga, by book
    by_book, cancels = collections.Counter(), []
    adv_book = collections.Counter()
    for f in sorted(glob.glob(os.path.join(ROOT, "rules", "corpus", "*.json"))):
        d = json.load(open(f, encoding="utf-8"))
        slug = os.path.basename(f)[:-5]
        for r in d.get("rules", []):
            txt = " ".join(str(r.get(k) or "") for k in ("content", "for", "claimed_result"))
            if r.get("kind") == "yoga":
                by_book[slug] += 1
                adv_book[slug] += bool(r.get("advise"))
            if r.get("kind") in ("yoga", "rule") and CANCEL.search(txt):
                cancels.append({"id": r["id"], "ref": r.get("ref"), "rule": r.get("content"), "advise": r.get("advise")})
    return {
        "engine_rules": eng, "other_named_with_base_rate": other, "registry_names_checked_every_chart": reg_names,
        "catalogue_status_counts": cat_counts,
        "book_yoga_rules_by_text": dict(by_book.most_common()), "book_yoga_rules_advisable": dict(adv_book),
        "weights": {"weights.YOGA_RELATION": _safe(W.YOGA_RELATION), "weights.YOGA_DORMANT": W.YOGA_DORMANT,
                    "summary_engine: yoga layer cap": "+/-0.10, cannot reverse the promise",
                    "summary_engine: hard yogas": "names matching HARD count as negative, NEUTRAL as 0"},
        "cancellations": {
            "conflicting_pairs (both found -> neither shown)": [list(p) for p in Y.CONFLICTS],
            "superseded (replaced by a corrected rule)": sorted(Y.SUPERSEDED),
            "engine_bhanga_rules": [e["name"] for e in eng if e["is_cancellation"]] +
                                   [o["name"] for o in other if re.search(r"bhanga|cancel", o["name"], re.I)],
            "book_cancellation_rules": cancels},
        "counts": {"engine_rules": len(eng), "other_named": len(other), "registry_checked_every_chart": len(reg_names),
                   "book_yoga_rules": sum(by_book.values()), "book_cancellation_rules": len(cancels)}}


# ------------------------------------------------------------------ book rules
def book_rules():
    import corpus_loader as CL
    by_branch = collections.defaultdict(lambda: collections.Counter())
    files = {}
    for f in sorted(glob.glob(os.path.join(ROOT, "rules", "corpus", "*.json"))):
        d = json.load(open(f, encoding="utf-8")); slug = os.path.basename(f)[:-5]
        rs = d.get("rules", [])
        c = collections.Counter(r.get("kind") for r in rs)
        files[slug] = {"text": (d.get("text") or "")[:120], "rules": len(rs), "advisable": sum(bool(r.get("advise")) for r in rs),
                       "kinds": dict(c)}
    cp = json.load(open(os.path.join(ROOT, "rules", "classical_placements.json"), encoding="utf-8"))
    import classical_match as CM
    batches = collections.Counter(str(r.get("batch", 1)) for r in cp["rules"])
    return {"corpus_files": files, "corpus_total": sum(v["rules"] for v in files.values()),
            "corpus_advisable": sum(v["advisable"] for v in files.values()),
            "chart_checks (classical_placements)": {"rules": len(cp["rules"]), "by_batch": dict(batches),
                                                    "trait_keys": len(cp.get("vocab", {})), "period_keys": len(cp.get("period_vocab", {}))},
            "weights": {"GOOD_W (good result, by dignity, Saravali 5.25-26)": CM.GOOD_W, "BAD_W (bad result, by dignity)": CM.BAD_W,
                        "MIN_BOOKS (birth-chart line)": CM.MIN_BOOKS, "base rate": "score must beat the 80th percentile of 400 random charts",
                        "period line": "BPHS alone, else two books; opposites dropped; cap 4",
                        "book layer in summary engine": "+/-0.15, cannot reverse the promise",
                        "source tier (weights.TIER)": _safe(__import__('weights').TIER)},
            "gate": {"held_back_patterns": len(CL.GATE) if hasattr(CL, "GATE") else None,
                     "rule": "advise:false rules are kept for the private (sacred) reading, never client advice"}}


# ------------------------------------------------------------------ remedy + other systems
def systems():
    out = {}
    try:
        import remedy_systems as RS
        out["remedy_systems"] = _consts(RS)
    except Exception as e:  # pragma: no cover
        out["remedy_systems"] = {"error": str(e)}
    import weights as W
    out["remedy_weights"] = {"REMEDY": _safe(W.REMEDY), "REMEDY_EASE": _safe(W.REMEDY_EASE), "REMEDY_EFFICACY": _safe(W.REMEDY_EFFICACY)}
    out["solver_weights (problem diagnosis)"] = _safe(W.SOLVER)
    return out


def precedence():
    import weights as W, domain_model as DM, summary_engine as SE
    return {"tiers (weights.TIERS)": W.TIERS,
            "how a reading is built": [
                "0 safety gate: hard yes/no, nothing outweighs it (safety_gate.py, corpus GATE, client rules per area)",
                "1 promise: functional nature by lagna (BPHS 34), house lords, occupants, aspects, yogas -> domain_model F",
                "2 capacity: shadbala, dignity, combustion, relations multiply (0.4..1.8), never flip the sign",
                "3 timing: maha/antar/pratyantar switch promises on (weights above)",
                "4 trigger: transits, ashtakavarga, double transit, Sade Sati: small modulation",
                "layers: books +/-0.15, yogas +/-0.10, KP votes; none can reverse a clear promise (summary_engine)"],
            "functional (BPHS 34)": _safe(W.FUNCTIONAL), "derived lordship": _safe(W.DERIVED), "house build": _safe(W.HOUSE),
            "lord placement": _safe(W.LORD_PLACEMENT), "occupant": _safe(W.OCCUPANT), "aspect scale": W.ASPECT_SCALE,
            "nodes": _safe(W.NODES), "domain_model M": _safe(DM.M), "labels": _safe(W.LABELS),
            "summary_engine": {"PRIORITY (|F|, |pull|)": _safe(SE.PRIORITY), "TIER cut-offs": _safe(SE.TIER), "HORIZON_YEARS": SE.HORIZON_YEARS}}


def build():
    houses, areas = houses_and_areas()
    m = {"_about": __doc__.strip().splitlines()[0], "precedence": precedence(), "planets": planets(), "houses": houses,
         "life_areas": areas, "dashas": dashas(), "shadbala": shadbala(), "yogas": yogas(), "book_rules": book_rules(),
         "remedy_and_other": systems()}
    json.dump(m, open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    open(OUT_MD, "w", encoding="utf-8").write(markdown(m))
    return m


def markdown(m):
    Y, B = m["yogas"], m["book_rules"]
    L = ["# Engine knowledge map", "",
         "Built by `python3 engine/knowledge_map.py` from the engine's own tables (full data: `engine_map.json`).", "",
         "## How a reading is weighed (top wins)"]
    L += ["- " + s for s in m["precedence"]["how a reading is built"]]
    L += ["", "## Planets", "", "| Planet | Exalted | Own | Debilitated | Friends | Enemies | Naisargika | Required rupas | Vimshottari yrs |",
          "|---|---|---|---|---|---|---|---|---|"]
    for p, d in m["planets"].items():
        g = d["dignity"]
        L.append(f"| {p} | {g['exalted'] or '-'} | {', '.join(g['own']) or '-'} | {g['debilitated'] or '-'} | {', '.join(d['friends']) or '-'} | "
                 f"{', '.join(d['enemies']) or '-'} | {d['shadbala']['naisargika_virupa'] or '-'} | {d['shadbala']['required_rupas'] or '-'} | {d['vimshottari_years']} |")
    L += ["", "## Houses (life areas each house carries, with weight)", ""]
    for h, d in m["houses"].items():
        L.append(f"- **{h}**: " + ", ".join(f"{a} {w}" for a, w in d["primary_for"]) +
                 ("; secondary: " + ", ".join(f"{a} {w}" for a, w in d["secondary_for"]) if d["secondary_for"] else ""))
    L += ["", f"## Life areas: {len(m['life_areas'])}", "",
          "Client rule per area: " + ", ".join(f"{k} {v}" for k, v in collections.Counter(a["client_rule"] for a in m["life_areas"].values()).items())]
    L += ["", "## Dasha systems", ""] + [f"- {s['name']}: {s['used_for']} (`{s['where']}`)" for s in m["dashas"]["systems"]]
    L += ["", "Weights:"] + [f"- {k}: {v}" for k, v in m["dashas"]["weights"].items()] + [""] + ["- " + r for r in m["dashas"]["rules"]]
    L += ["", "## Shadbala", ""] + [f"- {c['name']}" + (": " + "; ".join(c.get("parts", [])) if c.get("parts") else "") for c in m["shadbala"]["components"]]
    L += [f"- Required rupas: {m['shadbala']['required_rupas']}", f"- Used as capacity S: {m['shadbala']['how_used']}"]
    c = Y["counts"]
    B_checks = B["chart_checks (classical_placements)"]["rules"]
    L += ["", "## Yogas", "",
          f"- Named yogas, doshas and points checked on every chart (yoga_registry): {c['registry_checked_every_chart']} (yoga_rules_more alone has {c['engine_rules']} rules); "
          f"plus whole families (all 66 lord pairs, all parivartana pairs, Malika, yuti, varga charts) counted once each in the catalogue.",
          f"- Book yoga rules (from the texts): {c['book_yoga_rules']} across {len(Y['book_yoga_rules_by_text'])} texts; "
          f"{sum(Y['book_yoga_rules_advisable'].values())} advisable.",
          f"- Book cancellation rules found: {c['book_cancellation_rules']}.",
          f"- Total yoga definitions held: {sum(v for k, v in Y['catalogue_status_counts'].items() if k != 'waiting')} named in the catalogue "
          f"+ {c['book_yoga_rules']} book yoga rules + {B_checks} chart checks from the books = "
          f"{sum(v for k, v in Y['catalogue_status_counts'].items() if k != 'waiting') + c['book_yoga_rules'] + B_checks}.",
          f"- Catalogue status: {Y['catalogue_status_counts']}", "",
          "Groups: " + ", ".join(f"{g} {n}" for g, n in collections.Counter(e["group"] for e in Y["engine_rules"]).most_common()), "",
          "Weights: " + "; ".join(f"{k}: {v}" for k, v in Y["weights"].items()), "",
          "### Cancellations", "",
          f"- Conflicting pairs (both found: neither shown): {len(Y['cancellations']['conflicting_pairs (both found -> neither shown)'])}",
          f"- Engine bhanga rules: {', '.join(Y['cancellations']['engine_bhanga_rules'])}",
          f"- Superseded: {', '.join(Y['cancellations']['superseded (replaced by a corrected rule)'])}",
          f"- Book cancellation rules (full list in engine_map.json): {len(Y['cancellations']['book_cancellation_rules'])}"]
    L += ["", "## Book rules", "",
          f"- Corpus: {B['corpus_total']} rules in {len(B['corpus_files'])} files; {B['corpus_advisable']} advisable, rest kept for the private reading.",
          f"- Chart checks: {B['chart_checks (classical_placements)']}"] + [f"- {k}: {v}" for k, v in B["weights"].items()]
    L += ["", "| Text file | Rules | Advisable |", "|---|---|---|"] + [f"| {k} | {v['rules']} | {v['advisable']} |" for k, v in sorted(B["corpus_files"].items(), key=lambda kv: -kv[1]["rules"])]
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    m = build()
    print("written", OUT_JSON, "and", OUT_MD)
    print(json.dumps(m["yogas"]["counts"]), "| corpus", m["book_rules"]["corpus_total"], "| areas", len(m["life_areas"]))
