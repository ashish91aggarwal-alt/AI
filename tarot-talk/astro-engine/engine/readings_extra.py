"""
READINGS EXTRA: children (5th house) chapter, BPHS 83 shapa indications (consultant only),
and a birth-time rectification aid (BPHS 78 'lost horoscope' spirit, done the modern way: test candidate
times against the client's own life events).
"""
from __future__ import annotations

from datetime import datetime, timedelta

from chart import BirthData, SIGNS, SIGN_LORD, vimshottari


def children(analysis: dict, jaimini_res: dict, sav: list, gender: str | None, d7_shaky: bool) -> dict:
    """Phaladeepika 12 / BPHS 16 factors for the 5th house, in plain words. Care-only for conception."""
    P = analysis["planets"]
    h5 = analysis["houses"][4]
    asc = SIGNS.index(analysis["chart"]["lagna"]["sign"])
    moon5 = (SIGNS.index(P["Moon"]["sign"]) + 4) % 12
    in5 = [p for p, d in P.items() if d["house"] == 5]
    in5m = [p for p, d in P.items() if SIGNS.index(d["sign"]) == moon5]
    pk = next((k["planet"] for k in jaimini_res["chara_karakas"] if k["karaka"] in ("PK", "Putrakaraka")), None)
    word = lambda s: "strong" if s >= 1.2 else "good" if s >= 1.0 else "average" if s >= 0.85 else "weak"
    return {"fifth_sign": h5["sign"], "fifth_lord": h5["lord"], "lord_in": h5["lord_in_house"],
            "jupiter": word(P["Jupiter"]["S"]), "in_fifth": in5, "in_fifth_from_moon": in5m,
            "putrakaraka": pk, "sav_fifth": sav[(asc + 4) % 12], "verdict": h5["verdict"],
            "d7_used": not d7_shaky,
            "care": "For anything about conceiving or pregnancy, a doctor's advice comes first; the chart never decides this."}


SHAPA = [  # BPHS 83 (indications only; consultant use; never told to a client as a curse)
    ("Sarpa shapa", lambda P: P["Rahu"]["house"] == 5 and (P["Mars"]["house"] == 5 or (P["Mars"]["house"] + 3) % 12 + 1 in (5,))),
    ("Pitri shapa", lambda P: P["Sun"]["house"] == 5 and (P["Sun"].get("dignity") == "debilitated" or P["Saturn"]["house"] == 5 or P["Mars"]["house"] == 5)),
    ("Matri shapa", lambda P: P["Moon"]["house"] == 5 and (P["Moon"].get("dignity") == "debilitated" or P["Saturn"]["house"] == 5 or P["Rahu"]["house"] == 5)),
    ("Bhratri shapa", lambda P: P["Mars"]["house"] == 5 and P["Rahu"]["house"] == 5 and P["Saturn"]["house"] == 5),
    ("Brahma shapa", lambda P: P["Jupiter"]["house"] == 5 and P["Jupiter"].get("dignity") == "debilitated"),
    ("Patni shapa", lambda P: P["Venus"]["house"] == 5 and (P["Venus"].get("dignity") == "debilitated" or P["Saturn"]["house"] == 5)),
]


def shapa(analysis: dict) -> list:
    P = analysis["planets"]
    return [{"name": n, "source": "BPHS 83", "use": "consultant only; describe as a classical 5th-house indication, never as a curse; doctor first for any fertility question"}
            for n, f in SHAPA if f(P)]


EVENT_HOUSE = {"marriage": (7, {"Venus", "Jupiter"}), "child": (5, {"Jupiter"}), "job": (10, {"Sun", "Saturn", "Mercury"}),
               "abroad": (12, {"Rahu", "Moon"}), "property": (4, {"Mars", "Moon"}), "study": (4, {"Mercury", "Jupiter"}),
               "business": (7, {"Mercury"}), "promotion": (10, {"Sun", "Jupiter"})}


def rectify(y, m, d, hh, mm, tz, lat, lon, events: list, window_min: int = 30, step_min: int = 2) -> dict:
    """events: [("2021-06-15", "marriage"), ...]. For each candidate time, add a point when the running
    mahadasha or antardasha lord rules, occupies or signifies the event's house. An aid for the consultant,
    not proof: it narrows the window; the lagna it points to is then checked by asking the client."""
    from analysis import analyse
    base = datetime(y, m, d, hh, mm)
    rows = []
    for k in range(-window_min, window_min + 1, step_min):
        t = base + timedelta(minutes=k)
        b = BirthData(t.year, t.month, t.day, t.hour, t.minute, tz, lat, lon)
        r = analyse(b, events[0][0] if events else "2000-01-01")
        P = r["planets"]
        moon = next(p for p in r["chart"]["planets"] if p["name"] == "Moon")
        score, why = 0, []
        for date, kind in events:
            house, karakas = EVENT_HOUSE.get(kind, (None, set()))
            if not house:
                continue
            when = datetime.fromisoformat(date)
            v = vimshottari(moon["longitude"], b.utc(), levels=2)
            md = next((x for x in v["mahadashas"] if x["start"] <= date < x["end"]), None)
            lords = []
            if md:
                lords.append(md["lord"])
                ad = next((x for x in md.get("sub", []) if x["start"] <= date < x["end"]), None)
                if ad:
                    lords.append(ad["lord"])
            for L in dict.fromkeys(lords):
                if house in P[L]["owns"] or P[L]["house"] == house or L in karakas:
                    score += 1
                    why.append(f"{kind}: {L}")
        rows.append({"time": t.strftime("%H:%M"), "lagna": r["chart"]["lagna"]["sign"], "score": score, "why": why})
    best = max(x["score"] for x in rows) if rows else 0
    top = [x for x in rows if x["score"] == best]
    return {"candidates": rows, "best": top, "lagnas_in_window": sorted({x["lagna"] for x in rows}),
            "note": "an aid only: confirm with the client's life events and appearance; never change a birth time silently"}
