#!/usr/bin/env python3
"""Padmini gate and renderer.

  check : python padmini_build.py check  DATA.json CHAINS.json      -> exit 1 on any failure
  render: python padmini_build.py render DATA.json CHAINS.json OUT.md (runs check first; refuses on failure)

DATA.json comes from padmini_data.py (engine output, never edited by hand).
CHAINS.json is written by the agent; its format is in SKILL.md and examples/.
The gate is what makes two agents' reports agree: the same items must be covered,
the same remedies are allowed or refused, and every item is a full chain.
"""
import json, re, sys

PLANETS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
CHAIN = ["notice", "cause", "rule", "solution", "helps", "chosen"]
LABEL = {"notice": "What you notice", "cause": "Cause in your chart", "rule": "Rule", "solution": "Solution",
         "helps": "How it helps", "chosen": "How the engine chose it", "so": "So"}
ACT_TYPES = {"conduct", "money", "care", "prayer", "daan", "gem", "puja", "lal_kitab", "vastu"}
WHEN = {"now", "next", "later", "never"}
MIN_WORDS = 5
# a rule must name where it comes from: a book with a chapter, or an engine rule/system
SOURCE = re.compile(r"(BPHS|Brihat Parashara|Saravali|Jataka Parijata|Phaladeepika|Uttara Kalamrita|Bhrigu Sutras|Bhavartha Ratnakara|"
                    r"Hora Sara|Mansagari|Jataka Tattva|Hora Ratnam|Brihat Jataka|Lal Kitab|Vastu|balance [A-Z]\d|rule [BP]\d|\([BP]\d\)|fault rule|"
                    r"catalog|pressure check|domain model|balance check|yoga layer|wealth (layer|check)|functional roles)", re.I)
ENGINE_LAYER = re.compile(r"(balance|fault rule|catalog|wealth|Lal Kitab|yoga|book|why-not|engine|Vastu)", re.I)
STRENGTH_NUM = re.compile(r"strength[^.()]{0,25}?\(?(\d\.\d\d)\)?", re.I)


def _get(d, path):
    for k in path.split("."):
        if isinstance(d, list):
            k = int(k)
        d = d[k]
    return d


def coverage_targets(data):
    """Everything the engine found that a report must either explain or drop with a reason."""
    t = {}
    for p in PLANETS:
        for f in (data["cards"][p].get("chart_faults") or []):
            t[f"fault:{p}:{f[0]}"] = f[1]
    for tr in data["classical"]["traits_shown"]:
        t[f"trait:{tr['key']}"] = tr["en"]
    for dim, v in data["wealth"]["ratings"].items():
        if v not in ("No indication", "Unknown") and dim != "assets":
            t[f"wealth:{dim}"] = v
    for y in data["pack"]["yogas"]:
        t[f"yoga:{y['name']}|{'+'.join(y.get('members') or [])}"] = y.get("level")
    return t


def check(data, ch):
    err, warn = [], []
    cards = data["cards"]
    secs = {s["planet"]: s for s in ch.get("planets", [])}
    covered, prayers_now = set(), []
    for p in PLANETS:
        if p not in secs:
            err.append(f"{p}: no section (every planet must be covered)")
    for s in ch.get("planets", []):
        p = s["planet"]; card = cards.get(p)
        if not card:
            err.append(f"unknown planet section {p}"); continue
        bal = card["balance"] or {}
        if not any(it["kind"] in ("problem", "strength") for it in s["items"]):
            err.append(f"{p}: no problem or strength chain")
        for n, it in enumerate(s["items"], 1):
            tag = f"{p} item {n} ({it.get('title', '')[:40]})"
            if it["kind"] in ("problem", "strength"):
                for f in CHAIN:
                    if len(str(it.get(f, "")).split()) < MIN_WORDS:
                        err.append(f"{tag}: '{LABEL[f]}' missing or under {MIN_WORDS} words")
                if it.get("chosen") and not ENGINE_LAYER.search(it["chosen"]):
                    err.append(f"{tag}: 'How the engine chose it' names no engine layer")
            elif it["kind"] == "plan":
                for f in ("rule", "so"):
                    if len(str(it.get(f, "")).split()) < MIN_WORDS:
                        err.append(f"{tag}: '{LABEL[f]}' missing")
            else:
                err.append(f"{tag}: kind must be problem, strength or plan")
            if it.get("rule") and not SOURCE.search(it["rule"]):
                err.append(f"{tag}: rule names no book or engine rule")
            if not it.get("refs"):
                err.append(f"{tag}: no refs into the data file")
            for r in it.get("refs", []):
                try:
                    _get(data, r)
                except Exception:  # noqa: BLE001
                    err.append(f"{tag}: ref '{r}' not in data")
            for c in it.get("covers", []):
                covered.add(c)
            for a in it.get("acts", []):
                if a.get("type") not in ACT_TYPES or a.get("when") not in WHEN:
                    err.append(f"{tag}: bad act {a}"); continue
                ap = a.get("planet", p); ab = (cards.get(ap) or {}).get("balance") or {}
                live = a["when"] != "never"
                if a["type"] == "gem" and live:
                    err.append(f"{tag}: gem offered ({a.get('name')}); the why-not list refuses every gem")
                if a["type"] == "daan" and live and not ab.get("daan_ok"):
                    err.append(f"{tag}: daan for {ap} but balance says daan_ok=false")
                if a["type"] in ("prayer", "puja") and live and not ab.get("prayer_ok"):
                    err.append(f"{tag}: prayer for {ap} but balance says prayer_ok=false"
                               + (" (borderline: birth-time check first)" if ab.get("borderline") else ""))
                if a["type"] in ("prayer", "puja") and a["when"] == "now" and not a.get("instead_of"):
                    prayers_now.append(f"{a.get('name')} ({ap})")
                if live and ab.get("action") in ("protect",) and a["type"] in ("daan", "puja"):
                    err.append(f"{tag}: {a['type']} for protected {ap}")
        text = " ".join([s.get("summary", "")] + [str(it.get(f, "")) for it in s["items"] for f in ("cause", "rule", "so")])
        for m in STRENGTH_NUM.finditer(text):
            if abs(float(m.group(1)) - (card.get("S") or 0)) > 0.005:
                err.append(f"{p}: text says strength {m.group(1)}, engine S is {card.get('S')}")
    if len(prayers_now) > 2:
        err.append(f"more than two prayers now (balance B7 cap): {prayers_now}")
    for y in ch.get("yogas", []):
        for c in y.get("covers", []):
            covered.add(c)
    for d in ch.get("dropped", []):
        if len(d.get("why", "").split()) < MIN_WORDS:
            err.append(f"dropped {d.get('covers')}: give the reason")
        covered.update(d.get("covers", []))
    targets = coverage_targets(data)
    for k, v in targets.items():
        if k not in covered:
            err.append(f"not covered and not dropped: {k} ({v})")
    for k in covered - set(targets):
        warn.append(f"covers '{k}' is not an engine finding (typo?)")
    return err, warn, prayers_now


def render(data, ch):
    cards = data["cards"]; m = data["meta"]
    o = [f"# {ch.get('title') or m['name'] + ': every planet, good and bad side, from the engine'}", ""]
    if ch.get("intro"): o += [ch["intro"], ""]
    now_pr = {}
    for s in ch["planets"]:
        for it in s["items"]:
            for a in it.get("acts", []):
                if a.get("type") in ("prayer", "puja") and a.get("when") == "now" and not a.get("instead_of"):
                    now_pr.setdefault(a.get("planet", s["planet"]), []).append(a.get("name"))
    o += ["## At a glance", "", "| Planet | Where it sits | Houses it rules | For or against you | Strength (S) | What the engine does | Prayer allowed? | Prayer in your plan now | Daan? |",
          "|---|---|---|---|---|---|---|---|---|"]
    verb = {"protect": "Protect", "strengthen": "Build gently", "calm": "Calm", "channel": "Use well (channel)"}
    for s in ch["planets"]:
        c = cards[s["planet"]]; b = c["balance"] or {}
        how = "conduct + prayer" if s["planet"] in now_pr else "conduct only"
        allowed = "Yes" if b.get("prayer_ok") else ("No (birth-time check first)" if b.get("borderline") else "No")
        o.append(f"| {s['planet']} | {c['sign']}, house {c['house']}{', ' + c['dignity'].replace('_', ' ') if c.get('dignity') and c['dignity'] not in ('neutral', 'friend', 'enemy', 'great_friend', 'great_enemy') else ''} | "
                 f"{', '.join(map(str, c.get('owns') or [])) or 'none'} | {c.get('role')} | {c.get('S')}{' (at the enough line)' if b.get('borderline') else ''} | "
                 f"{verb.get(b.get('action'), b.get('action'))}: {how} | {allowed} | {'; '.join(now_pr.get(s['planet'], [])) or 'none'} | {'Yes' if b.get('daan_ok') else 'No'} |")
    o += ["", ch.get("how_to_read", "Every item below is one full chain: what you notice, the cause in your chart, the rule that links the two, "
                                     "the solution, how it helps, and how the engine chose it. Items whose chain the engine cannot complete are left out."), ""]
    for s in ch["planets"]:
        o += [f"## {s['planet']}: {s['title']}", "", s.get("summary", ""), ""]
        cnt = {"problem": 0, "strength": 0}
        for it in s["items"]:
            if it["kind"] in cnt:
                cnt[it["kind"]] += 1
                o += [f"### {it['kind'].title()} {cnt[it['kind']]}: {it['title']}", ""]
                o += [f"- **{LABEL[f]}:** {it[f]}" for f in CHAIN]
            else:
                o += [f"### {it['title']}", ""]
                o += [f"- **{LABEL[f]}:** {it[f]}" for f in ("cause", "rule", "so") if it.get(f)]
            o.append("")
    if ch.get("yogas"):
        o += ["## Combinations (yogas) and where their steps are", "", ch.get("yoga_intro", ""), "",
              "| Yoga | Cause in your chart | Rule | What it promises | Steps that activate it |", "|---|---|---|---|---|"]
        o += [f"| {y['name']} | {y['cause']} | {y['rule']} | {y['promise']} | {y['steps']} |" for y in ch["yogas"]]
        o += ["", ch.get("yoga_note", ""), ""]
    if ch.get("left_out"):
        o += ["## Left out for your chart, and why", "", ch.get("left_out_intro", ""), ""]
        o += [f"- **{x['title']}.** {x['text']}" for x in ch["left_out"]] + [""]
    o += ["## Sources and limits", "", ch.get("sources_intro", ""), "",
          f"Engine commit `{(m.get('engine_commit') or '?')[:10]}`, data tool {m.get('tool')}, read on {m['inputs']['today']}.", ""]
    o += [f"- {x}" for x in ch.get("limits", [])]
    return "\n".join(o) + "\n"


def main(a):
    if len(a) < 3 or a[0] not in ("check", "render"):
        sys.exit(__doc__)
    data = json.load(open(a[1])); ch = json.load(open(a[2]))
    err, warn, pn = check(data, ch)
    for w in warn: print("warn:", w)
    for e in err: print("FAIL:", e)
    n = sum(len(s["items"]) for s in ch.get("planets", []))
    print(f"{'FAILED' if err else 'PASSED'}: {len(err)} failures, {len(warn)} warnings, {n} items, prayers now: {pn}")
    if err:
        return 1
    if a[0] == "render":
        open(a[3], "w").write(render(data, ch)); print("wrote", a[3])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
