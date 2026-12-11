"""
DOMAIN MODEL: the same chart, read separately for every area of life.

For one area (domain) it answers four questions, each with the numbers that
produced it:
  1. Which planets matter here?        relevance r(p)   (0..~3)
  2. Do they help or hurt this area?   quality   q(p)   (about -2..+2)
  3. How strong is the area overall?   score           (-1..+1, labelled)
  4. What to do?                       remedy plan, ranked, through the safety gates

  Links are split by type, because the classics judge them differently:
    lordship  -> functional quality q (BPHS 34: lords act by the houses they rule)
    presence  -> occupying/aspecting: 60% natural nature (benefic helps, malefic hurts,
                 malefic in 3/6/10/11 helps) + 40% functional (BPHS bhava chapters)
    karaka    -> the karaka's own condition qk (BPHS 32-33)
  r(p) = sum over the area's houses h (weight w_h):
             1.0*w if p rules h  (Rahu/Ketu 0.5 as co-lords of Aquarius/Scorpio)
           + 0.8*w if p sits in h
           + 0.4*w if p aspects h (graha drishti; nodes: 7th only, school-safe)
         + natural karaka weight (gender karaka for spouse areas)
         + 0.5 if p is the area's chara karaka (Jaimini)
         + 0.3 if p rules or sits in the area's houses in its divisional chart
         + 0.25 if p rules or sits in the area's arudha sign
         + Rahu/Ketu: 0.5 x their dispositor's house links (BPHS 34.16)
  q(p) = E(p) from analysis.py  (E = functional direction F x strength S, BPHS 34 + shadbala)
         + area polarity rules (upachaya malefics, vipareeta, 12th for foreign/moksha, ...)
         + 0.2 if exalted/own in the area's varga, -0.2 if debilitated there
  drain(p) = for houses with a negative weight (e.g. 12th for savings):
             |w| x link x S(p) x 0.5  - strong ties to an outflow house reduce the area
  qk(p) = karaka condition (strength, dignity, combustion, phase) - a karaka is judged by
          its own condition, not by the houses it rules (BPHS 32-33)
  c(p) = r_lordship(p) x q(p) + r_karaka(p) x qk(p) - drain(p)   contribution to this area
  score = 0.6 x planet part (sum c / sum r) + 0.4 x house part (analysis.py house scores)

All weights are expert priors written down from the cited chapters; they are
NOT fitted to outcomes (our blind tests found no timing signal to fit them to).
The model is for structured reading and remedy selection, not for prediction.
"""
from __future__ import annotations
import math

import json
import os
import sys
from datetime import datetime, timedelta

HERE = os.path.dirname(__file__)
RULES = os.path.join(HERE, "..", "rules")
sys.path.insert(0, RULES)
sys.path.insert(0, HERE)

from analysis import analyse, aspects_of                       # noqa: E402
from chart import BirthData, SIGNS, SIGN_LORD                   # noqa: E402
from daily import dasha_at                                       # noqa: E402
import jaimini as J                                              # noqa: E402
import vargas as V                                               # noqa: E402
import weights as W                                              # noqa: E402

DOMAINS = {k: v for k, v in json.load(open(os.path.join(RULES, "domains.json"), encoding="utf-8")).items() if k != "_meta"}
PLANETS = {k: v for k, v in json.load(open(os.path.join(RULES, "planets.json"), encoding="utf-8")).items() if k != "_meta"}
NATURAL_MALEFIC = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}
DUSTHANA = {6, 8, 12}
DAYS = {"Sun": "Sunday", "Moon": "Monday", "Mars": "Tuesday", "Mercury": "Wednesday", "Jupiter": "Thursday",
        "Venus": "Friday", "Saturn": "Saturday", "Rahu": "Saturday", "Ketu": "Tuesday"}

M = {
    "lord_condition": 0.5,   # share of a house lord's own condition vs its functional label (reviewers, Dec 2026)  # every model constant in one place (expert priors, see module docstring)
    "lord": 1.0, "occupant": 0.8, "aspect": 0.4, "node_colord": 0.5, "chara": 0.5, "varga": 0.3,
    "arudha": 0.25, "node_dispositor": 0.5, "varga_dignity": 0.2, "drain": 0.5,
    "upachaya_malefic": 0.5, "vipareeta": 0.4, "dusthana_lord": -0.3, "twelfth_helps": 0.5, "ketu_helps": 0.6,
    "planet_part": 0.6, "house_part": 0.4, "patterns": 0.5, "natural": 0.6, "presence_natural": 0.6, "driver_cut": 0.15, "active_boost": 1.3,
    "dasha_levels": (0.45, 0.35, 0.20),
}


def _context(b: BirthData, on: str, r=None):
    ctx = _base_context(b, on, r)
    import classical_links as CL
    ctx["patterns"] = CL.patterns(ctx)
    ctx["stability"] = CL.birth_time_stability(b)
    ctx["viparita"] = {m for p in ctx["patterns"] if "viparita" in p["name"] for m in p["members"]}
    return ctx


def _base_context(b: BirthData, on: str, r=None):
    r = r or analyse(b, on)
    ch = r["chart"]
    asc = SIGNS.index(ch["lagna"]["sign"])
    lons = {p["name"]: p["longitude"] for p in ch["planets"]}
    sign_of = {p: int(l // 30) for p, l in lons.items()}
    vg = {p: {k: SIGNS.index(s) for k, s in d.items()} for p, d in V.all_vargas({**lons, "Lagna": ch["lagna"]["longitude"]}).items()}
    ck = {c["karaka"]: c["planet"] for c in J.chara_karakas({p: lons[p] for p in lons if p not in ("Rahu", "Ketu")} | {"Rahu": lons["Rahu"]})}
    abbrev = {"Atmakaraka": "AK", "Amatyakaraka": "AmK", "Bhratrikaraka": "BK", "Matrikaraka": "MK",
              "Pitrikaraka": "PiK", "Putrakaraka": "PK", "Gnatikaraka": "GK", "Darakaraka": "DK"}
    chara = {abbrev.get(k, k): v for k, v in ck.items()}
    ar = {f"A{n}": J.arudha((asc + n - 1) % 12, sign_of, lons) for n in range(1, 13)}
    ar["AL"], ar["UL"] = ar["A1"], ar["A12"]
    return dict(r=r, ch=ch, asc=asc, lons=lons, sign_of=sign_of, vg=vg, chara=chara, arudha=ar,
                H={h["house"]: h for h in r["houses"]}, P=r["planets"])


def _lords_of(sign):
    out = {SIGN_LORD[sign]: 1.0}
    if SIGNS[sign] == "Aquarius":
        out["Rahu"] = M["node_colord"]
    if SIGNS[sign] == "Scorpio":
        out["Ketu"] = M["node_colord"]
    return out


def _house_links(p, ctx, houses: dict):
    """link strength of planet p to a {house: weight} map, split by link type:
    lordship (judged by functional nature), presence = occupying/aspecting (judged mostly by
    natural nature, BPHS bhava rules), drain (houses with negative weight)"""
    asc, so = ctx["asc"], ctx["sign_of"]
    L = dict(lord=0.0, occ=0.0, occ_up=0.0, asp=0.0, drain=0.0)
    why = []
    asp = {(s - asc) % 12 + 1 for s in (aspects_of(p, so[p]) if p not in ("Rahu", "Ketu") else {(so[p] + 6) % 12})}
    my_house = (so[p] - asc) % 12 + 1
    for h, w in houses.items():
        h = int(h)
        lw = _lords_of((asc + h - 1) % 12).get(p, 0)
        parts = dict(lord=M["lord"] * lw if lw else 0.0,
                     occ=M["occupant"] if my_house == h else 0.0,
                     asp=M["aspect"] if h in asp else 0.0)
        for k, v in parts.items():
            if v:
                why.append({"lord": f"rules {h}", "occ": f"sits in {h}", "asp": f"aspects {h}"}[k])
                if w >= 0:
                    if k == "occ" and h in (3, 6, 10, 11):
                        L["occ_up"] += v * w      # upachaya benefit stays on this one link
                    else:
                        L[k] += v * w
                else:
                    L["drain"] += v * abs(w)
    L["occ_upachaya"] = L["occ_up"] > 0
    return L, why


def relevance(p, ctx, d, gender=None):
    """returns link components (see module docstring) and the reasons"""
    prim, sec = d["houses"]["primary"], d["houses"]["secondary"]
    A, why = _house_links(p, ctx, prim)
    B, why2 = _house_links(p, ctx, sec)
    why += [w + " (supporting)" for w in why2]
    comp = dict(lord=A["lord"] + B["lord"], presence=A["occ"] + B["occ"] + A["asp"] + B["asp"],
                presence_up=A["occ_up"] + B["occ_up"],
                drain=A["drain"] + B["drain"], other=0.0, karaka=0.0,
                upachaya=A["occ_upachaya"] or B["occ_upachaya"])
    kar = dict(d["karakas"])
    if d.get("gender_karaka"):
        if gender == "female":
            kar = {**kar, "Jupiter": 0.8, "Venus": kar.get("Venus", 0.8) * 0.6}   # Venus stays: marriage karaka
        elif gender is None:
            kar = {**kar, "Jupiter": 0.4}
    if p in kar:
        comp["karaka"] += kar[p]; why.append(f"karaka ({kar[p]})")
    if d.get("chara") and ctx["chara"].get(d["chara"]) == p:
        comp["karaka"] += M["chara"]; why.append(f"chara karaka {d['chara']}")
    unstable = ctx.get("stability", {}).get("unstable_vargas", [])
    if d.get("varga") and d["varga"][0] != "D1" and d["varga"][0] not in unstable:   # D1 counted above; unstable = birth time too uncertain
        vname, vh = d["varga"]
        vl = ctx["vg"]["Lagna"][vname]
        for h in vh:
            s = (vl + h - 1) % 12
            if SIGN_LORD[s] == p or ctx["vg"][p][vname] == s:
                comp["other"] += M["varga"]; why.append(f"{vname} house {h}"); break
    for a in d.get("arudha", []):
        s = ctx["arudha"].get(a)
        if s is not None and (SIGN_LORD[s] == p or ctx["sign_of"][p] == s):
            comp["other"] += M["arudha"]; why.append(f"arudha {a}")
    if p in ("Rahu", "Ketu"):
        disp = SIGN_LORD[ctx["sign_of"][p]]
        Dl, _ = _house_links(disp, ctx, {**prim, **{k: v for k, v in sec.items() if v > 0}})
        dp = Dl["lord"] + Dl["occ"] + Dl["asp"]
        if dp:
            comp["other"] += M["node_dispositor"] * dp; why.append(f"via dispositor {disp}")
    return comp, why


def natural_quality(p, ctx, upachaya: bool):
    """occupants/aspects: natural benefics help a house, natural malefics hurt it,
    except malefics occupying upachaya houses (3, 6, 10, 11)"""
    P = ctx["P"][p]
    so, lons = ctx["sign_of"], ctx["lons"]
    benefic = p in ("Jupiter", "Venus")
    if p == "Mercury":
        benefic = not any(so[q] == so["Mercury"] for q in NATURAL_MALEFIC if q != "Mercury")
    if p == "Moon":
        benefic = ((lons["Moon"] - lons["Sun"]) % 360) <= 180
    base = M["natural"] if benefic else -M["natural"]
    if not benefic and upachaya:
        base = M["natural"] * 0.5
    return base * P["S"]


def quality(p, ctx, d):
    P = ctx["P"][p]
    q, why = P["E"], [f"base E={P['E']:+.2f} ({P['role']}, S={P['S']})"]
    pol = " ".join(d.get("polarity", []))
    house = P["house"]
    owns = set(P.get("owns", []))
    prim = {int(h) for h in d["houses"]["primary"]}
    if "upachaya" in pol and p in NATURAL_MALEFIC and house in {3, 6, 10, 11} and house in prim:
        q += M["upachaya_malefic"] * P["S"]; why.append("malefic in upachaya helps here")
    if "6/8 are extra negative" in pol and owns & {6, 8} and 1 not in owns:
        q += M["dusthana_lord"]; why.append("6th/8th lord hurts this area")
    if "12th lord" in pol and (12 in owns or house == 12):
        q += M["twelfth_helps"]; why.append("12th link helps this area")
    if "Ketu counts" in pol and p == "Ketu":
        q += M["ketu_helps"]; why.append("Ketu helps this area")
    if (d.get("varga") and p not in ("Rahu", "Ketu") and d["varga"][0] != "D2"   # D2 has only Leo/Cancer
            and d["varga"][0] not in ctx.get("stability", {}).get("unstable_vargas", [])):
        vname = d["varga"][0]
        s = ctx["vg"][p][vname]
        dg = PLANETS[p]["dignity"]
        ex, db = dg["exalt"][0], dg["debil"][0]
        if SIGNS[s] == ex or SIGNS[s] in dg["own"]:
            q *= 1 + M["varga_dignity"]; why.append(f"strong in {vname} ({SIGNS[s]}): effect x{1 + M['varga_dignity']}")
        elif SIGNS[s] == db:
            q *= 1 - M["varga_dignity"]; why.append(f"debilitated in {vname}: effect x{1 - M['varga_dignity']}")
    return q, why


def karaka_quality(p, ctx):
    """a karaka is judged by its own condition (dignity, strength, combustion, affliction),
    not by the houses it rules from this lagna (BPHS 32-33; standard practice)"""
    P = ctx["P"][p]
    q = max(-1.0, min(1.0, (P["S"] - 1.0) * 1.2))
    why = [f"strength S={P['S']}"]
    dig = (P.get("dignity") or "").replace("moolatrikona_sign", "moolatrikona")   # chart.py's label
    bonus = {"exalted": 0.25, "moolatrikona": 0.2, "own": 0.15, "debilitated": -0.25}.get(dig, 0.0)
    if dig == "debilitated" and P.get("neecha_bhanga"):
        bonus = -0.1
    if bonus:
        q += bonus; why.append(f"{dig}")
    orb = PLANETS[p]["motion"].get("combust_orb")
    if orb and p != "Sun":
        dist = abs((ctx["lons"][p] - ctx["lons"]["Sun"] + 180) % 360 - 180)
        if dist < orb:
            q -= 0.3; why.append(f"combust ({dist:.1f} deg)")
    if p == "Moon":
        el = (ctx["lons"]["Moon"] - ctx["lons"]["Sun"]) % 360
        illum = (1 - math.cos(math.radians(el))) / 2        # 0 new .. 1 full, continuous
        q += 0.3 * (illum - 0.5); why.append(f"illumination {illum:.2f}")
    if "papa kartari" in " ".join(P.get("strength_notes", [])):
        q -= 0.15; why.append("hemmed by malefics")
    return max(-1.5, min(1.5, q)), why


def _chain(ctx, b, today):
    nm = ctx["lons"]["Moon"]
    return dasha_at(nm, b.utc(), today - timedelta(hours=b.tz_hours), 3)


def domain_reading(b: BirthData, domain: str, today: datetime, gender=None, ctx=None) -> dict:
    d = DOMAINS[domain]
    on = today.date().isoformat()
    ctx = ctx or _context(b, on)
    P = ctx["P"]
    rows = {}
    for p in P:
        comp, rwhy = relevance(p, ctx, d, gender)
        q, qwhy = quality(p, ctx, d)
        qk, kwhy = karaka_quality(p, ctx)
        qn = natural_quality(p, ctx, False)
        qn_up = natural_quality(p, ctx, True)
        qp = M["presence_natural"] * qn + (1 - M["presence_natural"]) * q
        qp_up = M["presence_natural"] * qn_up + (1 - M["presence_natural"]) * q
        rel, rk = comp["lord"] + comp["presence"] + comp["presence_up"] + comp["other"], comp["karaka"]
        drain = comp["drain"]
        # a house prospers when its lord is in good condition (BPHS bhava rules); the functional label
        # (e.g. 11th lord = trishadaya "malefic") colours how results come, so it gets half the say
        ql = M["lord_condition"] * qk + (1 - M["lord_condition"]) * q
        c = (comp["lord"] * ql + comp["other"] * q + comp["presence"] * qp + comp["presence_up"] * qp_up
             + rk * qk - M["drain"] * drain * P[p]["S"])
        rows[p] = dict(r=round(rel + rk, 3), r_lordship=round(rel, 3), r_karaka=round(rk, 3), q=round(q, 3),
                       q_karaka=round(qk, 3), q_presence=round(qp, 3), drain=round(drain, 3), c=round(c, 3),
                       why_relevant=rwhy, why_quality=qwhy, why_karaka=kwhy, role=P[p]["role"], F=P[p]["F"], S=P[p]["S"], E=P[p]["E"],
                       maraka=P[p].get("maraka", False), owns=P[p].get("owns", []), house=P[p]["house"])
    rsum = sum(v["r"] for v in rows.values()) or 1
    planet_part = max(-1, min(1, sum(v["c"] for v in rows.values()) / rsum))
    hw = {int(h): w for h, w in {**d["houses"]["primary"], **d["houses"]["secondary"]}.items()}
    hsum = sum(abs(w) for w in hw.values()) or 1
    # evidence ledger dedupe (re-review MUST 4): a house score is built from its lord, occupants, aspects,
    # karaka, SAV and multi-step chains. The planet part already counts lord, occupants, aspects and karaka,
    # so only the parts it does NOT count (SAV bindus and multi-step chains) enter the house part.
    HW = W.HOUSE
    indep = lambda h: (HW["sav"] * ctx["H"][h]["parts"]["sav"] + HW["network"] * ctx["H"][h]["parts"]["network"]) / (HW["sav"] + HW["network"])
    house_part = max(-1, min(1, sum(w * indep(h) for h, w in hw.items()) / hsum))
    chain = _chain(ctx, b, today)
    import classical_links as CL
    pat_eff, pats_used, pat_raw = CL.pattern_effect(ctx.get("patterns", []), d, [c["lord"] for c in chain], domain)
    score = max(-1, min(1, M["planet_part"] * planet_part + M["house_part"] * house_part + M["patterns"] * pat_eff))
    en, hi = W.label(score * 2)

    active = [c["lord"] for c in chain]
    cmax = max(abs(v["c"]) for v in rows.values()) or 1
    activation = sum(w * rows[c["lord"]]["c"] / cmax for w, c in zip(M["dasha_levels"], chain))
    drivers = sorted([p for p in rows if rows[p]["c"] < -M["driver_cut"]],
                     key=lambda p: rows[p]["c"] * (M["active_boost"] if p in active else 1))[:3]
    supports = sorted([p for p in rows if rows[p]["c"] > M["driver_cut"]], key=lambda p: -rows[p]["c"])[:3]
    # badhaka counts only where its lord is actually pressing on this area (review, Dec 2026)
    for pt in ctx.get("patterns", []):
        if pt.get("scored_by") == "drivers" and drivers and pt["members"][0] == drivers[0]:   # main pressure only
            # shown, not scored: its lord's pressure is already in the planet part (independent review, no double count)
            pats_used.append({**pt, "effect": 0.0, "note": "badhaka lord is the main pressure here (already counted)"})
    # both faces of the area (re-review MUST 1): what helping planets bring vs what pressing planets bring.
    # Levels are cut at the tertiles of 180 random chart-area readings, normalised by relevance (Dec 2026), so 'strong' means
    # stronger than about two thirds of readings, not a probability.
    rs_ = sum(v["r"] for v in rows.values()) or 1          # normalised by total relevance, so areas with
    pos = sum(v["c"] for v in rows.values() if v["c"] > 0) / rs_    # more houses do not read 'strong' more often
    neg = -sum(v["c"] for v in rows.values() if v["c"] < 0) / rs_
    lvl = lambda x, lo, hi: "strong" if x >= hi else "moderate" if x >= lo else "light"
    sides_lbl = d.get("sides") or ["what supports this", "what presses on this"]
    sides = {"constructive": {"what": sides_lbl[0], "level": lvl(pos, 0.20, 0.31), "raw": round(pos, 3),
                              "planets": [p for p, v in sorted(rows.items(), key=lambda kv: -kv[1]["c"]) if v["c"] > 0.15][:3]},
             "adverse": {"what": sides_lbl[1], "level": lvl(neg, 0.15, 0.25), "raw": round(neg, 3),
                         "planets": [p for p, v in sorted(rows.items(), key=lambda kv: kv[1]["c"]) if v["c"] < -0.15][:3]}}
    import corroboration as CO
    corr = CO.corroborate(ctx, d, domain, rows, chain, b, today)
    ledger = []                                         # every chart fact once, with the path it is counted in
    for p_, v in rows.items():
        for w_ in v["why_relevant"]:
            ledger.append({"fact": f"{p_} {w_}", "counted_in": "planet part", "effect": v["c"]})
    for h, w in hw.items():
        pr = ctx["H"][h]["parts"]
        ledger.append({"fact": f"house {h}: SAV {ctx['H'][h]['sav']}, chains {pr['network']:+.2f}", "counted_in": "house part (independent parts only)",
                       "effect": round(w * indep(h) / hsum, 3)})
        ledger.append({"fact": f"house {h}: lord, occupants, aspects, karaka", "counted_in": "not counted again (already in planet part)", "effect": 0})
    for pt in pats_used:
        ledger.append({"fact": pt.get("name", "pattern"), "counted_in": "patterns", "effect": pt.get("effect", None)})
    for c_ in corr["checks"]:
        ledger.append({"fact": c_["why"], "counted_in": "capacity", "effect": c_["factor"]})
    for n_ in corr["notes"]:
        ledger.append({"fact": n_["why"], "counted_in": "note only, not scored", "effect": 0})
    score_raw = score
    score = max(-1, min(1, score * corr["capacity"]))   # capacity only: never flips direction
    en, hi = W.label(score * 2)
    mode = d.get("score_mode", "scored")
    if mode != "scored":                  # care-only and safety-only areas get no verdict (review B1-32, A6)
        en, hi = ({"care_only": ("care only, not scored", "केवल सावधानी"),
                   "safety_only": ("safety first, not read from the chart", "पहले सुरक्षा")}[mode])
    plan = remedy_plan(d, rows, ctx, drivers, supports, active)
    return {"domain": domain, "en": d["en"], "hi": d["hi"], "score": round(score, 3), "score_raw": round(score_raw, 3),
            "score_mode": mode, "parent": d.get("parent"), "corroboration": corr, "sides": sides, "ledger": ledger, "confidence": corr["confidence"],
            "verdict": en, "verdict_hi": hi,
            "planet_part": round(planet_part, 3), "house_part": round(house_part, 3),
            "running_dasha": active, "dasha_activation": round(activation, 3),
            "drivers": [{"planet": p, **rows[p]} for p in drivers],
            "supports": [{"planet": p, **rows[p]} for p in supports],
            "planets": rows, "plan": plan, "sensitive": d.get("sensitive"),
            "varga": d.get("varga"), "chara_karaka": (d.get("chara"), ctx["chara"].get(d.get("chara"))),
            "arudha": {a: SIGNS[ctx["arudha"][a]] for a in d.get("arudha", []) if a in ctx["arudha"]},
            "patterns": pats_used, "patterns_raw": pat_raw,
            "varga_note": (f"{d['varga'][0]} not used: it changes if the birth time is off by "
                           f"{ctx['stability']['minutes']} minutes") if d.get("varga") and d["varga"][0] in ctx.get("stability", {}).get("unstable_vargas", []) else None,
            "note": "expert-prior weights; a structured reading, not a forecast"}


def action_for(p, rows, ctx):
    """strengthen / calm / protect, following the remedy rule book gates"""
    v = rows[p]
    blocked = {(x["planet"], x["kind"]) for x in ctx["r"]["remedies"]["blocked"]}
    owns = set(v["owns"])
    if 1 in owns:                     # lagna lord: always protected, never suppressed
        act = "strengthen gently" if v["S"] < 1.0 else "protect (already strong)"
    elif v["F"] > 0 and v["S"] < 1.0:
        act = "strengthen gently"
    elif v["F"] > 0:
        act = "protect (already strong)"
    elif v["F"] == 0:
        act = "neutral: conduct only"
    else:
        act = "calm (propitiate)"
    gem_ok = (act == "strengthen gently" and p not in ("Rahu", "Ketu") and ctx.get("stability", {}).get("lagna_stable", True) and (p, "gemstone") not in blocked and v["F"] >= W.REMEDY["gem_min_F"]
              and not v["maraka"] and not (owns & DUSTHANA) and v["house"] not in DUSTHANA)
    daan_ok = act.startswith("calm") and (p, "daan") not in blocked
    return act, gem_ok, daan_ok


def remedy_plan(d, rows, ctx, drivers, supports, active):
    items = []
    E, T = W.REMEDY_EFFICACY, W.TIER

    def add(kind, planet, what, how, tier, need):
        boost = M["active_boost"] if planet in active else 1.0
        items.append(dict(kind=kind, planet=planet, what=what, how=how, tier=tier,
                          raw=need * E.get(kind, 0.6) * T[tier] * boost))
    base = max([abs(rows[p]["c"]) for p in drivers] + [0.5])
    add("practical", None, d["practical"], "the main lever; remedies only support it", "A", base * 1.2)
    for n, h, t in [(x["name"], x["how"], x["tier"]) for x in d["remedies"]]:
        add("domain", None, n, h, t, base * 0.8)
    for p in drivers:
        R = PLANETS[p]["remedies"]
        need = abs(rows[p]["c"])
        act, gem_ok, daan_ok = action_for(p, rows, ctx)
        if act.startswith("neutral") or act.startswith("protect"):
            # helpful or neutral planet showing up as a driver: guide its energy through conduct, do not push or suppress it
            add("behaviour", p, f"channel {p}: " + PLANETS[p]["karma"]["rewards"][0],
                f"{act}: guide this planet's energy, no gem, no daan", "B", need)
            continue
        add("behaviour", p, PLANETS[p]["karma"]["rewards"][0] + "; avoid: " + PLANETS[p]["karma"]["provokes"][0],
            "daily conduct", "B", need)
        add("puja_stotra", p, f"{R['deity']}: {R['stotra']}", f"every {DAYS[p]} ({act})", "B", need)
        add("mantra", p, R["mantra"], ("108 a day as shanti (propitiation) japa; " if act.startswith("calm") else "108 a day; ")
            + "beej form is later tradition, BPHS 84 gives a Vedic mantra; high counts only with a teacher", "A", need)
        if daan_ok:
            add("daan", p, R["daan"].split(" / ")[0], f"on {DAYS[p]}s, small and affordable", "B", need)
        if gem_ok:
            add("gem", p, R["gem"], "consider only after a consultant reviews and a small trial (see rule book)", "B", need * 0.6)
    for p in supports:
        act, _, _ = action_for(p, rows, ctx)
        if act.startswith("strengthen"):
            R = PLANETS[p]["remedies"]
            add("puja_stotra", p, f"{R['deity']}: {R['stotra']}", f"every {DAYS[p]} (strengthen a helper)", "B", rows[p]["c"] * 0.6)
    tot = sum(i["raw"] for i in items) or 1
    for i in items:
        i["impact_pct"] = round(100 * i["raw"] / tot, 1)
        del i["raw"]
    items.sort(key=lambda i: (i["kind"] != "practical", -i["impact_pct"]))
    for i in items:
        i["priority"] = ("essential" if i["kind"] == "practical" else
                         "main" if i["impact_pct"] >= 10 else "support" if i["impact_pct"] >= 5 else "optional")
    avoid = []
    for p in set(drivers) | set(supports):
        act, gem_ok, daan_ok = action_for(p, rows, ctx)
        if not gem_ok:
            gem = PLANETS[p]['remedies']['gem'].split(' /')[0]
            why = "nodes never get a gem automatically" if p in ("Rahu", "Ketu") else {"calm (propitiate)": "it would feed a harmful planet",
                   "neutral: conduct only": "neutral planet, no gem",
                   "protect (already strong)": "not needed, already strong"}.get(act, "fails the safety gate (maraka / 6-8-12 link)")
            avoid.append(f"no {gem} for {p}: {why}")
        if not act.startswith("calm"):
            avoid.append(f"no daan of {p}'s items ({p} is helping or needs strengthening)")
    return {"items": items, "avoid": sorted(set(avoid))}


def all_domains(b: BirthData, today: datetime, gender=None) -> list:
    ctx = _context(b, today.date().isoformat())
    out = [domain_reading(b, k, today, gender, ctx) for k in DOMAINS]
    return sorted(out, key=lambda x: x["score"])


def combined_plan(b: BirthData, today: datetime, focus: dict, gender=None, max_items=8) -> dict:
    """Merge several areas into one routine. focus = {domain: weight}, e.g. {"debt_loans": 3, "health_physical": 1}.
    The same item asked for by several areas adds up (it serves all of them); a planet one area wants calmed
    and another wants strengthened is flagged, and only conduct remedies are kept for it."""
    ctx = _context(b, today.date().isoformat())
    wsum = sum(focus.values()) or 1
    pool, acts, avoid = {}, {}, set()
    scores = []
    for dom, w in focus.items():
        r = domain_reading(b, dom, today, gender, ctx)
        scores.append(r["score"])
        for i in r["plan"]["items"]:
            key = (i["kind"], i["planet"], i["what"])
            e = pool.setdefault(key, dict(i, score=0.0, areas=[]))
            e["score"] += i["impact_pct"] * w / wsum
            e["areas"].append(dom)
            if i["planet"]:
                acts.setdefault(i["planet"], set()).add(i["kind"])
        avoid |= set(r["plan"]["avoid"])
    conflicts = []
    for p, kinds in acts.items():
        if "daan" in kinds and kinds & {"gem"}:
            conflicts.append(p)
    items = [e for e in pool.values() if not (e["planet"] in conflicts and e["kind"] in {"daan", "gem"})]
    # one mantra / one stotra per planet is enough; cap the daily load
    items.sort(key=lambda e: -e["score"])
    worst = min(scores) if scores else 0
    max_m = 1 if worst > -0.2 else 2           # keep the daily load proportionate to how bad things look
    picked, seen_m = [], 0
    for e in items:
        if e["kind"] == "practical":      # real-world steps for every focus area always stay in
            picked.append(e)
            continue
        if e["kind"] in {"mantra", "puja_stotra"}:
            if seen_m >= max_m:
                continue
            seen_m += 1
        if sum(x["kind"] != "practical" for x in picked) >= max_items:
            continue
        picked.append(e)
    picked.sort(key=lambda e: (e["kind"] != "practical", -e["score"]))
    tot = sum(e["score"] for e in picked) or 1
    for e in picked:
        e["share_pct"] = round(100 * e["score"] / tot, 1)
    return {"focus": focus, "items": picked, "conflicts": conflicts, "avoid": sorted(avoid)}


def summary_text(res: list) -> str:
    lines = []
    for x in res:
        dr = ", ".join(f"{d['planet']}({d['c']:+.2f})" for d in x["drivers"]) or "-"
        sp = ", ".join(f"{d['planet']}({d['c']:+.2f})" for d in x["supports"]) or "-"
        lines.append(f"{x['score']:+.2f} {x['verdict']:18} {x['en']:42} drivers: {dr:32} supports: {sp}")
    return "\n".join(lines)


if __name__ == "__main__":
    b = BirthData(1990, 3, 15, 10, 20, 5.5, 26.91, 75.79)  # fictional sample
    res = all_domains(b, datetime(2026, 12, 5, 12), gender="male")
    print(summary_text(res))
