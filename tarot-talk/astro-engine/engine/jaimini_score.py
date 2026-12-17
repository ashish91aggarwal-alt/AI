"""Jaimini sign-dasha scoring: how each chara / narayana dasha sign stands for each life area.

Per dasha sign S (read as the lagna of its period, as Jaimini sign dashas are read):
  quality of S  - occupants of S (benefic +1, malefic -0.5), rashi drishti on S (benefic +0.5, malefic -0.5),
                  argala on S: planets in the 2nd, 4th, 11th (and 5th, secondary) intervene unless the 12th, 10th,
                  3rd (and 9th) hold as many or more (JUS 1.1.5-9; BPHS 31); benefic argala +1, malefic +0.5;
                  malefics in the 3rd from S give argala too (JUS 1.1.8);
  area houses   - occupants of the area's main houses counted from S (benefic +, malefic -);
  relevance     - S is a main house of the area from the natal lagna, holds or aspects the area's chara karaka, or
                  holds the area's arudha pada. An area with no relevance in S abstains (vote 0).
vote = relevance (capped at 1) x tanh((quality + 0.5 x area houses) / 2), in -1..+1.

jaimini_votes(b, start, years) returns [(system name, periods)] where each period has start, end, lord (the sign)
and votes {area: vote}: the shape summary_engine's agreement reads. These systems only rate windows made by
Vimshottari; they never add or drop one. Death / longevity sutras of the corpus are deliberately not used.
"""
from __future__ import annotations

import math
from datetime import datetime, timedelta

from chart import BirthData, SIGNS, vedic_chart
from jaimini import jaimini, rashi_aspects, chara_karakas
from extra_dashas import narayana
import domain_model as DM

SRC = "Jaimini Upadesa Sutras 1.1 (rashi drishti, argala, karakas); BPHS 31 (argala)"
NAT_MAL = ("Sun", "Mars", "Saturn", "Rahu", "Ketu")
KARAKA_ABBR = {"Atmakaraka": "AK", "Amatyakaraka": "AmK", "Bhratrikaraka": "BK", "Matrikaraka": "MK",
               "Putrakaraka": "PK", "Gnatikaraka": "GK", "Darakaraka": "DK"}
ARGALA = ((2, 12), (4, 10), (11, 3), (5, 9))            # (argala house, its obstruction) from the dasha sign


def _ord(n):
    return {1: "1st", 2: "2nd", 3: "3rd"}.get(n, f"{n}th")


def _benefic(p, lons, so):
    if p in ("Jupiter", "Venus"):
        return True
    if p == "Mercury":
        return not any(so[q] == so["Mercury"] for q in NAT_MAL)
    if p == "Moon":
        return ((lons["Moon"] - lons["Sun"]) % 360) <= 180
    return False


def _setup(b: BirthData):
    c = vedic_chart(b)
    lons = {p["name"]: p["longitude"] for p in c["planets"]}
    so = {p: int(l // 30) for p, l in lons.items()}
    lagna = SIGNS.index(c["lagna"]["sign"])
    ck = {KARAKA_ABBR[k["karaka"]]: k["planet"] for k in chara_karakas(lons)}
    J = jaimini(c, b.utc(), f"{b.year:04d}-{b.month:02d}-{b.day:02d}")
    padas = {k: SIGNS.index(v["sign"]) for k, v in J["arudha_padas"].items()}
    padas["UL"] = padas["A12"]
    return c, lons, so, lagna, ck, padas


def sign_quality(S: int, lons: dict, so: dict) -> dict:
    ben = lambda p: _benefic(p, lons, so)
    at = lambda k: [p for p, s in so.items() if s == (S + k - 1) % 12]
    score, why = 0.0, []
    occ = at(1)
    for p in occ:
        score += 1 if ben(p) else -0.5
    if occ:
        why.append(f"in {SIGNS[S]}: {', '.join(occ)}")
    asp = [p for p, s in so.items() if s != S and S in rashi_aspects(s)]
    for p in asp:
        score += 0.5 if ben(p) else -0.5
    if asp:
        why.append(f"rashi drishti from {', '.join(asp)}")
    for a, v in ARGALA:
        pa, pv = at(a), at(v)
        if a == 11:                                  # malefics in the 3rd give argala instead of obstructing
            mal3 = [p for p in pv if not ben(p)]
            pv = [p for p in pv if ben(p)]
            for p in mal3:
                score += 0.5; why.append(f"argala by {p} from the 3rd")
        if pa and len(pa) > len(pv):
            score += sum(1 if ben(p) else 0.5 for p in pa) * (0.5 if a == 5 else 1)
            why.append(f"argala from the {_ord(a)}: {', '.join(pa)}")
        elif pa:
            why.append(f"argala from the {_ord(a)} ({', '.join(pa)}) obstructed from the {_ord(v)} ({', '.join(pv)})")
    return {"score": round(score, 2), "why": why}


def area_votes(S: int, lons, so, lagna, ck, padas, qual=None) -> dict:
    q = qual or sign_quality(S, lons, so)
    out = {}
    for dmn, d in DM.DOMAINS.items():
        prim = {int(h): w for h, w in d["houses"]["primary"].items() if w > 0}
        rel = prim.get((S - lagna) % 12 + 1, 0.0)
        kar = ck.get(d.get("chara") or "")
        if kar and (so[kar] == S or S in rashi_aspects(so[kar])):
            rel += 0.5 if so[kar] != S else 0.75
        if any(padas.get(a) == S for a in d.get("arudha") or []):
            rel += 0.5
        if rel <= 0:
            out[dmn] = 0.0
            continue
        hs = 0.0
        for h, w in prim.items():
            for p, s in so.items():
                if s == (S + h - 1) % 12:
                    hs += w * (1 if _benefic(p, lons, so) else -0.5)
        out[dmn] = round(min(1.0, rel) * math.tanh((q["score"] + 0.5 * hs) / 2), 3)
    return out


def _chara_periods(c, lons, so, lagna, birth):
    """jaimini.jaimini's chara dasha (K.N. Rao) for the first cycle, then a second cycle of 12 - years."""
    J = jaimini(c, birth, birth.date().isoformat())
    first = J["chara_dasha"]
    out = [dict(p) for p in first]
    t = datetime.fromisoformat(first[-1]["end"])
    for p in first:
        y = 12 - p["years"]
        if y <= 0:
            continue
        e = t + timedelta(days=y * 365.25)
        out.append({"sign": p["sign"], "years": y, "start": t.date().isoformat(), "end": e.date().isoformat()})
        t = e
    return out


def dasha_scores(b: BirthData, start: datetime, years: int = 30) -> dict:
    c, lons, so, lagna, ck, padas = _setup(b)
    birth = b.utc().replace(tzinfo=None)
    a0, z0 = start.date().isoformat(), f"{start.year + years}-12-31"
    systems = {"Chara (Jaimini)": _chara_periods(c, lons, so, lagna, birth),
               "Narayana (Jaimini)": narayana(lagna, so, birth, start)["periods"]}
    cache = {}
    out = {}
    for name, periods in systems.items():
        rows = []
        for p in periods:
            if p["end"] <= a0 or p["start"] > z0:
                continue
            S = SIGNS.index(p["sign"])
            if S not in cache:
                q = sign_quality(S, lons, so)
                cache[S] = (q, area_votes(S, lons, so, lagna, ck, padas, q))
            q, v = cache[S]
            rows.append({"lord": p["sign"], "sign": p["sign"], "start": p["start"], "end": p["end"],
                         "house_from_lagna": (S - lagna) % 12 + 1, "quality": q["score"], "why": q["why"], "votes": v})
        out[name] = rows
    return {"systems": out, "karakas": ck, "source": SRC,
            "note": "rates windows only; tentative; no longevity or death sutras used"}


def jaimini_votes(b: BirthData, start: datetime, years: int = 30) -> list:
    """[(name, periods)] for summary_engine's agreement; each period carries votes {area: -1..+1}."""
    return list(dasha_scores(b, start, years)["systems"].items())
