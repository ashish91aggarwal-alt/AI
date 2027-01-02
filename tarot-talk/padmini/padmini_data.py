#!/usr/bin/env python3
"""Padmini data dump: every engine layer the planet-by-planet report needs, in one JSON.

The report text is written from this file only. Same engine commit + same inputs + same --today
=> byte-identical JSON (keys sorted, no clock reads except --today).

Usage (repo root = ai/):
  python tarot-talk/padmini/padmini_data.py --name "Sample" --date 1990-03-15 --time 10:20 \
      --lat 26.91 --lon 75.79 --tz 5.5 --gender male --today 2026-12-20 \
      --problems "money, debt, career, business, marriage, health, mental peace, property" \
      --out /tmp/padmini_sample.json
"""
import argparse, contextlib, hashlib, io, json, os, subprocess, sys
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.normpath(os.path.join(HERE, "..", "astro-engine"))
sys.path.insert(0, os.path.join(ENGINE, "engine")); sys.path.insert(0, os.path.join(ENGINE, "rules"))

from chart import BirthData, SIGNS, vedic_chart   # noqa: E402
from analysis import analyse                  # noqa: E402
import classical_match as CM                  # noqa: E402
import fault_funnel as FF                     # noqa: E402
import wealth as W                            # noqa: E402
import report_pack as RP                      # noqa: E402
import problem_reading as PR                  # noqa: E402
import connected as CN                        # noqa: E402
import granth_remedies as GR                  # noqa: E402
import granth_readings as GD                  # noqa: E402

PLANETS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
VERSION = "padmini-data 4"   # 4 (24 Dec 2026): + granth_readings, what the books say per placement and per view of the chart, and the remedy of each view; 3 (23 Dec 2026): + cards.<P>.granth_remedies, every remedy the books give, weighed; 2: + 21 Dec late: home Vastu per planet, muhurta start dates; 2 (21 Dec 2026): + connected layer (scout lore, remedy paths, book remedies, birth shanti, numbers, Tajika year)


def _git(*a):
    try:
        return subprocess.check_output(["git", "-C", ENGINE, *a], text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:  # noqa: BLE001
        return None


def _quiet(fn, *a, **k):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = fn(*a, **k)
    return rc, buf.getvalue()


def classical(r):
    c = CM.Chart.from_analysis(r)
    m = CM.match(c)
    byid = {x["id"]: x for x in m}
    vocab = CM.data()["vocab"]
    rules_by_planet = {p: [] for p in PLANETS}
    for x in m:
        for p in CM.planets_in(x["cond"], c):
            if p in rules_by_planet:
                rules_by_planet[p].append({"id": x["id"], "book": x["book"], "ref": x.get("ref"), "text": x.get("rule"),
                                           "traits": [[t["key"], t["tone"]] for t in x["traits"]]})
    shown = []
    for e in CM.read(c, max_per_theme=99, max_total=999)["all"]:
        if e.get("held") not in (None, "past the cap"):
            continue                      # only traits that pass the engine's gates (2+ books, above base rate, no contradiction)
        pls = {}
        for rr in e["rules"]:
            for p in CM.planets_in(byid[rr["id"]]["cond"], c):
                pls.setdefault(p, []).append({"ref": rr["ref"], "weight": rr["weight"]})
        shown.append({"key": e["key"], "tone": e["tone"], "en": vocab[e["key"]]["en"], "theme": e["theme"],
                      "score": round(e["score"], 3), "above_base": e["above_base"], "books": e["books"], "planets": pls})
    shown.sort(key=lambda t: (-t["score"], t["key"]))
    return {"traits_shown": shown, "rules_matched_by_planet": rules_by_planet}


def _area_keys(areas):
    """problem_reading areas (list of keys or of dicts with 'key' / 'domain') -> set of rulebook area keys"""
    out = set()
    for a in areas or []:
        if isinstance(a, str): out.add(a)
        elif isinstance(a, dict): out.update(str(a[k]) for k in ("key", "domain", "area") if a.get(k))
    return out


def _vastu(p, bp):
    """home direction for the planet (rules/vastu16.py, tier C steps; direction classical). Same rule as the kundli's home
    chapter (B1): an object is added only for a planet the balance says to build up; otherwise the corner is only kept clean."""
    from vastu16 import PLANET_ZONE, MAIN, degrees
    if p not in PLANET_ZONE:
        return None
    code, step = PLANET_ZONE[p]
    bp = bp or {}
    add = bp.get("action") == "strengthen" and not bp.get("excess")
    return {"zone": MAIN.get(code, code), "degrees": degrees(code), "mode": "add" if add else "keep_clean",
            "step": step if add else "Keep this corner clean and uncluttered; add nothing new to it for now.",
            "rule": "vastu16 PLANET_ZONE + balance B1 (add only for a planet to build up)", "tier": "C"}


def _readings(a, b, today, r, bal, gr, deep, pr, transits):
    import birth_panchang as BP
    import nakshatra_lore as NL
    import notes_layer as NT
    import sacred as SC
    from strength import ashtakavarga
    import birth_facts as BF
    f = {"female": True, "male": False}.get((a.gender or "").lower())
    md, ad = (list(pr.get("period_lords") or []) + [None, None])[:2]
    o = GD.read(b, f, md, ad)
    c = SC._chart(b, female=f)
    vc = vedic_chart(b); lons = {p["name"]: p["longitude"] for p in vc["planets"]}
    sav = ashtakavarga({p: SIGNS.index(v["sign"]) for p, v in r["planets"].items() if p not in ("Rahu", "Ketu")} | {"Lagna": int(vc["lagna"]["longitude"] // 30)})["sav"]
    tr = {x["planet"]: SIGNS.index(x["sign"]) for x in transits or [] if x["planet"] in ("Jupiter", "Saturn", "Rahu", "Ketu")}
    vara = BF.facts(b)["vara"]             # the day runs from sunrise to sunrise: a birth before sunrise belongs to the day before
    days = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
    limbs = BP.janma_phala(lons["Sun"], lons["Moon"], days.index(vara) if vara else 0)
    if not vara:
        limbs.pop("vara")
    o["views"] = GD.views(b, c, o, sav, tr, limbs, md, ad, lons, vc["lagna"]["longitude"])
    star = int(lons["Moon"] // (360 / 27)) + 1
    o["view_remedies"] = GR.views(gr, bal, sav, o["views"]["points_to"]["gochar"], [x["condition"] for x in deep.get("shanti") or []], NL.navatara(star)["rows"],
                                  [x["rin"] for x in NT.lk_rin(r["planets"])])
    o["sav"], o["transit_signs"], o["summary"] = sav, tr, GD.summary(o)
    return json.loads(json.dumps(o, default=str))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True); ap.add_argument("--date", required=True); ap.add_argument("--time", required=True)
    ap.add_argument("--lat", type=float, required=True); ap.add_argument("--lon", type=float, required=True)
    ap.add_argument("--tz", type=float, default=5.5); ap.add_argument("--gender")
    ap.add_argument("--today", required=True, help="YYYY-MM-DD; required so two runs give the same file")
    ap.add_argument("--problems", default="money, debt, career, business, marriage, health, mental peace, property")
    ap.add_argument("--relation"); ap.add_argument("--debt", choices=["yes", "no"])
    ap.add_argument("--preference", default="both", choices=["both", "secular", "devotional"])
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)

    y, mo, d = map(int, a.date.split("-")); hh, mm = map(int, a.time.split(":"))
    b = BirthData(y, mo, d, hh, mm, a.tz, a.lat, a.lon)
    today = datetime.fromisoformat(a.today).replace(hour=12)
    birth_args = ["--date", a.date, "--time", a.time, "--lat", str(a.lat), "--lon", str(a.lon), "--tz", str(a.tz), "--today", a.today]

    # 1. problem reading: balance, faults, why_not, start_with, traditions (the remedy decisions)
    pr_args = birth_args + ["--problems", a.problems, "--json", "--preference", a.preference]
    if a.gender: pr_args += ["--gender", a.gender]
    if a.relation: pr_args += ["--relation", a.relation]
    if a.debt: pr_args += ["--debt", a.debt]
    rc, txt = _quiet(PR.main, pr_args)
    if rc:
        sys.exit(f"problem_reading failed ({rc}): {txt[:400]}")
    pr = json.loads(txt)

    # 2. report pack: strength, yogas, house lords, mechanism, Lal Kitab, remedy start days
    pk = RP.pack(b, today, a.relation, a.gender, None, a.debt == "yes", deep=False)
    pk = json.loads(json.dumps(pk, default=str))

    # 3. wealth dimensions with verse evidence and birth-time stability
    wl = json.loads(json.dumps(W.wealth(b, a.today), default=str))

    # 4. classical books (gated traits) and fault detector per planet
    r = analyse(b, a.today)
    ctx = {"P": r["planets"], "r": r, "sign_of": {p: SIGNS.index(v["sign"]) for p, v in r["planets"].items()}}
    faults = {}
    for p in PLANETS:
        try:
            faults[p] = FF.detect(p, ctx)
        except Exception as e:  # noqa: BLE001
            faults[p] = [["ERROR", f"{type(e).__name__}: {e}"]]
    cl = classical(r)

    # 4b. connected layer (owner, 21 Dec 2026: connect everything): scout lore, remedy paths, v5 deep layer
    cn = json.loads(json.dumps(CN.extras(b, a.today, deep=True, debt=a.debt == "yes"), default=str))
    deep = cn.get("deep") or {}
    paths_all = [dict(x, group=g) for g in ("foresee", "wealth", "health") for x in (cn["remedy_paths"].get(g) or [])]

    # 5. one card per planet: the facts every chain must cite
    st = pk["strength"]["planets"]; mech = pk["mechanism"]["planets"]; bal = pr["balance"]
    cards = {}
    for p in PLANETS:
        cards[p] = {
            "sign": mech.get(p, {}).get("sign"), "house": mech.get(p, {}).get("house"), "dignity": mech.get(p, {}).get("dignity"),
            "owns": mech.get(p, {}).get("owns"), "joined": mech.get(p, {}).get("joined"),
            "S": st.get(p, {}).get("S"), "E": st.get(p, {}).get("E"), "role": st.get(p, {}).get("role"),
            "strength_why": st.get(p, {}).get("why"),
            "balance": bal.get(p), "chart_faults": pr.get("chart_faults", {}).get(p), "fault_funnel": faults[p],
            "yogas": [y["name"] for y in pk.get("yogas", []) if p in (y.get("members") or [])],
            "traits": [t["key"] for t in cl["traits_shown"] if p in t["planets"]],
            "lal_kitab": (pk.get("lal_kitab") or {}).get("effects", {}).get(p),
            "remedy_start": (pk.get("remedy_start") or {}).get(p),
            "remedy_paths": [i for i, x in enumerate(paths_all) if x["planet"] == p],
            "book_remedies": ((deep.get("book_remedies") or {}).get("planets") or {}).get(p) or [],
            "lord_verses": [i for i, x in enumerate(cn["lore"].get("house_lord_verses") or []) if x["planet"] == p],
            "vastu": _vastu(p, bal.get(p)),
        }

    # 6. granth remedies per planet, weighed for this chart (owner, 23 Dec 2026: solutions come from the granths, with weights)
    gr = GR.weigh({p: cards[p]["house"] for p in PLANETS}, bal, {p: cards[p]["chart_faults"] for p in PLANETS}, pr.get("period_lords"),
                  {p: cards[p]["owns"] for p in PLANETS}, a.today, (a.lat, a.lon, a.tz))
    for p in PLANETS:
        cards[p]["granth_remedies"] = gr[p]

    # 7. what the books say about this chart, verse by verse, and the same chart from every other side (owner, 23 Dec 2026)
    readings = _readings(a, b, today, r, bal, gr, deep, pr, cn.get("transits"))

    # 8. when, how long, from which day and how, for every weighed remedy (owner, 24 Dec 2026)
    import remedy_calendar as RCAL
    from graha_shanti_texts import NAIVEDYA
    moon = {x["name"]: x["longitude"] for x in vedic_chart(b)["planets"]}["Moon"]
    rows = {x["id"]: dict(x, planet=p) for p in PLANETS for x in gr[p]} | {x["id"]: x for v in (readings.get("view_remedies") or {}).values() for x in v["rows"]}
    calendar = RCAL.build(rows, a.today, (a.lat, a.lon, a.tz), int(moon // (360 / 27)), int(moon // 30),
                          {p: (pk["mechanism"]["planets"].get(p) or {}).get("dashas") or {} for p in PLANETS}, NAIVEDYA)

    out = {
        "meta": {"tool": VERSION, "name": a.name, "inputs": {k: v for k, v in vars(a).items() if k != "out"}, "engine_commit": _git("rev-parse", "HEAD"),
                 "engine_dirty": bool(_git("status", "--porcelain", "--", ".")), "lagna": r.get("lagna", {}).get("sign") if isinstance(r.get("lagna"), dict) else r.get("lagna")},
        "cards": cards,
        "problem_reading": {k: pr.get(k) for k in ["balance", "faults", "why_not", "start_with", "traditions", "chart_faults",
                                                   "period_lords", "period", "areas", "must", "life_plan", "version"]},
        "pack": {k: pk.get(k) for k in ["_meta", "strength", "yogas", "house_lords", "conjunctions", "mechanism", "lal_kitab",
                                        "remedy_start", "dasha_gists", "care", "lal_kitab_rin"]},
        "wealth": wl,
        "paths": dict(((pk.get("coded") or {}).get("paths")) or {}, client_axes=RP.CLIENT_AXES),     # each school read alone, then weighed (engine/paths.py)
        "classical": cl,
        "granth_readings": readings,
        "remedy_calendar": calendar,
        "connected": {"version": cn["version"], "lore": cn["lore"], "remedy_paths": paths_all,
                      "deep": {k: deep.get(k) for k in ("book_remedies", "shanti", "numbers", "tajika_astro", "masa", "av_reduced",
                                                         "jaimini_votes", "variants", "sade_sati", "dhaiya", "caveat", "muhurta")},
                      "transits": cn.get("transits"), "life_story": cn.get("life_story"),
                      "rulebook": dict(cn.get("rulebook") or {}, areas={k: v for k, v in ((cn.get("rulebook") or {}).get("areas") or {}).items()
                                                                       if k in _area_keys(pr.get("areas"))})},
    }
    # 6. owner, 1 Jan 2027: all 22 checks behind every report; no data file is written unless every check ran
    import full_check as FC
    out["full_check"] = FC.require(FC.for_report(b, a.today))
    print("private check sheet:", FC.write_sheet(out["full_check"], a.out))
    blob = json.dumps(out, ensure_ascii=False, sort_keys=True, indent=1, default=str)
    out_hash = hashlib.sha256(blob.encode()).hexdigest()[:16]
    with open(a.out, "w") as f:
        f.write(blob)
    print(f"wrote {a.out}  sha256:{out_hash}  engine {out['meta']['engine_commit']}{' (dirty)' if out['meta']['engine_dirty'] else ''}")
    for p in PLANETS:
        c = cards[p]; bp = c["balance"] or {}
        print(f"  {p:8} H{c['house']} {c['sign']:<11} S {c['S']}  {bp.get('action')}/{bp.get('dose')} prayer_ok={bp.get('prayer_ok')} "
              f"daan_ok={bp.get('daan_ok')} borderline={bp.get('borderline')}  traits={len(c['traits'])} yogas={len(c['yogas'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
