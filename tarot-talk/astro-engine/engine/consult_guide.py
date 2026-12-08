"""Data for Sakshi's consultation guide (owner, 6 Dec 2026; design reviewed:
kundli-report/reviews/2026-12-consult-guide/DESIGN.md).

Builds only from what the engine already knows: the analysis (dignity, net role E, shadbala),
fault_funnel.detect (the same faults the report uses), planet_persona.json (gift, shadow, fault
effects), the Vimshottari periods, and domain_model.all_domains (65 life areas). No nakshatra
traits, ishta devata or karmic stories are invented here (reviewer's rule).
"""
from __future__ import annotations

import json
import os
from datetime import datetime

from chart import BirthData, vedic_chart, SIGNS, SIGN_LORD
from fault_funnel import detect, PERSONA
from domain_model import all_domains

ORD = lambda n: f"{n}{'tsnrhtdd'[(n // 10 % 10 != 1) * (n % 10 < 4) * n % 10::4]}"
HOUSE_WORD = {1: "self and health", 2: "family money and speech", 3: "courage and siblings", 4: "home and mother",
              5: "children and learning", 6: "debts, disputes and daily work", 7: "marriage and partners",
              8: "sudden changes and joint money", 9: "luck, teachers and father", 10: "career and status",
              11: "gains and friends", 12: "expenses and foreign links"}

# Areas Sakshi never raises herself (reviewer list): she answers them only if the client brings them up.
NEVER_RAISE = {"domestic_safety", "separation_divorce", "accidents_safety", "addiction_recovery", "grief_loss",
               "children_conception", "children_wellbeing", "intimacy_wellbeing", "legal_disputes", "inheritance_disputes",
               "inheritance_sudden", "father", "mother", "elder_care", "healthy_ageing", "love_romance", "marital_harmony",
               "mental_health", "loneliness", "fraud_cyber", "job_loss",
               "insurance_protection", "tax_compliance"}     # insurance reads as a hint of death or accident (mock-call safety fail, 6 Dec)
GENTLE = {"health_physical", "fitness_nutrition", "sleep", "productivity_time"}     # only as a check-in question
NOT_ASKED_CUTOFF = -0.2     # about the lowest 5% of 65-area scores on 25 random charts (6 Dec 2026)


def _age(start: str, birth: datetime) -> int:
    d = datetime.fromisoformat(start)
    return d.year - birth.year - ((d.month, d.day) < (birth.month, birth.day))


def personality(r: dict, ctx: dict, worry_planets=frozenset()) -> dict:
    P, L = r["planets"], r["lagna"]
    asc = L if isinstance(L, str) else L["sign"]; lord = SIGN_LORD[SIGNS.index(asc)]
    moon = P["Moon"]
    order = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
    faults = {p: detect(p, ctx) for p in order}
    # strengths: highest net role among planets with no fault (else the best by net role)
    # a planet behind any worry, or in its weakest sign, is never shown as a strength (mock-call finding: Moon shown as both)
    clean = [p for p in order[:7] if not faults[p] and p not in worry_planets and P[p].get("dignity") != "debilitated"]
    weak = [p for p in sorted(order, key=lambda p: (P[p].get("E") or 0)) if faults[p]][:3]
    strong = sorted(clean, key=lambda p: -(P[p].get("E") or 0))[:2]
    strong += [p for p in sorted(order[:7], key=lambda p: -(P[p].get("E") or 0)) if p not in strong and p not in weak
               and p not in worry_planets and P[p].get("dignity") != "debilitated"][:2 - len(strong)]
    def gift(p):
        x = PERSONA[p]
        return {"planet": p, "role": x["role"], "gift": x["gift"], "in_charge_of": x["in_charge_of"][:3],
                "house": P[p].get("house"), "sign": P[p].get("sign")}
    def watch(p):
        t, fact = faults[p][0]
        f = PERSONA[p]["faults"].get(t, {})
        return {"planet": p, "fault": t, "fact": fact, "means": f.get("means", ""), "effects": f.get("effects", [])[:2],
                "your_part": f.get("your_part", ""), "shadow": PERSONA[p]["shadow"]}
    return {"lagna": asc, "lagna_lord": lord, "lagna_lord_house": P[lord].get("house"), "lagna_lord_sign": P[lord].get("sign"),
            "lagna_lord_faults": [t for t, _ in faults[lord]],
            "moon_sign": moon.get("sign"), "moon_house": moon.get("house"), "moon_faults": [t for t, _ in faults["Moon"]],
            "strengths": [gift(p) for p in strong], "watch": [watch(p) for p in weak]}


def past_checks(b: BirthData, r: dict, today: datetime, n=3) -> list:
    """2-3 past antardashas (age 18 up to today) to ask about: the hardest and the best by the sub-lord's net
    role. Worded as questions; they also test the birth time."""
    P = r["planets"]; v = vedic_chart(b)
    birth = datetime(b.year, b.month, b.day)
    rows = []
    for md in v["vimshottari"]["mahadashas"]:
        for ad in md["sub"]:
            if ad["end"] < today.date().isoformat() and _age(ad["start"], birth) >= 18 and \
                    (datetime.fromisoformat(ad["end"]) - datetime.fromisoformat(ad["start"])).days > 300:
                rows.append((md["lord"], ad["lord"], ad["start"], ad["end"]))
    if not rows:
        return []
    score = lambda x: (P[x[1]].get("E") or 0) + 0.5 * (P[x[0]].get("E") or 0)
    # one theme per question (the house the sub-lord sits in, else one it rules), never a never-raise house; prefer years outside 2020-21 (COVID: true for everyone)
    def theme(ad):
        for h in [P[ad].get("house")] + list(P[ad].get("owns", [])):
            if h and h not in (5, 7, 8):
                return h
        return None
    covid = lambda x: x[2] < "2021-12-31" and x[3] > "2020-03-01"
    rows = [x for x in rows if theme(x[1])]
    rows = sorted(rows, key=lambda x: covid(x))[:max(len([y for y in rows if not covid(y)]), 3)] if rows else rows
    hard = sorted(rows, key=score)[:2]; good = [g for g in sorted(rows, key=score)[-1:] if g not in hard]
    out = []
    for md, ad, s, e in sorted(hard + [g for g in good if g not in hard], key=lambda x: x[2])[:n]:
        hs = [theme(ad)]
        themes = "your " + HOUSE_WORD[hs[0]]
        kind = "hard" if (md, ad, s, e) in hard else "good"
        q = (f"Between {s[:4]} and {e[:4]}, did {themes} feel heavy for you?" if kind == "hard"
             else f"Between {s[:4]} and {e[:4]}, did {themes} go well for you?")
        out.append({"md": md, "ad": ad, "from": s, "to": e, "kind": kind, "houses": hs, "question": q})
    return out


def not_asked(b: BirthData, asked: set, today: datetime, gender=None, k=2) -> list:
    res = all_domains(b, today, gender)
    pick = []
    for x in sorted(res, key=lambda x: x["score"]):
        d = x["domain"]; conf = (x.get("corroboration") or {}).get("confidence")
        if x["score"] > NOT_ASKED_CUTOFF:
            break
        if d in asked or d in NEVER_RAISE or conf not in ("medium", "high"):
            continue
        pick.append({"domain": d, "title": x.get("en", d), "score": round(x["score"], 3), "confidence": conf,
                     "gentle": d in GENTLE,
                     "why": [n.get("why") for n in (x.get("corroboration") or {}).get("notes", [])[:2] if n.get("why")]})
        if len(pick) >= k:
            break
    return pick


def guide_data(b: BirthData, r: dict, ctx: dict, asked: list, today: datetime, gender=None, worry_planets=frozenset()) -> dict:
    return {"personality": personality(r, ctx, frozenset(worry_planets)), "past": past_checks(b, r, today),
            "not_asked": not_asked(b, set(asked), today, gender, k=4), "cutoff": NOT_ASKED_CUTOFF}
