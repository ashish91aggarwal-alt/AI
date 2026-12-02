"""
Weigh ANY remedy (ours or another astrologer's) for a person and a purpose.

remedy text -> ingredients (action, substance, recipient, tree, gem, metal,
finger, day) -> planet vector (each ingredient weighted by its source tier)
-> value for THIS chart and THIS problem:
   pacify     helps against planets harming the problem, mildly hurts helpers
   propitiate (worship, mantra, planting) helps blockers, mildly helps weak helpers, never harms
   strengthen (gems) helps weak helpers; harms if the planet is harmful/gated
-> score out of 100 against the best remedy our planner finds for the same
   problem (100 = as good as our best; negative = works against the person).
"""
from __future__ import annotations

import os
import re
import sys
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "rules"))
sys.path.insert(0, os.path.dirname(__file__))

from analysis import analyse
from chart import BirthData, SIGNS
from daily import dasha_at
from solver import relevance
from problems import PROBLEMS, detect_problem
import remedy_ontology as O
import weights as W

ACTION_WORDS = {"plant": ["plant", "lagana", "lagaye", "ped", "tree"],
                "feed": ["feed", "khilana", "khilaye", "khila"],
                "donate": ["donate", "daan", "dena"],
                "wear": ["wear", "ring", "pehen", "pendant", "anguthi"],
                "chant": ["chant", "jaap", "japa", "mantra"],
                "worship": ["worship", "puja", "pooja"],
                "flow": ["flow", "bahana", "pravahit"],
                "fast": ["fast", "vrat", "upvas"],
                "water": ["water the", "jal chadha"],
                "keep": ["keep", "rakh", "paas", "near"],
                "offer": ["offer", "give mustard", "chadha", "abhishek"],
                "visit": ["visit", "jaana", "darshan"]}


def _find(text, table):
    out = []
    for k in sorted(table, key=len, reverse=True):
        if re.search(r"\b" + re.escape(k) + r"\b", text):
            out.append(k)
            text = text.replace(k, " ")
    return out


def parse(text: str) -> dict:
    t = text.lower()
    acts = [a for a, ws in ACTION_WORDS.items() if any(w in t for w in ws)]
    gems = _find(t, O.GEM)
    if gems and "wear" not in acts:
        acts.append("wear")
    subs = _find(t, O.SUBSTANCE)
    if gems:   # in a ring the metal is the setting, judged as fit, not as a separate remedy
        subs = [x for x in subs if x not in ("gold", "silver", "copper", "iron")]
    return {"actions": acts, "substances": subs, "recipients": _find(t, O.RECIPIENT),
            "trees": _find(t, O.TREE), "gems": gems,
            "metals": [m for m in ("gold", "silver", "copper", "iron", "platinum", "panchdhatu") if m in t],
            "fingers": [f for f in O.FINGER if f"{f} finger" in t],
            "days": [O.DAY[d] for d in O.DAY if d in t],
            "symbols": _find(t, O.SYMBOL),
            "mantras": sorted({pl for k, pl in O.BEEJA.items() if k in t})}


def planet_vector(p: dict):
    parts, why = [], []
    for k in p["substances"]:
        v, tier, src = O.SUBSTANCE[k]; parts.append((v, tier)); why.append(f"{k} -> {v} [{tier}: {src}]")
    for k in p["recipients"]:
        v, tier, src = O.RECIPIENT[k]; parts.append((v, tier)); why.append(f"{k} -> {v} [{tier}: {src}]")
    for k in p["trees"]:
        v, tier, src = O.TREE[k]; parts.append((v, tier)); why.append(f"{k} -> {v} [{tier}: {src}]")
    for k in p["gems"]:
        pl, sub = O.GEM[k]; parts.append(({pl: 1.0}, "B"))
        why.append(f"{k} -> {pl}{' (substitute stone, potency x' + str(O.SUBSTITUTE_POTENCY) + ')' if sub else ''} [B]")
    for k in p.get("symbols", []):
        v, tier, src = O.SYMBOL[k]; parts.append((v, tier)); why.append(f"{k} -> {v} [{tier}: {src}]")
    for pl in p.get("mantras", []):
        parts.append(({pl: 1.0}, "A")); why.append(f"beeja mantra -> {pl} [A: graha mantra; BPHS 84 japa count]")
    for d in p["days"]:
        parts.append(({d: 1.0}, "A")); why.append(f"day -> {d} [A: weekday lord]")
    vec, tot = {}, 0.0
    for v, tier in parts:
        w = W.TIER[tier]
        for pl, x in v.items():
            vec[pl] = vec.get(pl, 0) + w * x
        tot += w
    vec = {k: v / tot for k, v in vec.items()} if tot else {}
    tier_avg = sum(W.TIER[t] for _, t in parts) / len(parts) if parts else 0
    return vec, why, tier_avg


def evaluate(b: BirthData, remedy_text: str, purpose: str | None, today: datetime) -> dict:
    p = parse(remedy_text)
    vec, why, tier_avg = planet_vector(p)
    pid = purpose if purpose in PROBLEMS else (detect_problem(purpose or remedy_text) or [None])[0]
    if not pid:
        return {"remedy": remedy_text, "error": "purpose not recognised", "parsed": p}
    prob = PROBLEMS[pid]
    on = today.date().isoformat()
    r = analyse(b, on)
    P = r["planets"]
    ch = r["chart"]
    asc = SIGNS.index(ch["lagna"]["sign"])
    sign_of = {x["name"]: int(x["longitude"] // 30) for x in ch["planets"]}
    nm = next(x for x in ch["planets"] if x["name"] == "Moon")["longitude"]
    active = {c["lord"] for c in dasha_at(nm, b.utc(), today, 3)}
    eff, rel = {}, {}
    for pl in P:
        rel[pl], _ = relevance(pl, P, sign_of, asc, prob)
        eff[pl] = rel[pl] * P[pl]["E"] * (1.5 if pl in active else 1.0)
    acts = p["actions"] or ["donate"]
    if p.get("mantras"):
        acts = ["chant"] + acts
    mode, efficacy = O.ACTION.get(acts[0] if acts[0] != "water" else "water", ("pacify", 0.75))
    if p["gems"]:
        mode, efficacy = O.ACTION["wear"]
    blocked = {(x["planet"], x["kind"]) for x in r["remedies"]["blocked"]}
    potency, fit, notes = 1.0, 1.0, []
    for g in p["gems"]:
        pl, sub = O.GEM[g]
        if sub:
            potency = O.SUBSTITUTE_POTENCY
        for m in p["metals"]:
            if m not in O.METAL_FIT[pl]:
                fit *= 0.85; notes.append(f"{m} is not the usual metal for {pl}")
        for f in p["fingers"]:
            if pl not in O.FINGER[f]:
                fit *= 0.85; notes.append(f"{f} finger is not the usual finger for {pl}")
        if not p["fingers"]:
            notes.append(f"finger not specified: {pl} is usually worn on the {' or '.join(k for k, v in O.FINGER.items() if pl in v)} finger")
    if p["days"] and vec and max(vec, key=vec.get) in p["days"]:
        fit *= 1.1
    benefit, per = 0.0, {}
    for pl, share in vec.items():
        e = eff.get(pl, 0.0)
        if mode == "pacify":
            b_ = abs(e) if e < 0 else -0.5 * e
        elif mode == "propitiate":
            b_ = abs(e) if e < 0 else 0.5 * e * max(0.2, 1.3 - P[pl]["S"])
        else:  # strengthen
            if (pl, "gemstone") in blocked or P[pl]["F"] < W.REMEDY["gem_min_F"]:
                b_ = -abs(e) - 0.3 * rel.get(pl, 0)
                notes.append(f"strengthening {pl} goes against this chart (gate)")
            else:
                b_ = max(0.0, e) * max(0.3, 1.4 - P[pl]["S"])
        per[pl] = round(share * b_, 3)
        benefit += share * b_
    # source confidence counts: a remedy known only from weak/conflicting sources
    # is worth less than the same remedy from a classical text
    raw = benefit * efficacy * potency * fit * (tier_avg or 0.4)
    # best our planner can do for the same problem, same units
    cands = []
    for pl in P:
        e = eff[pl]
        if e < 0:
            cands.append(abs(e) * O.ACTION["mantra"][1])
        elif P[pl]["F"] >= W.REMEDY["gem_min_F"] and (pl, "gemstone") not in blocked:
            cands.append(e * max(0.3, 1.4 - P[pl]["S"]) * O.ACTION["wear"][1])
    best = max(cands + [0.1])
    score = max(-100, min(100, round(100 * raw / best)))
    blockers = sorted([pl for pl in eff if eff[pl] < -0.15], key=lambda x: eff[x])
    top = blockers[0] if blockers else None
    verdict = ("strong fit" if score >= 70 else "useful" if score >= 40 else
               "weak fit" if score >= 10 else "little effect" if score >= -10 else "works against you")
    return {"remedy": remedy_text, "purpose": pid, "purpose_en": prob["en"], "parsed": p,
            "planet_vector": {k: round(v, 3) for k, v in vec.items()}, "mode": mode,
            "ingredients_trace": why, "source_tier_avg": round(tier_avg, 2),
            "per_planet_benefit": per, "potency": potency, "fit": round(fit, 3),
            "score_out_of_100": score, "verdict": verdict,
            "root_blocker_for_purpose": top,
            "addresses_root_blocker": bool(top and vec.get(top, 0) > 0.2),
            "running_periods": sorted(active), "notes": notes,
            "confidence": "high" if tier_avg >= 0.9 else "medium" if tier_avg >= 0.65 else "low"}


def eval_report(ev: dict) -> str:
    if "error" in ev:
        return f"{ev['remedy']}: {ev['error']}"
    L = [f"REMEDY: {ev['remedy']}  (purpose: {ev['purpose_en']})",
         f"  SCORE: {ev['score_out_of_100']}/100 - {ev['verdict']}",
         f"  acts on: {ev['planet_vector']} as '{ev['mode']}'",
         f"  per-planet benefit for this purpose: {ev['per_planet_benefit']}",
         f"  main planet behind this problem now: {ev['root_blocker_for_purpose']} -> "
         f"{'addressed' if ev['addresses_root_blocker'] else 'NOT addressed'}",
         f"  source strength (1.0 classical .. 0.4 popular): {ev['source_tier_avg']} -> confidence {ev['confidence']}"]
    for w in ev["ingredients_trace"]:
        L.append(f"   - {w}")
    for n in ev["notes"]:
        L.append(f"   ! {n}")
    return "\n".join(L)
