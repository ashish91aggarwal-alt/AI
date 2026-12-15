"""
SUMMARY ENGINE (owner request, 15 Dec 2026): one exhaustive reading of a chart that puts every rule layer
the engine has together, life area by life area, with the weight of each layer, the priority of each area,
the final effect, and tentative timing windows. Astrologer view: it keeps everything (sensitive areas too)
and marks what a client copy may never show. Method and weights: tools/summary_engine.md.

Order of judgement (fixed, so a weaker layer can never overturn a stronger one):
  0. gates        birth-time stability (lagna / D9 rules skipped when they shift), safety-only areas unread
  1. promise      domain_model.domain_reading: planets (lordship, occupation, aspect, karaka, Jaimini chara,
                  varga, arudha, nodes' dispositor), houses (SAV, chains), classical_links patterns (dhana,
                  raja, parivartana, badhaka ...), capacity (baladi). This is the base score B in -1..+1.
                  "A period gives only what the birth chart promises" (BPHS 46-47 dasha principle).
  2. books        classical_match.read: placement rules from the corpus that hold for the chart, weighed by
                  dignity, agreed by 2+ books, above the 400-chart base rate. Signed signal -> adjustment
                  of at most +-W_BOOKS.
  3. yogas        yoga_registry rule-yogas (good / hard, not cancelled, not in conflict), weighted by rarity
                  (1 - base rate). Engine yogas and lord-link patterns are already inside layer 1, so they are
                  listed, not scored again. Adjustment at most +-W_YOGAS.
  4. votes        KP cusp sub-lord promise and the sign of each layer vote on direction. Votes change the
                  agreement label, never the score.
  5. notes        Jaimini rules, argala, double transit now: shown, not scored.
  final F = clip(B + books + yogas, -1, 1); care-only areas get no verdict.
  priority P = 0.6 x |F| + 0.4 x |running-period pull on the area|; tiers high >= 0.40, medium >= 0.22.

Timing (tentative; the engine's blind tests on ~10,000 public life events found no timing method that beat
chance, see data/public/README.md): for every antardasha, the area's pull = 0.6 x c(MD lord) + 0.4 x c(AD lord)
over the largest |c| in the area (c = the planet's contribution in layer 1). A period is "switched on" when
its pull is in the top quarter of the person's life; its sign gives good / hard. Saturn and Jupiter are then
checked month by month: both touching a main house of the area (double transit) narrows the window. Book
period rules (classical_match.read_period) for that main and sub-period are attached as tradition's reading.

All weights are engineering priors written down here, not fitted to outcomes.
"""
from __future__ import annotations

import json
import math
import os
import re
import sys
from datetime import datetime, timedelta

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "rules"))

from chart import BirthData, SIGNS                                   # noqa: E402
from analysis import analyse, aspects_of                             # noqa: E402
import domain_model as DM                                            # noqa: E402
import classical_match as CM                                         # noqa: E402
import classical_links as CLK                                        # noqa: E402

W_BOOKS, W_YOGAS = 0.15, 0.10           # largest move each confirming layer may make on the base score
PRIORITY = (0.6, 0.4)                   # |final effect|, |running-period pull|
TIER = (0.40, 0.22)
LEVELS = (0.6, 0.4)                     # main period, sub-period share of a period's pull
HORIZON_YEARS = 30

# book trait themes -> life areas (classical_placements.json vocab / period_vocab themes)
THEME_DOM = {"nature": ["self_personality"], "looks": ["self_personality"], "mind": ["mental_health"],
             "speech": ["speech_communication"], "money": ["money_income", "savings_retention"],
             "work": ["career_job", "business"], "status": ["status_reputation"],
             "learning": ["education_school", "higher_education"], "home": ["property_home", "vehicles_comforts"],
             "travel": ["travel_foreign"], "spirit": ["spirituality"], "friends": ["friends_networks"],
             "health": ["health_physical"], "marriage": ["marital_harmony", "marriage_timing"],
             "children": ["children_wellbeing"], "family": ["family_harmony"]}
# yoga groups (yoga_rules_more) -> life areas; name keywords win over the group
GROUP_DOM = {"raja": ["status_reputation", "career_job"], "wealth": ["money_income", "savings_retention"],
             "property": ["property_home", "vehicles_comforts"], "marriage": ["marriage_timing", "marital_harmony"],
             "children": ["children_wellbeing", "children_conception"], "family": ["family_harmony"],
             "mind": ["mental_health"], "body": ["health_physical"], "longevity": ["healthy_ageing"],
             "chandra": ["mental_health", "general"], "surya": ["status_reputation"], "jaimini": ["status_reputation"],
             "curse": ["spirituality"], "bhava": ["general"], "info": [], "popular": []}
NAME_DOM = [(r"Dhana|Daridra|Lakshmi|wealth", ["money_income", "savings_retention"]), (r"Rina|debt", ["debt_loans"]),
            (r"Vivaha|kalatra|Upapada|marriage|spouse", ["marriage_timing", "marital_harmony"]),
            (r"Putra|child", ["children_wellbeing"]), (r"Bhoomi|Saudha|Vahana|house|land", ["property_home", "vehicles_comforts"]),
            (r"Pravrajya|Moksha|Sanyasa|ascetic", ["spirituality"]), (r"Matru|mother", ["mother"]),
            (r"Pitri|father", ["father"]), (r"Bhratri|sibling", ["siblings"]), (r"Vidya|Saraswati|learn", ["education_school"]),
            (r"Yuddha|fighter", ["enemies_competition"]), (r"Sanchara|travel", ["travel_foreign"])]
KP_DOM = {"marriage": ["marriage_timing"], "job_career": ["career_job"], "children": ["children_conception"],
          "property_home": ["property_home"], "foreign_travel_settle": ["travel_foreign", "immigration_settlement"],
          "education": ["education_school"], "recovery_from_illness": ["health_physical"],
          "win_dispute": ["legal_disputes", "enemies_competition"], "business_gain": ["business"],
          "loan_get": ["debt_loans"], "loan_repay": ["debt_loans"]}
# areas the owner keeps out of any client copy, and areas whose timing is never shown to a client
CLIENT_NEVER = {"health_physical", "mental_health", "children_conception", "separation_divorce", "grief_loss",
                "addiction_recovery", "accidents_safety", "healthy_ageing", "intimacy_wellbeing", "domestic_safety"}
NO_CLIENT_TIMING = CLIENT_NEVER | {"marriage_timing", "marital_harmony", "love_romance", "children_wellbeing",
                                   "family_harmony", "mother", "father", "siblings", "in_laws", "elder_care",
                                   "burnout_stress", "sleep_recovery", "fitness_nutrition", "loneliness"}


def _sgn(x, eps=0.05):
    return 1 if x > eps else -1 if x < -eps else 0


def _yoga_domains(name, group):
    for pat, doms in NAME_DOM:
        if re.search(pat, name, re.I):
            return doms
    return GROUP_DOM.get(group, ["general"])


# ---------------------------------------------------------------- layers 2-4 (chart level, split by area)
def book_layer(r, lagna_ok, nav_ok):
    x = CM.read(CM.Chart.from_analysis(r), lagna_ok=lagna_ok, nav_ok=nav_ok)
    by = {}
    for e in x["all"]:
        if len(e["books"]) < CM.MIN_BOOKS or e.get("above_base", 0) <= 0 or e.get("held") == "books disagree":
            continue                                         # not agreed, common in most charts, or contradicted
        V = CM.data()["vocab"][e["key"]]
        sign = {"+": 1, "-": -1}.get(e["tone"], 0)
        for dmn in THEME_DOM.get(e["theme"], []):
            by.setdefault(dmn, []).append({"key": e["key"], "line": V["en"], "tone": e["tone"], "score": e["score"],
                                           "books": e["books"], "refs": [q["ref"] for q in e["rules"]],
                                           "signal": round(sign * min(e["score"], 2.0), 3),
                                           "client_ok": bool(V["client"]) and e.get("held") in (None, "past the cap")})
    return by, x


def yoga_layer(b, on):
    import yoga_registry as YR
    import yoga_rules_more as YM
    group = {R["name"]: R["group"] for R in YM.RULES}
    reg = YR.register(b, on)
    by, inside = {}, []
    for y in reg["present"]:
        kind, lvl = y.get("kind"), y.get("level")
        if lvl in ("cancelled", "popular") or kind == "popular":
            continue
        if kind not in ("good", "hard"):
            inside.append(y["name"])                      # engine yogas / lord-link patterns: already in layer 1
            continue
        br = y.get("base_rate")
        rarity = round(1 - br / 100, 3) if isinstance(br, (int, float)) else 0.5
        w = (y.get("weight") or 0.1) * rarity * (1 if kind == "good" else -1)
        if y.get("conflict"):
            w = 0.0                                       # textbook yogas that contradict: never one side alone
        for dmn in _yoga_domains(y["name"], group.get(y["name"], "")):
            by.setdefault(dmn, []).append({"name": y["name"], "kind": kind, "why": y.get("why"), "source": y.get("source"),
                                           "base_rate": br, "rarity": rarity, "signal": round(w, 3),
                                           "conflict": y.get("conflict"), "sensitive": y.get("sensitive")})
    return by, inside, reg


def kp_layer(b, on):
    import kp as KP
    out = {}
    for ev, j in KP.judge_all(b, on)["events"].items():
        for dmn in KP_DOM.get(ev, []):
            out.setdefault(dmn, []).append({"event": ev, "verdict": j.get("verdict"), "score": j.get("score"),
                                            "cusp_sub_lord": j.get("cusp_sub_lord"), "source": j.get("source")})
    return out


# ---------------------------------------------------------------- timing
def _transit_months(today, years):
    """Saturn and Jupiter signs month by month (sidereal, Lahiri as the rest of the engine)."""
    import transits as TR
    rows, d = [], datetime(today.year, today.month, 1)
    for _ in range(years * 12):
        T = TR.L(TR._jd(d))
        rows.append((d, int(T["Saturn"][0] // 30), int(T["Jupiter"][0] // 30)))
        d = (d + timedelta(days=32)).replace(day=1)
    return rows


def _spans(months, pred):
    out, cur = [], None
    for d, s, j in months:
        if pred(s, j):
            cur = [d, d] if cur is None else [cur[0], d]
        elif cur:
            out.append(cur); cur = None
    if cur:
        out.append(cur)
    return [(a.strftime("%Y-%m"), b.strftime("%Y-%m")) for a, b in out]


def sade_sati(moon_sign, months):
    ph = {11: "phase 1 (12th from Moon)", 0: "phase 2 (over the Moon)", 1: "phase 3 (2nd from Moon)"}
    spans = _spans(months, lambda s, j: (s - moon_sign) % 12 in ph)
    dhaiya = _spans(months, lambda s, j: (s - moon_sign) % 12 in (3, 7))
    return {"sade_sati": spans, "dhaiya (4th / 8th from Moon)": dhaiya, "source": "tradition (gochara from the Moon)"}


def period_pulls(r, rows, today, years):
    cmax = max(abs(v["c"]) for v in rows.values()) or 1
    allp = []
    for md in r["chart"]["vimshottari"]["mahadashas"]:
        for ad in md["sub"]:
            c1, c2 = rows[md["lord"]]["c"] / cmax, rows[ad["lord"]]["c"] / cmax
            allp.append({"md": md["lord"], "ad": ad["lord"], "start": ad["start"], "end": ad["end"],
                         "pull": round(LEVELS[0] * c1 + LEVELS[1] * c2, 3),
                         "activation": round(LEVELS[0] * abs(c1) + LEVELS[1] * abs(c2), 3)})
    acts = sorted(p["activation"] for p in allp)
    cut = acts[int(0.75 * (len(acts) - 1))] if acts else 1
    now, end = today.date().isoformat(), f"{today.year + years}-12-31"
    for p in allp:
        p["switched_on"] = p["activation"] >= cut
        p["reading"] = ("good" if p["pull"] > 0.2 else "hard" if p["pull"] < -0.2 else "mixed") if p["switched_on"] else "quiet"
    return [p for p in allp if p["end"] >= now and p["start"] <= end]


def _touches(sign, planet, lagna, houses):
    hs = {(s - lagna) % 12 + 1 for s in {sign} | aspects_of(planet, sign)}
    return bool(hs & houses)


def timing_for(dmn, rows, r, today, months, cchart, years):
    d = DM.DOMAINS[dmn]
    lagna = SIGNS.index(r["chart"]["lagna"]["sign"])
    prim = {int(h) for h, w in d["houses"]["primary"].items() if w > 0}
    periods = period_pulls(r, rows, today, years)
    out = []
    for p in periods:
        if not p["switched_on"]:
            continue
        s0, e0 = p["start"][:7], p["end"][:7]
        inside = [(m, s, j) for m, s, j in months if s0 <= m.strftime("%Y-%m") <= e0]
        dt = _spans(inside, lambda s, j: _touches(s, "Saturn", lagna, prim) and _touches(j, "Jupiter", lagna, prim))
        jup = _spans(inside, lambda s, j: _touches(j, "Jupiter", lagna, prim))
        cchart.md, cchart.ad = p["md"], p["ad"]
        pr = CM.read_period(cchart)
        PV = CM.data()["period_vocab"]
        lines = [{"line": PV[e["key"]]["en"], "tone": e["tone"], "refs": [q["ref"] for q in e["rules"]], "score": e["score"],
                  "client_ok": e.get("held") is None}
                 for e in pr["all"] if e.get("held") in (None, "private theme", "past the cap") and dmn in THEME_DOM.get(e["theme"], [])]
        out.append({**p, "double_transit": dt, "jupiter_support": jup[:3], "book_period_lines": lines,
                    "strength": "narrowed by double transit" if dt else "period only"})
    return out


# ---------------------------------------------------------------- the summary
def summarise(b: BirthData, today: datetime | None = None, gender=None, years=HORIZON_YEARS) -> dict:
    today = today or datetime.now()
    on = today.date().isoformat()
    r = analyse(b, on)
    st = CLK.birth_time_stability(b)
    lagna_ok, nav_ok = st["lagna_stable"], "D9" not in st["unstable_vargas"]
    ctx = DM._context(b, on, r)
    books, bx = book_layer(r, lagna_ok, nav_ok)
    yogas, inside, reg = yoga_layer(b, on)
    kp = kp_layer(b, on)
    months = _transit_months(today, years)
    cchart = CM.Chart.from_analysis(r)
    md_now, ad_now = cchart.md, cchart.ad
    areas = []
    for dmn, d in DM.DOMAINS.items():
        mode = d.get("score_mode", "scored")
        if mode == "safety_only":
            areas.append({"domain": dmn, "en": d["en"], "mode": mode, "note": d.get("sensitive"), "client": "safety steps only"})
            continue
        dr = DM.domain_reading(b, dmn, today, gender, ctx)
        B = dr["score"]
        bk = books.get(dmn, []); ys = yogas.get(dmn, []); kv = kp.get(dmn, [])
        bsig = sum(x["signal"] for x in bk); ysig = sum(x["signal"] for x in ys)
        badj = round(W_BOOKS * math.tanh(bsig / 2), 3) if bk else 0.0
        yadj = round(W_YOGAS * math.tanh(ysig * 3), 3) if ys else 0.0
        F = round(max(-1, min(1, B + badj + yadj)), 3)
        votes = [("promise", _sgn(B))] + ([("books", _sgn(bsig))] if bk else []) + ([("yogas", _sgn(ysig, 0.01))] if ys else []) \
            + [("KP " + k["event"], _sgn(k["score"] or 0)) for k in kv if k.get("score") is not None]
        fs = _sgn(F)
        agree = sum(1 for _, v in votes if v == fs and fs != 0)
        pull_now = dr["dasha_activation"]
        # care-only areas carry no verdict, so only the running period's pull sets how soon they need care
        P = round((PRIORITY[0] * abs(F) if mode == "scored" else 0) + PRIORITY[1] * min(1, abs(pull_now)), 3)
        tier = "high" if P >= TIER[0] else "medium" if P >= TIER[1] else "low"
        en, hi = DM.W.label(F * 2)
        areas.append({
            "domain": dmn, "en": d["en"], "hi": d["hi"], "parent": d.get("parent"), "mode": mode,
            "final": F, "verdict": en if mode == "scored" else dr["verdict"], "verdict_hi": hi if mode == "scored" else dr["verdict_hi"],
            "weights": {"promise": B, "books": badj, "yogas": yadj, "book_signal": round(bsig, 3), "yoga_signal": round(ysig, 3),
                        "planet_part": dr["planet_part"], "house_part": dr["house_part"], "capacity": dr["corroboration"]["capacity"]},
            "votes": votes, "agreement": f"{agree} of {len(votes)} layers agree", "chart_confidence": dr["confidence"],
            "priority": P, "tier": tier, "pull_now": pull_now, "running": [md_now, ad_now],
            "supports": [{"planet": x["planet"], "c": x["c"], "why": x["why_relevant"][:3]} for x in dr["supports"]],
            "drivers": [{"planet": x["planet"], "c": x["c"], "why": x["why_relevant"][:3]} for x in dr["drivers"]],
            "planets": {p: {"c": v["c"], "r": v["r"], "q": v["q"], "role": v["role"]} for p, v in dr["planets"].items()},
            "patterns": [{"name": p.get("name"), "effect": p.get("effect")} for p in dr["patterns"]],
            "books": sorted(bk, key=lambda x: -abs(x["signal"])), "yogas": sorted(ys, key=lambda x: -abs(x["signal"])), "kp": kv,
            "notes": [n["why"] for n in dr["corroboration"]["notes"]], "ledger_size": len(dr["ledger"]),
            "timing": timing_for(dmn, dr["planets"], r, today, months, cchart, years),
            "client": ("never in a client copy" if dmn in CLIENT_NEVER else
                       "client copy without timing" if dmn in NO_CLIENT_TIMING else "client copy allowed through the report gates"),
            "care": d.get("sensitive")})
    # life timeline: for each coming sub-period, the scored areas it switches on, good and hard
    life = {}
    for a in areas:
        if a.get("mode") != "scored":
            continue
        for t in a["timing"]:
            k = (t["md"], t["ad"], t["start"], t["end"])
            e = life.setdefault(k, {"md": t["md"], "ad": t["ad"], "start": t["start"], "end": t["end"], "good": [], "hard": [], "mixed": []})
            e[t["reading"] if t["reading"] in ("good", "hard") else "mixed"].append((a["en"], t["pull"], bool(t["double_transit"])))
    for e in life.values():
        for k in ("good", "hard", "mixed"):
            e[k] = [x for x in sorted(e[k], key=lambda x: -abs(x[1]))]
    cchart.md, cchart.ad = md_now, ad_now
    pr_now = CM.read_period(cchart, lagna_ok, nav_ok)
    moon = SIGNS.index(next(p for p in r["chart"]["planets"] if p["name"] == "Moon")["sign"])
    import corpus_loader as C
    return {"made_on": on, "birth_time": st, "rules_used": {
                "corpus_rules": len(C.load_all()), "encoded_as_chart_conditions": len(CM.data()["rules"]),
                "book_rules_holding_for_chart": bx["matched"], "yoga_register_checked": reg.get("checked"),
                "yogas_present": len(reg["present"]), "yogas_counted_in_promise": len(inside),
                "not_machine_checked": "corpus rules that are definitions, tables, remedies, conduct or not yet encoded as conditions"},
            "running_period": {"md": md_now, "ad": ad_now, "book_lines": pr_now["client"]},
            "sade_sati": sade_sati(moon, months),
            "life_timeline": sorted(life.values(), key=lambda e: e["start"]),
            "areas": sorted(areas, key=lambda a: -a.get("priority", -1)),
            "caveat": "Structured reading from expert-prior weights. Timing windows are tentative: blind tests on about 10,000 "
                      "public life events found no timing method that beat chance. Use windows for preparation, never as dated predictions.",
            "method": "tools/summary_engine.md"}


# ---------------------------------------------------------------- markdown
def to_markdown(S: dict, name: str = "Chart") -> str:
    L = [f"# Complete summary: {name}", "", f"Made on {S['made_on']}. Astrologer view: every area, sensitive ones included. "
         "Lines marked 'never in a client copy' or 'without timing' follow the owner's report rules.", "",
         "> " + S["caveat"], ""]
    bt = S["birth_time"]
    L += ["## Gates", f"- Lagna stable within the checked minutes: {bt['lagna_stable']}. Divisional charts that shift: {', '.join(bt['unstable_vargas']) or 'none'}."]
    ru = S["rules_used"]
    L += [f"- Book rules: {ru['corpus_rules']:,} in the corpus; {ru['encoded_as_chart_conditions']:,} are encoded as chart conditions; "
          f"{ru['book_rules_holding_for_chart']} hold for this chart. The rest are definitions, tables, remedies or not yet encoded.",
          f"- Yogas: {ru['yogas_present']} present; {ru['yogas_counted_in_promise']} already counted inside the life-area model.", ""]
    rp = S["running_period"]
    L += ["## Running period", f"{rp['md']} main period, {rp['ad']} sub-period."]
    L += [f"- {l['en']} ({' · '.join(l['refs'])})" for l in rp["book_lines"]] or ["- No book period line passes the gates."]
    ss = S["sade_sati"]
    L += ["", "## Saturn from the Moon (next years)", "- Sade sati: " + ("; ".join(f"{a} to {b}" for a, b in ss["sade_sati"]) or "none in the horizon"),
          "- Dhaiya: " + ("; ".join(f"{a} to {b}" for a, b in ss["dhaiya (4th / 8th from Moon)"]) or "none"), ""]
    L += ["## Life timeline (tentative)", "Each coming sub-period with the areas it switches on (scored areas only; * = Saturn and Jupiter both touch the area's main house inside the period).", "",
          "| Period | Dates | Good | Hard | Mixed |", "|---|---|---|---|---|"]
    fmt = lambda xs: ", ".join(f"{n}{'*' if dt else ''}" for n, _, dt in xs[:6]) + (f" +{len(xs) - 6}" if len(xs) > 6 else "") or "-"
    for e in S["life_timeline"]:
        L.append(f"| {e['md']}-{e['ad']} | {e['start']} to {e['end']} | {fmt(e['good'])} | {fmt(e['hard'])} | {fmt(e['mixed'])} |")
    L += ["", "## Priorities", "| Area | Final effect | Priority | Agreement | Client |", "|---|---|---|---|---|"]
    for a in S["areas"]:
        if a["mode"] == "safety_only":
            continue
        L.append(f"| {a['en']} | {a['verdict']} ({a['final']:+.2f}) | {a['tier']} ({a['priority']:.2f}) | {a['agreement']} | {a['client']} |")
    L.append("")
    for a in S["areas"]:
        L += [f"## {a['en']}"]
        if a["mode"] == "safety_only":
            L += [f"Safety first, not read from the chart. {a['note']}", ""]; continue
        w = a["weights"]
        L += [f"**Final effect:** {a['verdict']} ({a['final']:+.2f}). **Priority:** {a['tier']} ({a['priority']:.2f}); running-period pull {a['pull_now']:+.2f}. "
              f"**Agreement:** {a['agreement']}; chart signals agree {a['chart_confidence']}. **Client:** {a['client']}.", ""]
        if a.get("care"):
            L += [f"Care rule: {a['care']}.", ""]
        L += ["| Layer | Value | Note |", "|---|---|---|",
              f"| 1 Promise (planets {w['planet_part']:+.2f}, houses {w['house_part']:+.2f}, capacity x{w['capacity']}) | {w['promise']:+.3f} | base |",
              f"| 2 Books (signal {w['book_signal']:+.2f}) | {w['books']:+.3f} | at most ±{W_BOOKS} |",
              f"| 3 Yogas (signal {w['yoga_signal']:+.2f}) | {w['yogas']:+.3f} | at most ±{W_YOGAS} |",
              "| 4 Votes | " + ", ".join(f"{k} {'+' if v > 0 else '-' if v < 0 else '0'}" for k, v in a["votes"]) + " | direction only |", ""]
        if a["supports"]:
            L.append("- Helps: " + "; ".join(f"{s['planet']} ({s['c']:+.2f}: {', '.join(s['why'])})" for s in a["supports"]))
        if a["drivers"]:
            L.append("- Presses: " + "; ".join(f"{s['planet']} ({s['c']:+.2f}: {', '.join(s['why'])})" for s in a["drivers"]))
        for p in a["patterns"]:
            L.append(f"- Pattern: {p['name']} ({p['effect']})")
        for x in a["books"]:
            L.append(f"- Books ({len(x['books'])} agree, {x['tone']}): {x['line']} [{' · '.join(x['refs'])}]" + ("" if x["client_ok"] else " (astrologer only)"))
        for y in a["yogas"]:
            L.append(f"- Yoga {y['name']} ({y['kind']}, base rate {y['base_rate']}%, signal {y['signal']:+.3f}): {y['why']} [{y['source']}]"
                     + (f" conflicts with {y['conflict']}, not scored" if y["conflict"] else ""))
        for k in a["kp"]:
            L.append(f"- KP {k['event']}: {k['verdict']} (cusp sub-lord {k['cusp_sub_lord']})")
        for n in a["notes"]:
            L.append(f"- Note: {n}")
        if a["timing"]:
            L += ["", "Tentative windows (switched-on periods)" + (" (astrologer only)" if a["domain"] in NO_CLIENT_TIMING else "") + ":"]
            for t in a["timing"]:
                L.append(f"- {t['md']}-{t['ad']} {t['start']} to {t['end']}: {t['reading']} (pull {t['pull']:+.2f}); "
                         + (f"double transit {', '.join(f'{x}–{y}' for x, y in t['double_transit'])}" if t["double_transit"] else "no double transit")
                         + "".join(f"; books: {l['line']}" for l in t["book_period_lines"][:2]))
        L.append("")
    return "\n".join(L)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Exhaustive summary of one chart (astrologer view)")
    ap.add_argument("--date"); ap.add_argument("--time"); ap.add_argument("--lat", type=float); ap.add_argument("--lon", type=float)
    ap.add_argument("--tz", type=float, default=5.5); ap.add_argument("--today"); ap.add_argument("--name", default="Chart")
    ap.add_argument("--gender"); ap.add_argument("--json"); ap.add_argument("--md")
    a = ap.parse_args()
    y, m, d = map(int, a.date.split("-")); hh, mm = map(int, a.time.split(":"))
    S = summarise(BirthData(y, m, d, hh, mm, a.tz, a.lat, a.lon), datetime.fromisoformat(a.today) if a.today else None, a.gender)
    if a.json:
        json.dump(S, open(a.json, "w"), ensure_ascii=False, indent=1, default=str)
    md = to_markdown(S, a.name)
    if a.md:
        open(a.md, "w").write(md)
    else:
        print(md)
