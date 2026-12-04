"""
Life plan: turns a client's problems into a ranked plan across every part of their life.

For each problem (life area):
  1 Do first      the real-world steps for that problem, research or professional practice first
  2 Live by       chart-specific guidance across the 20 life dimensions (name, thoughts, speech,
                  habits, food, money, things owned, home, clothes, people, giving, worship ...)
                  for the planets pressing on the area and the one helping it
  3 Practice      at most two devotional practices
  4 Optional      folk-tradition items, clearly marked, ranked last
Then one whole-life plan merges all problems: one or two lines per dimension, best first.

Ranking (every number is an expert prior, stated in DOMAIN_MODEL.md):
  value = need x dimension_weight(area, dimension) x evidence_weight x cost_weight
  need  = the planet's share of the pressure (or support) in that area, x1.2 if it runs in the dasha
  evidence_weight: A 1.0 > S 0.9 > B 0.75 > C 0.5 > D 0.3 (+0.05 when research and text agree)
Safety: a planet that helps the chart never gets 'calm' items (giving away its things);
'strengthen' items (its colour, its metal) go only to a weak helpful planet; gems are never here.
"""
from __future__ import annotations

import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from domain_model import DOMAINS, domain_reading, action_for, _context, _chain   # noqa: E402

RULES = os.path.join(os.path.dirname(__file__), "..", "rules")
CAT = json.load(open(os.path.join(RULES, "remedy_catalog.json"), encoding="utf-8"))
EV, TIER_W, COST_W = CAT["evidence"], CAT["_meta"]["tiers"], {int(k): v for k, v in CAT["_meta"]["costs"].items()}
DIM_EN = {d[0]: d[1] for d in CAT["_meta"]["dimensions"]}
DIM_HI = {d[0]: d[2] for d in CAT["_meta"]["dimensions"]}
DIM_ORDER = [d[0] for d in CAT["_meta"]["dimensions"]]


def _group(area):
    for g, areas in CAT["groups"].items():
        if area in areas:
            return g
    return "mind_learning"


def dim_weight(area, dim):
    return CAT["dim_weight"][_group(area)].get(dim, 0.4)


def _tier_for(k, area):
    """a research source counts at full strength only for the kind of problem it measured"""
    t = EV[k]["tier"]
    o = EV[k].get("outcomes")
    if t in "AS" and o and o != "*" and area and _group(area) not in o.split():
        return "B"
    return t


def ev_weight(keys, area=None, mech=False):
    tiers = [_tier_for(k, area) for k in keys]
    if mech:
        tiers = ["B" if t in "AS" else t for t in tiers]
    best = max(TIER_W[t] for t in tiers)
    both = any(t in "ASB" for t in tiers) and any(t in "CD" for t in tiers)
    return min(1.0, best + (0.05 if both else 0.0))


def tier(keys, area=None, mech=False):
    ts = [_tier_for(k, area) for k in keys]
    if mech:
        ts = ["B" if t in "AS" else t for t in ts]
    return max(ts, key=lambda t: TIER_W[t])


def allowed_directions(act, daan_ok):
    if act.startswith("calm"):
        return {"calm", "both"} if daan_ok else {"both"}
    if act.startswith("strengthen"):
        return {"strengthen", "both"}
    return {"both"}                      # protect / neutral: conduct only


def area_plan(b, area, today, gender=None, ctx=None):
    ctx = ctx or _context(b, today.date().isoformat())
    r = domain_reading(b, area, today, gender, ctx)
    rows = r["planets"]
    active = set(c["lord"] for c in _chain(ctx, b, today))
    focus = [(x["planet"], "pressure") for x in r["drivers"][:2]] + [(x["planet"], "support") for x in r["supports"][:1]]
    mx = max([abs(rows[p]["c"]) for p, _ in focus] or [1]) or 1

    do_first = []
    for a in CAT["area_actions"].get(area, []):
        w = ev_weight(a["evidence"], area) * COST_W[a["cost"]]
        do_first.append(dict(text=a["text"], how=a["how"], dim=a["dim"], tier=tier(a["evidence"], area),
                             evidence=a["evidence"], value=round(1.5 * w, 3), planet=None, role="area"))
    do_first.sort(key=lambda x: -x["value"])

    scored = []
    for p, role in focus:
        act, gem_ok, daan_ok = action_for(p, rows, ctx)
        dirs = allowed_directions(act, daan_ok) if role == "pressure" else ({"strengthen", "both"} if act.startswith("strengthen") else {"both"})
        need = abs(rows[p]["c"]) / mx * (1.2 if p in active else 1.0) * (1.0 if role == "pressure" else 0.6)
        for e in CAT["planet_entries"]:
            if e["planet"] != p or e["direction"] not in dirs:
                continue
            mech = e.get("mechanism_only", False)
            v = need * dim_weight(area, e["dim"]) * ev_weight(e["evidence"], area, mech) * COST_W[e["cost"]]
            scored.append(dict(text=e["text"], how=e["how"], dim=e["dim"], tier=tier(e["evidence"], area, mech), evidence=e["evidence"],
                               value=round(v, 3), planet=p, role=role, action=act, safety=e.get("safety", "")))
    scored.sort(key=lambda x: -x["value"])

    def _words(t):
        return set(w.strip(".,;:()").lower() for w in t.split() if len(w) > 3)
    first = [_words(x["text"]) for x in do_first[:3]]
    live_by, practice, optional, seen_dim = [], [], [], {}
    for s in scored:
        w = _words(s["text"])
        if any(len(w & f) / max(1, min(len(w), len(f))) > 0.5 for f in first):
            continue                       # already said in "do first"
        if s["tier"] == "D":
            if len(optional) < 3:
                optional.append(s)
            continue
        if s["dim"] == "worship":
            if len(practice) < 2:
                practice.append(s)
            continue
        if seen_dim.get(s["dim"], 0) >= 1 or len(live_by) >= 8:
            continue
        seen_dim[s["dim"]] = seen_dim.get(s["dim"], 0) + 1
        live_by.append(s)
    return {"area": area, "title": DOMAINS[area]["en"], "score": r["score"], "do_first": do_first[:3],
            "live_by": live_by, "practice": practice, "optional": optional,
            "planets": [{"planet": p, "role": role, "action": action_for(p, rows, ctx)[0]} for p, role in focus],
            "avoid": r["plan"]["avoid"], "all_scored": scored}


def life_plan(b, areas, today, gender=None, weights=None):
    """one plan across all the client's problems: per dimension, the best one or two lines"""
    ctx = _context(b, today.date().isoformat())
    weights = weights or {a: len(areas) - i for i, a in enumerate(areas)}
    tot = sum(weights.values()) or 1
    per_area = [area_plan(b, a, today, gender, ctx) for a in areas]
    pool = {}
    for ap in per_area:
        w = weights[ap["area"]] / tot
        for s in ap["all_scored"] + ap["do_first"]:
            key = (s["text"], s.get("planet"))
            e = pool.setdefault(key, dict(s, value=0.0, areas=[]))
            e["value"] += s["value"] * w
            e["areas"].append(ap["area"])
    by_dim = {}
    for e in sorted(pool.values(), key=lambda x: -x["value"]):
        if e["tier"] == "D":
            continue
        lst = by_dim.setdefault(e["dim"], [])
        if len(lst) < 2:
            lst.append(e)
    dims = sorted(by_dim, key=lambda d: -by_dim[d][0]["value"])
    used = sorted({k for ap in per_area for x in ap["do_first"] + ap["live_by"] + ap["practice"] + ap["optional"] for k in x["evidence"]})
    return {"areas": per_area,
            "by_dimension": [{"dim": d, "en": DIM_EN[d], "hi": DIM_HI[d], "items": by_dim[d]} for d in dims],
            "dimensions_covered": len(dims), "dimensions_total": len(DIM_ORDER),
            "evidence_used": {k: EV[k] for k in used}}
