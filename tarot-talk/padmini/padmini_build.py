#!/usr/bin/env python3
"""Padmini gate and renderer.

  check : python padmini_build.py check  DATA.json CHAINS.json      -> exit 1 on any failure
  render: python padmini_build.py render DATA.json CHAINS.json OUT.md (runs check first; refuses on failure)
  annex : python padmini_build.py annex DATA.json OUT.md              (every verse behind the report; needs data version 4)
  scaffold: python padmini_build.py scaffold DATA.json CHAINS.json   (the template: a skeleton with TODOs, no readings)

DATA.json comes from padmini_data.py (engine output, never edited by hand).
CHAINS.json is written by the agent; its format is in SKILL.md and examples/.
The gate is what makes two agents' reports agree: the same items must be covered,
the same remedies are allowed or refused, and every item is a full chain.
"""
import json, re, sys
from datetime import date

PLANETS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
CHAIN = ["notice", "cause", "rule", "solution", "helps", "chosen"]
LABEL = {"notice": "What you notice", "cause": "Cause in your chart", "rule": "Rule", "solution": "Solution",
         "helps": "How it helps", "chosen": "How the engine chose it", "so": "So"}
ACT_TYPES = {"day gift", "vow", "conduct", "money", "care", "prayer", "daan", "gem", "puja", "lal_kitab", "vastu"}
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
                    r"scout(ed)? (lore|ledger)|Prasna Marga|Jyotish Sarva Sangrah|Kalaprakasika|Jyotishsar|Hora Ratnam|Sarvartha Chintamani|Chamatkar Chintamani|Brihat Samhita|nakshatra lore|Tajika|Lo Shu)", re.I)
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


VIEWS = {"lagna": "Lagna (the rising sign)", "houses": "The twelve houses and their lords", "combinations": "Yogas and doshas (combinations)",
         "birth_day": "Birth star, tithi, day, yoga and karana", "dasha": "Dasha (the period running now)", "gochar": "Gochar (where the slow planets are now)",
         "divisional": "Divisional charts (D9, D10 and others)", "ashtakavarga": "Ashtakavarga (points per sign)", "jaimini": "Jaimini (karakamsha)", "lal_kitab": "Lal Kitab"}


def verse_index(data):
    """id -> printed verse row of granth_readings (data version 4)"""
    g = data.get("granth_readings") or {}; v = g.get("views") or {}
    rows = [r for x in (g.get("planets") or {}).values() for r in x["rows"]] + [r for k in ("lagna", "combinations", "period") for r in g.get(k) or []]
    rows += [r for k in ("birth_day", "gochar") for r in v.get(k) or []] + [r for h in v.get("houses") or [] for r in h["verses"]]
    return {r["id"]: r for r in rows}


def view_rows(data):
    return {r["id"]: r for x in ((data.get("granth_readings") or {}).get("view_remedies") or {}).values() for r in x["rows"]}


def _items(ch):
    """(section name, planet or None, item) for every item: planet sections first, then the other views"""
    for s in ch.get("planets", []):
        for it in s["items"]: yield s["planet"], s["planet"], it
    for s in ch.get("views", []):
        for it in s["items"]: yield f"view {s['view']}", None, it


def check_readings(data, ch):
    """Owner, 23 Dec 2026: "Add complete proper readings from the granths" and every side of the chart, not planets only.
    Applies to chains written for data version 4."""
    err, V, G = [], verse_index(data), {**granth_index(data), **view_rows(data)}
    for s in ch.get("planets", []):
        g = s.get("granth_says") or {}
        if len(str(g.get("text", "")).split()) < 25:
            err.append(f"{s['planet']}: 'granth_says' (what the books say, in plain words) is missing or under 25 words")
        if len(g.get("verses") or []) < 3:
            err.append(f"{s['planet']}: 'granth_says' must cite at least 3 verse ids from granth_readings")
        for i in g.get("verses") or []:
            if i not in V: err.append(f"{s['planet']}: verse '{i}' is not in granth_readings")
            elif not _ref_in(V[i]["ref"], g.get("text", "")): err.append(f"{s['planet']}: 'granth_says' does not name {V[i]['ref']} ({i})")
    have = {s["view"]: s for s in ch.get("views", [])}
    for k in VIEWS:
        if k not in have or not have[k].get("items"):
            err.append(f"view '{k}' has no item: every side of the chart must be read")
    for s in ch.get("views", []):
        if s["view"] not in VIEWS:
            err.append(f"unknown view '{s['view']}'"); continue
        for n, it in enumerate(s["items"], 1):
            tag = f"view {s['view']} item {n} ({it.get('title', '')[:40]})"
            for f in ("notice", "cause", "rule"):
                if len(str(it.get(f, "")).split()) < MIN_WORDS: err.append(f"{tag}: '{LABEL[f]}' missing or under {MIN_WORDS} words")
            if it.get("kind") not in ("problem", "strength"): err.append(f"{tag}: kind must be problem or strength")
            if it.get("rule") and not SOURCE.search(it["rule"]): err.append(f"{tag}: rule names no book or engine rule")
            if not it.get("verses") and not it.get("refs"): err.append(f"{tag}: needs 'verses' (granth_readings ids) or 'refs' into the data")
            for i in it.get("verses") or []:
                if i not in V: err.append(f"{tag}: verse '{i}' is not in granth_readings")
                elif not _ref_in(V[i]["ref"], it.get("rule", "")): err.append(f"{tag}: the rule does not name {V[i]['ref']} ({i})")
            for r in it.get("refs") or []:
                try: _get(data, r)
                except Exception: err.append(f"{tag}: ref '{r}' not in data")  # noqa: BLE001
            if it["kind"] == "problem":
                for f in ("solution", "helps", "chosen"):
                    if len(str(it.get(f, "")).split()) < MIN_WORDS: err.append(f"{tag}: '{LABEL[f]}' missing or under {MIN_WORDS} words")
            err += _granth_item(tag, it, G, None)
    return err


def _granth_item(tag, it, G, p):
    """the solution rules shared by planet items and view items"""
    err = []; ids = it.get("granth") or []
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
        elif a["type"] != g["kind"] or g.get("planet") and a.get("planet", p) != g["planet"]:
            err.append(f"{tag}: act '{a.get('name')}' must be type {g['kind']}" + (f" for {g['planet']}" if g.get("planet") else ""))
    return err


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
            used |= set(it.get("granth") or [])
            err += _granth_item(tag, it, G, p)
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
    for s in ch.get("views", []):
        for it in s["items"]:
            for a in it.get("acts", []):
                if a.get("type") not in ACT_TYPES or a.get("when") not in WHEN or a.get("type") in ("gem", "daan") and a["when"] != "never":
                    err.append(f"view {s['view']}: bad act {a}"); continue
                if a["type"] in ("prayer", "puja") and a["when"] == "now" and not a.get("instead_of"):
                    row = f"{a.get('name')} ({a.get('planet')})"
                    if row not in prayers_now:
                        prayers_now.append(row)
    # facts about the person that are not in the chart (work, family, situation) must be declared, never slipped in
    ctx = ch.get("context", [])
    for c in ctx:
        if not c.get("fact") or not c.get("source"):
            err.append(f"context entry needs 'fact' and 'source' (where it came from): {c}")
    words = PERSONAL + [w.lower() for c in ctx for w in c.get("words", [])]
    for sec in dict.fromkeys(x[0] for x in _items(ch)):
        for n, it in enumerate([x[2] for x in _items(ch) if x[0] == sec], 1):
            txt = " ".join(str(v) for v in it.values() if isinstance(v, str)).replace("Tarot Talk", "")
            hit = sorted({w for w in words if re.search(r"\b" + w + r"\b", txt, re.I)})
            if hit and not it.get("uses_context"):
                err.append(f"{sec} item {n}: mentions {hit} (not from the chart); declare it in 'context' and set uses_context")
            if it.get("uses_context") and not ctx:
                err.append(f"{sec} item {n}: uses_context but the 'context' list is empty")
    if chains_version(ch) >= 3:
        err += check_granth(data, ch)
        if chains_version(ch) >= 4:
            err += check_readings(data, ch)
        elif data.get("granth_readings"):
            warn.append("chains were written before data version 4: the granth readings and the other views of the chart are not checked")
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


def _cell(t):
    return str(t).replace("|", "/")


def verse_table(rows, n=None):
    o = ["| Weight | Book and verse | Why it applies to you | What it says |", "|---|---|---|---|"]
    o += [f"| {r['weight']} | {_cell(r['ref'])} | {_cell(r['cause'][:1].upper() + r['cause'][1:])} | {_cell(r['text'])}{' †' if r.get('cut') else ''} |" for r in rows[:n]]
    return o + [""]


def says(data, p, s):
    """what the books say about one planet: the written reading, what books agree on, and the heaviest verses"""
    g = data["granth_readings"]["planets"][p]; t = s["granth_says"]
    o = [f"### What the granths say about your {p}", "", t["text"], ""]
    if g["agree"]:
        o += ["**Where two or more books say the same thing:**", ""]
        o += [f"- {a['en']} ({len(a['books'])} books: {', '.join(a['refs'][:4])}{' and more' if len(a['refs']) > 4 else ''})" for a in g["agree"][:5]] + [""]
    rows = g["rows"]; top = [r for r in rows if r["id"] in t["verses"]]
    top += [r for r in rows if r not in top][:max(0, 8 - len(top))]
    o += verse_table(sorted(top, key=lambda r: (-r["weight"], r["ref"])))
    return o + ([f"{len(rows) - len(top)} more verses for {p} are in the list of all verses.", ""] if len(rows) > len(top) else [])


def view_facts(data, k):
    """the computed table of a view: never typed by hand"""
    g = data["granth_readings"]; v = g["views"]
    if k == "houses":
        o = ["| House | Life area | Sign and lord | Lord sits in | Planets there | Points | Main verse for the lord |", "|---|---|---|---|---|---|---|"]
        for h in v["houses"]:
            r = h["verses"][0] if h["verses"] else None
            o.append(f"| {h['house']} | {h['area']} | {h['sign']}, {h['lord']} | house {h['lord_house']} | {', '.join(h['occupants']) or 'none'} | {h['points']} ({h['points_band']}) | {_cell(r['text']) + ' (' + r['ref'] + ')' if r else 'only a sensitive verse; private report'} |")
        return o + [""]
    if k == "divisional" and v.get("vargas"):
        d9, d10 = v["vargas"]["D9"], v["vargas"]["D10"]
        f = lambda x: f"{x['sign']}, house {x['house']}" + (f" ({x['dignity']}{' sign' if x['dignity'] == 'own' else ''})" if x["dignity"] else "")  # noqa: E731
        return [f"D9 rises in {d9['lagna']}, D10 rises in {d10['lagna']}.", "", "| Planet | D9 (marriage, inner strength) | D10 (work) |", "|---|---|---|"] + [f"| {p} | {f(d9['planets'][p])} | {f(d10['planets'][p])} |" for p in PLANETS] + [""]
    if k == "gochar":
        return ["| Planet | Now in | House from your birth Moon | Good places (Jyotish Sarva Sangrah p.51) | Points of that sign |", "|---|---|---|---|---|"] + [
            f"| {x['planet']} | {x['sign']} | {x['from_moon']} ({'good' if x['good'] else 'not a good place'}) | {', '.join(map(str, x['good_places']))} | {x['points']} |" for x in v["gochar_places"]] + [""]
    if k == "birth_day":
        return ["| Limb | Yours | What Mansagari says |", "|---|---|---|"] + [f"| {x['limb'].replace('_', ' ')} | {x['name']} | {_cell(x['text'])}{' †' if x['cut'] else ''} |" for x in v["birth_day"]] + [""]
    if k == "ashtakavarga":
        return ["| House | Sign | Points | Reading (BPHS 72.6) |", "|---|---|---|---|"] + [f"| {h['house']} ({h['area']}) | {h['sign']} | {h['points']} | {h['points_band']}{', over 40' if h['over_40'] else ''} |" for h in v["houses"]] + [""]
    rows = {"lagna": v["lagna"], "combinations": v["combinations"], "dasha": v["dasha"], "jaimini": v["jaimini"], "lal_kitab": v["lal_kitab"]}[k]
    return verse_table(sorted(rows, key=lambda r: (-r["weight"], r["ref"])), 8) + ([f"{len(rows) - 8} more are in the list of all verses.", ""] if len(rows) > 8 else [])


def render_views(data, ch):
    R = data["granth_readings"]["view_remedies"]; o = ["# The same chart from ten other sides", "", ch.get("views_intro", ""), ""]
    call = data["granth_readings"]["views"]["points_to"]
    if call:
        o += ["## Which planets these sides point to", "", "A planet is counted for a side when it is the lagna lord or sits in the lagna, rules a house with under 25 points, is part of a hard combination, runs the present period, or is in an adverse passage. This is the engine's tally, not a verse.", "", "| Planet | Sides that name it | Its heaviest granth remedy | Now? |", "|---|---|---|---|"]
        for p in sorted(PLANETS, key=lambda p: (-sum(p in x for x in call.values()), PLANETS.index(p))):
            on = [k for k, x in call.items() if p in x]
            if on:
                g = data["cards"][p]["granth_remedies"][0]
                o.append(f"| {p} | {', '.join(k.replace('_', ' ') for k in VIEWS if k in on)} | {_short(re.sub(r' *[(][^)]*[)]', '', g['step']), 110)} ({g['ref'].split(';')[0]}, weight {g['weight']}) | {'Allowed' if g['status'] == 'allowed' else 'Held back'} |")
        o.append("")
    for s in ch["views"]:
        k = s["view"]
        o += [f"## {VIEWS[k]}", "", s.get("summary", ""), ""] + view_facts(data, k)
        cnt = {"problem": 0, "strength": 0}
        for it in s["items"]:
            cnt[it["kind"]] += 1
            o += [f"### {it['kind'].title()} {cnt[it['kind']]}: {it['title']}", ""] + [f"- **{LABEL[f]}:** {it[f]}" for f in CHAIN if it.get(f)]
            if it["kind"] == "strength" and not it.get("solution"): o.append("- **Solution:** none needed. This is a strength to keep.")
            o.append("")
        r = R.get(k)
        if r:
            if r["rows"]:
                o += ["**What the granths give for this side, heaviest first**", "", "| Weight | What the book gives | Book and verse | Now? |", "|---|---|---|---|"]
                o += [f"| {x['weight']} | {_cell(x['step'])} | {x['ref']} | {'Allowed' if x['status'] == 'allowed' else 'Held back: ' + x['held_why']} |" for x in r["rows"]] + [""]
            if r["none"]: o += [f"**Granth remedy:** {r['none']}", ""]
    return o


def annex(data):
    """every printed verse of the chart, planet by planet and view by view"""
    g = data["granth_readings"]; v = g["views"]; n = g["summary"]; skip = n["not_printed"]
    say = {"modern": "from modern books", "more_conditions": "ask for a further condition the chart does not clearly meet", "sensitive": "speak only of death, illness, family harm or private matters",
           "case_verse": "Nadi verses or worked example charts", "absence": "say only what is missing", "act": "are acts the engine does not weigh yet", "other_subject": "written for questions, buildings or choosing dates"}
    tot = {k: sum(x for kk, x in skip.items() if kk in (k, "period_" + k)) for k in say}
    o = [f"# All granth verses for {data['meta']['name']}", "",
         f"{n['total']} verses, heaviest first. Each line is a short English meaning, not the Sanskrit. A † means part of the verse is left out here because it speaks of illness, death, family harm or another private matter.", "",
         "Not listed: " + "; ".join(f"{x} {say[k]}" for k, x in tot.items() if x) + ".", "",
         "The weight (0 to 100) = how old and trusted the book is × how directly the verse names your placement × how far the planet's strength supports it × how many books agree. It is the engine's own scale, not a verse, and not a chance that it comes true.", ""]
    for p in PLANETS: o += [f"## {p}", ""] + verse_table(g["planets"][p]["rows"])
    for t, k in (("Lagna", "lagna"), ("Combinations (yogas, two planets together, aspects)", "combinations"), ("Period running now", "period")): o += [f"## {t}", ""] + verse_table(g[k])
    return "\n".join(o + ["## Passages now (gochar)", ""] + verse_table(v["gochar"])) + "\n"


def _name(r):
    """one clear line for a remedy in the ranked list"""
    t = re.sub(r" *[(](?:RV|YV|SV|AV) [^)]*[)]", "", r["step"])
    t = re.sub(r"; rishi/chhanda/devata.*", "", t)
    t = re.sub(r"\b(Worship|for) (Sun|Moon)\b", r"\1 the \2", t)
    t = re.sub(r",? and stay away from illicit lust", "", re.sub(r": it makes him[^;]*", "", t))       # harsh side clauses, not steps
    for a, b in (("Repeating the Sun's seed mantra brings all benefits", "Repeat the Sun's seed mantra"), (": it protects from harm by planets in bad transit", ", given for planets in a hard passage"),
                 (": then even afflicted planets do good", ""), (", to be spared Saturn's trouble (text says for seven births)", ""), (" at home is lucky; care for a dog", " at home; care for a dog"),
                 (", called the most effective relief", "")):
        t = t.replace(a, b)                    # what a verse promises is not part of the step
    t = _short(t, 330)
    return t[:1].upper() + t[1:]


def ranked_remedies(data, ch):
    """Owner, 24 Dec 2026: the report starts with every single remedy, highest score first, and all the issues it is for.
    The issues are the report's own problems that name the remedy. One no problem names is an alternative for its planet: it points
    to the planet's best named remedy."""
    G = {**granth_index(data), **view_rows(data)}
    if not G: return []
    hits, keeps, when = {}, {}, {}
    for s in ch["planets"] + ch.get("views", []):
        where = s.get("planet") or {"houses": "Houses", "birth_day": "Birth star and day"}.get(s["view"], VIEWS[s["view"]].split(" (")[0])
        for it in s["items"]:
            for i in it.get("granth") or []:
                d = hits if it["kind"] == "problem" else keeps
                x = f"{it['title'][:1].upper() + it['title'][1:]} ({where})"
                if x not in d.setdefault(i, []): d[i].append(x)
            for a in it.get("acts") or []:
                if a.get("id") in G and a.get("when") in ("now", "next", "later"):
                    when[a["id"]] = min(when.get(a["id"], "z"), a["when"], key=["now", "next", "later", "z"].index)
    rows = sorted(G.items(), key=lambda x: (-x[1]["weight"], x[1]["status"] != "allowed", -len(hits.get(x[0], [])), x[0]))
    no = {i: n for n, (i, _) in enumerate(rows, 1)}
    own = lambda i: next((p for p in PLANETS if any(r["id"] == i for r in data["cards"][p]["granth_remedies"])), None)
    best = {}
    for i, r in rows:
        if i in hits and own(i) and r["kind"] != "conduct": best.setdefault(own(i), i)
    lead = {}                                  # the planet's prayer that is first in the plan: its other prayers join it or replace it
    for i, r in rows:
        if when.get(i) == "now" and r["kind"] == "prayer": lead.setdefault(own(i), i)
    cal, ok = data.get("remedy_calendar") or {}, lambda r: r["status"] == "allowed"
    review = ch.get("review_date")
    o = ["## Every remedy, highest score first", "",
         f"All {len(rows)} remedies weighed for this chart, one by one. {sum(ok(r) for _, r in rows)} are allowed now and {sum(not ok(r) for _, r in rows)} are held back. "
         "The score (0 to 100) is the weight used in the whole report. The issues are the problems in this report that the remedy is for; the name in brackets is the section with the full chain.", "",
         "This is a list to choose from, not a list to do. At most two prayers run at a time. The issues are what the books give the remedy for, not a promise that it fixes them.", ""]
    if cal:
        o += ["**How to read \"Safe to continue?\"**", "",
              "- **Yes:** once you have started, you can keep it up. The book sets no end.",
              "- **Yes, then stop:** the book sets a count or a period. Stop when it is done.",
              "- **Swap only:** safe, but in place of a prayer in your plan, not on top of it.",
              "- **No, do not start now:** the chart check holds it back. The reason is given.", "",
              "The marks are about this chart and the books' own limits. They are not medical advice.", ""] + _coming(cal, rows, no, when, review, own, lead)
    planet = lambda i: own(i) or next(iter(G[i].get("planets") or []), None)
    for i, r in rows:
        p = own(i); of = f"the {p}" if p in ("Sun", "Moon") else p; c = cal.get(i) or {}
        swap = i not in hits and i not in keeps and r["kind"] != "conduct" and p in best and i not in when
        if i in hits: t = " • ".join(hits[i])
        elif i in keeps: t = "No problem. It keeps a strength: " + " • ".join(keeps[i])
        elif swap:
            t = f"Same issues as no. {no[best[p]]}. " + (f"It is the book's gift for {of}." if r["kind"] == "daan" else f"It is another practice for {of}: a swap, not an extra.")
        else: t = "No problem in this report needs it."
        st = ("Held back: " + r["held_why"].strip() if not ok(r) else
              {"now": "First in your plan", "next": "Next in your plan", "later": "Later in your plan"}.get(when.get(i), "Allowed, not in your plan"))
        o += [f"**{no[i]}. {_name(r)}**", "", f"- **Score:** {r['weight']}", *_nest("Issues it is for", t.split(" • "), "-")]
        if c:
            mark, why = c["safe"], c["safe_why"]
            if ok(r) and swap and r["kind"] in ("prayer", "vow"):
                why = f"Do it in place of no. {no[best[p]]}, not on top of it" + ("" if mark == "Safe to continue" else f". {mark}: {why[:1].lower() + why[1:]}")
                mark = "Swap only"
            L, wait = lead.get(planet(i)), False
            if ok(r) and r["kind"] == "prayer" and L != i:
                if L and when.get(i) == "now": why = f"It is part of no. {no[L]}: together they count as one prayer"
                elif L and when.get(i): mark, why = "Swap only", f"Do it in place of no. {no[L]}, not on top of it"
                wait = not L
            mark = {"Safe to continue": "Yes", "Do not start now": "No, do not start now"}.get(mark, re.sub(r"^Safe,? (?=on|for|only|until)", "Yes, ", mark))
            o += [f"- **Safe to continue?** {mark}." + (f" {why}." if why else ""), "- **Important time:** " + ". ".join(c["timing"]) + "."]
            if ok(r):
                start = c["start"]
                if "start_days" in c:
                    start = _start_text(c["start_days"], review if wait or when.get(i) in ("next", "later") else None)
                if wait: start = "Only when a prayer place is free. " + start
                o += [f"- **Start muhurta:** {start}.", *_nest("Procedure", c["steps"], "1.")]
        o += [f"- **Status:** {st}", f"- **Book and verse:** {r['ref']}", ""]
    return o


def _nest(label, xs, sign):
    """a labelled line, with its parts as a list under it when there is more than one"""
    xs = [x.rstrip(".") for x in xs]
    return [f"- **{label}:** {xs[0]}."] if len(xs) == 1 else [f"- **{label}:**", ""] + [f"    {sign} {x}" for x in xs] + [""]


def _date(d):
    d = date.fromisoformat(d)
    return f"{d:%a} {d.day} {d:%b %Y}"


def _start_text(days, after=None):
    """the first good start day (on or after `after`), and the first in a month the stricter book prefers"""
    days = [g for g in days if not after or g["date"] >= after]
    if not days:
        return "No day in the next two years passes every rule. Use the planet's weekday at sunrise"
    g, s = days[0], next((x for x in days if x["strict"]), None)
    return (f"{_date(g['date'])}, {g['time']} ({g['why']})" +
            (f". One book (Kalaprakasika 10) prefers other months; by it, {_date(s['date'])}, {s['time']}" if s and s is not g else ""))


def _coming(cal, rows, no, when, review, own, lead):
    """the coming year's dates of the remedies in the plan, in order, with those of other allowed vows after them"""
    G, out = dict(rows), {}
    name = lambda i: (("the " if own(i) in ("Sun", "Moon") else "") + own(i) + (" vow" if G[i]["kind"] == "vow" else " prayer"))
    first = min((d for i in when for d in [next((g["date"] for g in cal[i].get("start_days") or []), None)] if d), default=None)
    limit = str(int((first or min((d for c in cal.values() for d in c["dates"]), default="2000"))[:4]) + 1)
    for i, r in rows:
        c = cal.get(i) or {}
        if r["status"] != "allowed":
            continue
        if when.get(i) and c.get("start_days"):
            g = next((g for g in c["start_days"] if when[i] == "now" or not review or g["date"] >= review), None)
            if g and g["date"] < limit: out.setdefault(g["date"], []).append((f"{g['time']}: " + ("start" if when[i] == "now" else (f"good day to swap no. {no[lead[own(i)]]} for" if own(i) in lead else "earliest good start, only if a prayer place is free,")), i))
        for d in c.get("dates") or []:
            if d < limit: out.setdefault(d, []).append(("", i))
    o = ["**Dates to mark**", ""]
    if review: out.setdefault(review, []).insert(0, ("review the first two prayers after 30 days", None))
    for d in sorted(out):
        parts, seen = [], {}
        for w, i in out[d]: seen.setdefault(w, []).append(i)
        for w, ids in seen.items():
            if ids == [None]: parts.append(w); continue
            plan = "" if w or any(when.get(i) for i in ids) else ", not in your plan"
            parts.append((w + " " if w else "fixed day of ") + "no. " + (" or " if not w and all(G[i]["kind"] == "vow" for i in ids) else ", ").join(str(no[i]) for i in ids) + f" ({name(ids[0])}{plan})")
        x = "; ".join(parts)
        o.append(f"- **{_date(d)}:** {x}")
    return o + [""]


def render(data, ch):
    cards = data["cards"]; m = data["meta"]
    o = [f"# {ch.get('title') or m['name'] + ': every planet, good and bad side, from the engine'}", ""]
    lead, _, rest = (ch.get("intro") or "").partition("\n\n")       # the birth line, then the ranked list, then the plan
    o += [lead, ""] + ranked_remedies(data, ch) + (["## Your plan", "", rest, ""] if rest.strip() else [])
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
        if chains_version(ch) >= 4:
            o += says(data, s["planet"], s)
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
    if chains_version(ch) >= 4:
        o += render_views(data, ch)
    if ch.get("yogas"):
        o += ["## Combinations (yogas) and where their steps are", "", ch.get("yoga_intro", ""), "",
              "| Yoga | Cause in your chart | Rule | What it promises | Where it is explained |", "|---|---|---|---|---|"]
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
    if data.get("granth_readings"):
        for x in secs:
            x["granth_says"] = {"text": "TODO what the books say about this planet here, in plain words: what they agree on, what they dispute; name each verse cited", "verses": ["TODO ids from granth_readings.planets.<P>.rows"]}
    views = [{"view": k, "summary": "TODO what this side of the chart looks at, one or two sentences", "items": [dict(kind="TODO problem or strength", title="TODO", **T, verses=["TODO granth_readings ids named in the rule"],
              granth=["TODO ids from cards.<P>.granth_remedies or granth_readings.view_remedies, or remove and give granth_none"], acts=[], refs=["granth_readings.views"])]} for k in VIEWS] if data.get("granth_readings") else []
    return {"views_intro": "TODO", "views": views, "meta": {"data_version": 4 if views else 3 if cards["Sun"].get("granth_remedies") else 2 if data.get("connected") else 1},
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
    if len(a) == 3 and a[0] == "annex":
        open(a[2], "w").write(annex(json.load(open(a[1])))); print("wrote", a[2])
        return 0
    if len(a) < 3 or a[0] not in ("check", "render", "scaffold"):
        sys.exit(__doc__)
    data = json.load(open(a[1])); ch = json.load(open(a[2]))
    err, warn, pn = check(data, ch)
    for w in warn: print("warn:", w)
    for e in err: print("FAIL:", e)
    n = len(list(_items(ch)))
    print(f"{'FAILED' if err else 'PASSED'}: {len(err)} failures, {len(warn)} warnings, {n} items, prayers now: {pn}")
    if err:
        return 1
    if a[0] == "render":
        open(a[3], "w").write(render(data, ch)); print("wrote", a[3])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
