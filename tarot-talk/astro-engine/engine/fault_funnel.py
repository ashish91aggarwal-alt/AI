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
    so = ctx["sign_of"]
    out = []
    for m, asp in MALEFIC.items():
        if m == p or m not in so or {m, p} == {"Rahu", "Ketu"}:   # the nodes always face each other
            continue
        if so[m] == so[p]:
            out.append(f"joined by {m}")
        elif ((so[p] - so[m]) % 12 + 1) in asp:
            out.append(f"aspected by {m}")
    return out


def detect(p, ctx):
    """list of (fault_type, chart fact) for one planet"""
    P = ctx["P"][p]
    notes = " ".join(P.get("strength_notes", []))
    f = []
    if P.get("dignity") == "debilitated":
        nb = "neecha bhanga" in notes
        f.append(("debilitated", f"{p} is debilitated in {P['sign']}" +
                  (" (the fall is cancelled by neecha bhanga: tradition reads it as rising after a struggle)" if nb else "")))
    if "combust" in notes and p not in ("Sun", "Rahu", "Ketu"):
        f.append(("combust", f"{p} is combust (too close to the Sun)"))
    aff = _afflicted_by(p, ctx)
    if aff:
        f.append(("afflicted", f"{p} is {', '.join(aff)}"))
    hard = [h for h in P.get("owns", []) if h in (6, 8, 12)]
    if hard and 1 not in P.get("owns", []):                    # a lagna lord is not faulted for its other house
        f.append(("hard_lord", f"{p} rules your {', '.join(ORD(h) for h in hard)} house"))
    if P["house"] in (6, 8, 12):
        f.append(("hidden_house", f"{p} sits in your {ORD(P['house'])} house"))
    if P.get("retrograde") and p not in ("Sun", "Moon", "Rahu", "Ketu"):
        f.append(("retrograde", f"{p} is retrograde"))
    if not f and (P["S"] < 0.8 or "papa kartari" in notes or P.get("dignity") == "enemy"):
        why = "low strength" if P["S"] < 0.8 else "hemmed in by malefics (papa kartari)" if "papa kartari" in notes else "in an enemy's sign"
        f.append(("weak", f"{p} is weak ({why})"))
    if P["S"] >= 1.2 and P.get("F", 0) < 0:
        f.append(("overbright", f"{p} is strong but difficult for your lagna, so it can overdo its themes"))
    known = PERSONA[p]["faults"]
    return [(t, fact) for t, fact in f if t in known]


def cards(ctx, readings: dict, max_cards=6):
    """readings: {area_key: domain_reading}. Cards for planets pressing on the asked problems."""
    press = {}
    lagna_lord = next((p for p, v in ctx["P"].items() if 1 in v.get("owns", [])), None)
    for k, r in readings.items():
        if r.get("score_mode") == "safety_only":
            continue
        for p, row in r["planets"].items():
            # a planet presses on a problem if it pulls the area down noticeably; the lagna lord counts
            # whenever it is linked at all, because it is you
            if row["c"] < -0.15 or (p == lagna_lord and row["r"] > 0 and row["c"] < 0):
                press.setdefault(p, []).append((k, r, row))
    if lagna_lord and lagna_lord not in press and detect(lagna_lord, ctx):
        press[lagna_lord] = []
    out, seen_txt = [], set()
    top = {}
    for k, r in readings.items():
        for d in r["drivers"][:2]:
            top[d["planet"]] = top.get(d["planet"], 0) + 1
    def rank(p):
        f = detect(p, ctx)
        worst = min((SEV.index(t) for t, _ in f), default=99)
        # you first, then planets that are a main pressure in more of your questions, then the most serious faults
        return (p != lagna_lord, -top.get(p, 0), worst, -len(press[p]))
    order = sorted(press, key=rank)
    for p in order:
        faults = detect(p, ctx)
        if not faults:
            continue
        per = PERSONA[p]
        fl = sorted(faults, key=lambda x: SEV.index(x[0]))
        rem, axes = [], set()
        for t, _ in fl:                                         # most severe fault first; one remedy per axis
            for ax, txt in per["faults"][t]["remedies"].items():
                key = re.sub(r"\W+", " ", txt.lower()).strip()
                if ax in axes or key in seen_txt:
                    continue
                axes.add(ax); seen_txt.add(key)
                rem.append({"axis": ax, "text": txt, "fault": t})
        touches = []
        for k, r, row in press[p]:
            how = "; ".join(row["why_relevant"][:2])
            touches.append({"area": k, "title": r["en"], "how": how})
        lk = LKB.remedies(p, ctx["P"][p]["house"])[:1]
        out.append({
            "id": f"F{len(out) + 1}", "planet": p, "hi": ctx["P"][p].get("name_hi", ""),
            "facts": [fact for _, fact in fl], "types": [t for t, _ in fl],
            "role": per["role"], "metaphor": per["metaphor"], "images": per["images"][:2],
            "drive": per["drive"], "gift": per["gift"], "shadow": per["shadow"],
            "in_charge_of": per["in_charge_of"],
            "means": [{"fault": t, "means": per["faults"][t]["means"], "effects": per["faults"][t]["effects"],
                       "your_part": per["faults"][t]["your_part"]} for t, _ in fl],
            "is_lagna_lord": p == lagna_lord,
            "touches": touches, "remedies": rem[:6],
            "worship": per["worship"], "day": per["day"],
            "lal_kitab": [f"{p} in house {ctx['P'][p]['house']}: {t}" for t in lk if t not in seen_txt],
        })
        if len(out) >= max_cards:
            break
    return out
