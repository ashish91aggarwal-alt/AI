"""
PROBLEM SOLVER: problem text -> weighted diagnosis -> root planets ->
time windows -> remedy plan where every item carries its own impact weight.

All weights live in rules/weights.py (SOLVER, REMEDY_EFFICACY). They are
tradition-based priors (which remedies the texts rank first, how strongly
a planet is tied to the problem), not measured outcomes.
"""
from __future__ import annotations

import math
import os
import sys
from datetime import datetime, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "rules"))
sys.path.insert(0, os.path.dirname(__file__))

from analysis import analyse, aspects_of
from chart import BirthData, SIGNS, SIGN_LORD, PLANETS_HI
from daily import dasha_at
from kp import judge_all
from transits import _jd, L as transit_L
from muhurta import remedy_timing, find_muhurta
from annual import year_view
import notes_layer as NL
import weights as W
from problems import PROBLEMS, detect_problem
from remedies import PLANET_REMEDIES, BPHS84, DEITY, LK_EFFECT

DAYS = {"Sun": "Sunday", "Moon": "Monday", "Mars": "Tuesday", "Mercury": "Wednesday",
        "Jupiter": "Thursday", "Venus": "Friday", "Saturn": "Saturday", "Rahu": "Saturday",
        "Ketu": "Tuesday"}


def relevance(p, planets, sign_of, asc, prob):
    prim, sec = prob["primary"], prob["secondary"]
    lords_p = {SIGN_LORD[(asc + h - 1) % 12] for h in prim}
    lords_s = {SIGN_LORD[(asc + h - 1) % 12] for h in sec}
    d = planets[p]
    r = 0.0
    why = []
    if p in lords_p:
        r += 1.0; why.append("lord of main house")
    if d["house"] in prim:
        r += 0.8; why.append("sits in main house")
    if p in prob["karakas"]:
        r += 0.6; why.append("karaka")
    asp = {(s - asc) % 12 + 1 for s in aspects_of(p, sign_of[p])}
    if asp & set(prim):
        r += 0.5; why.append("aspects main house")
    if p in lords_s:
        r += 0.4; why.append("lord of supporting house")
    if d["house"] in sec:
        r += 0.3; why.append("sits in supporting house")
    if p in ("Rahu", "Ketu"):
        disp = SIGN_LORD[sign_of[p]]
        if disp in lords_p:
            r += 0.4; why.append("node with main-house lord's sign")
    return min(r, 2.0), why


def _future_windows(chart, planets, rel, on: str, years=12):
    out = []
    for md in chart["vimshottari"]["mahadashas"]:
        if md["end"] < on:
            continue
        for ad in md["sub"]:
            if ad["end"] < on or ad["start"] > f"{int(on[:4]) + years}":
                continue
            s = 0.6 * rel[md["lord"]] * planets[md["lord"]]["E"] + 0.4 * rel[ad["lord"]] * planets[ad["lord"]]["E"]
            out.append({"md": md["lord"], "ad": ad["lord"], "start": ad["start"], "end": ad["end"],
                        "score": round(s, 3)})
    good = sorted([w for w in out if w["score"] > 0.1], key=lambda w: -w["score"])[:3]
    tough = sorted([w for w in out if w["score"] < -0.1], key=lambda w: w["score"])[:2]
    return sorted(good, key=lambda w: w["start"]), sorted(tough, key=lambda w: w["start"])


def solve(b: BirthData, problem: str, today: datetime, lat=None, lon=None, tz=5.5,
          gender: str | None = None) -> dict:
    lat = b.lat if lat is None else lat
    lon = b.lon if lon is None else lon
    pid = problem if problem in PROBLEMS else (detect_problem(problem) or [None])[0]
    if not pid:
        return {"error": "problem not recognised", "known": list(PROBLEMS)}
    prob = PROBLEMS[pid]
    on = today.date().isoformat()
    r = analyse(b, on)
    ch = r["chart"]
    P = r["planets"]
    asc = SIGNS.index(ch["lagna"]["sign"])
    sign_of = {p["name"]: int(p["longitude"] // 30) for p in ch["planets"]}
    H = {h["house"]: h for h in r["houses"]}
    S = W.SOLVER

    rel, rel_why = {}, {}
    for p in P:
        rel[p], rel_why[p] = relevance(p, P, sign_of, asc, prob)

    # ---------------- diagnosis factors (each roughly -1..+1)
    f = {}
    wsum = len(prob["primary"]) + 0.5 * len(prob["secondary"])
    f["house_promise"] = (sum(H[h]["score"] for h in prob["primary"]) +
                          0.5 * sum(H[h]["score"] for h in prob["secondary"])) / wsum
    plords = [SIGN_LORD[(asc + h - 1) % 12] for h in prob["primary"]]
    f["house_lords"] = sum(P[l]["E"] for l in plords) / len(plords) / 1.5
    f["karakas"] = sum(P[k]["E"] for k in prob["karakas"]) / len(prob["karakas"]) / 1.5
    ys = [y for y in r["yogas"] if any(rel.get(m, 0) > 0.5 for m in y["members"])]
    f["yogas"] = max(-1, min(1, sum(y["effective_weight"] for y in ys)))
    kpj = None
    if prob["kp"]:
        kpj = judge_all(b, on)["events"][prob["kp"]]
        f["kp_promise"] = max(-1, min(1, kpj["score"] / 2))
    else:
        f["kp_promise"] = 0.0
    nm = next(p for p in ch["planets"] if p["name"] == "Moon")["longitude"]
    chain = dasha_at(nm, b.utc(), today - timedelta(hours=tz), 3)
    f["dasha_now"] = max(-1.5, min(1.5, sum(w * rel[c["lord"]] * P[c["lord"]]["E"]
                                            for w, c in zip((0.45, 0.35, 0.20), chain))))
    T = transit_L(_jd(today, tz))
    tr, tr_why = 0.0, []
    from transits import double_transit
    dt = set(double_transit(ch, today)) & set(prob["primary"] + prob["secondary"])
    if dt:
        tr += 0.5; tr_why.append(f"Jupiter+Saturn both on house {sorted(dt)}")
    moon_s = sign_of["Moon"]
    for g, val in (("Jupiter", 0.3), ("Saturn", -0.3), ("Rahu", -0.2)):
        s = int(T[g][0] // 30)
        for ref, base in (("lagna", asc), ("Moon", moon_s)):
            h = (s - base) % 12 + 1
            if h in prob["primary"]:
                tr += val; tr_why.append(f"{g} transiting house {h} from {ref}")
    sat_h = (int(T["Saturn"][0] // 30) - moon_s) % 12 + 1
    if sat_h in (12, 1, 2) and pid in ("health", "mental_peace", "career_job", "money_debt"):
        tr -= 0.2; tr_why.append("sade sati running")
    f["transit_now"] = max(-1, min(1, tr))
    yr = today.year if (today.month, today.day) >= (b.month, b.day) else today.year - 1
    yv = year_view(b, yr)
    yscore, y_why = 0.0, []
    if yv["muntha_house"] in prob["primary"] + prob["secondary"]:
        yscore += 0.3 if "growth" in yv["muntha_reading"] else -0.3
        y_why.append(f"muntha in house {yv['muntha_house']} ({yv['muntha_reading']})")
    for ty in yv.get("tajika_yogas", []):
        if ty["house_matter"] in prob["primary"]:
            yscore += 0.3 if ty["yoga"] == "Ithasala" else -0.1
            y_why.append(f"Tajika {ty['yoga']} for house {ty['house_matter']}")
    f["year"] = max(-1, min(1, yscore))
    contrib = {k: round(S[k] * v, 3) for k, v in f.items()}
    total = sum(contrib.values())
    en, hi = W.label(total * 2)

    # ---------------- root planets
    active = {c["lord"] for c in chain}
    eff = {p: rel[p] * P[p]["E"] * (1.5 if p in active else 1.0) for p in P if rel[p] > 0}
    blockers = sorted([p for p in eff if eff[p] < -0.15], key=lambda p: eff[p])[:3]
    helpers = sorted([p for p in eff if eff[p] > 0.15], key=lambda p: -eff[p])[:3]
    weak_helpers = [p for p in P if rel[p] > 0.3 and P[p]["F"] >= W.REMEDY["gem_min_F"]
                    and P[p]["S"] < 1.1][:2]

    good_w, tough_w = _future_windows(ch, P, rel, on)

    # ---------------- remedy plan
    items = []
    E = W.REMEDY_EFFICACY
    T_ = W.TIER

    def add(kind, planet, what, how, start, duration, tier, need, note=""):
        timing = 1.3 if planet in active else 1.0
        impact = need * E[kind] * T_[tier] * timing
        items.append({"kind": kind, "planet": planet, "what": what, "how": how,
                      "start": start, "duration": duration, "tier": tier,
                      "raw_impact": impact, "note": note})

    blocked = {(x["planet"], x["kind"]) for x in r["remedies"]["blocked"]}
    lk_done = False
    for p in blockers:
        need = abs(eff[p])
        R = PLANET_REMEDIES[p]
        rt = remedy_timing(b, p, today, 30, lat, lon, tz)
        start = f"{rt['date']} {rt.get('time', '')}".strip() if rt.get("date") else f"next {DAYS[p]} at sunrise"
        malas = math.ceil(R["japa"] / 108 / 40)
        add("mantra", p, f"{R['mantra']}",
            f"{R['japa']} japa total (BPHS 84.19-20) = {malas} malas of 108 daily for 40 days",
            start, "40 days", "A", need)
        dname, stotra = DEITY[p]
        add("puja_stotra", p, f"Worship {dname}: {stotra}", f"every {DAYS[p]}", start, "11 weeks", "B", need)
        add("homa", p, f"Graha shanti homa with {BPHS84[p]['samidh']} wood",
            "108 (or 28) offerings with ghee/honey/curd/milk (BPHS 84.21-22); by a priest",
            "at the end of the 40-day japa", "once", "A", need)
        if (p, "daan") not in blocked and P[p]["E"] < W.REMEDY["daan_block_E"]:
            add("daan", p, f"Donate: {R['daan'].split(' / ')[0]}",
                f"on {DAYS[p]}s; about 1.25 kg (sava kilo) of the grain/item, or a small amount you can easily afford - never borrow for it",
                start, "11 consecutive weeks", "C", need,
                note=f"classical dakshina (BPHS 84.25): {BPHS84[p]['dakshina']}")
        add("behaviour", p, R["behaviour"].split(" / ")[0], "daily conduct", "today", "ongoing", "B", need)
        if not lk_done and LK_EFFECT[p] == "pacify" and (p, "lalkitab") not in blocked:
            add("lal_kitab", p, R["lalkitab"].split(" / ")[0],
                "daytime only, one remedy at a time, no break (restart if missed)", "next daytime", "43 days", "C", need)
            lk_done = True
        if pid != "health":
            add("fast", p, f"Fast on {DAYS[p]} (fruit/one meal)", "only if health allows", start, "11 weeks", "C", need * 0.8)
    for p in weak_helpers:
        need = rel[p] * P[p]["F"] * max(0.1, 1.1 - P[p]["S"])
        R = PLANET_REMEDIES[p]
        rt = remedy_timing(b, p, today, 30, lat, lon, tz)
        start = f"{rt['date']} {rt.get('time', '')}".strip() if rt.get("date") else f"next {DAYS[p]} at sunrise"
        malas = math.ceil(R["japa"] / 108 / 40)
        add("mantra", p, R["mantra"], f"{R['japa']} japa total = {malas} malas daily for 40 days (to strengthen)",
            start, "40 days", "A", need)
        if (p, "gemstone") not in blocked:
            fw = NL.GEM_WEAR[p]
            add("gem", p, R["gem"], f"{fw[0]}, set in {fw[1]}; wear on {fw[2]} in {p}'s hora after purifying in raw milk/Ganga jal; "
                "size: consultant decides (popular rule ~1 carat per 10 kg body weight); natural, untreated stone",
                start, "observe 3-7 days before keeping", "B", need,
                note="only after the consultant confirms; never with an enemy planet's gem")
    base_need = max([abs(eff[p]) for p in blockers] + [0.5])
    for name, how, tier in prob["domain"]:
        add("domain", None, name, how, "next auspicious day", "40 days", tier, base_need * 0.8)
    add("practical", None, prob["practical"], "this is the main lever; remedies support it", "today", "ongoing", "A", base_need * 1.2)

    # strongest blocker = highest impact (effect x running-dasha boost)
    top_b = max(blockers, key=lambda p: abs(eff[p]) * (1.3 if p in active else 1.0)) if blockers else None
    # one homa is enough: keep it only for the strongest blocker
    items = [i for i in items if i["kind"] != "homa" or i["planet"] == top_b]
    # gender-specific domain items
    if gender in ("female", "male"):
        drop = "groom" if gender == "female" else "bride"
        items = [i for i in items if not (i["kind"] == "domain" and drop in i["what"].lower())]
    tot = sum(i["raw_impact"] for i in items) or 1
    for i in items:
        i["impact_pct"] = round(100 * i["raw_impact"] / tot, 1)
    items.sort(key=lambda i: -i["raw_impact"])
    for k, i in enumerate(items, 1):
        i["rank"] = k

    # core plan: doable daily load (practical + 1 domain + top blocker's mantra,
    # daan, homa + Lal Kitab + all behaviour + weak helper's gem/mantra)
    core_ids = set()
    for i in items:
        k, pl = i["kind"], i["planet"]
        if k == "practical" or k == "behaviour" or k == "lal_kitab":
            core_ids.add(id(i))
        elif k == "domain" and not any(j["kind"] == "domain" and id(j) in core_ids for j in items):
            core_ids.add(id(i))
        elif pl == top_b and k in ("mantra", "daan", "homa"):
            core_ids.add(id(i))
        elif pl in weak_helpers and k in ("gem", "mantra") and pl == (weak_helpers[0] if weak_helpers else None):
            core_ids.add(id(i))
    for i in items:
        i["plan"] = "core" if id(i) in core_ids else "optional"
    core_malas = sum(int(i["how"].split("= ")[1].split(" ")[0]) for i in items
                     if i["plan"] == "core" and i["kind"] == "mantra" and "= " in i["how"])
    daily_minutes = core_malas * 8 + 10
    core_share = round(sum(i["impact_pct"] for i in items if i["plan"] == "core"), 1)

    act = None
    if prob["muhurta"]:
        m = find_muhurta(prob["muhurta"], [b], today, 45, lat, lon, tz, limit=4)
        act = {"event": prob["muhurta"], "dates": m["dates"], "second_best": m["second_best_dates"][:3]}

    avoid = [x for x in r["remedies"]["blocked"] if x["planet"] in set(blockers) | set(weak_helpers)]
    gem_planets = [i["planet"] for i in items if i["kind"] == "gem"]
    avoid_combo = NL.gem_conflicts(gem_planets)

    return {"problem": pid, "problem_en": prob["en"], "problem_hi": prob["hi"],
            "situation_score": round(total, 3), "verdict": en, "verdict_hi": hi,
            "factors": {k: {"value": round(f[k], 3), "weight": S[k], "contribution": contrib[k]} for k in f},
            "factor_notes": {"transit_now": tr_why, "year": y_why,
                             "yogas": [y["yoga"] for y in ys],
                             "kp": (f"{kpj['verdict']} (sub lord {kpj['cusp_sub_lord']})" if kpj else None)},
            "running_dasha": [c["lord"] for c in chain],
            "blocking_planets": [{"planet": p, "effect": round(eff[p], 3), "why": rel_why[p],
                                  "role": P[p]["role"]} for p in blockers],
            "helping_planets": [{"planet": p, "effect": round(eff[p], 3), "why": rel_why[p]} for p in helpers],
            "better_windows": good_w, "tough_windows": tough_w,
            "remedy_plan": items, "act_on_dates": act,
            "core_plan_share_pct": core_share, "core_daily_minutes": daily_minutes,
            "avoid": avoid, "avoid_gem_combinations": avoid_combo,
            "cautions": r["remedies"]["cautions"],
            "note": "weights are tradition-based priors for comparing options, not guaranteed outcomes"}


def solver_report(res: dict) -> str:
    if "error" in res:
        return "Problem not recognised. Known: " + ", ".join(res["known"])
    L = []
    w = L.append
    w(f"PROBLEM / समस्या: {res['problem_en']} / {res['problem_hi']}")
    w(f"Situation: {res['verdict']} / {res['verdict_hi']} (score {res['situation_score']:+.2f})")
    w("")
    w("1. WHAT IS DRIVING IT (factor, weight, contribution)")
    for k, v in sorted(res["factors"].items(), key=lambda x: x[1]["contribution"]):
        w(f"  {k:14s} value {v['value']:+.2f} x weight {v['weight']:.2f} = {v['contribution']:+.3f}")
    fn = res["factor_notes"]
    if fn["kp"]:
        w(f"  KP: {fn['kp']}")
    for x in fn["transit_now"] + fn["year"]:
        w(f"  - {x}")
    if fn["yogas"]:
        w("  Yogas involved: " + ", ".join(fn["yogas"]))
    w(f"  Running periods: {' > '.join(res['running_dasha'])}")
    w("")
    w("2. ROOT PLANETS / मूल ग्रह")
    for x in res["blocking_planets"]:
        w(f"  Blocking: {x['planet']} ({PLANETS_HI[x['planet']]}) effect {x['effect']:+.2f} - {', '.join(x['why'])}")
    for x in res["helping_planets"]:
        w(f"  Helping:  {x['planet']} ({PLANETS_HI[x['planet']]}) effect {x['effect']:+.2f} - {', '.join(x['why'])}")
    w("")
    w("3. TIME WINDOWS / समय")
    for x in res["better_windows"]:
        w(f"  Better: {x['start']} to {x['end']} ({x['md']}-{x['ad']}, {x['score']:+.2f})")
    for x in res["tough_windows"]:
        w(f"  Harder: {x['start']} to {x['end']} ({x['md']}-{x['ad']}, {x['score']:+.2f})")
    if res["act_on_dates"]:
        a = res["act_on_dates"]
        for d in a["dates"]:
            w(f"  Act on: {d['date']} {d['vara']} {d['nakshatra']} {', '.join(d['windows'])}"
              + (f" [{', '.join(d['special_yogas'])}]" if d.get("special_yogas") else ""))
        for d in a["second_best"]:
            w(f"  Second best: {d['date']} {d['vara']} (only issue: {d['only_issue']})")
    w("")
    w(f"4. REMEDY PLAN / उपाय योजना (core plan = {res['core_plan_share_pct']}% of total impact, "
      f"about {res['core_daily_minutes']} min/day)")
    for i in res["remedy_plan"]:
        pl = f"{i['planet']} " if i["planet"] else ""
        w(f"  {i['rank']:>2}. [{i['plan']}] {i['impact_pct']:>4}%  {i['kind']} {pl}- {i['what']}")
        w(f"        how: {i['how']}; start: {i['start']}; duration: {i['duration']}; source tier {i['tier']}"
          + (f"; {i['note']}" if i["note"] else ""))
    if res["avoid"] or res["avoid_gem_combinations"]:
        w("")
        w("5. AVOID / वर्जित")
        for x in res["avoid"]:
            w(f"  - {x['planet']} {x['kind']}: {x['reason']}")
        for x in res["avoid_gem_combinations"]:
            w(f"  - {x}")
    w("")
    for c in res["cautions"]:
        w(f"  ! {c}")
    w(f"  ! {res['note']}")
    return "\n".join(L)


if __name__ == "__main__":
    b = BirthData(2000, 1, 1, 12, 0, 5.5, 28.6139, 77.2090)
    q = " ".join(sys.argv[1:]) or "shaadi mein deri"
    print(solver_report(solve(b, q, datetime(2026, 12, 2, 12))))
