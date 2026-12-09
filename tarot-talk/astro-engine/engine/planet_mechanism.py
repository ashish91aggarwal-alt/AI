"""
Planet mechanism and period plan (for the kundli report's "How each planet works" and "Your periods" chapters).

mechanism(b, today): for each of the nine planets, the full working in this chart:
  - where it sits (sign, house, dignity, strength S, net effect E and functional role, BPHS 34)
  - which houses it rules
  - which planets sit with it (conjunction, same sign)
  - its drishti (BPHS 26, whole sign): the houses it looks at, the planets in them, and which planets look at it.
    Every planet aspects the 7th; Mars also 4th and 8th, Jupiter 5th and 9th, Saturn 3rd and 10th.
    Rahu and Ketu 5th and 9th is common practice (texts differ), so those aspects are marked "common practice".
  - every house it touches (sits in, rules, aspects) and whether the touch helps or presses, from its net effect E
  - which life areas it is most relevant to (solver.relevance, the same weights the timeline uses)
  - the dasha periods it rules (its mahadasha, its sub-periods in the running mahadasha, its pratyantars in the
    running and next sub-period)

period_plan(b, today): every period from now to the end of the sub-period after next, at three levels
  (mahadasha, antardasha, pratyantar), each with the timeline model's reading per life area
  (timeline.Person.score: MD/AD/PD lords' relevance x net effect, plus the slow transits), using the same
  lifetime thresholds as timeline.timeline() so a pratyantar reading means the same as a sub-period reading.

Traditional reading only. The owner's blind test found dasha timing no better than chance on public birth data.
"""
from __future__ import annotations

import os
import sys
from datetime import datetime, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "rules"))
sys.path.insert(0, os.path.dirname(__file__))

from analysis import aspects_of, HOUSE_MEANING
from chart import BirthData, SIGNS, vimshottari
from timeline import Person, AREAS, AREA_NAME

PL = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
SPECIAL = {"Mars": [4, 8], "Jupiter": [5, 9], "Saturn": [3, 10], "Rahu": [5, 9], "Ketu": [5, 9]}
NODES = {"Rahu", "Ketu"}
HELP, PRESS = 0.3, -0.3          # |E| below 0.3 reads as a light or mixed touch


def tone_of(E: float) -> str:
    return "helps" if E >= HELP else "presses" if E <= PRESS else "light"


def _house(sign: int, asc: int) -> int:
    return (sign - asc) % 12 + 1


def mechanism(b: BirthData, today: datetime, per: Person | None = None) -> dict:
    per = per or Person(b, today.date().isoformat())
    P, asc, sign_of = per.P, per.asc, per.sign_of
    v = per.r["chart"]
    md_tree = vimshottari(per.moon_lon, b.utc(), levels=3)["mahadashas"]
    now = today.date().isoformat()
    md_now = next(m for m in md_tree if m["start"] <= now < m["end"])
    ad_i = next(i for i, a in enumerate(md_now["sub"]) if a["start"] <= now < a["end"])
    ad_now = md_now["sub"][ad_i]
    ad_next = md_now["sub"][ad_i + 1] if ad_i + 1 < len(md_now["sub"]) else \
        md_tree[md_tree.index(md_now) + 1]["sub"][0]
    out = {}
    for p in PL:
        d = P[p]
        s = sign_of[p]
        house = d["house"]
        joined = [q for q in PL if q != p and sign_of[q] == s]
        casts = []
        for off in [7] + SPECIAL.get(p, []):
            ts = (s + off - 1) % 12
            casts.append({"aspect": off, "house": _house(ts, asc), "sign": SIGNS[ts],
                          "planets": [q for q in PL if q != p and sign_of[q] == ts],
                          "basis": "common practice" if p in NODES else "BPHS 26"})
        casts.sort(key=lambda c: c["aspect"])
        received = []
        for q in PL:
            if q == p or sign_of[q] == s:
                continue
            if s in aspects_of(q, sign_of[q]):
                off = (s - sign_of[q]) % 12 + 1
                received.append({"from": q, "aspect": off, "tone": tone_of(P[q]["E"]),
                                 "basis": "common practice" if q in NODES else "BPHS 26"})
        t = tone_of(d["E"])
        touches = [{"house": house, "how": "sits in", "tone": t}]
        touches += [{"house": h, "how": "rules", "tone": t} for h in d.get("owns", []) if h != house]
        touches += [{"house": c["house"], "how": "aspects (" + str(c["aspect"]) + "th)", "tone": t} for c in casts]
        for x in touches:
            x["area"] = HOUSE_MEANING[x["house"]][0]
        rel = sorted(((per.rel[a][p], a) for a in AREAS), reverse=True)
        dashas = {
            "mahadasha": next(({"start": m["start"], "end": m["end"], "running": m is md_now}
                               for m in md_tree if m["lord"] == p and m["end"] > now
                               and m["start"] < (today + timedelta(days=30 * 365.25)).date().isoformat()), None),
            "antardashas": [{"in": md_now["lord"], "start": a["start"], "end": a["end"], "running": a is ad_now}
                            for a in md_now["sub"] if a["lord"] == p and a["end"] > now],
            "pratyantars": [{"in": par["lord"], "start": x["start"], "end": x["end"],
                             "running": x["start"] <= now < x["end"]}
                            for par in (ad_now, ad_next) for x in par["sub"] if x["lord"] == p and x["end"] > now],
        }
        out[p] = {"sign": SIGNS[s], "house": house, "dignity": d.get("dignity") or "",
                  "retrograde": bool(d.get("retrograde")), "S": round(d["S"], 2), "E": round(d["E"], 2),
                  "F": d["F"], "role_source": d.get("source", ""), "tone": t,
                  "owns": d.get("owns", []), "joined": joined, "casts": casts, "received": received,
                  "touches": touches,
                  "areas": [{"key": a, "name": AREA_NAME[a], "weight": round(w, 2)} for w, a in rel if w >= 0.8][:4],
                  "dashas": dashas}
    return {"planets": out, "lagna": v["lagna"]["sign"],
            "note": "Drishti by whole sign (BPHS 26). Rahu and Ketu 5th and 9th aspects are common practice; texts differ."}


def _thresholds(per: Person, b: BirthData, md_tree: list, today: datetime) -> dict:
    """The lifetime 75th-percentile activation per area, over the same sub-periods timeline.timeline() uses (birth to 40 years ahead)."""
    th = {}
    for area in AREAS:
        acts = []
        for md in md_tree:
            for ad in md["sub"]:
                s, e = datetime.fromisoformat(ad["start"]), datetime.fromisoformat(ad["end"])
                if ad["end"] < f"{b.year}" or ad["start"] > f"{today.year + 40}":   # as timeline(): 40 years ahead
                    continue
                acts.append(per.score(area, s + (e - s) / 2)[0])
        acts.sort()
        th[area] = acts[int(0.75 * (len(acts) - 1))] if acts else 9e9
    return th


def _reading(act, dirn, hi):
    on = act >= hi
    return ("strong good period" if on and dirn > 0.2 else "strong hard period" if on and dirn < -0.2 else
            "active, mixed" if on else "quiet")


def period_plan(b: BirthData, today: datetime, per: Person | None = None) -> dict:
    per = per or Person(b, today.date().isoformat())
    md_tree = vimshottari(per.moon_lon, b.utc(), levels=3)["mahadashas"]
    th = _thresholds(per, b, md_tree, today)
    now = today.date().isoformat()
    mi = next(i for i, m in enumerate(md_tree) if m["start"] <= now < m["end"])
    md = md_tree[mi]
    ai = next(i for i, a in enumerate(md["sub"]) if a["start"] <= now < a["end"])
    flat = [(md, a) for a in md["sub"]] + ([(md_tree[mi + 1], a) for a in md_tree[mi + 1]["sub"]] if mi + 1 < len(md_tree) else [])
    k = next(i for i, (m, a) in enumerate(flat) if a is md["sub"][ai])
    rows = []

    def row(level, lord, s, e, chain):
        a, z = datetime.fromisoformat(s), datetime.fromisoformat(e)
        mid = max(a, today) + (z - max(a, today)) / 2
        areas = {}
        for area in AREAS:
            act, dirn = per.score(area, mid)
            areas[area] = {"reading": _reading(act, dirn, th[area]), "direction": round(dirn, 3)}
        rows.append({"level": level, "lord": lord, "chain": chain, "start": s, "end": e,
                     "running": s <= now < e, "areas": areas})

    row("mahadasha", md["lord"], md["start"], md["end"], [md["lord"]])
    # every sub-period to the end of the running mahadasha (owner 9 Dec 2026: the table must reach as far as the text)
    for m, a in [x for x in flat[k:] if x[0] is md] or flat[k:k + 3]:
        row("antardasha", a["lord"], a["start"], a["end"], [m["lord"], a["lord"]])
        if (m, a) in flat[k:k + 2]:
            for x in a["sub"]:
                if x["end"] > now:
                    row("pratyantar", x["lord"], x["start"], x["end"], [m["lord"], a["lord"], x["lord"]])
    nxt = md_tree[mi + 1] if mi + 1 < len(md_tree) else None
    return {"rows": rows, "area_names": AREA_NAME,
            "next_mahadasha": nxt and {"lord": nxt["lord"], "start": nxt["start"], "end": nxt["end"]},
            "note": "Readings per area come from the timeline model (dasha lords at three levels plus slow transits), "
                    "with the same thresholds as the sub-period timeline. Traditional reading, not a tested forecast."}


if __name__ == "__main__":
    import argparse
    import json
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True); ap.add_argument("--time", required=True)
    ap.add_argument("--lat", type=float, required=True); ap.add_argument("--lon", type=float, required=True)
    ap.add_argument("--tz", type=float, default=5.5); ap.add_argument("--today")
    a = ap.parse_args()
    y, m, d = map(int, a.date.split("-")); hh, mm = map(int, a.time.split(":"))
    b = BirthData(y, m, d, hh, mm, a.tz, a.lat, a.lon)
    t = (datetime.fromisoformat(a.today) if a.today else datetime.now()).replace(hour=12)
    per = Person(b, t.date().isoformat())
    print(json.dumps({"mechanism": mechanism(b, t, per), "period_plan": period_plan(b, t, per)}, ensure_ascii=False, default=str))
