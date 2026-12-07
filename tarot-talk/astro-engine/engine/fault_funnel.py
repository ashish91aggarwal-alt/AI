"""
Chart fault -> remedy funnel (Dec 2026, owner request).

For the planets that press on the client's problems, each card says, once:
  1. the fault in the chart (fact)          e.g. Venus in Virgo, debilitated, in the 12th house
  2. who the planet is (persona, metaphor)  the artist and the host
  3. what it is in charge of in your life
  4. what this fault means and does (tendencies, never predictions)
  5. your part (the responsibility it asks of you)
  6. which of your problems it touches, and how
  7. remedies across parts of the day, chosen by the KIND of fault, so two faults never share advice
  8. one worship line and, optional, one Lal Kitab line for its house
Each remedy appears once in the whole reading (global de-duplication).
"""
from __future__ import annotations

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "rules"))
import lal_kitab as LKB                                         # noqa: E402

PERSONA = json.load(open(os.path.join(HERE, "..", "rules", "planet_persona.json"), encoding="utf-8"))
SEV = PERSONA["_meta"]["severity_order"]
MALEFIC = {"Saturn": (3, 7, 10), "Mars": (4, 7, 8), "Rahu": (5, 7, 9), "Ketu": (5, 7, 9)}   # graha drishti, nodes as in ontology
ORD = lambda n: {1: "1st", 2: "2nd", 3: "3rd"}.get(n, f"{n}th")


def _afflicted_by(p, ctx):
    """malefics joining or aspecting p. Not counted: a planet that is a yogakaraka or otherwise good for this
    lagna (functional benefic), and the nodes' aspects (schools differ); the nodes count only by conjunction."""
    so, P = ctx["sign_of"], ctx["P"]
    out = []
    for m, asp in MALEFIC.items():
        if m == p or m not in so or {m, p} == {"Rahu", "Ketu"}:
            continue
        if m not in ("Rahu", "Ketu") and m in P and (P[m].get("role") == "yogakaraka" or P[m].get("F", 0) > 0):
            continue                                   # e.g. Mars for Cancer lagna, Saturn for Libra lagna
        if so[m] == so[p]:
            out.append(f"joined by {m}")
        elif m not in ("Rahu", "Ketu") and ((so[p] - so[m]) % 12 + 1) in asp:
            out.append(f"aspected by {m}")
    return out


def detect(p, ctx):
    """list of (fault_type, chart fact) for one planet, most serious first"""
    P = ctx["P"][p]
    notes = " ".join(P.get("strength_notes", []))
    owns = P.get("owns", [])
    f = []
    hard = [h for h in owns if h in (6, 8, 12) and not (h == 8 and p in ("Sun", "Moon"))]   # BPHS: Sun, Moon free of 8th-lord blame
    viparita = bool(hard) and P["house"] in (6, 8, 12) and 1 not in owns   # a 6/8/12 lord in a 6/8/12 house; not the lagna lord
    if P.get("dignity") == "debilitated":
        if "neecha bhanga" in notes or P.get("retrograde"):
            why = "neecha bhanga" if "neecha bhanga" in notes else "retrograde, which tradition reads as lifting a fallen planet"
            f.append(("debilitated", f"{p} is in its sign of fall ({P['sign']}), but the fall is cancelled ({why}): "
                                     "tradition reads it as rising after a struggle", "cancelled"))
        else:
            f.append(("debilitated", f"{p} is debilitated in {P['sign']}", None))
    if "combust" in notes and p not in ("Sun", "Rahu", "Ketu"):
        f.append(("combust", f"{p} is combust (too close to the Sun)", None))
    aff = _afflicted_by(p, ctx)
    if aff:
        f.append(("afflicted", f"{p} is {', '.join(aff)}", None))
    # a hard lord only when it is truly difficult for this lagna: not the lagna lord, no trine lordship,
    # functional score below zero, and not in viparita
    if hard and 1 not in owns and not ({5, 9} & set(owns)) and P.get("F", 0) < 0 and not viparita:
        f.append(("hard_lord", f"{p} rules your {', '.join(ORD(h) for h in hard)} house", None))
    if P["house"] in (6, 8, 12) and not viparita:
        f.append(("hidden_house", f"{p} sits in your {ORD(P['house'])} house", None))
    if P.get("retrograde") and p not in ("Sun", "Moon", "Rahu", "Ketu") and P.get("dignity") != "debilitated":
        f.append(("retrograde", f"{p} is retrograde", None))
    if not f and (P["S"] < 0.8 or "papa kartari" in notes or P.get("dignity") == "enemy"):
        why = "low strength" if P["S"] < 0.8 else "hemmed in by malefics (papa kartari)" if "papa kartari" in notes else "in an enemy's sign"
        f.append(("weak", f"{p} is weak ({why})", None))
    if P["S"] >= 1.2 and P.get("F", 0) < 0:
        f.append(("overbright", f"{p} is very active in your chart but difficult for your lagna, so it can overdo its themes", None))
    known = PERSONA[p]["faults"]
    sev = lambda x: SEV.index(x[0]) + (6 if x[2] == "cancelled" else 0)    # a cancelled fall ranks low
    return [(t, fact) for t, fact, _ in sorted([x for x in f if x[0] in known], key=sev)]


def viparita_note(p, ctx):
    P = ctx["P"][p]
    hard = [h for h in P.get("owns", []) if h in (6, 8, 12) and not (h == 8 and p in ("Sun", "Moon"))]
    if hard and P["house"] in (6, 8, 12) and 1 not in P.get("owns", []):
        return (f"{p} rules your {', '.join(ORD(h) for h in hard)} house and sits in the {ORD(P['house'])}: "
                "tradition (viparita) reads this as strength that grows through difficulty, so it is not counted as a fault")
    return None


# themes: two remedies on the same theme count as the same advice (independent review, Dec 2026)
THEMES = {
    "screens": r"screen|social media|news|phone|app-free|notification", "writing": r"in writing|written|writing|term sheet|document",
    "exercise": r"exercise|sport|running|run\b|walk|strength training|sweat|stretching|yoga", "finish": r"finish|half-done|backlog|pending|old commitment|old dues?",
    "northeast": r"north-east", "sleep": r"sleep|bedtime|bedroom", "checkup": r"check-up|checkups|check of", "sunlight": r"sunlight|daylight",
    "silence": r"silence|meditation|breathing", "budget": r"budget|fixed monthly amount|written plan to repay", "elders": r"elder|senior|father",
}
SENSITIVE_DROP = r"sharp|driv|accident|injur|helmet|seat belt"          # not for a client in distress (safety gate)
SPOUSE = r"spouse|partner|marriage|married|wife|husband|in-law|flirt|romance|romantic|\blove\b|affection|faithful|adultery|couple"
DEBT = r"\bdebt|\bloan|borrow|repay|\bdues?\b"
COSTLY = r"\bgold\b|\bsilver\b"


def _theme(t):
    return {k for k, rx in THEMES.items() if re.search(rx, t.lower())}


def cards(ctx, readings: dict, max_cards=6, sensitive=False, relation=None, debt=False):
    """readings: {area_key: domain_reading}. Cards for planets pressing on the asked problems.
    sensitive: the safety gate fired or a mind question was asked -> no injury or driving lines.
    relation: 'married' allows spouse steps; otherwise (or with a separation question) they are left out."""
    press = {}
    lagna_lord = next((p for p, v in ctx["P"].items() if 1 in v.get("owns", [])), None)
    for k, r in readings.items():
        if r.get("score_mode") != "scored":            # care-only and safety-only questions are not tied to chart faults
            continue
        for p, row in r["planets"].items():
            if row["c"] < -0.15 or (p == lagna_lord and row["r"] > 0 and row["c"] < 0):
                press.setdefault(p, []).append((k, r, row))
    if lagna_lord and lagna_lord not in press and detect(lagna_lord, ctx):
        press[lagna_lord] = []
    # planets that must get a remedy even without a classical fault (case T1: Jupiter was the main pressure and the
    # running period lord, but had no card, so no Jupiter remedy reached the client): the top pressure planet of
    # each asked area, and the running major and sub-period lords when they press on an asked area
    need = set()
    for k, r in readings.items():
        if r.get("score_mode") != "scored":
            continue
        if r["drivers"]:
            need.add(r["drivers"][0]["planet"])
        for p in (r.get("running_dasha") or [])[:2]:
            if p in r["planets"] and r["planets"][p]["c"] < -0.15:
                need.add(p)
    spouse_ok = relation == "married" and "separation_divorce" not in readings
    out, seen_txt, seen_theme = [], set(), set()
    top = {}
    for k, r in readings.items():
        if r.get("score_mode") == "scored":
            for d in r["drivers"][:2]:
                top[d["planet"]] = top.get(d["planet"], 0) + 1
    def rank(p):
        f = detect(p, ctx)
        worst = min((SEV.index(t) for t, _ in f), default=99)
        return (p != lagna_lord, -top.get(p, 0), worst, -len(press[p]))
    for p in sorted(press, key=rank):
        fl = detect(p, ctx)
        if not fl:
            if p in need:
                c = _pressure_card(p, ctx, readings, press[p], seen_txt, sensitive, spouse_ok, debt, lagna_lord)
                if c:
                    c["id"] = f"F{len(out) + 1}"
                    out.append(c)
                    if len(out) >= max_cards:
                        break
            continue
        per = PERSONA[p]
        rem, axes = [], set()
        for strict in (True, False):                            # second pass only if the first found nothing
            if rem:
                break
            for t, _ in fl:                                     # most serious fault first; one remedy per axis and theme
              for ax, txt in per["faults"][t]["remedies"].items():
                key = re.sub(r"\W+", " ", txt.lower()).strip()
                th = _theme(txt)
                if ax in axes or key in seen_txt or (strict and th & seen_theme):
                    continue
                if sensitive and re.search(SENSITIVE_DROP, txt.lower()):
                    continue
                if not spouse_ok and re.search(SPOUSE, txt.lower()):
                    continue
                if not debt and re.search(DEBT, txt.lower()):
                    continue
                axes.add(ax); seen_txt.add(key); seen_theme |= th
                rem.append({"axis": ax, "text": txt, "fault": t})
        if not rem:
            if p in need:                                       # a must-remedy planet still gets its conduct card
                c = _pressure_card(p, ctx, readings, press[p], seen_txt, sensitive, spouse_ok, debt, lagna_lord)
                if c:
                    c["id"] = f"F{len(out) + 1}"
                    out.append(c)
                    if len(out) >= max_cards:
                        break
            continue                                            # nothing safe and new to say: no card
        # the questions this fault presses on most (top two), so 'touches' says something specific
        tops = sorted(press[p], key=lambda x: x[2]["c"])[:2]
        touches = [{"area": k, "title": r["en"], "how": "; ".join(row["why_relevant"][:2])} for k, r, row in tops]
        lk = [t + (" (costs a little)" if re.search(COSTLY, t.lower()) else "") for t in LKB.remedies(p, ctx["P"][p]["house"])[:2]
              if not re.search(r"\bgold\b", t.lower()) and (spouse_ok or not re.search(SPOUSE, t.lower()))][:1]
        means = []
        for t, fact in fl:
            m = per["faults"][t]
            eff, part = m["effects"], m["your_part"]
            if not spouse_ok:                               # no couple wording for single clients or a separation question
                eff = [e for e in eff if not re.search(SPOUSE, e.lower())] or ["less ease in close relationships"]
                if re.search(SPOUSE, part.lower()):
                    part = "keep warmth in the relationships that matter to you"
            means.append({"fault": t, "means": m["means"], "effects": eff, "your_part": part,
                          "cancelled": "cancelled" in fact})
        vn = viparita_note(p, ctx)
        out.append({
            "id": f"F{len(out) + 1}", "planet": p, "hi": ctx["P"][p].get("name_hi", ""),
            "facts": [fact for _, fact in fl] + ([vn] if vn else []), "types": [t for t, _ in fl],
            "role": per["role"], "metaphor": per["metaphor"], "images": per["images"][:2],
            "drive": per["drive"], "gift": per["gift"], "shadow": per["shadow"],
            "in_charge_of": per["in_charge_of"], "means": means,
            "is_lagna_lord": p == lagna_lord,
            "sign": ctx["P"][p].get("sign"), "house": ctx["P"][p].get("house"), "owns": ctx["P"][p].get("owns", []),
            "with": [q for q in ctx["P"] if q != p and ctx["P"][q].get("house") == ctx["P"][p].get("house") and ctx["P"][q].get("house")],
            "touches": touches, "remedies": rem[:5],
            "worship": per["worship"], "day": per["day"],
            "lal_kitab": [f"{p} in house {ctx['P'][p]['house']}: {t}" for t in lk if t not in seen_txt],
        })
        if len(out) >= max_cards:
            break
    return out

# conduct for a pressure card, by planet and action: plain, positive, no spouse/mother/debt assumption in the first line
# (a second line is the fallback when the first is filtered or already said). Calm = what settles the planet's themes;
# channel = an outlet for its energy; strengthen / protect = living its virtue.
PRESSURE_CONDUCT = {
    "Sun": {"calm": ["Keep your word on small things; let others take credit sometimes", "Own one mistake each week without excuses"],
            "channel": ["Take charge of one task and finish it fully", "Lead one small thing at home or work"],
            "strengthen": ["Wake at a fixed time and start the day with your most important task", "Take charge of one task and finish it fully"],
            "protect": ["Keep a fixed wake-up time and honest dealings", "Keep your word on small things"]},
    "Moon": {"calm": ["Pause before reacting when upset; sleep and wake at fixed times", "Talk worries through with one trusted person"],
             "channel": ["Put feelings into care: cook or check on someone who is alone", "Keep a short evening note of how the day felt"],
             "strengthen": ["Keep fixed sleep and meal times", "Spend calm time near water or with family, phones away"],
             "protect": ["Keep fixed sleep and meal times", "Keep a calm evening routine"]},
    "Mars": {"calm": ["Wait ten breaths before replying when angry; no money decision in a hurry", "Settle one dispute in writing, calmly"],
             "channel": ["Put this energy into exercise or one hard task, not arguments", "Finish one hard task before noon"],
             "strengthen": ["Exercise three times a week, adapted to your fitness", "Take one small brave step on a task you avoid"],
             "protect": ["Keep regular exercise and calm speech", "Finish what you start"]},
    "Mercury": {"calm": ["Check figures and messages once before sending; no gossip", "Keep promises in writing"],
                "channel": ["Use your mind for one useful skill each week", "Keep simple accounts of money in and out"],
                "strengthen": ["Keep simple accounts of money in and out", "Learn one useful skill in short daily practice"],
                "protect": ["Keep simple accounts and honest words", "Re-check facts before you decide"]},
    "Jupiter": {"calm": ["Keep big plans and spending modest and written; promise only what you can keep", "Give advice only when asked"],
                "channel": ["Teach or guide someone in what you know", "Keep a weekly hour for learning"],
                "strengthen": ["Keep a weekly hour for learning or teaching", "Respect teachers and elders; keep your promises"],
                "protect": ["Keep your promises and a weekly hour for learning", "Guide others without preaching"]},
    "Venus": {"calm": ["Keep comforts modest: one no-shopping day a week", "Enjoy free pleasures: music, art, cooking at home"],
              "channel": ["Put your taste into a free, creative hobby", "Keep the home clean and pleasant without buying more"],
              "strengthen": ["Keep the home clean and pleasant; make time for art or music", "Speak kindly and dress neatly"],
              "protect": ["Keep comforts modest and the home pleasant", "Make time for art or music"]},
    "Saturn": {"calm": ["Be punctual; finish one pending task each week", "Pay helpers fully and on time"],
               "channel": ["Put patience into one long, steady task", "Clear one old backlog each week"],
               "strengthen": ["Keep a fixed routine and finish one pending task each week", "Pay helpers fully and on time"],
               "protect": ["Keep a fixed routine and honest work", "Be punctual"]},
    "Rahu": {"calm": ["No shortcuts that need hiding; sleep before midnight", "Wait a day before any big or tempting decision"],
             "channel": ["Learn one new tool or skill properly, step by step", "Put ambition into one honest project"],
             "strengthen": ["Learn one new tool or skill properly", "Put ambition into one honest project"],
             "protect": ["Keep ambition honest; no shortcuts", "Wait a day before any tempting decision"]},
    "Ketu": {"calm": ["Keep one door open to people: reply to one friend each day", "Ten quiet minutes a day, then back to work"],
             "channel": ["Go deep in one narrow skill", "Ten quiet minutes a day, then back to work"],
             "strengthen": ["Ten quiet minutes of prayer or silence a day", "Go deep in one narrow skill"],
             "protect": ["Keep a short quiet practice", "Go deep in one narrow skill"]},
}

def _pressure_card(p, ctx, readings, pressed, seen_txt, sensitive, spouse_ok, debt, lagna_lord):
    """a card for a planet that presses hard on the questions (or runs the period) but has no classical fault.
    The action follows domain_model.action_for: calm -> conduct + prayer; strengthen -> conduct + prayer;
    protect / neutral -> conduct only. Never a gem, never daan (giving away a planet's items can weaken what it
    also gives; the remedy rule book decides daan, not this card)."""
    import domain_model as DM
    per = PERSONA[p]
    k, r, row = min(pressed, key=lambda x: x[2]["c"]) if pressed else next(
        ((k, r, r["planets"][p]) for k, r in readings.items() if r.get("score_mode") == "scored" and p in r["planets"]), (None, None, None))
    if r is None:
        return None
    act = DM.action_for(p, r["planets"], ctx)[0]
    verb = "calm" if act.startswith("calm") else "strengthen" if act.startswith("strengthen") else "channel" if act.startswith("neutral") else "protect"
    # hand-written, positive conduct per planet and action (review: lines built from the karma lists read as accusations)
    cands = list(PRESSURE_CONDUCT[p][verb])
    ok = lambda t: not (re.sub(r"\W+", " ", t.lower()).strip() in seen_txt or (sensitive and re.search(SENSITIVE_DROP, t.lower()))
                        or (not spouse_ok and re.search(SPOUSE, t.lower())) or (not debt and re.search(DEBT, t.lower())))
    txt = next((t for t in cands if ok(t)), None)
    if not txt:
        return None
    key = re.sub(r"\W+", " ", txt.lower()).strip()
    seen_txt.add(key)
    md, ad = (r.get("running_dasha") or [None, None])[:2]
    runs = ["major period"] * (p == md) + ["sub-period"] * (p == ad)
    facts = [f"{p} presses most on these questions now"]
    if runs:
        facts.append(f"{p} runs your current " + " and ".join(runs))
    part = {"calm": "steady it with this conduct and a short prayer, not with gems or big rituals",
            "strengthen": "build it gently with this conduct and a short prayer",
            "channel": "use its energy well; this conduct gives it a good outlet",
            "protect": "keep up this conduct; it already has enough strength"}[verb]
    tops = sorted(pressed, key=lambda x: x[2]["c"])[:2]
    return {
        "id": "", "planet": p, "hi": ctx["P"][p].get("name_hi", ""), "kind": "pressure", "action": verb,
        "facts": facts, "types": [],
        "role": per["role"], "metaphor": per["metaphor"], "images": per["images"][:2],
        "drive": per["drive"], "gift": per["gift"], "shadow": per["shadow"], "in_charge_of": per["in_charge_of"],
        "means": [{"fault": "pressure", "means": "the planet pressing hardest on your questions now" + (" and running your period" if runs else ""),
                   "effects": [x.strip() for x in per["shadow"].split(",")][:2], "your_part": part, "cancelled": False}],
        "is_lagna_lord": p == lagna_lord,
        "sign": ctx["P"][p].get("sign"), "house": ctx["P"][p].get("house"), "owns": ctx["P"][p].get("owns", []),
        "with": [q for q in ctx["P"] if q != p and ctx["P"][q].get("house") == ctx["P"][p].get("house") and ctx["P"][q].get("house")],
        "touches": [{"area": k2, "title": r2["en"], "how": "; ".join(row2["why_relevant"][:2])} for k2, r2, row2 in tops],
        "remedies": [{"axis": "mind", "text": txt, "fault": "pressure"}],
        "worship": per["worship"] if verb in ("calm", "strengthen") else None, "day": per["day"],
        "lal_kitab": [],
    }
