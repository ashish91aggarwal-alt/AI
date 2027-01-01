#!/usr/bin/env python3
"""Sacred report: one chart, everything the client reports hold back, for Ashish and Sakshi only.

    python tarot-talk/sacred/sacred_report.py --name "<Name>" --date YYYY-MM-DD --time HH:MM --lat <lat> --lon <lon> --tz 5.5 \
        --gender <male|female> --today YYYY-MM-DD --out /mnt/project-files/sacred/<name>/

Writes two working files: "Sacred report <Name> - engine notes.md" (what stands out, in the books' own short notes) and
"Sacred report <Name> - all rules.md" (every rule that holds). The report people read is made by readable.py, see SKILL.md.
It refuses to write inside a git repository, because this repository is public.
Data and method: astro-engine/engine/sacred.py. Same inputs and engine give the same files.
"""
import argparse
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "astro-engine", "engine"))
import sacred as S            # noqa: E402
from chart import BirthData   # noqa: E402

BANNER = "> **PRIVATE. For Ashish and Sakshi only. Never send, print or read out to a client.**"
MAX_RULES = 3                 # rules quoted under one finding; the rest are in the second file
SHOWN = 6                     # findings per part of life; the rest are named in one line


def _d(iso):
    y, m, d = iso.split("-")
    return f"{int(d)} {'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()[int(m) - 1]} {y}"


def _share(x):
    if x is None:
        return "not measured"
    if x < 0.005:
        return "in fewer than 1 of 100 charts"
    return f"in about {max(1, round(x * 100))} of 100 charts"


def _pl(n, w):
    return f"{n} {w}{'' if n == 1 else 's'}"


def _why(l):
    return (l["why_held"] or "").replace("gate: ", "word gate: ").strip().rstrip(".")


def _sure(f):
    a = "Very marked" if f["level"] == "strong" else "Marked"
    t = f"{a}: {_pl(f['n_rules'], 'rule')} from {_pl(len(f['books']), 'book')} say it, more than in {'95' if f['level'] == 'strong' else '80'} of 100 random charts."
    if f["contested"]:
        t += " But the opposite is marked just as strongly, so treat this as undecided."
    elif f["against"]["n_rules"]:
        t += f" {_pl(f['against']['n_rules'], 'rule')} {'says' if f['against']['n_rules'] == 1 else 'say'} the opposite, less strongly for this chart."
    else:
        t += " No tested rule says the opposite."
    if f["stable_share"] < 0.9:
        t += f" {round((1 - f['stable_share']) * 100)}% of these rules change if the birth time is off by 5 minutes."
    return t


def finding(f, R, seen):
    L = R["lines"]
    o = [f"#### {f['title']}", ""]
    # rare rules first, one line per verse; rules that hold in most charts are quoted only when nothing else is left
    pool = [i for i in f["rules"] if (L[i]["share"] or 0) <= 0.6] or f["rules"]
    fresh, refs = [], set()
    for i in sorted(pool, key=lambda i: i in seen):
        if L[i]["ref"] not in refs and len(fresh) < MAX_RULES:
            fresh.append(i); refs.add(L[i]["ref"])
    o.append("- **What the books say, and what in the chart causes it:**")
    for i in fresh:
        l = L[i]; seen.add(i)
        o.append(f"  - {l['cause']}: \"{l['text'].strip()}\" ({l['ref']}; holds {_share(l['share'])}{'; ' + l['note'] if l['note'] else ''})")
    o.append(f"- **How sure:** {_sure(f)}")
    opp = [i for i in f["against"]["ids"] if i in L]
    if opp:
        l = L[opp[0]]
        o.append(f"- **The other side:** {l['cause']}: \"{l['text'].strip()}\" ({l['ref']})")
    why = Counter(w.strip() for i in fresh for w in _why(L[i]).split(";")).most_common(3)
    o.append(f"- **Why clients never see it:** {'; '.join(w for w, _ in why)}.")
    if f["planets"]:
        o.append(f"- **Planet behind it:** {f['planets'][0]} (safe steps in part 4).")
    return o + [""]


def report(R, name) -> str:
    g = R["gates"]; F = R["findings"]; C = R["coverage"]
    marked = [f for f in F if f["level"] != "usual"]
    o = [f"# Sacred report: {name}", "", BANNER, "", f"Made for {_d(R['on'])}. {g['lagna']} lagna." +
         (f" Running period: {R['running']['md']}, sub-period {R['running']['ad']}, until {_d(R['running']['end'])}." if R["running"] else ""), "",
         "## How to read this", "",
         "- These are sentences from the books that we chose not to show clients. They are not facts about the person.",
         f"- {len(R['held_ids'])} held-back birth rules hold for this chart. Every chart has hundreds, and most of them are hard, because old books say hard things about almost everyone.",
         f"- So part 1 shows only what stands out against {g['base_charts']} random charts and is said by two or more books. Even so, some lines stand out by chance.",
         "- Each finding shows the other side too. Where both sides are strong, it says undecided.",
         "- No dates are given for death, illness, children or family. Our own tests found no timing method that beats chance."]
    if not g["lagna_stable"]:
        o.append("- **Birth time warning:** the lagna changes within 5 minutes of the given time. Confirm the time before using any house-based line.")
    elif g["unstable_vargas"]:
        o.append(f"- These divisional charts change within 5 minutes of the given time, so trust their lines less: {', '.join(g['unstable_vargas'])}.")
    if not g["sex_given"]:
        o.append("- Male or female was not given, so rules that need it were left out.")
    if not g["base_current"]:
        o.append("- The comparison with random charts is older than the rules. Rebuild it with `python engine/sacred.py --base`.")
    o += ["", "## 1. What stands out", ""]
    if not marked:
        o += ["Nothing held back stands out in this chart.", ""]
    seen = set()
    for th in S.ORDER:
        fs = [f for f in marked if f["theme"] == th]
        if not fs:
            continue
        fs.sort(key=lambda f: (f["contested"], f["level"] != "strong", -len(f["books"]), -f["score"], f["key"]))
        o += [f"### {S.TITLE[th]}", "", f"**How to use this part:** {R['handle'][th][0]}", ""]
        for f in fs[:SHOWN]:
            o += finding(f, R, seen)
        if fs[SHOWN:]:
            o += ["Also marked, with fewer books behind it: " + "; ".join(f["title"].lower() for f in fs[SHOWN:]) + ".", ""]
    usual = [f for f in F if f["level"] == "usual"]
    o += ["### Held back, but nothing special about this chart", "",
          "The books say these too, at a level most charts have or from a single book. Do not worry over them.", ""]
    for th in S.ORDER:
        u = list(dict.fromkeys(f["title"].lower() for f in usual if f["theme"] == th))
        if u:
            o.append(f"- **{S.TITLE[th]}:** {', '.join(u)}")
    o += ["", "## 2. Each school on its own, for the parts of life clients never see", "",
          "Each school reads the chart from its own books only. Then they are weighed together. The weights are our judgement, not proven by results.", "",
          "| Part of life | Together | Schools that lean good | Schools that lean hard |", "|---|---|---|---|"]
    nm = lambda k: R["schools"]["names"][k].split(" (")[0]
    for ax, x in R["schools"]["axes"].items():
        if x["client_sees"] or not x["combined"]:
            continue
        lean = {"+": "good", "-": "hard", "0": "middle"}[x["combined"]["lean"]] + (", firm" if x["combined"]["firm"] else "")
        up = [nm(k) for k, p in x["paths"].items() if p["lean"] == "+"]; dn = [nm(k) for k, p in x["paths"].items() if p["lean"] == "-"]
        o.append(f"| {ax.capitalize()} | {lean} | {', '.join(up) or 'none'} | {', '.join(dn) or 'none'} |")
    o += ["", "## 3. Periods: the held-back lines", ""]
    main = {}
    und = {}
    for p in R["periods"]:
        for l in p["main_period_lines"]:
            main.setdefault(p["md"], {})[l["id"]] = l
        for l in p["undated"]:
            und[l["id"]] = l
    q = lambda l: f"- \"{l['text'].strip()}\" ({l['ref']}). Cause: {l['cause']}. Held back: {_why(l)}." + (f" Note: {l['note']}." if l["note"] else "")
    for p in R["periods"]:
        if p["lines"]:
            o += [f"### {p['md']} period, {p['ad']} sub-period: {_d(p['start'])} to {_d(p['end'])}{' (now)' if p['now'] else ''}", ""] + [q(l) for l in p["lines"]] + [""]
    for md, ls in main.items():
        o += [f"### All through the {md} main period", ""] + [q(l) for l in ls.values()] + [""]
    if und:
        o += [f"There are also {len(und)} period lines on lifespan, illness, children or family. They are in the second file, without saying which period each belongs to.", ""]
    o += ["## 4. Safe steps for the planets behind the findings", "", "These come from the same remedy rules the client reports use. They are the part you may say aloud.", ""]
    for p, x in R["steps"].items():
        o += [f"### {p}", "", f"- **In the chart:** {x['chart']}", f"- **Why this route:** {x['mechanism']}", f"- **How it is treated:** {x['why_mode'][0].upper() + x['why_mode'][1:]}.", "- **Steps:**"]
        o += [f"  - {s['text']}{' Best on ' + s['day'] + '.' if s.get('day') else ''}" for s in x["steps"]] + [""]
    o += ["## 5. Remedies the books give, kept back", "", "For your knowledge only. Each one has a reason it is not advised.", ""]
    for r in R["remedies"]["rows"]:
        o.append(f"- **{r['planet']}** ({r['for']}): {r['text']} ({r['ref']}). Not advised: {_why(r)}.")
    if not R["remedies"]["rows"]:
        o.append("- None tied to this chart's placements.")
    if R["remedies"]["unsafe_not_printed"]:
        o.append(f"- Left out even here, because the steps could hurt a person or an animal: {R['remedies']['unsafe_not_printed']}.")
    o += ["", "## 6. Verse halves cut from the client reports", "", "The client reports show these verses with the hard half removed. This is the removed half.", ""]
    o += [f"- {l['cause']}: \"{l['text'].strip()}\" ({l['ref']}). Cut because: {_why(l)}." for l in R["lore"]] or ["- None for this chart."]
    o += ["", "## 7. What was checked", "", f"The library has {C['corpus_total']:,} rules. {C['held_back_total']:,} of them are held back from clients. For this chart:", "",
          "| Held-back rules | Count |", "|---|---|"]
    LAB = {"holds": "Hold for this chart (birth and running period)", "does not hold": "Do not hold for this chart now", "part of the condition cannot be tested": "Cannot be fully tested from birth details"}
    o += [f"| {LAB.get(k, k[0].upper() + k[1:])} | {n:,} |" for k, n in C["where"].items() if n]
    return "\n".join(o).rstrip() + "\n"


def appendix(R, name) -> str:
    L = R["lines"]
    o = [f"# Sacred report: {name} - all rules", "", BANNER, "",
         "Every held-back rule that holds for this chart, rarest first in each part. A rule that holds in most charts says little about this person.", ""]
    row = lambda l: (f"- \"{l['text'].strip()}\" ({l['ref']}). Cause: {l['cause']}. Holds {_share(l['share'])}. Held back: {_why(l)}."
                     + (f" Note: {l['note']}." if l["note"] else "") + (" Changes if the birth time is off by 5 minutes." if l["time_ok"] is False else ""))
    for th in S.ORDER:
        ls = sorted((L[i] for i in R["held_ids"] if L[i]["theme"] == th), key=lambda l: (l["share"] or 0, l["id"]))
        if ls:
            o += [f"## {S.TITLE[th]} ({len(ls)})", "", f"**How to use this part:** {R['handle'][th][0]}", ""] + [row(l) for l in ls] + [""]
    und = {l["id"]: l for p in R["periods"] for l in p["undated"]}
    if und:
        o += [f"## Period lines on lifespan, illness, children and family ({len(und)})", "",
              "Which period each belongs to is left out on purpose: no timing method here has beaten chance.", ""]
        o += [f"- \"{l['text'].strip()}\" ({l['ref']}). Held back: {_why(l)}." for _, l in sorted(und.items())]
    return "\n".join(o).rstrip() + "\n"


def in_git(path) -> bool:
    p = os.path.realpath(path)
    while True:
        if os.path.exists(os.path.join(p, ".git")):
            return True
        if os.path.dirname(p) == p:
            return False
        p = os.path.dirname(p)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True); ap.add_argument("--date", required=True); ap.add_argument("--time", required=True)
    ap.add_argument("--lat", type=float, required=True); ap.add_argument("--lon", type=float, required=True); ap.add_argument("--tz", type=float, default=5.5)
    ap.add_argument("--gender", choices=["male", "female"]); ap.add_argument("--today", required=True); ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if in_git(a.out):
        sys.exit("refused: the sacred report never goes inside a git repository (this one is public). Use /mnt/project-files/sacred/<name>/")
    y, m, d = map(int, a.date.split("-")); hh, mm = map(int, a.time.split(":"))
    R = S.read(BirthData(y, m, d, hh, mm, a.tz, a.lat, a.lon), a.today, gender=a.gender)
    import full_check as FC         # owner, 1 Jan 2027: all 22 checks behind every report
    fc = FC.require(FC.for_report(BirthData(y, m, d, hh, mm, a.tz, a.lat, a.lon), a.today))
    os.makedirs(a.out, exist_ok=True)
    print("wrote", FC.write_sheet(fc, os.path.join(a.out, f"Sacred report {a.name}.md")))
    for fn, txt in ((f"Sacred report {a.name} - engine notes.md", report(R, a.name)), (f"Sacred report {a.name} - all rules.md", appendix(R, a.name))):
        with open(os.path.join(a.out, fn), "w") as f:
            f.write(txt)
        print("wrote", os.path.join(a.out, fn), f"{len(txt) // 1024} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
