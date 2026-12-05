"""
PRASHNA (question chart), Prashna Marga / Tajika-prashna method, kept simple and transparent.

The chart is cast for the moment and place the question is asked. The answer is read from:
  1. the lagna lord and the lord of the question's house: joined, in mutual aspect, or in each other's
     houses (a link) -> yes; a Tajika applying aspect -> coming; separating -> it has passed
  2. the Moon: applying to the house lord helps; void of links weakens
  3. benefics in angles help; malefics in the 7th or 8th, or the house lord in 6/8/12, obstruct
A score from these gives yes / likely with effort / not now. KP horary (1-249) lives in kp.py.
This is guidance for reflection; health, legal and money questions still need a professional.
"""
from __future__ import annotations

from datetime import datetime

from chart import BirthData, vedic_chart, SIGNS, SIGN_LORD
from annual import _tajika_link, DEEPTAMSA

QUESTION_HOUSE = {"marriage": 7, "relationship": 7, "job": 10, "career": 10, "promotion": 10, "money": 2, "gain": 11,
                  "business": 7, "property": 4, "house": 4, "vehicle": 4, "study": 4, "exam": 5, "child": 5,
                  "travel": 9, "abroad": 12, "court": 6, "debt": 6, "loan": 6, "health": 1, "lost item": 2, "partner": 7}
BEN, MAL = {"Jupiter", "Venus", "Mercury", "Moon"}, {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}


def prashna(question: str, when_local: datetime, lat: float, lon: float, tz: float = 5.5) -> dict:
    q = question.lower()
    house = next((h for k, h in QUESTION_HOUSE.items() if k in q), 1)
    b = BirthData(when_local.year, when_local.month, when_local.day, when_local.hour, when_local.minute, tz, lat, lon)
    v = vedic_chart(b)
    asc = SIGNS.index(v["lagna"]["sign"])
    P = {p["name"]: p for p in v["planets"]}
    hof = {n: (SIGNS.index(p["sign"]) - asc) % 12 + 1 for n, p in P.items()}
    l1, lh = SIGN_LORD[asc], SIGN_LORD[(asc + house - 1) % 12]
    score, why = 0.0, []
    TP = {n: p for n, p in P.items() if n in DEEPTAMSA}
    if l1 == lh:
        score += 1; why.append(f"the lagna lord also rules the {house}th house: the matter is in your own hands")
    else:
        link = _tajika_link(TP, l1, lh) if l1 in TP and lh in TP else None
        if link and link["applying"]:
            score += 1.5 if link["kind"] == "friendly" else 0.8
            why.append(f"{l1} (you) and {lh} (the matter) are coming together ({'easily' if link['kind'] == 'friendly' else 'with some struggle'})")
        elif link:
            score -= 0.5; why.append(f"{l1} and {lh} are separating: the main chance may have passed")
        if hof[l1] == house or hof[lh] == 1:
            score += 1; why.append("the lords sit in each other's houses: a link")
    if "Moon" != lh and "Moon" in TP and lh in TP:
        ml = _tajika_link(TP, "Moon", lh)
        if ml and ml["applying"]:
            score += 0.7; why.append("the Moon moves towards the matter's lord: helpful")
    if hof[lh] in (6, 8, 12):
        score -= 1; why.append(f"the matter's lord {lh} is in a hidden house ({hof[lh]}): obstacles")
    ben_k = [n for n in BEN if hof[n] in (1, 4, 7, 10)]
    mal_78 = [n for n in MAL if hof[n] in (7, 8)]
    if ben_k:
        score += 0.5; why.append("benefics in angles: support")
    if mal_78:
        score -= 0.5; why.append(f"{', '.join(mal_78)} in the 7th/8th: friction or delay")
    verdict = "yes, the signs are good" if score >= 1.5 else "likely, with effort" if score >= 0.5 else "not now; ask again later"
    return {"question": question, "house": house, "lagna": SIGNS[asc], "lagna_lord": l1, "matter_lord": lh,
            "score": round(score, 2), "verdict": verdict, "why": why,
            "note": "guidance for reflection; for health, legal or money matters see a professional"}
