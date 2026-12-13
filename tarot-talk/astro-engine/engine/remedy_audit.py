"""
End-to-end remedy audit (batch F, 13 Dec 2026). Walks every remedy line a finished reading would show and checks it
against that chart's balance decision. Used by tests/test_remedy_conflicts.py and callable on any reading:

    import remedy_audit; remedy_audit.audit(reading_dict, profile) -> list of violations (empty = clean)

Rules checked (owner rules + balance.py):
 A1 giving away a planet's own items (its substances) only when balance says daan_ok
 A2 prayer / stotra / mantra / worship for a planet only when prayer_ok
 A3 keep / wear / colour / Vastu object / rudraksha / yantra for a planet only when it is being built up (strengthen)
 A4 no line both builds up and gives away the same planet
 A5 at most one Lal Kitab upay per planet in one reading (one remedy at a time)
 A6 no fasting line when the client profile says pregnant, diabetic, on medicine, elderly or minor
"""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "rules"))
import remedy_ontology as O

GIVE = re.compile(r"\b(give|giving|gift|donat\w*|daan|offer|feed|charity|bury|pour|float|floating|flow|immerse|distribut\w*|dena|dein|karein daan|daan karein)\b|दान|चढ़ा|खिला", re.I)
PRAY = re.compile(r"\b(stotra|chalisa|mantra|chant|recite|jaap|japa|sahasranama|hridayam|suktam|ashtakam|kavach|namah|worship|puja|pooja|arghya|"
                  r"pray|prayer|aarti|path\b|paath|lamp|diya|deepak|hanuman|ganesha|lakshmi|shiva|vishnu|durga|surya|bhairav|shani dev)\w*|पाठ|जाप|मंत्र|पूजा", re.I)
KEEP = re.compile(r"\b((wear|wearing|pehn\w*)\b[^.;:]{0,30}\b(ring|chain|thread|bracelet|colour|color|silver|copper|gold|gem|stone|rudraksha|kada|locket)|rudraksha|yantra|carry (a|an|the)? ?(silver|copper|gold|iron|coin|piece|square|ball|stone)|"
                  r"keep\b[^.;:]{0,40}\b(silver|copper|gold|iron|brass|piece|square|ball|coin|stone|crystal|picture|idol|plant)|"
                  r"(use|wear|add)\b[^.;:]{0,20}\b(colour|color|rang)|wear (red|white|yellow|green|blue|black|saffron|orange)|"
                  r"(lal|safed|peela|hara|neela|kala) rang|place\b[^.;:]{0,30}\b(north|south|east|west))\b|पहन|(चांदी|तांबा|सोना|लोहा|पीतल|सिक्का|टुकड़ा)[^।.]{0,20}रखें", re.I)
PRAY_STRICT = re.compile(r"\b(stotra|chalisa|mantra|jaap|japa|sahasranama|hridayam|suktam|ashtakam|kavach|namah|puja|pooja|arghya|aarti|paath)\w*", re.I)   # habit lines: only named practices count (a generic 'reading or prayer' habit is conduct)
FAST = re.compile(r"\b(fast|fasting|vrat|upvas)\b|व्रत|उपवास", re.I)
NEG = re.compile(r"\b(no|never|not|avoid|instead of|without|don't|do not|nahi|mat|na)\b\s+(\w+\s+){0,3}?(give|giving|donat\w*|daan|wear|keep|feed|offer|pray|chant|recite|fast|use|carry|buy)\b", re.I)
HINDI_SUBST = {"sarson ka tel": "mustard oil", "सरसों": "mustard oil", "til": "sesame", "तिल": "sesame", "उड़द": "urad", "urad": "urad",
               "गुड़": "jaggery", "चावल": "rice", "chawal": "rice", "दूध": "milk", "doodh": "milk", "कंबल": "blanket", "kambal": "blanket",
               "नारियल": "coconut", "nariyal": "coconut", "masoor": "masoor", "मसूर": "masoor", "moong": "moong", "मूंग": "moong",
               "chana": "chana", "चना": "chana", "haldi": "haldi", "हल्दी": "haldi", "chandi": "silver", "चांदी": "silver"}
TAGS = {"black dog": {"Ketu": 0.6, "Saturn": 0.5}, "dog": {"Ketu": 0.6}, "crow": {"Saturn": 1.0}, "crows": {"Saturn": 1.0},
        "shani temple": {"Saturn": 1.0}, "oil": {"Saturn": 0.6}, "red": {"Mars": 0.6}, "lal rang": {"Mars": 0.6}, "cow": {"Venus": 0.6, "Sun": 0.4}, "cows": {"Venus": 0.6, "Sun": 0.4}, "white sweets": {"Venus": 0.7, "Moon": 0.5}}
SUBST = {w: pl for w, (pl, _t, _n) in O.SUBSTANCE.items()}
_CARD = re.compile(r"\((Sun|Moon|Mars|Mercury|Jupiter|Venus|Saturn|Rahu|Ketu) card\)")


def _planet_items(text: str):
    t = text.lower()
    out = {}
    for h, e in HINDI_SUBST.items():
        if re.search(r"(?<![\w\u0900-\u097F])" + re.escape(h) + r"(?![\w\u0900-\u097F])", t):
            t += " " + e
    for h, pls in TAGS.items():
        if re.search(r"\b" + re.escape(h) + r"\b", t):
            for p, wt in pls.items():
                out[p] = max(out.get(p, 0), wt)
    for w, pls in SUBST.items():
        if re.search(r"\b" + re.escape(w) + r"\b", t):
            for p, wt in pls.items():
                if wt >= 0.5:
                    out[p] = max(out.get(p, 0), wt)
    return out


SKIP = ("why_not", "no_daan", "research", "note", "guide", "faults_explained", "chart_faults", "tried", "held_back", "why", "facts",
        "means", "metaphor", "images", "in_charge_of", "shadow", "gift", "drive", "role", "dropped", "hidden", "side",
        "held_lal_kitab", "held_worship", "no_worship", "traditions", "held_remedies")


def _lines(o, path="", planet=None):
    if isinstance(o, dict):
        pl = o.get("planet") if o.get("planet") in SUBST_PLANETS else planet
        for k, v in o.items():
            if k in SKIP:
                continue
            if isinstance(v, str) and k in ("text", "worship", "daan", "how") and pl:
                yield f"{path}.{k}", pl, v, o
            elif k in ("practice", "items") and isinstance(v, list):
                for t in v:
                    if isinstance(t, str):
                        m = _CARD.search(t)
                        yield f"{path}.{k}", (m.group(1) if m else pl), t, {"role": "area_practice"} if k == "practice" else {}
            elif k == "lal_kitab" and isinstance(v, list) and pl:
                for t in v:
                    if isinstance(t, str):
                        yield f"{path}.lal_kitab", pl, "Lal Kitab: " + t, {}
            elif isinstance(v, (dict, list)):
                yield from _lines(v, f"{path}.{k}", pl)
    elif isinstance(o, list):
        for x in o:
            if isinstance(x, str):
                m = _CARD.search(x)
                if m:
                    yield path, m.group(1), x, {}
            else:
                yield from _lines(x, path, planet)


SUBST_PLANETS = {"Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"}


def audit(r: dict, profile: dict | None = None) -> list:
    import balance as BAL
    dec = r.get("balance") or {}
    feeds = [(p, BAL.FEEDS[p]) for p, d in dec.items() if d.get("excess") and p in BAL.FEEDS]
    bad, lk = [], {}
    for path, p, text, item in _lines(r):
        d = dec.get(p)
        if not d:
            continue
        for cl in _clauses(text):
            low = cl.lower().strip()
            if not low or NEG.search(low):
                continue                       # a clause that says what NOT to do
            gives = bool(GIVE.search(low)) and p in _planet_items(low)
            if gives and not d["daan_ok"]:
                bad.append(f"A1 {p} ({d['action']}): gives its items without daan_ok -> {cl[:90]} [{path}]")
            habit = path.endswith(".remedies.text") and ".faults" in path or ".start_with" in path
            if (PRAY_STRICT if habit else PRAY).search(low) and not d["prayer_ok"] and item.get("role") != "area_practice":
                bad.append(f"A2 {p} ({d['action']}): prayer though prayer_ok is False -> {cl[:90]} [{path}]")
            if KEEP.search(low) and d["action"] != "strengthen" and item.get("direction") != "calm":
                bad.append(f"A3 {p} ({d['action']}): keep/wear item for a planet not being built up -> {cl[:90]} [{path}]")
            if gives and KEEP.search(low):
                bad.append(f"A4 {p}: one clause both gives away and keeps the planet's things -> {cl[:90]}")
            for q, f in feeds:
                if re.search(f, low) and not GIVE.search(low):     # giving a planet's things away calms it: not feeding
                    bad.append(f"A7 {q}: line feeds a planet the client already has too much of -> {cl[:90]} [{path}]")
            if FAST.search(low) and profile and any(profile.get(k) for k in ("pregnant", "diabetic", "on_medicine", "elderly", "minor")):
                bad.append(f"A6 {p}: fasting line for a client whose health profile rules it out -> {cl[:90]}")
        if "lal kitab" in text.lower():
            lk.setdefault(p, set()).add(re.sub(r"\W+", " ", text.split(":")[-1].lower()).strip()[:60])
    for a in r.get("areas", []):
        jy = a.get("jyotish") or {}
        ks = [_pkey(x["text"].lower()) for x in jy.get("remedies", [])] + [_pkey(t.lower()) for t in (a.get("practice") or []) if isinstance(t, str)]
        dup = {k for k in ks if ks.count(k) > 1}
        if dup:
            bad.append(f"A8 {a.get('key')}: same practice twice in one area ({', '.join(sorted(dup))})")
        if a.get("jyotish") is not None and not jy.get("remedies"):
            bad.append(f"A9 {a.get('key')}: area left with no remedy")
    for p, s in lk.items():
        if len(s) > 1:
            bad.append(f"A5 {p}: {len(s)} different Lal Kitab upay in one reading (one at a time)")
    return sorted(set(bad))


def _clauses(text):
    """Split at . and ; always; at a comma only when the next part starts a new action (a comma list after a giving verb stays one clause)."""
    out = []
    for part in re.split(r"[.;]\s*", text or ""):
        cur = ""
        for bit in re.split(r",\s*", part):
            if cur and re.match(r"\s*(or|and)?\s*(a|an|the|some|black|white|red|yellow|green)?\s*\w+(\s+\w+)?\s*(or|and|$)", bit) and GIVE.search(cur) and not re.match(r"\s*(no|never|avoid|don't|do not)\b", bit, re.I):
                cur += ", " + bit
            else:
                if cur: out.append(cur)
                cur = bit
        if cur: out.append(cur)
    return out


def gate_line(text: str, p: str, d: dict, feeds=()) -> str | None:
    """Reason a remedy line must be held back for planet p under decision d, or None when it may be shown."""
    for cl in _clauses(text):
        low = cl.lower().strip()
        if not low or NEG.search(low):
            continue
        items = _planet_items(low)
        gives = bool(GIVE.search(low)) and (p in items or (not items and re.search(r"\b(charity|donat\w*|daan)\b|दान", low)))
        if gives and not d["daan_ok"]:
            return f"balance: giving away {p}'s things is ruled out for this chart"
        if KEEP.search(low) and d["action"] != "strengthen":
            return f"balance: {p} is not being built up, so nothing that adds to it"
        if PRAY.search(low) and not d["prayer_ok"]:
            return f"balance: no prayer for {p} now"
        if any(re.search(f, low) for f in feeds) and not GIVE.search(low):
            return "feeds a planet the client already has too much of"
    return None


def gate_cards(faults: list, dec: dict) -> None:
    """Fault cards: Lal Kitab lines and the worship line obey the same decision (batch F re-review)."""
    import balance as BAL
    feeds = [BAL.FEEDS[q] for q, d in dec.items() if d.get("excess") and q in BAL.FEEDS]
    for c in faults:
        d = dec.get(c.get("planet"))
        if not d:
            continue
        rk, rh = [], []                                   # habit lines on the card: giving / keeping obey the decision too
        for x in c.get("remedies") or []:
            why = gate_line(x.get("text", ""), c["planet"], dict(d, prayer_ok=True), feeds)
            (rh.append(dict(x, reason=why)) if why else rk.append(x))
        if rh:
            c["remedies"] = rk or c["remedies"][:0]; c["held_remedies"] = rh
        keep, held = [], []
        for t in c.get("lal_kitab") or []:
            why = gate_line(t, c["planet"], d, feeds)
            (held.append({"text": t, "reason": why}) if why else keep.append(t))
        if c.get("lal_kitab") is not None:
            c["lal_kitab"] = keep
        if held:
            c["held_lal_kitab"] = held
        if c.get("worship"):
            why = gate_line(c["worship"], c["planet"], d, feeds)
            if why:
                c["held_worship"] = c["worship"]; c["no_worship"] = why; c["worship"] = None


PRACTICE_NAME = re.compile(r"hanuman chalisa|aditya hridayam|vishnu sahasranama|sri suktam|kanakadhara|om namah shivaya|rin mochan|"
                           r"mahamrityunjaya|durga saptashati|ganesha atharvashirsha|shani stotra|santana gopala|uma-maheshwara|katyayani")


def _pkey(low: str) -> str:
    """Dedupe key: the named practice if the line has one (two Hanuman Chalisa lines are one practice), else the words."""
    m = PRACTICE_NAME.search(low)
    return m.group(0) if m else re.sub(r"\W+", " ", low).strip()


def ensure_nonempty(jy: dict) -> dict:
    if jy is None or jy.get("remedies"):
        return jy
    held = jy.get("held_back") or []
    c = next(iter(jy.get("conduct") or []), None)
    jy["remedies"] = [dict(text=(c["text"] if c else "Steady conduct: a fixed daily routine and one honest talk a week with someone you trust."),
                           planet=c.get("planet") if c else None, kind="conduct", role="area_practice", answers=None,
                           why="No prayer or giving suits this chart for this worry now, so the remedy is steady conduct.")]
    return jy


def one_lal_kitab(areas: list, faults: list, dec: dict | None = None) -> None:
    """A5 in the engine: one Lal Kitab upay per planet. The planet card's line wins; an area line with a different upay
    for the same planet is held back."""
    dec = dec or {}
    # only a card line that is itself shown and passes the gate can win over an area line
    card = {c["planet"]: [re.sub(r"\W+", " ", t.split(":")[-1].lower()).strip() for t in (c.get("lal_kitab") or [])
                          if not (dec.get(c["planet"]) and gate_line(t, c["planet"], dec[c["planet"]]))] for c in faults}
    for a in areas:
        jy = a.get("jyotish") or {}
        keep = []
        for x in jy.get("remedies", []):
            if x.get("lk") and card.get(x.get("planet")) and re.sub(r"\W+", " ", x["text"].split(":")[-1].lower()).strip() not in card[x["planet"]]:
                jy.setdefault("held_back", []).append({"planet": x["planet"], "text": x["text"], "reason": "one Lal Kitab upay per planet at a time (the planet card's line is kept)"})
                continue
            keep.append(x)
        if jy:
            jy["remedies"] = keep
            ensure_nonempty(jy)
        # the area's own practice list never repeats a practice already in its remedies
        have = {_pkey(x["text"].lower()) for x in jy.get("remedies", [])} if jy else set()
        if a.get("practice"):
            a["practice"] = [t for t in a["practice"] if not isinstance(t, str) or _pkey(t.lower()) not in have]


def reconcile(jy: dict, dec: dict, deity: dict) -> dict:
    """Make a jyotish_diagnosis remedy list obey the balance decision (one decision for the whole reading).
    build-up wording only if being built up; giving only if daan_ok; prayer only if prayer_ok; nothing that feeds a planet
    in excess. The worry's own classical stotra stays as the area practice unless it feeds a planet in excess, and an
    area is never left with no remedy."""
    import balance as BAL
    if not jy:
        return jy
    dec = dec or {}
    feeds = [BAL.FEEDS[p] for p, d in dec.items() if d.get("excess") and p in BAL.FEEDS]
    fed = lambda t: any(re.search(f, t.lower()) for f in feeds) and not GIVE.search(t.lower())
    out, dropped, seen = [], [], set()
    for x in jy.get("remedies", []):
        p, d = x.get("planet"), dec.get(x.get("planet"))
        low = x["text"].lower()
        key = _pkey(low)
        if key in seen:
            continue
        if fed(low):
            dropped.append(dict(x, reason="feeds a planet the client already has too much of")); continue
        if not d:
            seen.add(key); out.append(x); continue
        if x.get("answers") is None and not x.get("lk"):          # the worry's classical stotra
            seen.add(key); out.append(dict(x, role="area_practice")); continue
        if x.get("lk"):
            why = gate_line(x["text"], p, d, feeds)
            if why:
                dropped.append(dict(x, reason=why)); continue
            seen.add(key); out.append(x); continue
        if not d["prayer_ok"]:
            dropped.append(dict(x, reason=f"balance: no prayer for {p} now")); continue
        gives = bool(GIVE.search(low)) and p in _planet_items(low)
        if d["action"] == "strengthen":
            if x.get("kind") == "support" and gate_line(x["text"], p, dict(d, prayer_ok=True), feeds):
                x = dict(x, text=f"Support {p}: {deity[p]}.")                  # keep the prayer, drop the giving/keeping clause
            y = x if x.get("kind") == "support" else dict(x, text=f"Support {p}: {deity[p]}.", kind="support",
                    why=f"{p} needs building up in this chart, so tradition supports it through prayer and does not give its things away.")
        elif (gives and not d["daan_ok"]) or x.get("kind") == "support":
            verb = "calmed" if d["action"] == "calm" else "kept steady"
            y = dict(x, text=f"{'Calm' if d['action'] == 'calm' else 'Steady'} {p}: {deity[p]}.", kind="calm",
                     why=f"{p} is {verb} in this chart, by prayer only: giving its things away is ruled out by the balance check.")
        else:
            y = x
        seen.add(_pkey(y["text"].lower())); out.append(y)
    if not out:                                                    # never an empty area: the stotra comes back, else conduct
        st = next((x for x in jy.get("remedies", []) if x.get("answers") is None and not x.get("lk") and not fed(x["text"].lower())), None)
        if st:
            out.append(dict(st, role="area_practice")); dropped = [y for y in dropped if y["text"] != st["text"]]
        else:
            c = next(iter(jy.get("conduct") or []), None)
            out.append(dict(text=(c["text"] if c else "Steady conduct: a fixed daily routine and one honest talk a week with someone you trust."),
                            planet=c.get("planet") if c else None, kind="conduct", role="area_practice", answers=None,
                            why="No prayer or giving suits this chart for this worry now, so the remedy is steady conduct."))
    return dict(jy, remedies=out, held_back=[{"planet": x.get("planet"), "text": x["text"], "reason": x.get("reason", "")} for x in dropped])
