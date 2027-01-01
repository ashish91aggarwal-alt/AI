"""Profession & 50-year life-path pack: birth details + intake -> one JSON every report page is written from.

  python3 run.py --name "A B" --date 1990-03-15 --time 10:20 --lat 26.91 --lon 75.79 --tz 5.5 \
                 --intake intake.json --out /tmp/work/pack.json

The pack holds: chart summary, career_fit (every kind of work, verdict and why, plus work structure: job / own practice /
partnership / own capital), wealth (earning, surplus, protection, debt creation and recovery, retention, assets: each its own
band with sources, birth-time check and place among random charts), profession_compare (every line with industry,
function, structure, ownership, money exposure and the wealth readings it leans on, kept apart), life_path (every line of
the catalogue over 50 years: level from the chart, years from the dasha, robustness from work_profile.robust), bands (each occupation's own verdict and whether it holds at every time and
reading; no first choice, never decimals), arrangements (the eight ways of working, each on its own), year_plan
(year-by-year actions and flags), coverage (every chart and situation fact the report must use or rule out),
gates (job -> own work) and the birth-time check. Client data never goes into the repo: write --out outside it.
"""
from __future__ import annotations
import argparse, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "astro-engine", "engine"))
from chart import BirthData, vedic_chart
from career_fit import career_fit
from wealth import wealth
from life_path import run as life_run, job_business_gates
from year_plan import year_plan
from coverage import coverage, situation_items
from daily import dasha_at
from timeline import Person
from datetime import datetime


def pack(b: BirthData, intake: dict, today: str, years: int = 50) -> dict:
    start = int(today[:4]) + 1
    v = vedic_chart(b)
    per = Person(b, today)
    cf = career_fit(b, today, debt=bool(intake.get("debt")))
    from career_robust import default_window
    intake = {**intake, "time_uncertainty_min": int(intake["time_uncertainty_min"]) if intake.get("time_uncertainty_min") is not None else default_window(b)}
    lp = life_run(b, intake, start=start, years=years, runs=intake.get("runs", 300))
    yp = year_plan(b, start, start + years - 1, intake)
    order = sorted(lp["life"], key=lambda k: lp["life"][k]["rank_key"])
    cfrows = {w["key"]: w for w in cf["work"]}
    from career_robust import robust_recommendation
    robust = robust_recommendation(b, today, uncertainty_min=intake["time_uncertainty_min"], debt=bool(intake.get("debt")))
    import work_profile as WP
    from wealth import wealth as _wealth
    arrangements = WP.arrangements(b, today, cf["structure"], _wealth(b, today), bool(intake.get("debt")))
    from profession_money import profession_compare
    cmp_ = profession_compare(b, today, debt=bool(intake.get("debt")), cf=cf)
    money = {x["key"]: x["money"] for x in cmp_["lines"]}
    # part 6: how much of each occupation the chart can read (ask 9) and, kept apart, the direct classical verses met on
    # this chart that name the occupation or bear on its defining characteristics (ask 7): counted, never weighted
    A6, info6, _ = WP.families(b, today)
    occ6 = WP.read(A6, info6)["occupations"]
    ov6 = WP.occupation_verses(b, today, info6)       # default window: the one its random-chart table uses
    bands = [{"key": k, "name": lp["life"][k]["name"], "verdict": lp["life"][k]["verdict"],
              # part 4: no comparison with the first line (that depends on which lines exist); the line's own stability
              "stability": ("cannot be read from this chart" if k in lp["robust"].get("not_assessable", [])
                            else "holds at every time and reading" if lp["robust"]["stable"].get(k) else "depends on birth time or reading"),
              "money_rank": None, "money": money[k],
              "tied_with": lp["life"][k].get("tied_with", []),
              # share of random charts where this line is 'good' (about the same for every line, by construction)
              # None when the line cannot be read at all (part 5: none of its core characteristics has a planet)
              "base_good_pct": (lambda g: None if g is None else round(100 * g, 1))(((cfrows.get(k) or {}).get("base_rate") or {}).get("good")),
              "held_pct": round(100 * lp["robust"]["held"].get(k, 0)),
              "fit_level": None,
              "scope": (occ6.get(k) or {}).get("scope", "none"),
              "read_on": ((occ6.get(k) or {}).get("core_read") or "0 of %d" % len((WP.ontology()["occupations"].get(k) or {}).get("core", []))) + " defining characteristics",
              "classical_verses": {**{x: (ov6.get(k) or {}).get(x, 0) for x in ("named_for", "named_against", "core_for", "core_against")},
                                   "say": (ov6.get(k) or {}).get("say"), "random_charts": (ov6.get(k) or {}).get("random_charts")}}
             for k in order]
    # role assessment (19 Dec 2026): fit over essential duties with the coverage rule, 12 wealth dimensions with
    # chart-wide evidence kept apart from role-specific evidence and arrangement exposure, timing and sensitivity
    import role_assessment as RA
    ra = RA.assess(b, today, intake.get("roles") or list(WP.ontology()["occupations"]) + list(intake.get("custom_roles", [])),
                   uncertainty_min=intake["time_uncertainty_min"])
    domains = ("career", "money", "property", "family")
    cov = {d: coverage(b, d, start, start + years - 1) for d in domains}
    seen, items = set(), []
    for d in domains:
        for it in cov[d]:
            if it["id"] not in seen: seen.add(it["id"]); items.append(it)
    items += situation_items(intake)
    now = [{"level": i, "lord": c["lord"], "start": c["start"], "end": c["end"]} for i, c in
           enumerate(dasha_at(per.moon_lon, b.utc(), datetime.fromisoformat(today), 3))]
    # yearly ease per life area (0-100 against this person's own 50 years), for the planner graphs
    AREAS = ("money_debt", "career_job", "business_loss", "property_home", "health", "mental_peace", "family_peace", "children")
    raw = {a: [] for a in AREAS}
    for y in range(start, start + years):
        for a in AREAS:
            raw[a].append(sum(per.score(a, datetime(y, m, 15))[1] for m in (2, 5, 8, 11)) / 4)
    def pct(v, arr): return round(100 * sum(1 for x in arr if x <= v) / len(arr))
    areas = {a: [pct(v, raw[a]) for v in raw[a]] for a in AREAS}
    # connected layer (owner, 21 Dec 2026: connect everything): scout lore, remedy paths, and the weighed book rules
    import connected as CN, report_pack as RPK
    conn = {"lore": CN.lore(b, today, v), "remedy_paths": CN.remedy_paths(b, today)}
    for k_, f_ in (("transits", lambda: CN.slow_transits(b, today)), ("life_story", lambda: CN.life_story_parts(b, today, bool(intake.get("debt")))),
                   ("rulebook", lambda: CN.rulebook_extras(("career_job", "money_debt", "business_loss", "property_home")))):
        try:   # owner, 22 Dec 2026: add all
            conn[k_] = f_()
        except Exception as e:  # noqa: BLE001
            conn[k_ + "_error"] = f"{type(e).__name__}: {e}"
    try:   # start dates for work and money steps (Muhurta Chintamani lists + the person's tarabala/chandrabala), next 90 days
        conn["muhurta"] = {e: x for e, x in CN.muhurta_dates(b, today).items() if e in ("job_start", "business_start", "property_purchase")}
    except Exception as e:  # noqa: BLE001
        conn["muhurta_error"] = f"{type(e).__name__}: {e}"
    books = RPK._safe_coded(v, intake.get("gender"), True, __import__("datetime").date.fromisoformat(str(today)[:10]), b)
    books = {"client": [x for x in books.get("client", []) if x["axis"] in ("money", "status", "property", "spending", "fortune", "courage")],
             "error": books.get("error")}
    return {"name": intake.get("name", ""), "today": today, "areas": areas, "connected": conn, "books_weighed": books, "start": start, "lagna": v["lagna"]["sign"],
            "planets": [{k: p[k] for k in ("name", "sign", "house", "nakshatra", "dignity") if k in p} for p in v["planets"]],
            "dasha_now": now, "career_fit": cf, "wealth": wealth(b, today), "profession_compare": cmp_, "robust": robust, "arrangements": arrangements, "life_path": lp, "bands": [{**x, "fit_level": (ra["roles"].get(x["key"]) or {}).get("fit", {}).get("level")} for x in bands], "year_plan": yp, "role_assessment": ra,
            "classical_verse_layer": {"note": "direct classical verses whose condition this chart meets at every time in the window; "
                                      "shown beside each occupation against random charts, never weighted, never ranked, never "
                                      "changing its verdict; a verse met is not a prediction (no tested predictive validity)",
                                      "above_typical": sorted(k for k, x in ov6.items() if x.get("above_typical")),
                                      "expected_by_chance": "with %d occupations and two counts each, about %d would sit above the "
                                      "95th random-chart percentile by chance alone" % (len(ov6), round(len(ov6) * 2 * 0.05)),
                                      "occupations": ov6},
            "gates": job_business_gates(intake.get("gates")), "coverage": items,
            "rules": ["Show bands, never decimals, when comparing paths.",
                      "Legal deadlines before astro dates.", "A way of working never changes an occupation's verdict; its cautions stay on that way.",
                      "Say 'read on k of n defining characteristics' beside every occupation read only in part; never call it a full fit.",
                      "Use role_assessment for fit levels and the 12 wealth dimensions; a chart-wide wealth reading is never comparative evidence between roles.",
                      "Classical verses met are shown only against random charts ('no more than a typical chart' or 'above 95% of random charts'), never as support, a score or a reason to rank.",
                      "Job -> own work only when every gate is met.", "No fear, no fate, no gems, no illness or death lines."]}


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--name", default=""); a.add_argument("--date", required=True); a.add_argument("--time", required=True)
    a.add_argument("--lat", type=float, required=True); a.add_argument("--lon", type=float, required=True)
    a.add_argument("--tz", type=float, default=5.5); a.add_argument("--intake", default="")
    a.add_argument("--today", default=datetime.now().date().isoformat()); a.add_argument("--out", required=True)
    x = a.parse_args()
    if os.path.abspath(x.out).startswith(os.path.abspath(os.path.join(HERE, "..", ".."))):
        sys.exit("refused: --out is inside the repo; client data stays outside it")
    y, m, d = map(int, x.date.split("-")); hh, mm = map(int, x.time.split(":"))
    intake = json.load(open(x.intake)) if x.intake else {}
    intake.setdefault("name", x.name)
    out = pack(BirthData(y, m, d, hh, mm, x.tz, x.lat, x.lon), intake, x.today)
    import full_check as FC         # owner, 1 Jan 2027: all 22 checks behind every report
    out["full_check"] = FC.require(FC.for_report(BirthData(y, m, d, hh, mm, x.tz, x.lat, x.lon), x.today))
    os.makedirs(os.path.dirname(os.path.abspath(x.out)), exist_ok=True)
    print("private check sheet:", FC.write_sheet(out["full_check"], os.path.abspath(x.out)))
    json.dump(out, open(x.out, "w"), indent=1, default=str)
    print("pack:", x.out)
    for r in out["bands"]:   # every occupation, by verdict then name (no top-N cut)
        print(f"  {r['name']}{' (tied with ' + ', '.join(r['tied_with']) + ')' if r['tied_with'] else ''}: {r['verdict']}{(' [fit: ' + r['fit_level'] + ']') if r.get('fit_level') else ''}{' (read on ' + r['read_on'] + ', not a full fit)' if r.get('scope') in ('partial', 'thin') else ''}, {r['stability']} (same verdict in {r['held_pct']}% of times x readings); " + (f"good on {r['base_good_pct']}% of random charts" if r['base_good_pct'] is not None else "the corpus cannot read this line") + (f"; classical verses: {r['classical_verses']['say']}" if r['classical_verses'].get('say') else ""))
    from role_report import md as _role_md
    rp = os.path.splitext(os.path.abspath(x.out))[0] + "_roles.md"
    open(rp, "w").write(_role_md(out["role_assessment"]))
    print("role comparison:", rp)
    print("robust:", out["robust"]["say"])
    print("coverage items:", len(out["coverage"]), "| gates met:", out["gates"]["met"], "of", out["gates"]["of"])
