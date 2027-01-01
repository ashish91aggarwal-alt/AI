"""Readable comparison of roles: fit, the 12 wealth dimensions, arrangements, timing, coverage, evidence and reasons.
Renders role_assessment.assess() output as Markdown. Client files go to /tmp, never into the repo.

    python3 role_report.py --date 1990-03-15 --time 10:20 --lat 26.91 --lon 75.79 --roles software,religious \
        [--role-json spec.json] --today 2026-12-19 --out /tmp/roles.md
"""
from __future__ import annotations
import argparse, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "astro-engine", "engine"))
import role_assessment as RA  # noqa: E402
ARR_MODEL = RA.ARRANGEMENTS

SYM = {"favourable": "for", "adverse": "against", "neutral": "neutral", "conflicting": "conflicting", "unknown": "unknown",
       "no indication": "no indication", "excluded by policy": "excluded"}


def md(R: dict) -> str:
    L = ["# Roles compared: fit and wealth", "",
         f"_Engine {R['version']}, reading date {R['on']}, birth-time window +-{R['uncertainty_min']} min. "
         + R["status"] + "._", "",
         "**How to read this.** Each role is judged only on its own essential duties. Wealth is read in 12 separate "
         "dimensions; the chart-wide reading is the same for every role and is never used to compare them. Practical "
         "exposure comes from the working arrangement, not from the chart. Nothing here is an amount.", "",
         "**Coverage rule (fixed before results):** " + R["coverage_rule"]["why"] + ".", ""]
    C = R["comparison"]
    L += ["## Summary", "", "| role | fit | duties read | recommendation | why |", "|---|---|---|---|---|"]
    for k, x in R["roles"].items():
        rec = C["recommendation"][k]
        L.append(f"| {x['role']['en']} | {x['fit']['level']} | {x['fit']['coverage']} | {rec['say']} | {'; '.join(rec['why'])} |")
    for a in R["absent"]:
        L.append(f"| {a['key']} | not assessed | - | absent from the catalogue | {a['say']} |")
    for a in R.get("renamed", []):
        L.append(f"| {a['name']} ({a['key']}) | see its section | - | - | {a['say']} |")
    L += ["", C["no_winner"] + ".", ""]
    if C["tradeoffs"]:
        L += ["**Trade-offs:** " + " ".join(C["tradeoffs"]), ""]
    CW = R["chart_wide"]
    L += ["## Wealth: the chart-wide reading (the same for every role)", "",
          "| dimension | question | reading | state | holds over birth time | houses | evidence |", "|---|---|---|---|---|---|---|"]
    for d in RA.W12:
        ev = "; ".join(f"{t['inference']}: {t['chart_fact']} ({t['rule']})" for t in CW["trace"][d]) or CW["no_rule"].get(d, "no rule applies to this chart")
        L.append(f"| {d} | {CW['question'][d]} | {CW['bands'][d]} | {CW['state'][d]} | {'yes' if CW['stable_in_window'][d] else 'NO'} | "
                 f"{', '.join(map(str, CW['houses'][d])) or '-'} | {ev} |")
    L += ["", f"Earning against keeping: {CW['earning_vs_keeping']}.", ""]
    L += ["_" + CW["interaction_limits"] + "._", ""]
    if CW["interactions"]:
        L += ["**Same planet on both sides:** " + "; ".join(f"{i['planet']} supports earning and appears against {i['also_in']} "
                                                            f"({i['item']}, {i['rule']})" for i in CW["interactions"]), ""]
    else:
        L += ["**Same planet on both sides:** none found (no planet that supports earning also appears in adverse outflow, leakage, debt or retention evidence).", ""]
    L += ["Never known from a chart: " + ", ".join(CW["never_known"]) + ".", ""]
    L += ["## What separates the roles on wealth", "", "| dimension | roles differ on chart evidence? | why |", "|---|---|---|"]
    for d, x in C["dimensions"].items():
        L.append(f"| {d} | {'yes' if x['differs'] else 'no: withheld'} | {x['why']}{('. ' + x['practical_note']) if x.get('practical_note') else ''} |")
    L.append("")
    for k, x in R["roles"].items():
        r, f = x["role"], x["fit"]
        L += [f"## {r['en']}" + (f" ({r['key']})" if "#" in r["key"] else ""), "", f"_{r['source']}._" + (f" Ways not given; salaried assumed." if r.get("ways_assumed") else ""), ""]
        if r.get("unresolved_duties"):
            L += ["Unresolved duties (counted as unknown, never guessed): " + "; ".join(
                f"'{u['input']}' ({u['status']}{': ' + ', '.join(u.get('candidates', [])) if u.get('candidates') else ''})" for u in r["unresolved_duties"]), ""]
        wm = [m for m in (r.get("duty_matches") or []) if m.get("id") and m["status"] != "matched"]
        if wm:
            L += ["Duties read by word match (check them): " + "; ".join(
                f"'{m['input']}' read as {m['id']} (share of its words found: {m.get('score')})" for m in wm), ""]
        if r.get("invalid_inputs"):
            L += ["Inputs not recognised: " + ", ".join(r["invalid_inputs"]), ""]
        L += [f"**Fit: {f['level']}** ({f['coverage']}; confidence in the reading: {f['confidence']}). " + " ".join(f["reasons"]), "",
              "| essential duty | evidence | planets |", "|---|---|---|"]
        for d in f["duties"]:
            L.append(f"| {d['label']} | {SYM.get(d['state'], d['state'])}{(' (' + d['why'] + ')') if d.get('why') else ''} | {', '.join(d.get('planets', [])) or '-'} |")
        L += ["", "| aspect | reading | relevance |", "|---|---|---|"]
        for n, s in x["suitability"].items():
            st = s["state"] if s["state"] is not None else f["level"]
            L.append(f"| {n} | {st} | {s.get('relevance', s.get('note', ''))} |")
        L += ["", "**Working arrangements** (exposure is practical, the same for every chart):", "",
              "| arrangement | chart reading of the arrangement | capital | income | delivery | operations | exposure |", "|---|---|---|---|---|---|---|"]
        grp = {}
        for lab, a in x["arrangements"].items():      # labels that are the same arrangement share one row
            grp.setdefault(ARR_MODEL.get(lab, lab), []).append(lab)
        for labs in grp.values():
            lab, a = " / ".join(labs), x["arrangements"][labs[0]]
            e, c = a["exposure"], a["chart"]["arrangement"]
            ex = "; ".join(v for vs in e["by_dimension"].values() for v in (vs if isinstance(vs, list) else [])) or "none beyond ordinary"
            L.append(f"| {lab} | {c['chart_reading']}{'' if c['stable'] in (None, True) else ' (changes with birth time)'} | {e['capital']} | "
                     f"{e['by_dimension']['income continuity']} | {e['delivery']} | {e['operations']} | {ex} |")
        L += ["", "**Wealth for this role** (role-specific evidence only; chart-wide reading above):", ""]
        g = x["wealth"]["earning capacity"]["role_specific_chart"]
        L.append("- earning capacity: " + ("; ".join(f"{v['text']} ({v['rule']}; domain {', '.join(v['domains'])})" for v in g)
                                           if g else "no role-specific chart evidence; the chart-wide reading applies"))
        L.append("- all other dimensions: no role-specific chart evidence in the engine; only arrangement exposure differs (table above)")
        L += ["", "**Timing:** " + x["timing"]["say"] + ". " + R["timing"]["date_note"] + "."]
        for p in x["timing"]["periods_touching_essential_duties"][:8]:
            L.append(f"- {p['period']} ({p['start']} to {p['end']}): {', '.join(p['lords_on_essential_duties'])} signifies an essential duty; "
                     f"planet readings {p['lord_verdicts']}")
        L += ["", "**Sensitivity:** " + "; ".join(x["sensitivity"]) + ".", ""]
    L += ["## Periods ahead and the wealth dimensions", "", "_" + R["timing"]["natal_vs_period"] + "; " + R["timing"]["layer"] + "._", "",
          "| period | from | to | maha lord in | antar lord in |", "|---|---|---|---|---|"]
    for p in R["timing"]["periods"][:20]:
        fm = lambda ln: ", ".join(f"{d} ({v})" for d, v in ln["wealth_dimensions"].items()) or "none"
        L.append(f"| {p['maha']}/{p['antar']} | {p['start']} | {p['end']} | {fm(p['maha_links'])} | {fm(p['antar_links'])} |")
    L += ["", "_Repeated runs under related assumptions measure sensitivity, not predictive accuracy._", ""]
    return "\n".join(L)


if __name__ == "__main__":
    from chart import BirthData
    a = argparse.ArgumentParser()
    a.add_argument("--date", required=True); a.add_argument("--time", required=True)
    a.add_argument("--lat", type=float, required=True); a.add_argument("--lon", type=float, required=True)
    a.add_argument("--tz", type=float, default=5.5); a.add_argument("--today", required=True)
    a.add_argument("--roles", default=""); a.add_argument("--role-json", default="")
    a.add_argument("--out", required=True); a.add_argument("--json", default="")
    x = a.parse_args()
    for p in (x.out, x.json):
        if p and os.path.abspath(p).startswith(os.path.abspath(os.path.join(HERE, ".."))):
            sys.exit("refusing to write a client file inside the repository; use /tmp")
    y, m, d = map(int, x.date.split("-")); hh, mm = map(int, x.time.split(":"))
    b = BirthData(y, m, d, hh, mm, x.tz, x.lat, x.lon)
    roles = [r for r in x.roles.split(",") if r]
    if x.role_json:
        sp = json.load(open(x.role_json))
        roles += sp if isinstance(sp, list) else [sp]
    R = RA.assess(b, x.today, roles)
    import full_check as FC         # owner, 1 Jan 2027: all 22 checks behind every report
    fc = FC.require(FC.for_report(b, x.today, ("career_job", "business", "money_income", "savings_retention", "debt_loans")))
    open(x.out, "w").write(md(R))
    print("private check sheet:", FC.write_sheet(fc, x.out))
    if x.json:
        json.dump(R, open(x.json, "w"), indent=1, default=str)
    print("wrote", x.out)
