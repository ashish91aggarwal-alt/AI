#!/usr/bin/env python3
"""Works out what the consultations need beyond data.json: rising times of the birth day, houses touched by Jupiter and Saturn, and a first day for each remedy.
Usage: python consult/sky.py   (needs pyswisseph). Writes consult/sky.json"""
import json
from datetime import datetime, timedelta, date
from pathlib import Path
import swisseph as swe
H = Path(__file__).parent
P = json.loads((H / "people.json").read_text())
D = json.loads((H / "data.json").read_text())
P.pop("_today")
swe.set_sid_mode(swe.SIDM_LAHIRI)
IST = timedelta(hours=5.5)
PL = dict(Sun=0, Moon=1, Mars=4, Mercury=2, Jupiter=5, Venus=3, Saturn=6)
DAY = "Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split()
DAYLORD = dict(zip(DAY, "Moon Mars Mercury Jupiter Venus Saturn Sun".split()))


def jd(ist):
    u = ist - IST
    return swe.julday(u.year, u.month, u.day, u.hour + u.minute / 60 + u.second / 3600)


def lon(p, ist):
    return swe.calc_ut(jd(ist), PL[p], swe.FLG_SIDEREAL | swe.FLG_MOSEPH)[0][0]


def asc(ist, la, lo):
    return swe.houses_ex(jd(ist), la, lo, b"W", swe.FLG_SIDEREAL)[1][0]


def sun_event(d, la, lo, up=True):
    r = swe.rise_trans(jd(datetime(d.year, d.month, d.day)), 0, swe.CALC_RISE if up else swe.CALC_SET, (lo, la, 0), 0, 0, swe.FLG_MOSEPH)
    y, m, dd, h = swe.revjul(r[1][0])
    return datetime(y, m, dd) + timedelta(hours=h) + IST


def rising(t):
    y, m, d, h, mi, la, lo, _ = t
    b = datetime(y, m, d, h, mi)
    s = int(asc(b, la, lo) // 30)
    a = z = b
    while int(asc(a - timedelta(minutes=1), la, lo) // 30) == s:
        a -= timedelta(minutes=1)
    while int(asc(z + timedelta(minutes=1), la, lo) // 30) == s:
        z += timedelta(minutes=1)
    return {"from": a.isoformat(), "to": (z + timedelta(minutes=1)).isoformat()}


def day_table(t):
    """when each sign begins to rise, from sunrise of the birth day"""
    y, m, d, h, mi, la, lo, _ = t
    x = sun_event(date(y, m, d), la, lo)
    out = [[x.isoformat(), int(asc(x, la, lo) // 30)]]
    for _ in range(24 * 60):
        x += timedelta(minutes=1)
        s = int(asc(x, la, lo) // 30)
        if s != out[-1][1]:
            out.append([x.isoformat(), s])
    return out


def first_day(planet, nak, la, lo, start=date(2026, 12, 23)):
    for i in range(120):
        d = start + timedelta(days=i)
        if DAYLORD[DAY[d.weekday()]] != {"Rahu": "Saturn", "Ketu": "Mars"}.get(planet, planet):
            continue
        r, s = sun_event(d, la, lo), sun_event(d, la, lo, False)
        hora = r + (s - r) / 12
        ok = True
        for x in (r, hora):
            el = (lon("Moon", x) - lon("Sun", x)) % 360
            ti, half = int(el // 12) + 1, int(el % 12 // 6)
            nk = int(lon("Moon", x) // (360 / 27)) + 1
            tara = (nk - nak) % 27 % 9 + 1
            bhadra = (ti, half) in ((4, 1), (8, 0), (11, 1), (15, 0))
            ok &= ti <= 15 and ti not in (4, 9, 14) and tara in (2, 4, 6, 8, 9) and not bhadra
        if ok:
            part = (s - r) / 8
            k = {"Monday": 2, "Tuesday": 7, "Wednesday": 5, "Thursday": 6, "Friday": 4, "Saturday": 3, "Sunday": 8}[DAY[d.weekday()]]
            return {"date": d.isoformat(), "day": DAY[d.weekday()], "from": r.strftime("%H:%M"), "to": hora.strftime("%H:%M"), "tithi": ti, "nak": nk, "tara": tara,
                    "rahu": [(r + part * (k - 1)).strftime("%H:%M"), (r + part * k).strftime("%H:%M")]}


def next_day(planet, la, lo, start=date(2026, 12, 24)):
    """the next weekday of the planet, for a month without a day that passes every test"""
    d = next(d for d in (start + timedelta(days=i) for i in range(7)) if DAYLORD[DAY[d.weekday()]] == {"Rahu": "Saturn", "Ketu": "Mars"}.get(planet, planet))
    r, s = sun_event(d, la, lo), sun_event(d, la, lo, False)
    return {"date": d.isoformat(), "day": DAY[d.weekday()], "from": r.strftime("%H:%M"), "to": (r + (s - r) / 12).strftime("%H:%M")}


def windows(lagna):
    """dates on which Jupiter and Saturn both occupy or aspect a house, from the reading day to the end of 2029"""
    out = {}
    for h in range(1, 13):
        run, on = [], None
        for i in range(0, 1105):
            x = datetime(2026, 12, 22, 23, 59) + timedelta(days=i)
            a = {(int(lon("Jupiter", x) // 30) - lagna + k) % 12 + 1 for k in (0, 4, 6, 8)}
            b = {(int(lon("Saturn", x) // 30) - lagna + k) % 12 + 1 for k in (0, 2, 6, 9)}
            hit = h in a and h in b
            if hit and on is None:
                on = x.date()
            if not hit and on is not None:
                run.append([on.isoformat(), x.date().isoformat()])
                on = None
        if on:
            run.append([on.isoformat(), None])
        out[h] = run
    return out


if __name__ == "__main__":
    o = {}
    for k, t in P.items():
        L = D[k]["lon"]
        nak = int(L["Moon"] // (360 / 27)) + 1
        o[k] = {"rising": rising(t), "sunrise": sun_event(date(*t[:3]), t[5], t[6]).isoformat(), "double": windows(int(L["Lagna"] // 30)),
                "first": {p: first_day(p, nak, t[5], t[6]) for p in [*PL, "Rahu", "Ketu"]},
                "next": {p: next_day(p, t[5], t[6]) for p in [*PL, "Rahu", "Ketu"]}}
    o["naina"]["day"] = day_table(P["naina"])
    (H / "sky.json").write_text(json.dumps(o))
    for k in o:
        print(k, o[k]["rising"], o[k]["sunrise"][11:16], o[k]["double"], {p: (v and (v["date"], v["day"][:3], v["from"], v["to"], v["tithi"], v["nak"], v["tara"], v["rahu"])) for p, v in o[k]["first"].items()}, "\n")
    print(o["naina"]["day"])
