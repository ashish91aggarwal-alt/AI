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

GIVE = re.compile(r"\b(give|donat|daan|offer\b.*\bto (the )?(poor|needy|temple|priest)|distribut|float|flow)\w*", re.I)
PRAY = re.compile(r"\b(stotra|chalisa|mantra|chant|recite|jaap|japa|sahasranama|hridayam|suktam|ashtakam|kavach|namah|worship|puja|arghya)\w*", re.I)
KEEP = re.compile(r"\b(wear|keep (a|an|the)?\s*\w*\s*(in|at|on)\b|carry|ring|rudraksha|yantra|wear .* colour|use .* colour|place .* (in|on) the (north|south|east|west))\w*", re.I)
FAST = re.compile(r"\b(fast|vrat|upvas)\w*", re.I)
SUBST = {w: pl for w, (pl, _t, _n) in O.SUBSTANCE.items()}


def _planet_items(text: str):
    t = text.lower()
    out = {}
    for w, pls in SUBST.items():
        if re.search(r"\b" + re.escape(w) + r"\b", t):
            for p, wt in pls.items():
                if wt >= 0.5:
                    out[p] = max(out.get(p, 0), wt)
    return out


def _lines(o, path=""):
    if isinstance(o, dict):
        if isinstance(o.get("text"), str) and o.get("planet"):
            yield path, o["planet"], o["text"] + " " + str(o.get("how") or ""), o
        for k, v in o.items():
            if k in ("why_not", "no_daan", "research", "note", "guide", "faults_explained", "chart_faults", "tried", "held_back"):
                continue                       # explanations of what is left out, never advice
            yield from _lines(v, f"{path}.{k}")
    elif isinstance(o, list):
        for x in o:
            yield from _lines(x, path)


def audit(r: dict, profile: dict | None = None) -> list:
    dec = r.get("balance") or {}
    bad, lk = [], {}
    for path, p, text, item in _lines(r):
        d = dec.get(p)
        if not d:
            continue
        low = text.lower()
        if re.search(r"\b(no|never|not|avoid|instead of)\b[^.]{0,40}\b(give|donat|daan|gem|wear)", low):
            continue                           # a line that says what NOT to do
        gives = bool(GIVE.search(low)) and p in _planet_items(low)
        if gives and not d["daan_ok"]:
            bad.append(f"A1 {p} ({d['action']}): gives its items without daan_ok -> {text[:90]} [{path}]")
        if PRAY.search(low) and not d["prayer_ok"] and item.get("role") != "area_practice":
            bad.append(f"A2 {p} ({d['action']}): prayer though prayer_ok is False -> {text[:90]} [{path}]")
        if KEEP.search(low) and d["action"] != "strengthen" and item.get("direction") != "calm":
            bad.append(f"A3 {p} ({d['action']}): keep/wear item for a planet not being built up -> {text[:90]} [{path}]")
        if gives and KEEP.search(low):
            bad.append(f"A4 {p}: one line both gives away and keeps the planet's things -> {text[:90]}")
        if "lal kitab" in low:
            lk.setdefault(p, set()).add(text.strip()[:80])
        if FAST.search(low) and profile and any(profile.get(k) for k in ("pregnant", "diabetic", "on_medicine", "elderly", "minor")):
            bad.append(f"A6 {p}: fasting line for a client whose health profile rules it out -> {text[:90]}")
    for p, s in lk.items():
        if len(s) > 1:
            bad.append(f"A5 {p}: {len(s)} different Lal Kitab upay in one reading (one at a time)")
    return sorted(set(bad))


def reconcile(jy: dict, dec: dict, deity: dict) -> dict:
    """Make a jyotish_diagnosis remedy list obey the balance decision (one decision for the whole reading).
    support -> only if being built up; giving -> only if daan_ok; prayer -> only if prayer_ok;
    the worry's own classical stotra is kept as the area practice (balance.py already allows one)."""
    if not jy or not dec:
        return jy
    out, dropped = [], []
    for x in jy.get("remedies", []):
        p, d = x.get("planet"), dec.get(x.get("planet"))
        if not d:
            out.append(x); continue
        low = x["text"].lower()
        if x.get("answers") is None and not x.get("lk"):          # the worry's classical stotra
            if d.get("excess"):
                dropped.append(x); continue
            out.append(dict(x, role="area_practice")); continue
        gives = bool(GIVE.search(low)) and p in _planet_items(low)
        if x.get("lk"):
            if (gives and not d["daan_ok"]) or (KEEP.search(low) and d["action"] != "strengthen") or (PRAY.search(low) and not d["prayer_ok"]):
                dropped.append(x); continue
            out.append(x); continue
        if not d["prayer_ok"]:
            dropped.append(x); continue
        if d["action"] == "strengthen":
            out.append(x if x.get("kind") == "support" else dict(x, text=f"Support {p}: {deity[p]}.", kind="support")); continue
        if gives and not d["daan_ok"] or x.get("kind") == "support":
            out.append(dict(x, text=f"Calm {p}: {deity[p]}.", kind="calm",
                            why=x.get("why", "") + " No giving away of its things here: the balance check rules it out for this chart."))
            continue
        out.append(x)
    return dict(jy, remedies=out, held_back=[{"planet": x.get("planet"), "text": x["text"]} for x in dropped])
