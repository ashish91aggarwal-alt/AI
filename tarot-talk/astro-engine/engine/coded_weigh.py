"""Weights, agreement and conflict -> fallback for the coded corpus rules (rules/coded/*.json).

Owner, 16 Dec 2026: "there should not be any conflict. If there is a conflict, then we go to fallback."
Nothing is dropped. When rules that fire for a chart disagree on one trait (one says +, one says -), the side
with the larger score is the primary reading and the other side is kept as the fallback, in order, with its
rule ids, so a reader can try it if the primary does not fit the client's life.

Score of one rule = coder weight x book tier x agreement x specificity
  - book tier: A 1.0, B 0.8, C 0.6 (the corpus tier of the rule)
  - agreement: the same condition and the same trait and tone in other book families: 1 + 0.25 per extra
    family, capped at 2
  - specificity: 1 + 0.1 per extra atom (a narrow rule outranks a broad one, as the commentators read it),
    capped at 1.5
Static conflicts (same condition, same trait, opposite tone) are listed by build_conflicts() in
rules/coded_conflicts.json; they are resolved the same way.
"""
import glob
import json
import os
import re
from collections import defaultdict
from functools import lru_cache

import coded_eval as ce
from classical_match import family

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "rules")
TIER_W = {"A": 1.0, "B": 0.8, "C": 0.6}
CONFLICTS = os.path.join(ROOT, "coded_conflicts.json")
BASE = os.path.join(ROOT, "coded_base_rate.json")


@lru_cache(maxsize=1)
def corpus_meta():
    """rule id -> (tier, book family, ref)."""
    out = {}
    for f in glob.glob(os.path.join(ROOT, "corpus", "*.json")):
        stem = os.path.basename(f)[:-5]
        fam = family(stem)
        if fam == stem:
            fam = re.sub(r"_(?:[a-z]|w\d+[a-z]?|\d+)$", "", stem)
        d = json.load(open(f))
        for r in (d["rules"] if isinstance(d, dict) else d):
            out[r["id"]] = (r.get("tier") or "B", fam, r.get("ref", ""))
    return out


def base_id(i):
    return i.split("#")[0]


def canon(cond):
    return json.dumps(cond, sort_keys=True)


def n_atoms(cond):
    if isinstance(cond, list):
        return sum(n_atoms(a) for a in cond)
    if isinstance(cond, dict):
        if len(cond) == 1:
            (k, v), = cond.items()
            if k in ("any",):
                return min((n_atoms(b) for b in v), default=1)
            if k in ("all",):
                return n_atoms(v)
            if k == "not":
                return 1
            return 1
        return len(cond)
    return 1


def traits_of(e):
    t = list(e.get("traits") or [])
    eff = e.get("effect")
    if isinstance(eff, dict) and eff.get("key"):
        t.append(eff)
    if e.get("domain") == "prashna" and e.get("value"):
        tone = {"yes": "+", "no": "-"}.get(e.get("verdict"), "~")
        t.append({"key": "q:" + str(e.get("qtype")) + ":" + str(e.get("value") if e.get("verdict") == "key" else "outcome"), "tone": tone})
    return [x for x in t if isinstance(x, dict) and x.get("key") and x.get("tone") in ("+", "-", "~")]


@lru_cache(maxsize=1)
def agreement():
    """(domain, cond, key, tone) -> set of book families stating it."""
    ag = defaultdict(set)
    meta = corpus_meta()
    for i, e in ce.coded().items():
        if "cond" not in e or not e["cond"]:
            continue
        fam = meta.get(base_id(i), ("B", e["file"], ""))[1]
        for t in traits_of(e):
            ag[(e["domain"], canon(e["cond"]), t["key"], t["tone"])].add(fam)
    return ag


def score(i, e=None, key=None, tone=None, fams=None):
    """fams: count agreement only among these book families (paths.py: one school's own books, so schools stay independent)"""
    e = e or ce.coded()[i]
    tier, fam, _ = corpus_meta().get(base_id(i), ("B", e.get("file"), ""))
    w = float(e.get("weight", 1.0)) * TIER_W.get(tier, 0.8)
    if key and "cond" in e and e["cond"]:
        ag = agreement().get((e["domain"], canon(e["cond"]), key, tone), {fam})
        n = len(ag if fams is None else (ag & fams) | {fam})
        w *= min(2.0, 1 + 0.25 * (n - 1))
    if "cond" in e and e["cond"]:
        w *= min(1.5, 1 + 0.1 * (n_atoms(e["cond"]) - 1))
    return round(w, 3)


# Opposite traits read as one question (an axis): the side with the larger score is primary, the other its
# fallback. Keys not listed stand on their own (their + and - rules still resolve against each other).
AXES = {
    "money": (["wealthy", "wealth_gain", "family_fortune", "gains_from_property", "self_made"],
              ["limited_wealth", "poverty", "money_losses", "fluctuating_wealth", "high_expenses"]),
    "status": (["high_position", "famous", "respected", "influential", "favoured_by_authority", "leadership"],
               ["low_status", "authority_friction", "friction_with_authority"]),
    "fortune": (["fortunate", "successful", "happy", "contented"], ["hard_life", "obstacles", "discontented"]),
    "conduct": (["virtuous", "truthful", "kind", "gentle", "modest"],
                ["poor_conduct", "questionable_conduct", "deceitful", "stretches_truth", "hard_hearted", "questionable_means"]),
    "mind": (["intelligent", "learned", "wise"], ["limited_intellect", "study_obstacles"]),
    "temper": (["calm", "steady", "self_disciplined"], ["short_tempered", "quarrelsome", "restless", "fickle_minded"]),
    "mood": (["happy", "contented"], ["low_mood", "worrier"]),
    "courage": (["courageous", "enthusiastic"], ["timid", "low_energy"]),
    "rivals": (["overcomes_rivals"], ["enemy_trouble"]),
    "faith": (["religious", "spiritual_study", "spiritual_seeker", "pilgrimage"], ["less_religious"]),
    "speech": (["eloquent", "sweet_speech"], ["harsh_speech"]),
    "property": (["owns_property", "owns_vehicles"], ["property_loss"]),
    "spending": (["generous"], ["tight_with_money", "acquisitive"]),
    "friends": (["many_friends", "well_liked", "has_support", "helpful"], ["relative_trouble", "relatives_friction"]),
    "family": (["happy_family", "close_to_family", "respected_in_family"], ["relatives_friction", "relative_trouble"]),
    "siblings": (["close_to_siblings"], ["sibling_friction", "siblings_struggle", "sibling_loss"]),
    "parents": (["close_to_parents"], ["parent_friction"]),
    "father": (["father_wellbeing", "father_fortunate", "prominent_father"], ["father_hardship"]),
    "mother": (["mother_wellbeing"], ["mother_worries"]),
    "marriage": (["good_spouse", "happy_marriage", "gains_through_spouse", "married"],
                 ["marriage_strain", "spouse_loss", "spouse_health", "infidelity"]),
    "children": (["children_blessed", "many_children"], ["children_concerns", "few_children", "child_loss"]),
    "health": (["strong_constitution", "long_life"], ["health_watch", "health_issue", "illness_period", "injury_risk",
                                                       "longevity_concerns", "eye_trouble"]),
    "independence": (["self_made"], ["depends_on_others"]),
    "looks": (["attractive", "impressive_presence", "charming"], ["plain_looks"]),
}
KEY_AXIS = {}
for _ax, (_p, _m) in AXES.items():
    for _k in _p: KEY_AXIS.setdefault(_k, (_ax, "+"))
    for _k in _m: KEY_AXIS.setdefault(_k, (_ax, "-"))


def resolve_axes(traits: dict):
    """Per axis: which side leads after weighing, and the other side as fallback (owner: conflict -> fallback)."""
    out = {}
    for ax, (pk, mk) in AXES.items():
        def side(keys, want):
            rows = []
            for k in keys:
                v = traits.get(k)
                if not v: continue
                if v["tone"] == want or (want == "+" and v["tone"] == "~"):
                    rows.append((v["score"], k))
                if v.get("fallback") and v["fallback"]["tone"] == want:
                    rows.append((v["fallback"]["score"], k + " (fallback)"))
            return rows
        # a key on the + list read with '-' tone counts for the - side, and the reverse
        plus = side(pk, "+") + [(traits[k]["score"], k) for k in mk if traits.get(k, {}).get("tone") == "+"]
        minus = side(mk, "-") + [(traits[k]["score"], k) for k in pk if traits.get(k, {}).get("tone") == "-"]
        if not plus and not minus:
            continue
        sp, sm = sum(w for w, _ in plus), sum(w for w, _ in minus)
        # judged against random charts: books say more about money and health for everyone, so the raw
        # difference is compared with its usual value (median over the base sample)
        b = base_axes().get(ax)
        tilt = (sp - sm) - (b["p50"] if b else 0.0)
        spread = max(1e-6, (b["p80"] - b["p20"]) / 2) if b else None
        lead, rest = (("+", plus), ("-", minus)) if tilt >= 0 else (("-", minus), ("+", plus))
        out[ax] = {"lead": lead[0], "raw_plus": round(sp, 3), "raw_minus": round(sm, 3), "tilt": round(tilt, 3),
                   "strength": (round(abs(tilt) / spread, 2) if spread else None),
                   "keys": [k for _, k in sorted(lead[1], reverse=True)],
                   "fallback": {"tone": rest[0], "score": round(min(sp, sm), 3), "keys": [k for _, k in sorted(rest[1], reverse=True)]} if rest[1] else None}
    return out


def resolve(ids, fams=None):
    """Fired rule ids -> {trait key: {tone, score, primary: [ids], fallback: {tone, score, ids} | None}}.
    '~' (mixed) rules count half to each side."""
    by = defaultdict(lambda: {"+": [], "-": [], "~": []})
    E = ce.coded()
    for i in ids:
        e = E[i]
        for t in traits_of(e):
            by[t["key"]][t["tone"]].append((score(i, e, t["key"], t["tone"], fams), i))
    out = {}
    for k, s in by.items():
        mix = sum(w for w, _ in s["~"]) / 2
        plus, minus = sum(w for w, _ in s["+"]) + mix, sum(w for w, _ in s["-"]) + mix
        if not s["+"] and not s["-"]:
            out[k] = {"tone": "~", "score": round(2 * mix, 3), "primary": [i for _, i in sorted(s["~"], reverse=True)], "fallback": None}
            continue
        top, other = ("+", "-") if plus >= minus else ("-", "+")
        prim = sorted(s[top], reverse=True)
        fb = sorted(s[other], reverse=True)
        out[k] = {"tone": top, "score": round(max(plus, minus), 3), "margin": round(abs(plus - minus), 3),
                  "primary": [i for _, i in prim],
                  "fallback": {"tone": other, "score": round(min(plus, minus), 3), "ids": [i for _, i in fb]} if fb else None}
    return out


def build_conflicts():
    """Same domain + same condition + same trait with opposite tones, across the whole coded corpus."""
    groups = defaultdict(lambda: {"+": [], "-": []})
    for i, e in ce.coded().items():
        if "cond" not in e or not e["cond"]:
            continue
        for t in traits_of(e):
            if t["tone"] in "+-":
                groups[(e["domain"], canon(e["cond"]), t["key"])][t["tone"]].append(i)
    rows = []
    for (dom, c, k), s in groups.items():
        if s["+"] and s["-"]:
            sp = sum(score(i, None, k, "+") for i in s["+"])
            sm = sum(score(i, None, k, "-") for i in s["-"])
            top = "+" if sp >= sm else "-"
            rows.append({"domain": dom, "cond": json.loads(c), "key": k, "primary": {"tone": top, "ids": s[top], "score": round(max(sp, sm), 3)},
                         "fallback": {"tone": "-" if top == "+" else "+", "ids": s["-" if top == "+" else "+"], "score": round(min(sp, sm), 3)},
                         "tie": abs(sp - sm) < 1e-9})
    json.dump({"note": "Same condition, same trait, opposite tone. Primary = larger score (weight x tier x agreement x "
                       "specificity); fallback kept, never dropped (owner 16 Dec 2026). Ties go to '+' first and are flagged.",
               "count": len(rows), "conflicts": rows}, open(CONFLICTS, "w"), indent=0, ensure_ascii=False)
    return rows


def read_chart(chart, transits=None, facts=None, domains=("natal", "period", "lal_kitab", "nakshatra")):
    # nakshatra (owner, 22 Dec 2026: add all): birth-star results; they need the birth facts (birth_facts.facts), else unknown
    """Fired rules for a chart, resolved per trait, with the base rate of each trait attached when known."""
    r = ce.run(chart, facts, transits, set(domains))
    res = resolve(r["true"])
    br = base_rates()
    for k, v in res.items():
        b = br.get(k)
        if b:
            v["base_share"] = b["share"]
            v["above_base"] = v["score"] > b["p80"]
    return {"traits": res, "axes": resolve_axes(res), "fired": len(r["true"]), "not_holding": r["false"], "unknown": r["unknown"]}


@lru_cache(maxsize=1)
def base_axes():
    return json.load(open(BASE)).get("axes", {}) if os.path.exists(BASE) else {}


@lru_cache(maxsize=1)
def base_rates():
    return json.load(open(BASE))["base"] if os.path.exists(BASE) else {}


def axis_values(res: dict) -> dict:
    """resolved traits -> {axis: plus score - minus score} (the raw value build_base compares across charts)"""
    out = {}
    for ax, (pk, mk) in AXES.items():
        sp = sum(res[k]["score"] for k in pk if res.get(k, {}).get("tone") in ("+", "~")) + \
             sum(res[k]["score"] for k in mk if res.get(k, {}).get("tone") == "+")
        sm = sum(res[k]["score"] for k in mk if res.get(k, {}).get("tone") == "-") + \
             sum(res[k]["score"] for k in pk if res.get(k, {}).get("tone") == "-")
        out[ax] = sp - sm
    return out


def build_base(n=300, seed=1617):
    """Share of random charts where each trait fires, and the 80th percentile of its winning score."""
    import random
    from chart import BirthData, vedic_chart
    import bk_avastha as BK, birth_facts as BF
    rng = random.Random(seed)
    dist = defaultdict(list)
    axd = defaultdict(list)
    for _ in range(n):
        b = BirthData(rng.randint(1950, 2010), rng.randint(1, 12), rng.randint(1, 28), rng.randint(0, 23),
                      rng.randint(0, 59), 5.5, 28.61, 77.21)
        v_ = vedic_chart(b); c = BK.attach(ce.FullChart.from_vedic(v_, female=rng.random() < 0.5), b, v_)   # same rules as a live chart
        res = resolve(ce.run(c, BF.facts(b), domains={"natal", "lal_kitab", "nakshatra"})["true"])
        for k, v in res.items():
            dist[k].append(v["score"])
        for ax, val in axis_values(res).items():
            axd[ax].append(val)
    base = {}
    for k, v in dist.items():
        v = sorted(v + [0.0] * (n - len(v)))
        base[k] = {"share": round(len(dist[k]) / n, 3), "p50": v[n // 2], "p80": v[int(n * 0.8)]}
    axes = {}
    for ax, v in axd.items():
        v = sorted(v)
        axes[ax] = {"p20": round(v[int(n * 0.2)], 3), "p50": round(v[n // 2], 3), "p80": round(v[int(n * 0.8)], 3)}
    json.dump({"n": n, "seed": seed, "note": "coded_weigh.build_base over random charts (natal + Lal Kitab).", "base": base,
               "axes": axes}, open(BASE, "w"), indent=0)
    base_rates.cache_clear(); base_axes.cache_clear()
    return base


if __name__ == "__main__":
    import sys
    if "--conflicts" in sys.argv:
        rows = build_conflicts()
        print(len(rows), "conflicts,", sum(r["tie"] for r in rows), "ties")
    if "--base" in sys.argv:
        print(len(build_base()), "traits in base rate")


# ---------- per planet and per period (17 Dec 2026: "feed the weighed rules into planet cards, remedies, timing")
PLANETS7 = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]


def planets_named(cond, chart=None, out=None):
    """Planets a condition rests on: named ones, plus the lords of houses it names (when a chart is given)."""
    out = set() if out is None else out
    if isinstance(cond, list):
        for a in cond: planets_named(a, chart, out)
    elif isinstance(cond, dict):
        for k, v in cond.items():
            if k in ("any", "all", "not"):
                planets_named(v, chart, out); continue
            if k == "count_at_least":
                planets_named([x for x in v[1] if chart is None or ce.holds(chart, x)], chart, out); continue
            for x in (v if isinstance(v, list) else [v]):
                if chart is not None: x = ce.lord_token(chart, x)
                if x in PLANETS7: out.add(x)
            if chart is not None and k.startswith("lord") and isinstance(v, (list, int)):
                h = v[0] if isinstance(v, list) else v
                if isinstance(h, int) and 1 <= h <= 12: out.add(chart.lord(h))
    return out


def planet_tilt(ids, chart=None):
    """Sum of + minus - scores of the fired rules that rest on each planet ('~' ignored)."""
    E = ce.coded()
    t = {p: 0.0 for p in PLANETS7}
    for i in ids:
        e = E[i]
        ps = planets_named(e.get("cond"), chart)
        if not ps: continue
        for tr in traits_of(e):
            if tr["tone"] == "~": continue
            s = score(i, e, tr["key"], tr["tone"]) * (1 if tr["tone"] == "+" else -1) / len(ps)
            for p in ps: t[p] += s
    return {p: round(x, 3) for p, x in t.items()}


def planet_traits(ids, chart=None):
    """Per planet: its resolved traits (only from rules resting on it)."""
    E = ce.coded()
    by = defaultdict(list)
    for i in ids:
        for p in planets_named(E[i].get("cond"), chart): by[p].append(i)
    return {p: resolve(v) for p, v in by.items()}


def base_planets():
    return json.load(open(BASE)).get("planet_tilt", {}) if os.path.exists(BASE) else {}


def build_planet_base(n=200, seed=1718):
    import random, statistics
    from chart import BirthData, vedic_chart
    import bk_avastha as BK
    rng = random.Random(seed)
    d = defaultdict(list)
    for _ in range(n):
        b = BirthData(rng.randint(1950, 2010), rng.randint(1, 12), rng.randint(1, 28), rng.randint(0, 23),
                      rng.randint(0, 59), 5.5, 28.61, 77.21)
        v_ = vedic_chart(b); c = BK.attach(ce.FullChart.from_vedic(v_, female=rng.random() < 0.5), b, v_)   # same rules as a live chart
        for p, x in planet_tilt(ce.run(c, domains={"natal", "lal_kitab"})["true"], c).items(): d[p].append(x)
    pb = {p: {"mean": round(statistics.mean(v), 3), "sd": round(statistics.pstdev(v) or 1.0, 3)} for p, v in d.items()}
    j = json.load(open(BASE)); j["planet_tilt"] = pb
    json.dump(j, open(BASE, "w"), indent=0)
    return pb


def planet_z(ids, chart=None):
    """How far each planet's book tilt sits from random charts, in standard deviations."""
    pb = base_planets()
    t = planet_tilt(ids, chart)
    return {p: round((t[p] - pb[p]["mean"]) / pb[p]["sd"], 2) if p in pb else 0.0 for p in t}


def period_reads(chart, subs):
    """subs: [(md, ad, start, end)]. Period rules re-run with that md/ad; per period the resolved axes."""
    out = []
    md0, ad0 = chart.md, chart.ad
    try:
        for md, ad, s, e in subs:
            chart.md, chart.ad = md, ad
            r = ce.run(chart, domains={"period"})
            res = resolve(r["true"])
            out.append({"md": md, "ad": ad, "start": s, "end": e, "fired": len(r["true"]), "traits": res})
    finally:
        chart.md, chart.ad = md0, ad0
    return out
