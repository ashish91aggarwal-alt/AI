#!/usr/bin/env python3
"""Sacred report, the version people read: full sentences written from the engine data, with a gate that keeps them honest.

    python tarot-talk/sacred/readable.py data   --name "<Name>" --date YYYY-MM-DD --time HH:MM --lat <lat> --lon <lon> --tz 5.5 \
        --gender <male|female> --today YYYY-MM-DD --out DATA.json
    python tarot-talk/sacred/readable.py todo   DATA.json                    the findings the reading must cover, with their rules
    python tarot-talk/sacred/readable.py check  DATA.json READING.json       the gate
    python tarot-talk/sacred/readable.py render DATA.json READING.json OUT.md

READING.json is written by hand from DATA.json only (format in SKILL.md). The gate fails when a rule named does not hold for the
chart, when a step is not one of the engine's own, when a marked finding is neither explained nor set aside with a reason,
or when the wording slips back into notes: fragments, semicolons, verse numbers in the text, very long sentences.
Data and readings are private: this refuses to write inside a git repository.
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sacred_report as SR    # noqa: E402  (also puts the engine on the path)

TRUST = {"serious": "Take this seriously", "mind": "Keep this in mind", "undecided": "Undecided", "aside": "Do not believe this one"}
FIELDS = ("says", "cause", "against", "reading", "helps")
MIN_WORDS, MAX_WORDS, MIN_SENTENCE = 12, 34, 4
DEATH_AGE = re.compile(r"\b(?:at|age|aged|by|before|after) (?:age )?\d{1,2}\b", re.I)
HARM_LIFE = re.compile(r"\b(?:die|dies|death|short life|short-lived|lifespan|illness|widow)", re.I)


def _write(path, text):
    if SR.in_git(os.path.dirname(os.path.abspath(path))):
        sys.exit("refused: sacred data and reports never go inside a git repository (this one is public). Use /mnt/project-files/sacred/<name>/")
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    print("wrote", path, f"{len(text) // 1024} KB")


def marked(D):
    return [f for f in D["findings"] if f["level"] != "usual"]


def period_lines(D):
    return {l["id"]: l for p in D["periods"] for l in p["lines"] + p["main_period_lines"]}


def sentences(t):
    return [s for s in re.split(r"(?<=[.?!])\s+", t.strip()) if s]


def _wording(where, t, bad, least=MIN_WORDS):
    if len(t.split()) < least:
        bad.append(f"{where}: too short to explain anything ({len(t.split())} words)")
    if not re.search(r"[.?!]$", t.strip()):
        bad.append(f"{where}: does not end as a sentence")
    if ";" in t or "—" in t or "..." in t or "…" in t:
        bad.append(f"{where}: semicolon, dash or dots; write sentences")
    if re.search(r"\b\d+\.\d+|\bTODO\b|\([+-]\)", t):
        bad.append(f"{where}: verse number, code or TODO in the text; book references go in `rules`")
    for s in sentences(t):
        n = len(s.split())
        if n > MAX_WORDS or n < MIN_SENTENCE:
            bad.append(f"{where}: sentence of {n} words: {s[:70]}")


def step_ok(D, st):
    if st.get("theme"):
        return st["text"] in D["handle"].get(st["theme"], [""])[0]
    return any(st["text"] == s["text"] for s in (D["steps"].get(st.get("planet")) or {"steps": []})["steps"])


def check(D, C) -> list:
    bad = []; L = dict(D["lines"]); P = period_lines(D); keys = {f["key"]: f for f in marked(D)}
    if (C.get("on"), C.get("lagna")) != (D["on"], D["gates"]["lagna"]):
        bad.append("reading and data are not for the same chart and day (`on`, `lagna`)")
    for i, t in enumerate(C.get("short", [])):
        _wording(f"short[{i}]", t, bad, 8)
    if not C.get("short"):
        bad.append("no short version")
    seen_cover, seen_step, seen_rule = {}, {}, {}
    for n, it in enumerate(C["items"], 1):
        w = f"item {n} ({it.get('title', '?')[:40]})"
        if it.get("trust") not in TRUST:
            bad.append(f"{w}: trust must be one of {', '.join(TRUST)}")
        for k in FIELDS:
            _wording(f"{w} {k}", it.get(k, ""), bad)
        if not it.get("rules"):
            bad.append(f"{w}: names no rule")
        for r in it.get("rules", []) + it.get("other", []):
            if r not in L and r not in P:
                bad.append(f"{w}: rule {r} does not hold for this chart")
        for r in it.get("rules", []):
            seen_rule.setdefault(r, []).append(n)
        for k in it.get("covers", []):
            if k not in keys:
                bad.append(f"{w}: {k} is not a marked finding")
            elif not set(it.get("rules", [])) & set(keys[k]["rules"]):
                bad.append(f"{w}: covers {k} but names none of its rules")
            seen_cover.setdefault(k, []).append(n)
        if not it.get("covers") and not it.get("period"):
            bad.append(f"{w}: covers no marked finding")
        st = it.get("step") or {}
        if not step_ok(D, st):
            bad.append(f"{w}: the step is not one of the engine's own: {st.get('text', '')[:60]}")
        seen_step.setdefault(st.get("text"), []).append(n)
        if it.get("school") and it["school"] not in D["schools"]["axes"]:
            bad.append(f"{w}: no school reading for {it['school']}")
        body = " ".join(it.get(k, "") for k in FIELDS)
        for s in sentences(body):
            if HARM_LIFE.search(s) and (DEATH_AGE.search(s) or re.search(r"\b20\d\d\b", s)):
                bad.append(f"{w}: an age or year beside life or illness: {s[:70]}")
    for k, why in C.get("aside", {}).items():
        if k not in keys:
            bad.append(f"aside {k}: not a marked finding")
        _wording(f"aside {k}", why, bad, 10)
        seen_cover.setdefault(k, []).append("aside")
    for k in keys:
        if k not in seen_cover:
            bad.append(f"marked finding not explained and not set aside: {k}")
    bad += [f"finding {k} is used twice: {v}" for k, v in seen_cover.items() if len(v) > 1]
    bad += [f"the same step is given twice: {v}" for t, v in seen_step.items() if len(v) > 1]
    bad += [f"rule {r} carries more than two items: {v}" for r, v in seen_rule.items() if len(v) > 2]
    return bad


def school_line(D, ax) -> str:
    p = [x["lean"] for x in D["schools"]["axes"][ax]["paths"].values() if x["lean"]]
    dn, up = p.count("-"), p.count("+")
    say = lambda n, w: f"{'none' if not n else n} {'leans' if n == 1 else 'lean'} {w}"
    mid = len(p) - dn - up
    rest = f", {say(up, 'good')} and {mid} {'stays' if mid == 1 else 'stay'} in the middle" if mid else f" and {say(up, 'good')}"
    return f"We also read this subject from {len(p)} schools of astrology, each on its own. Of these, {say(dn, 'hard')}{rest}."


def step_text(t) -> str:
    """The engine writes "With X: do this: like that"; two colons in a row read as notes, so print the same words as sentences"""
    m = re.match(r"(With [^:]+): ([^:]+): (.+)$", t)
    t = f"{m[1]}, {m[2]}. {m[3][0].upper()}{m[3][1:]}" if m else t
    t = t.replace("build the bond. Keep", "stay close. Keep")
    if m and re.search(r"your (?:mother|father)$", m[1]):       # one person, not a group
        her = "her" if m[1].endswith("mother") else "him"
        t = re.sub(r"\bthem\b", her, t)
    return t[0].upper() + t[1:]


def step_from(D, st) -> str:
    if st.get("theme"):
        return "This step comes from our safety rule for health, not from a verse."
    p = st["planet"]
    return f"This is the engine's step for {'the ' if p in ('Sun', 'Moon') else ''}{p}, a planet that needs {'calming' if D['steps'][p]['mode'] == 'settle' else 'strengthening'} in this chart."


def src(l) -> str:
    s = l["share"]; ref = re.sub(r"(?: \(third part, gutka\))?, approx\..*$", "", l["ref"])
    return ref + (f" ({'under 1' if s < 0.005 else max(1, round(s * 100))} in 100 charts)" if s is not None else "")


def render(D, C) -> str:
    L = {**period_lines(D), **D["lines"]}; g = D["gates"]; r = D["running"]
    o = [f"# Sacred report: {C['name']}", "", SR.BANNER, "",
         f"Made on {SR._d(D['on'])}. Rising sign {g['lagna']}. Running period {r['md']}, with {r['ad']} inside it until {SR._d(r['end'])}.", "",
         "## The short version", ""] + [f"- {t}" for t in C["short"]]
    o += ["", "## How to read this", "",
          "- These are the things the old books say about this chart that we never show a client. They are the books' claims, not facts about you.",
          f"- We compared this chart with {g['base_charts']} random charts and kept only what stands out here.",
          "- Each point tells you what the books say, what in the chart makes them say it, what speaks against it, and what we conclude.",
          "- Every step, except the one on health, comes from the engine's remedy rules. A planet that is difficult for your rising sign is calmed by giving, or by a habit that keeps it in check. A helpful or weak planet is strengthened by steady contact and steady habits.",
          "- The books used are listed under each point. Where we measured it, you also see how common the placement is. A placement found in many charts proves little.", ""]
    n = 0
    for part in C["parts"]:
        o += [f"## {part}", ""]
        for it in [x for x in C["items"] if x["part"] == part]:
            n += 1; st = it["step"]
            o += [f"### {n}. {it['title']}", "", f"**{TRUST[it['trust']]}.** {it['reading']}", "",
                  f"**What the books say.** {it['says']}", "", f"**What in the chart causes it.** {it['cause']}", "",
                  f"**What speaks against it.** {it['against']}" + (" " + school_line(D, it["school"]) if it.get("school") else ""), "",
                  f"**What to do.** {step_text(st['text'])} {it['helps']} {step_from(D, st)}", "",
                  "*Books behind this: " + "; ".join(dict.fromkeys(src(L[i]) for i in it["rules"])) + "." +
                  (" On the other side: " + "; ".join(dict.fromkeys(src(L[i]) for i in it["other"])) + "." if it.get("other") else "") + "*", ""]
    T = {f["key"]: f["title"] for f in marked(D)}
    o += ["## Claims we checked and set aside", "", "These also came up, but the reasoning behind them does not hold up well enough to give you as a reading.", ""]
    T["late_bloomer"] = "Early or late success"
    o += [f"- **{T[k]}.** {w}" for k, w in C.get("aside", {}).items()]
    o += ["", "## If you ever use this with someone else", "",
          "- Never repeat these lines to a client, even softened. Use them only to decide what to ask gently.",
          "- We give no age or year for death, illness, children or family. Our own tests found no timing method that beats chance.",
          "- The full list of every rule that matched is kept as a separate file, for checking a source."]
    return "\n".join(o).rstrip() + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
    d = sp.add_parser("data")
    for k in ("name", "date", "time", "today", "out"):
        d.add_argument("--" + k, required=True)
    d.add_argument("--lat", type=float, required=True); d.add_argument("--lon", type=float, required=True)
    d.add_argument("--tz", type=float, default=5.5); d.add_argument("--gender", choices=["male", "female"])
    for c, xs in (("todo", ["data"]), ("check", ["data", "reading"]), ("render", ["data", "reading", "out"])):
        q = sp.add_parser(c); [q.add_argument(x) for x in xs]
    a = ap.parse_args(argv)
    if a.cmd == "data":
        y, m, dd = map(int, a.date.split("-")); hh, mm = map(int, a.time.split(":"))
        D = SR.S.read(SR.BirthData(y, m, dd, hh, mm, a.tz, a.lat, a.lon), a.today, gender=a.gender)
        import full_check as FC         # owner, 1 Jan 2027: all 22 checks behind every report
        fc = FC.require(FC.for_report(SR.BirthData(y, m, dd, hh, mm, a.tz, a.lat, a.lon), a.today))
        _write(a.out, json.dumps(D, ensure_ascii=False, sort_keys=True, default=str))
        print("private check sheet:", FC.write_sheet(fc, a.out))
        return 0
    D = json.load(open(a.data, encoding="utf-8"))
    if a.cmd == "todo":
        for f in marked(D):
            ways = len({D["lines"][i]["cause"] for i in f["rules"]})
            print(f"\n{f['key']}: {f['title']} ({f['level']}; {f['n_rules']} rules on {ways} different placements; {f['against']['n_rules']} against)")
            for i in f["rules"][:8]:
                l = D["lines"][i]; print(f"  {i} | {l['cause']} | {l['text']} | {l['share']}")
            for i in [i for i in f["against"]["ids"] if i in D["lines"]][:4]:
                l = D["lines"][i]; print(f"  AGAINST {i} | {l['cause']} | {l['text']}")
        return 0
    C = json.load(open(a.reading, encoding="utf-8"))
    bad = check(D, C)
    if bad:
        print("GATE: FAIL"); [print(" -", b) for b in bad]
        return 1
    print("GATE: PASS", len(C["items"]), "points,", len(C.get("aside", {})), "set aside")
    if a.cmd == "render":
        _write(a.out, render(D, C))
    return 0


if __name__ == "__main__":
    sys.exit(main())
