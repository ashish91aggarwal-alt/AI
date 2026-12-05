"""
Life plan: turns a client's problems into a ranked plan across every part of their life.
Rebuilt after the Dec 2026 review (ChatGPT 5.7/10, Gemini attribution check).

Order is fixed, never a single multiplied score (so tradition can never outrank research):
  0 Must know     safety lines that are never ranked away (crisis line, doctor first, abuse, money limits)
  1 Do first      real-world steps for the problem: research (A) > professional standard (S) >
                  related research (B) > classical (C) > practical advice (P)
  2 Live by       chart-linked conduct across life dimensions, practical kind only, one per dimension
  3 Practice      at most two devotional practices (stotras), pressure planets first
  4 Optional      symbolic and folk items (colours, metals, planet-day offerings, beej mantra with a teacher)
Then a whole-life plan built ONLY from what was chosen above, plus four universal dimensions,
and a short "start with these" list (3 steps, up to 5 habits, up to 2 practices).

Evidence: a study gives credit only when it tested this very practice for this kind of problem;
otherwise the entry stands on its classical or practical basis. The planetary link is never
called "research-backed": research is about the practice, not the planet.
Within a section the key is (evidence tier, -need x dimension weight, cost). need is absolute:
min(1, |planet contribution| / 0.6), x1.2 if the planet runs in the dasha.
"""
from __future__ import annotations

import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "rules"))
import remedy_catalog as C                                                   # noqa: E402
import lal_kitab as LKB                                                      # noqa: E402
from domain_model import DOMAINS, domain_reading, action_for, _context, _chain   # noqa: E402

EV = C.EVIDENCE
CAT = {"planet_entries": C.PLANET_ENTRIES, "area_actions": C.AREA_ACTIONS}   # kept for tests
DIM_EN = {d[0]: d[1] for d in C.DIMENSIONS}
DIM_HI = {d[0]: d[2] for d in C.DIMENSIONS}
DIM_ORDER = [d[0] for d in C.DIMENSIONS]
RANK = {t: i for i, t in enumerate(C.TIER_ORDER)}


def _group(area):
    return C.group_of(area)


def dim_weight(area, dim):
    return C.dim_weight(area, dim)


def credited_tier(keys, area, research_keys=None):
    """best tier that actually applies: research only for its measured outcome group"""
    g = _group(area)
    best = "D"
    for k in keys:
        t = EV[k]["tier"]
        if t in "ASB":
            if research_keys is not None and k not in research_keys:
                continue
            o = EV[k].get("outcomes", "*")
            if o != "*" and g not in o.split():
                continue
        if RANK[t] < RANK[best]:
            best = t
    if best == "D" and not any(EV[k]["tier"] == "D" for k in keys):
        best = "P"                       # a practical step whose study measured something else
    return best


def allowed_directions(act, daan_ok):
    if act.startswith("calm"):
        return {"calm", "both"} if daan_ok else {"both"}
    if act.startswith("strengthen"):
        return {"strengthen", "both"}
    return {"both"}


def _must(area):
    m = C.MANDATORY
    out = []
    if area in m:
        out.append(m[area])
    g = _group(area)
    if g == "relations":
        out.append(m["relations"])
    if g == "money":
        out.append(m["money"])
    return out


CAREER_AREAS = {"career_job", "business", "money_income", "entrepreneurship", "leadership", "sales_negotiation",
                "purpose_meaning", "general", "self_personality", "status_reputation"}


def area_plan(b, area, today, gender=None, ctx=None):
    ctx = ctx or _context(b, today.date().isoformat())
    r = domain_reading(b, area, today, gender, ctx)
    rows = r["planets"]
    active = set(c["lord"] for c in _chain(ctx, b, today))
    focus = [(x["planet"], "pressure") for x in r["drivers"][:2]] + [(x["planet"], "support") for x in r["supports"][:1]]

    do_first = []
    for a in C.AREA_ACTIONS.get(area, []):
        t = credited_tier(a["evidence"], area)
        do_first.append(dict(id="area_" + area + "_" + str(len(do_first)), text=a["text"], how=a["how"], dim=a["dim"],
                             tier=t, evidence=a["evidence"], cost=a["cost"], planet=None, role="area", kind="practical"))
    do_first.sort(key=lambda x: (RANK[x["tier"]], x["cost"]))

    cands = []
    for p, role in focus:
        act, gem_ok, daan_ok = action_for(p, rows, ctx)
        dirs = allowed_directions(act, daan_ok) if role == "pressure" else ({"strengthen", "both"} if act.startswith("strengthen") else {"both"})
        need = min(1.0, abs(rows[p]["c"]) / 0.6) * (1.2 if p in active else 1.0) * (1.0 if role == "pressure" else 0.7)
        for e in C.PLANET_ENTRIES:
            if e["planet"] != p or e["direction"] not in dirs:
                continue
            if e["text"].startswith("Worth exploring") and area not in CAREER_AREAS:
                continue                                  # career ideas only where the question is about work or income
            t = credited_tier(e["evidence"], area, e["research"])
            cands.append(dict(id=e["id"], text=e["text"], how=e["how"], dim=e["dim"], tier=t, evidence=e["evidence"],
                              cost=e["cost"], planet=p, role=role, action=act, kind=e["kind"], safety=e.get("safety", ""), direction=e["direction"],
                              rel=round(need * dim_weight(area, e["dim"]), 3)))
    key = lambda x: (RANK[x["tier"]], -x["rel"], x["cost"])
    first_dims = {x["dim"] for x in do_first[:3]}

    live_by, seen = [], set()
    for x in sorted([c for c in cands if c["kind"] == "practical"], key=key):
        if x["dim"] in seen or x["dim"] in first_dims or len(live_by) >= 6:
            continue
        seen.add(x["dim"])
        live_by.append(x)
    practice, pl = [], set()
    for x in sorted([c for c in cands if c["kind"] == "devotional"], key=lambda x: (x["role"] != "pressure", -x["rel"])):
        if x["planet"] in pl or len(practice) >= 2:
            continue
        pl.add(x["planet"])
        practice.append(x)
    optional = []
    for x in sorted([c for c in cands if c["kind"] in ("tradition", "teacher")], key=lambda x: (-x["rel"], x["cost"])):
        if len(optional) >= 3 or any(o["dim"] == x["dim"] and o["planet"] == x["planet"] for o in optional):
            continue
        if x["kind"] == "teacher":
            x = dict(x, text=x["text"] + " (traditionally learned from a teacher)")
        optional.append(x)
    # Lal Kitab house remedies: only for a planet this area is calming, for the house it sits in
    lal_kitab = []
    for p, role in focus:
        act = action_for(p, rows, ctx)[0]
        if role != "pressure" or not act.startswith("calm"):
            continue
        h = rows[p]["house"]
        for i, t in enumerate(LKB.remedies(p, h)[:2]):
            cost = 2 if "gold" in t.lower() else 1 if re.search(r"silver|give|copper|ghee|almond", t.lower()) else 0
            lal_kitab.append(dict(id=f"lk_{p}_{h}_{i}", text=t, how="", dim="giving" if t.lower().startswith("give") else "conduct",
                                  tier="D", evidence=["lal_kitab"], cost=cost, planet=p, role=role, action=act, kind="tradition",
                                  direction="calm", lk_house=h, rel=0.0))
    eligible = sorted([c for c in cands if c["kind"] == "practical"], key=key)
    return {"area": area, "title": DOMAINS[area]["en"], "score": r["score"], "must": _must(area), "eligible": eligible,
            "do_first": do_first[:3], "live_by": live_by, "practice": practice, "optional": optional, "lal_kitab": lal_kitab[:3],
            "planets": [{"planet": p, "role": role, "action": action_for(p, rows, ctx)[0]} for p, role in focus],
            "avoid": r["plan"]["avoid"]}


def life_plan(b, areas, today, gender=None, weights=None):
    """one plan across all problems, built only from what each area plan already chose"""
    ctx = _context(b, today.date().isoformat())
    weights = weights or {a: 1.0 for a in areas}                 # equal unless the client says otherwise
    per_area = [area_plan(b, a, today, gender, ctx) for a in areas]
    pool = {}
    for ap in per_area:
        w = weights.get(ap["area"], 1.0)
        for x in ap["do_first"] + ap["live_by"]:
            e = pool.setdefault(x["id"], dict(x, weight=0.0, areas=[]))
            e["weight"] += w
            e["areas"].append(ap["area"])
            if RANK[x["tier"]] < RANK[e["tier"]]:
                e["tier"] = x["tier"]
    by_dim = {}
    for e in sorted(pool.values(), key=lambda x: (RANK[x["tier"]], -x["weight"], -x.get("rel", 1))):
        lst = by_dim.setdefault(e["dim"], [])
        if len(lst) < 2:
            lst.append(e)
    # every other part of life gets its best eligible line from the same safe candidates (reference, not homework)
    for ap in per_area:
        for x in ap["eligible"]:
            if x["dim"] not in by_dim:
                by_dim[x["dim"]] = [dict(x, weight=0.0, areas=[ap["area"]])]
    if "worship" not in by_dim:
        wp = [x for ap in per_area for x in ap["practice"]]
        if wp:
            by_dim["worship"] = [dict(x, weight=0.0, areas=[]) for x in wp[:2]]
    for u in C.UNIVERSAL:
        by_dim.setdefault(u["dim"], []).append(dict(u, tier=credited_tier(u["evidence"], areas[0]), how="", planet=None))
    dims = [d for d in DIM_ORDER if d in by_dim]
    lorder = [k for k, _, _ in C.LAYERS]
    dims.sort(key=lambda d: (lorder.index(C.LAYER_OF.get(d, "growth")), RANK[by_dim[d][0]["tier"]]))

    start = sorted(pool.values(), key=lambda x: (x["role"] != "area", RANK[x["tier"]], -x["weight"]))
    steps = []                                   # the best real-world step of each problem first
    for ap in per_area:
        if ap["do_first"] and len(steps) < max(3, min(4, len(per_area))):
            steps.append(pool[ap["do_first"][0]["id"]])
    for x in start:
        if x["role"] == "area" and x not in steps and len(steps) < 3:
            steps.append(x)
    def _w(t):
        return set(w.strip(".,;:()").lower() for w in t.split() if len(w) > 3)
    habits = []
    for x in start:
        if x["role"] == "area" or len(habits) >= 5:
            continue
        if any(len(_w(x["text"]) & _w(y["text"])) / max(1, min(len(_w(x["text"])), len(_w(y["text"])))) > 0.4
               for y in steps + habits):
            continue                          # same advice already in the list
        habits.append(x)
    practices, seen = [], set()
    for ap in per_area:
        for x in ap["practice"]:
            if x["id"] not in seen and len(practices) < 2:
                seen.add(x["id"])
                practices.append(x)
    musts = []
    for ap in per_area:
        for m in ap["must"]:
            if m not in musts:
                musts.append(m)

    shown = [(x, ap["area"]) for ap in per_area for x in ap["do_first"] + ap["live_by"] + ap["practice"] + ap["optional"]]
    used = sorted({k for x, a in shown for k in x["evidence"] if EV[k]["tier"] in "AB" and credited_tier([k], a) in "AB"})
    return {"areas": per_area, "area_keys": [ap["area"] for ap in per_area], "must": musts,
            "start_with": {"steps": steps, "habits": habits, "practices": practices},
            "by_dimension": [{"dim": d, "en": DIM_EN[d], "hi": DIM_HI[d], "layer": C.LAYER_OF.get(d, "growth"),
                              "layer_en": {k: n for k, n, _ in C.LAYERS}[C.LAYER_OF.get(d, "growth")], "items": by_dim[d]} for d in dims],
            "dimensions_covered": len(dims), "dimensions_total": len(DIM_ORDER),
            "evidence_used": {k: EV[k] for k in used}}
