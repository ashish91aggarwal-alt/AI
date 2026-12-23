#!/usr/bin/env python3
"""Padmini gate and renderer.

  check : python padmini_build.py check  DATA.json CHAINS.json      -> exit 1 on any failure
  render: python padmini_build.py render DATA.json CHAINS.json OUT.md (runs check first; refuses on failure)
  scaffold: python padmini_build.py scaffold DATA.json CHAINS.json   (the template: a skeleton with TODOs, no readings)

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
ACT_TYPES = {"vow", "conduct", "money", "care", "prayer", "daan", "gem", "puja", "lal_kitab", "vastu"}
WHEN = {"now", "next", "later", "never"}
MIN_WORDS = 5
# words that can only come from knowing the person (their work, platform, life), not from the chart
PERSONAL = ["tarot", "jyotish", "astrolog\\w*", "reels?", "clients?", "instagram", "youtube", "followers", "consultations?", "readings",
            "reading for people", "a reading", "wife", "husband"]
ACTION_ORDER = {"protect": 0, "strengthen": 1, "channel": 2, "calm": 3}
# a rule must name where it comes from: a book with a chapter, or an engine rule/system
SOURCE = re.compile(r"(BPHS|Bhava Kutuhalam|Brihat Parashara|Saravali|Jataka Parijata|Phaladeepika|Uttara Kalamrita|Bhrigu Sutras|Bhavartha Ratnakara|"
                    r"Hora Sara|Mansagari|Jataka Tattva|Hora Ratnam|Brihat Jataka|Lal Kitab|Padma Purana|Matsya Purana|Skanda Purana|Bhavishya Purana|Mangala Stotra|granth weigh|Vastu|balance [A-Z]\d|rule [BP]\d|\([BP]\d\)|fault rule|"
                    r"catalog|pressure check|domain model|balance check|yoga layer|wealth (layer|check)|functional roles|"
                    r"remedy path|Brihat Samhita|Deva Keralam|Garuda Purana|Agni Purana|Mantra Mahodadhi|Yajnavalkya|Muhurta Chintamani|"
                    r"scout(ed)? (lore|ledger)|nakshatra lore|Tajika|Lo Shu)", re.I)
ENGINE_LAYER = re.compile(r"(balance|fault rule|catalog|wealth|Lal Kitab|yoga|book|why-not|engine|Vastu|granth weigh|remedy path|connected layer|scout|muhurta)", re.I)
STRENGTH_NUM = re.compile(r"strength[^.()]{0,25}?\(?(\d\.\d\d)\)?", re.I)


def _get(d, path):
    for k in path.split("."):
        if isinstance(d, list):
            k = int(k)
        d = d[k]
    return d


def chains_version(ch):
    """Data version the chains were written for (scaffold stamps it; files from before 21 Dec 2026 have none = 1)."""
    return int(((ch or {}).get("meta") or {}).get("data_version") or 1)


def granth_index(data):
    """id -> granth remedy row (cards.<P>.granth_remedies), with its planet"""
    return {x["id"]: dict(x, planet=p) for p in PLANETS for x in (data["cards"][p].get("granth_remedies") or [])}


def _ref_in(ref, text):
    """the solution names the verse: the first book + verse of the row's ref must stand in the text"""
    norm = lambda s: re.sub(r"[^a-z0-9.\-]+", " ", s.lower()).strip()  # noqa: E731
    return norm(re.split(r";| \(| and ", ref)[0]) in norm(text)


def check_granth(data, ch):
    """Owner, 23 Dec 2026: a solution is a remedy a granth gives, with its verse and its weight; a habit or a money tip never
    stands as the solution. Applies to chains written for data version 3."""
    err, G = [], granth_index(data)
    for s in ch.get("planets", []):
        p, used = s["planet"], set()
        for n, it in enumerate(s["items"], 1):
            tag = f"{p} item {n} ({it.get('title', '')[:40]})"
            ids = it.get("granth") or []
            used |= set(ids)
            sol = f"{it.get('solution', '')} {it.get('so', '')}"
            if it["kind"] == "problem" and not ids and len(str(it.get("granth_none", "")).split()) < MIN_WORDS:
                err.append(f"{tag}: a problem needs 'granth' (ids from cards.<P>.granth_remedies) or 'granth_none' (why the books give nothing usable)")
            for i in ids:
                if i not in G:
                    err.append(f"{tag}: granth id '{i}' is not in the data"); continue
                if not _ref_in(G[i]["ref"], sol):
                    err.append(f"{tag}: the solution does not name the verse of {i} ({G[i]['ref']})")
                if G[i]["status"] == "held" and not re.search(r"\b(held|holds|waits?|not now)\b", sol, re.I):
                    err.append(f"{tag}: {i} is held back by the balance, and the solution does not say so")
            nums = {G[i]["weight"] for i in ids if i in G}
            for m in re.finditer(r"\bweight (\d+)", f"{sol} {it.get('chosen', '')}"):
                if int(m.group(1)) not in nums:
                    err.append(f"{tag}: weight {m.group(1)} is not the weight of a remedy cited there ({sorted(nums)})")
            for a in it.get("acts", []):
                if a.get("when") == "never" or a.get("type") == "vastu" or it["kind"] == "plan" and a.get("type") == "conduct":
                    continue
                g = G.get(a.get("id"))
                if not g:
                    err.append(f"{tag}: act '{a.get('name')}' has no granth remedy 'id'; a habit goes in 'support', never in the solution")
                elif g["status"] == "held":
                    err.append(f"{tag}: act '{a.get('name')}' uses {a['id']}, which the balance holds back ({g['held_why']})")
                elif a["type"] != g["kind"] or a.get("planet", p) != g["planet"]:
                    err.append(f"{tag}: act '{a.get('name')}' must be type {g['kind']} for {g['planet']}")
        top = next((x for x in data["cards"][p]["granth_remedies"] if x["status"] == "allowed"), None)
        if top and not any(i in used for i in [x["id"] for x in data["cards"][p]["granth_remedies"] if x["status"] == "allowed" and x["weight"] == top["weight"]]):
            err.append(f"{p}: the heaviest allowed remedy ({top['id']}, weight {top['weight']}) is used in no item")
    return err


def coverage_targets(data, ch=None):
    """Everything the engine found that a report must either explain or drop with a reason.
    The connected layer (padmini-data 2) is required for chains written for data version 2 (every new scaffold)."""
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
    cn = data.get("connected")          # padmini-data 2 (21 Dec 2026): the connected layer is part of what must be covered
    if cn and (ch is None or chains_version(ch) >= 2):
        for i, x in enumerate(cn.get("remedy_paths") or []):
            t[f"path:{i}:{x['planet']}"] = f"remedy path ({x['group']}): {x.get('goal')}"
        for x in (cn.get("lore") or {}).get("house_lord_verses") or []:
            t[f"lordverse:{x['lord_of']}"] = " ".join(l["text"] for l in x["lines"])
        for x in (cn.get("deep") or {}).get("shanti") or []:
            if not x.get("sensitive") and x.get("free"):
                t[f"shanti:{x['condition']}"] = " ".join(x["free"])
        for p in PLANETS:                 # home Vastu direction per planet (owner, 21 Dec 2026: connect everything)
            v = data["cards"][p].get("vastu")
            if v:
                t[f"vastu:{p}"] = f"{v['zone']} ({v['degrees']}): {v['step']}"
        for ax, x in (((data.get("paths") or {}).get("axes")) or {}).items():   # parts of life the schools agree on
            cm = x.get("combined") or {}
            if cm.get("firm") and ax in ((data.get("paths") or {}).get("client_axes") or []):
                t[f"school:{ax}"] = f"{ax}: {cm['lean']} ({', '.join(cm['agree'])} agree)"
        for x in cn.get("transits") or []:          # slow planets now, from the birth Moon (rulebook use / care words)
            t[f"transit:{x['planet']}"] = x.get("use") or x.get("care")
        wh = (cn.get("life_story") or {}).get("who_helps")
        if wh:
            t["help:who"] = f"{wh.get('who')} ({wh.get('why_who')}); channel: {wh.get('channel')} ({wh.get('why_channel')})"
        for e, x in (((cn.get("deep") or {}).get("muhurta") or {}).get("starts") or {}).items():
            if x.get("dates") or x.get("second"):
                t[f"muhurta:{e}"] = f"dates to {x['en']}: " + ", ".join(d["date"] for d in (x.get("dates") or x.get("second")))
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
                # a strength needs no remedy (data version 3): cause and rule are its chain, unless it cites a granth remedy
                plain = it["kind"] == "strength" and chains_version(ch) >= 3 and not it.get("granth")
                for f in (CHAIN[:3] if plain else CHAIN):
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
                for nv in (((data.get("connected") or {}).get("rulebook") or {}).get("never_advise") or []) if live else []:
                    w1 = set(re.findall(r"[a-z]{4,}", (nv.get("remedy") or "").lower())); w2 = set(re.findall(r"[a-z]{4,}", str(a.get("name", "")).lower()))
                    if w1 and len(w1 & w2) >= max(2, int(0.6 * len(w1))):
                        err.append(f"{tag}: act '{a.get('name')}' matches the remedy scout's never-advise list ({nv.get('remedy')})")
                if a["type"] == "gem" and live:
                    err.append(f"{tag}: gem offered ({a.get('name')}); the why-not list refuses every gem")
                if a["type"] == "daan" and live and not ab.get("daan_ok"):
                    err.append(f"{tag}: daan for {ap} but balance says daan_ok=false")
                if a["type"] in ("prayer", "puja", "vow") and live and not ab.get("prayer_ok"):
                    err.append(f"{tag}: prayer for {ap} but balance says prayer_ok=false"
                               + (" (borderline: birth-time check first)" if ab.get("borderline") else ""))
                if a["type"] in ("prayer", "puja") and a["when"] == "now" and not a.get("instead_of"):
                    row = f"{a.get('name')} ({ap})"
                    if row not in prayers_now:          # one prayer may answer several problems: it counts once
                        prayers_now.append(row)
                if live and ab.get("action") in ("protect",) and a["type"] in ("daan", "puja"):
                    err.append(f"{tag}: {a['type']} for protected {ap}")
        text = " ".join([s.get("summary", "")] + [str(it.get(f, "")) for it in s["items"] for f in ("cause", "rule", "so")])
        for m in STRENGTH_NUM.finditer(text):
            if abs(float(m.group(1)) - (card.get("S") or 0)) > 0.005:
                err.append(f"{p}: text says strength {m.group(1)}, engine S is {card.get('S')}")
    # facts about the person that are not in the chart (work, family, situation) must be declared, never slipped in
    ctx = ch.get("context", [])
    for c in ctx:
        if not c.get("fact") or not c.get("source"):
            err.append(f"context entry needs 'fact' and 'source' (where it came from): {c}")
    words = PERSONAL + [w.lower() for c in ctx for w in c.get("words", [])]
    for s in ch.get("planets", []):
        for n, it in enumerate(s["items"], 1):
            txt = " ".join(str(v) for v in it.values() if isinstance(v, str)).replace("Tarot Talk", "")
            hit = sorted({w for w in words if re.search(r"\b" + w + r"\b", txt, re.I)})
            if hit and not it.get("uses_context"):
                err.append(f"{s['planet']} item {n}: mentions {hit} (not from the chart); declare it in 'context' and set uses_context")
            if it.get("uses_context") and not ctx:
                err.append(f"{s['planet']} item {n}: uses_context but the 'context' list is empty")
    if chains_version(ch) >= 3:
        err += check_granth(data, ch)
    elif data["cards"]["Sun"].get("granth_remedies"):
        warn.append("chains were written before data version 3: their solutions are not checked against the granth remedies")
    blob = json.dumps(ch, ensure_ascii=False)
    if "TODO" in blob:
        err.append(f"{blob.count('TODO')} TODO placeholders left from the scaffold")
    if len(prayers_now) > 2:
        err.append(f"more than two prayers now (balance B7 cap): {prayers_now}")
    for y in ch.get("yogas", []):
        for c in y.get("covers", []):
            covered.add(c)
    for d in ch.get("dropped", []):
        if len(d.get("why", "").split()) < MIN_WORDS:
            err.append(f"dropped {d.get('covers')}: give the reason")
        covered.update(d.get("covers", []))
    targets = coverage_targets(data, ch)
    if data.get("connected") and chains_version(ch) < 2:
        warn.append("chains were written for data version 1: the connected layer (remedy paths, BPHS 24 lord verses, birth shanti) "
                    "is not checked; re-scaffold to cover it")
    for k, v in targets.items():
        if k not in covered:
            err.append(f"not covered and not dropped: {k} ({v})")
    for k in covered - set(targets):
        warn.append(f"covers '{k}' is not an engine finding (typo?)")
    return err, warn, prayers_now


def _short(t, n=170):
    t = t if len(t) <= n else re.split(r";|\. ", t)[0]
    return (t[:n].rsplit(" ", 1)[0] + " ..." if len(t) > n else t).rstrip(".").replace("|", "/")


def granth_table(rows, n=6):
    """the planet's granth remedies by weight: the best n, and always the heaviest allowed, held and conduct rows"""
    pick = rows[:n]
    for st, kinds in (("held", None), ("allowed", None), ("allowed", ("conduct",))):   # a way of living is never hidden under prayers
        x = next((r for r in rows if r["status"] == st and (not kinds or r["kind"] in kinds)), None)
        if x and x not in pick:
            pick.append(x)
    o = ["| Weight | What the book gives | Book and verse | Now? |", "|---|---|---|---|"]
    for r in sorted(pick, key=lambda r: (-r["weight"], r["status"])):
        o.append(f"| {r['weight']} | {_short(r['step'])} | {r['ref']} | {'Allowed' if r['status'] == 'allowed' else 'Held back: ' + r['held_why']} |")
    left = len(rows) - len(pick)
    return o + ([f"", f"{left} more, none heavier than the first six, {'is' if left == 1 else 'are'} not shown."] if left > 0 else []) + [""]


def render(data, ch):
    cards = data["cards"]; m = data["meta"]
    o = [f"# {ch.get('title') or m['name'] + ': every planet, good and bad side, from the engine'}", ""]
    if ch.get("intro"): o += [ch["intro"], ""]
    if ch.get("context"):
        o += ["**What this report knew about you besides your chart.** These facts did not come from the chart or the engine; they were used only to pick examples, and items that use them are marked *(uses what we know about you)*:", ""]
        o += [f"- {c['fact']} (source: {c['source']})" for c in ch["context"]] + [""]
    now_pr = {}
    for s in ch["planets"]:
        for it in s["items"]:
            for a in it.get("acts", []):
                if a.get("type") in ("prayer", "puja") and a.get("when") == "now" and not a.get("instead_of"):
                    names = now_pr.setdefault(a.get("planet", s["planet"]), [])
                    if a.get("name") not in names:
                        names.append(a.get("name"))
    o += ["## At a glance", "", "| Planet | Where it sits | Houses it rules | For or against you | Strength (S) | What the engine does | Prayer allowed? | Prayer in your plan now | Daan? |",
          "|---|---|---|---|---|---|---|---|---|"]
    verb = {"protect": "Protect", "strengthen": "Build gently", "calm": "Calm", "channel": "Use well (channel)"}
    for s in ch["planets"]:
        c = cards[s["planet"]]; b = c["balance"] or {}
        how = ("conduct + prayer" if s["planet"] in now_pr else
               "prayer when a place is free" if b.get("prayer_ok") and chains_version(ch) >= 3 else "conduct only")
        allowed = "Yes" if b.get("prayer_ok") else ("No (birth-time check first)" if b.get("borderline") else "No")
        o.append(f"| {s['planet']} | {c['sign']}, house {c['house']}{', ' + c['dignity'].replace('_', ' ') if c.get('dignity') and c['dignity'] not in ('neutral', 'friend', 'enemy', 'great_friend', 'great_enemy') else ''} | "
                 f"{', '.join(map(str, c.get('owns') or [])) or 'none'} | {c.get('role')} | {c.get('S')}{' (at the enough line)' if b.get('borderline') else ''} | "
                 f"{verb.get(b.get('action'), b.get('action'))}: {how} | {allowed} | {'; '.join(now_pr.get(s['planet'], [])) or 'none'} | {'Yes' if b.get('daan_ok') else 'No'} |")
    o += ["", ch.get("how_to_read", "Every item below is one full chain: what you notice, the cause in your chart, the rule that links the two, "
                                     "the solution, how it helps, and how the engine chose it. "
                                     + ("A solution is always a remedy a book gives, with its verse and weight. " if chains_version(ch) >= 3 else "") + "Items whose chain the engine cannot complete are left out."), ""]
    if ch.get("weights_note"):
        o += ["## How the remedies are weighed", "", ch["weights_note"], ""]
    for s in ch["planets"]:
        o += [f"## {s['planet']}: {s['title']}", "", s.get("summary", ""), ""]
        if chains_version(ch) >= 3:
            o += [f"**What the granths give for {s['planet']}, heaviest first**", ""] + granth_table(cards[s["planet"]]["granth_remedies"])
        cnt = {"problem": 0, "strength": 0}
        for it in s["items"]:
            if it["kind"] in cnt:
                cnt[it["kind"]] += 1
                o += [f"### {it['kind'].title()} {cnt[it['kind']]}: {it['title']}" + (" *(uses what we know about you)*" if it.get("uses_context") else ""), ""]
                o += [f"- **{LABEL[f]}:** {it[f]}" for f in CHAIN if it.get(f)]
                if it["kind"] == "strength" and not it.get("solution"):
                    o.append("- **Solution:** none needed. This is a strength to keep.")
                if it.get("support"):
                    o.append(f"- **Everyday support (a habit, not a granth remedy):** {it['support']}")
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
        o += ["## " + (ch.get("left_out_title") or "Left out for your chart, and why"), "", ch.get("left_out_intro", ""), ""]
        o += [f"- **{x['title']}.** {x['text']}" for x in ch["left_out"]] + [""]
    o += ["## Sources and limits", "", ch.get("sources_intro", ""), "",
          f"Engine commit `{(m.get('engine_commit') or '?')[:10]}`, data tool {m.get('tool')}, read on {m['inputs']['today']}.", ""]
    o += [f"- {x}" for x in ch.get("limits", [])]
    return "\n".join(o) + "\n"


def scaffold(data):
    """A CHAINS.json skeleton built from the data: sections in the engine's order, each finding placed as a TODO item.
    It holds no reading and no verse: every text field is a TODO that says what must go there."""
    cards = data["cards"]; targets = coverage_targets(data)
    why = {x["planet"]: x for x in data["problem_reading"]["why_not"].get("planets", [])}
    order = sorted(PLANETS, key=lambda p: (ACTION_ORDER.get((cards[p]["balance"] or {}).get("action"), 9), -(cards[p].get("S") or 0)))
    home = {}
    for k in targets:
        kind = k.split(":")[0]
        if kind == "fault":
            home.setdefault(k.split(":")[1], []).append(k)
        elif kind == "trait":
            tr = next(t for t in data["classical"]["traits_shown"] if t["key"] == k[6:])
            pl = sorted((p for p in tr["planets"] if p in PLANETS), key=lambda p: -max(r["weight"] for r in tr["planets"][p]))
            home.setdefault(pl[0] if pl else "_place_me", []).append(k)
        elif kind == "yoga":
            mem = k.split("|")[1].split("+")
            home.setdefault(mem[0] if mem[0] else "_place_me", []).append(k)
        elif kind == "path":                      # remedy path: its own planet
            home.setdefault(k.split(":")[2], []).append(k)
        elif kind == "transit":                   # slow planet now: its own section
            home.setdefault(k.split(":")[1], []).append(k)
        elif kind == "help":                      # who helps: the planet life_story names
            home.setdefault(((data["connected"].get("life_story") or {}).get("who_helps") or {}).get("who_planet") or "_place_me", []).append(k)
        elif kind == "vastu":                     # home direction: the planet's own section
            home.setdefault(k.split(":")[1], []).append(k)
        elif kind == "lordverse":                 # BPHS 24 verse: the lord's section
            x = next(v for v in data["connected"]["lore"]["house_lord_verses"] if str(v["lord_of"]) == k.split(":")[1])
            home.setdefault(x["planet"], []).append(k)
        else:
            home.setdefault("_place_me", []).append(k)
    T = {"notice": "TODO what the person sees in daily life, no astrology words",
         "cause": "TODO the placement/lordship/aspect in THIS chart (from cards, pack.mechanism)",
         "rule": "TODO the rule linking cause to effect + its book and verse, or engine rule id, exactly as the data gives it",
         "solution": "TODO the remedy a granth gives, from cards.<P>.granth_remedies, heaviest allowed first: the step, its book and verse, 'weight N'; say when a heavier one is held back and why. Never a habit or money tip (those go in 'support', optional)",
         "helps": "TODO the mechanism: why this step answers this cause",
         "chosen": "TODO the granth weighing: its weight and the four parts (call, source, fit, agree), then what the balance check allowed or held back"}
    secs = []
    for p in order:
        c = cards[p]; b = c["balance"] or {}
        items = [dict(kind="TODO problem or strength", title=f"TODO plain-words name for {k}", **T, covers=[k], granth=["TODO ids from cards.<P>.granth_remedies, or remove and give granth_none"],
                      acts=[{"type": "TODO prayer|vow|conduct|daan (the row's kind)", "id": "TODO granth id", "name": "TODO", "when": "TODO now|next|later|never"}],
                      refs=[f"cards.{p}.balance"]) for k in home.get(p, [])]
        w = why.get(p)
        if w or b.get("prayer_ok") is False or not b.get("daan_ok"):
            items.append({"kind": "plan", "title": f"TODO 'Why no ...' for {p}" + (f" (common: {w['gem']}; daan: {w['daan_items']})" if w else ""),
                          "cause": "TODO its balance in plain words", "rule": "TODO balance rule (P1/B2/B4/B7/check) from balance.why",
                          "so": "TODO now / next / later / not at all, from why_not and start_with.fallback", "acts": [], "refs": [f"cards.{p}.balance", "problem_reading.why_not"]})
        secs.append({"planet": p, "title": "TODO short title", "_facts": {k: c.get(k) for k in ("sign", "house", "dignity", "owns", "joined", "S", "E", "role")} | {
                     "action": b.get("action"), "dose": b.get("dose"), "prayer_ok": b.get("prayer_ok"), "daan_ok": b.get("daan_ok"), "borderline": b.get("borderline")},
                     "summary": "TODO where it sits, what it rules, strength, for/against, in plain words", "items": items})
    return {"meta": {"data_version": 3 if cards["Sun"].get("granth_remedies") else 2 if data.get("connected") else 1},
            "title": f"{data['meta']['name']}: every planet, good and bad side, from the engine",
            "intro": "TODO birth line, lagna, Moon sign, current period, and the start plan (start_with) in one paragraph",
            "weights_note": "TODO the four parts of the weight in plain words (engine/granth_remedies.py), and that it ranks remedies, it is not a chance of success",
            "context": [], "_place_me": home.get("_place_me", []), "planets": secs, "yogas": [], "dropped": [],
            "yoga_intro": "TODO", "yoga_note": "TODO", "left_out_intro": "TODO", "left_out": [], "sources_intro": "TODO", "limits": ["TODO"]}


def main(a):
    if len(a) == 3 and a[0] == "scaffold":
        json.dump(scaffold(json.load(open(a[1]))), open(a[2], "w"), indent=1, ensure_ascii=False)
        print("wrote", a[2], "- fill every TODO, move each _place_me finding into an item, yogas or dropped, then delete _place_me and _facts")
        return 0
    if len(a) < 3 or a[0] not in ("check", "render", "scaffold"):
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
