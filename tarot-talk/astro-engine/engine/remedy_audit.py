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

GIVE = re.compile(r"\b(give|giving|gift|donat\w*|daan|offer|feed|pour|float|flow|distribut\w*|dena|dein|karein daan|daan karein)\b|दान|चढ़ा|खिला", re.I)
PRAY = re.compile(r"\b(stotra|chalisa|mantra|chant|recite|jaap|japa|sahasranama|hridayam|suktam|ashtakam|kavach|namah|worship|puja|pooja|arghya|"
                  r"pray|prayer|aarti|path\b|paath|lamp|diya|deepak|hanuman|ganesha|lakshmi|shiva|vishnu|durga|surya|bhairav|shani dev)\w*|पाठ|जाप|मंत्र|पूजा", re.I)
KEEP = re.compile(r"\b((wear|wearing|pehn\w*)\b[^.;:]{0,30}\b(ring|chain|thread|bracelet|colour|color|silver|copper|gold|gem|stone|rudraksha|kada|locket)|rudraksha|yantra|carry (a|an|the)? ?(silver|copper|gold|iron|coin|piece|square|ball|stone)|"
                  r"keep\b[^.;:]{0,40}\b(silver|copper|gold|iron|brass|piece|square|ball|coin|stone|crystal|picture|idol|plant)|"
                  r"(use|wear|add)\b[^.;:]{0,20}\b(colour|color|rang)|place\b[^.;:]{0,30}\b(north|south|east|west))\b|पहन", re.I)
PRAY_STRICT = re.compile(r"\b(stotra|chalisa|mantra|jaap|japa|sahasranama|hridayam|suktam|ashtakam|kavach|namah|puja|pooja|arghya|aarti|paath)\w*", re.I)   # habit lines: only named practices count (a generic 'reading or prayer' habit is conduct)
FAST = re.compile(r"\b(fast|fasting|vrat|upvas)\b|व्रत|उपवास", re.I)
NEG = re.compile(r"\b(no|never|not|avoid|instead of|without|don't|nahi|mat)\b", re.I)
HINDI_SUBST = {"sarson ka tel": "mustard oil", "सरसों": "mustard oil", "til": "sesame", "तिल": "sesame", "उड़द": "urad", "urad": "urad",
               "गुड़": "jaggery", "चावल": "rice", "chawal": "rice", "दूध": "milk", "doodh": "milk", "कंबल": "blanket", "kambal": "blanket",
               "नारियल": "coconut", "nariyal": "coconut", "masoor": "masoor", "मसूर": "masoor", "moong": "moong", "मूंग": "moong",
               "chana": "chana", "चना": "chana", "haldi": "haldi", "हल्दी": "haldi", "chandi": "silver", "चांदी": "silver",
               "black dog": "sesame", "crows": "sesame", "shani temple": "mustard oil", "oil": "mustard oil"}
SUBST = {w: pl for w, (pl, _t, _n) in O.SUBSTANCE.items()}
_CARD = re.compile(r"\((Sun|Moon|Mars|Mercury|Jupiter|Venus|Saturn|Rahu|Ketu) card\)")


def _planet_items(text: str):
    t = text.lower()
    for h, e in HINDI_SUBST.items():
        if h in t:
            t += " " + e
    out = {}
    for w, pls in SUBST.items():
        if re.search(r"\b" + re.escape(w) + r"\b", t):
            for p, wt in pls.items():
                if wt >= 0.5:
                    out[p] = max(out.get(p, 0), wt)
    return out


SKIP = ("why_not", "no_daan", "research", "note", "guide", "faults_explained", "chart_faults", "tried", "held_back", "why", "facts",
        "means", "metaphor", "images", "in_charge_of", "shadow", "gift", "drive", "role", "dropped", "hidden", "side")


def _lines(o, path="", planet=None):
    if isinstance(o, dict):
        pl = o.get("planet") if o.get("planet") in SUBST_PLANETS else planet
        for k, v in o.items():
            if k in SKIP:
                continue
            if isinstance(v, str) and k in ("text", "worship", "daan", "how") and pl:
                yield f"{path}.{k}", pl, v, o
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
        for cl in re.split(r"[.;]\s+|;\s*|\.\s*$", text):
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
                if re.search(f, low):
                    bad.append(f"A7 {q}: line feeds a planet the client already has too much of -> {cl[:90]} [{path}]")
            if FAST.search(low) and profile and any(profile.get(k) for k in ("pregnant", "diabetic", "on_medicine", "elderly", "minor")):
                bad.append(f"A6 {p}: fasting line for a client whose health profile rules it out -> {cl[:90]}")
        if "lal kitab" in text.lower():
            lk.setdefault(p, set()).add(text.strip()[:80])
    for p, s in lk.items():
        if len(s) > 1:
            bad.append(f"A5 {p}: {len(s)} different Lal Kitab upay in one reading (one at a time)")
    return sorted(set(bad))


def reconcile(jy: dict, dec: dict, deity: dict) -> dict:
    """Make a jyotish_diagnosis remedy list obey the balance decision (one decision for the whole reading).
    build-up wording only if being built up; giving only if daan_ok; prayer only if prayer_ok; nothing that feeds a planet
    in excess. The worry's own classical stotra stays as the area practice unless it feeds a planet in excess, and an
    area is never left with no remedy."""
    import balance as BAL
    if not jy or not dec:
        return jy
    feeds = [BAL.FEEDS[p] for p, d in dec.items() if d.get("excess") and p in BAL.FEEDS]
    fed = lambda t: any(re.search(f, t.lower()) for f in feeds)
    out, dropped = [], []
    for x in jy.get("remedies", []):
        p, d = x.get("planet"), dec.get(x.get("planet"))
        low = x["text"].lower()
        if fed(low):
            dropped.append(dict(x, reason="feeds a planet the client already has too much of")); continue
        if not d:
            out.append(x); continue
        if x.get("answers") is None and not x.get("lk"):          # the worry's classical stotra
            out.append(dict(x, role="area_practice")); continue
        gives = bool(GIVE.search(low)) and p in _planet_items(low)
        if x.get("lk"):
            if (gives and not d["daan_ok"]) or (KEEP.search(low) and d["action"] != "strengthen") or (PRAY.search(low) and not d["prayer_ok"]):
                dropped.append(dict(x, reason=f"balance: {p} is to be {d['action']}ed" if d["action"] in ("calm",) else f"balance: {p} {d['action']}")); continue
            out.append(x); continue
        if not d["prayer_ok"]:
            dropped.append(dict(x, reason=f"balance: no prayer for {p} now")); continue
        if d["action"] == "strengthen":
            out.append(x if x.get("kind") == "support" else dict(x, text=f"Support {p}: {deity[p]}.", kind="support",
                       why=f"{p} needs building up in this chart, so tradition supports it through prayer and does not give its things away.")); continue
        if (gives and not d["daan_ok"]) or x.get("kind") == "support":
            out.append(dict(x, text=f"Calm {p}: {deity[p]}.", kind="calm",
                            why=f"{p} is calmed in this chart, by prayer only: giving its things away is ruled out by the balance check.")); continue
        out.append(x)
    if not out:                                                    # never an empty area: the stotra comes back, else conduct
        st = next((x for x in jy.get("remedies", []) if x.get("answers") is None and not x.get("lk") and not fed(x["text"].lower())), None)
        if st:
            out.append(dict(st, role="area_practice")); dropped = [y for y in dropped if y["text"] != st["text"]]
    return dict(jy, remedies=out, held_back=[{"planet": x.get("planet"), "text": x["text"], "reason": x.get("reason", "")} for x in dropped])
