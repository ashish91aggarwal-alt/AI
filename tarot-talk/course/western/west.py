"""Tropical (Western) charts for the Western astrology course. It is separate from the Vedic engine: nothing here goes into a Vedic score.
Reads people.json in a folder, {"name": [year, month, day, hour, minute, latitude, longitude, "Place"]} in Indian Standard Time, and writes west.json there.
Usage: EPHE=<folder with sepl_18.se1, semo_18.se1, seas_18.se1> python west.py <folder>        (needs pyswisseph)
"""
import sys, os, json, datetime as dt
import swisseph as swe
swe.set_ephe_path(os.environ.get("EPHE", "/tmp/w/eph"))
SG = "Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces".split()
TEN = dict(Sun=0, Moon=1, Mercury=2, Venus=3, Mars=4, Jupiter=5, Saturn=6, Uranus=7, Neptune=8, Pluto=9)
POINTS = dict(Chiron=swe.CHIRON, Lilith=swe.MEAN_APOG, Node=swe.MEAN_NODE)
RULER = "Mars Venus Mercury Moon Sun Mercury Venus Mars Jupiter Saturn Saturn Jupiter".split()
MODERN = {8: "Pluto", 11: "Uranus", 12: "Neptune"}
OWN = dict(Sun=[5], Moon=[4], Mercury=[3, 6], Venus=[2, 7], Mars=[1, 8], Jupiter=[9, 12], Saturn=[10, 11])
EXALT = dict(Sun=1, Moon=2, Mercury=6, Venus=12, Mars=10, Jupiter=4, Saturn=7)
ASPECTS = [("conjunction", 0, 8), ("sextile", 60, 6), ("square", 90, 8), ("trine", 120, 8), ("opposition", 180, 8)]
IST = 5.5
opp = lambda s: (s + 5) % 12 + 1
gap = lambda a, b: abs((a - b + 180) % 360 - 180)
def jd(y, m, d, H=0, M=0, tz=IST): return swe.julday(y, m, d, H + M / 60 - tz)
def day(j, tz=IST):
    y, m, d, h = swe.revjul(j + tz / 24); return f"{y:04d}-{m:02d}-{d:02d}"
def lon(j, n):
    r = swe.calc_ut(j, {**TEN, **POINTS}[n], swe.FLG_SWIEPH | swe.FLG_SPEED)[0]; return r[0], r[3]
def split(l):
    l = l % 360; t = int(l * 60 + 1e-7); return dict(lon=round(l, 4), sign=t // 1800 + 1, deg=t % 1800 // 60, min=t % 60)
def dignity(n, s):
    if n not in OWN: return ""
    if s in OWN[n]: return "own"
    if s == EXALT[n]: return "exalted"
    if opp(s) in OWN[n]: return "detriment"
    if s == opp(EXALT[n]): return "fall"
    return ""
def house(l, cusps):
    for i in range(12):
        a, b = cusps[i], cusps[(i + 1) % 12]
        if (l - a) % 360 < (b - a) % 360: return i + 1
def aspect(a, b, points=False, orb=None):
    g = gap(a, b)
    for n, x, o in ASPECTS:
        o = orb if orb is not None else (3 if points else o)
        if abs(g - x) <= o: return n, abs(g - x)
def cast(j, la, lo):
    cus, ang = swe.houses(j, la, lo, b"P"); cus = list(cus)
    P = {}
    for n in [*TEN, *POINTS]:
        l, v = lon(j, n); P[n] = {**split(l), "house": house(l, cus), "whole": (int(l // 30) - int(ang[0] // 30)) % 12 + 1, "retro": v < 0 and n in TEN and n not in ("Sun", "Moon"), "speed": round(v, 4), "dignity": dignity(n, int(l // 30) + 1)}
    A = dict(Asc=ang[0], MC=ang[1], Dsc=ang[0] + 180, IC=ang[1] + 180)
    sun, moon = P["Sun"]["lon"], P["Moon"]["lon"]
    isday = P["Sun"]["house"] >= 7
    P["Fortune"] = {**split(ang[0] + (moon - sun if isday else sun - moon))}; P["Fortune"]["house"] = house(P["Fortune"]["lon"], cus)
    return P, {k: split(v) for k, v in A.items()}, [split(c) for c in cus], isday
def aspects(P, names):
    r = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            x = aspect(P[a]["lon"], P[b]["lon"])
            if x:
                fut = aspect(P[a]["lon"] + P[a]["speed"] * .02, P[b]["lon"] + P[b]["speed"] * .02, orb=12)
                r.append(dict(a=a, b=b, type=x[0], orb=round(x[1], 2), applying=bool(fut and fut[1] < x[1])))
    return r
def weights(P, A, asp, ruler):
    """The five weights of Chapter 21: near an angle or in an angle house; own or exalted sign; an aspect within 2 degrees; Sun, Moon or chart ruler; four or more aspects."""
    W = {}
    for n in TEN:
        mine = [x for x in asp if n in (x["a"], x["b"])]
        t = [P[n]["house"] in (1, 4, 7, 10) or min(gap(P[n]["lon"], A[k]["lon"]) for k in A) <= 8, P[n]["dignity"] in ("own", "exalted"), any(x["orb"] <= 2 for x in mine), n in ("Sun", "Moon", ruler), len(mine) >= 4]
        W[n] = dict(tests=t, total=sum(t), easy=sum(x["type"] in ("trine", "sextile") for x in mine), hard=sum(x["type"] in ("square", "opposition") for x in mine), conj=sum(x["type"] == "conjunction" for x in mine))
    return W
def hits(P, A, y0, y1):
    """exact transits of Jupiter to Pluto to the birth planets and the two main angles"""
    out = []; pts = {n: P[n]["lon"] for n in TEN} | {k: A[k]["lon"] for k in ("Asc", "MC")}
    a, b = jd(y0, 1, 1), jd(y1, 12, 31, 23)
    for t in ("Jupiter", "Saturn", "Uranus", "Neptune", "Pluto"):
        js = [a + i for i in range(int(b - a) + 1)]; ls = [lon(x, t)[0] for x in js]
        for q, pl in pts.items():
            for nm, ang, _ in ASPECTS:
                for tg in {(pl + ang) % 360, (pl - ang) % 360}:
                    f = lambda l: (l - tg + 180) % 360 - 180
                    for i in range(len(js) - 1):
                        u, v = f(ls[i]), f(ls[i + 1])
                        if u * v <= 0 and abs(u) < 5: out.append(dict(planet=t, type=nm, to=q, date=day(js[i] + abs(u) / (abs(u) + abs(v) or 1)), retro=v < u))
    seen = set(); res = []
    for h in sorted(out, key=lambda h: h["date"]):
        k = (h["planet"], h["type"], h["to"], h["date"])
        if k not in seen: seen.add(k); res.append(h)
    return res
def progressed(P, birth, on, la, lo, cusps):
    """secondary progression: one day after birth for each year of life"""
    age = (on - birth) / 365.2422; j = birth + age; r = {}
    for n in ("Sun", "Moon", "Mercury", "Venus", "Mars"):
        l, v = lon(j, n); r[n] = {**split(l), "house": house(l, cusps), "retro": v < 0}
    asp = []
    for n in r:
        for b in [*TEN]:
            x = aspect(r[n]["lon"], P[b]["lon"], orb=1)
            if x and not (n == b and x[0] == "conjunction" and n != "Moon"): asp.append(dict(a=n, b=b, type=x[0], orb=round(x[1], 2)))
    # sign changes and house changes of the progressed Moon, and sign changes of the Sun
    ev = []
    for n, step in (("Moon", .01), ("Sun", .05)):
        d = 0; s = int(lon(birth, n)[0] // 30); h = house(lon(birth, n)[0], cusps)
        while d < 80:
            d += step; l = lon(birth + d, n)[0]
            if int(l // 30) != s: s = int(l // 30); ev.append(dict(planet=n, sign=s + 1, date=day(birth + d * 365.2422)))
            if house(l, cusps) != h: h = house(l, cusps); ev.append(dict(planet=n, house=h, date=day(birth + d * 365.2422)))
    ph = (r["Moon"]["lon"] - r["Sun"]["lon"]) % 360
    return dict(age=round(age, 2), day=day(j), planets=r, aspects=asp, events=sorted(ev, key=lambda e: e["date"]), phase=round(ph, 1))
def solar_return(sun, year, month, la, lo):
    j = jd(year, month, 1) - 25
    while abs((lon(j, "Sun")[0] - sun + 180) % 360 - 180) > 1.2: j += 1
    for _ in range(12): j -= ((lon(j, "Sun")[0] - sun + 180) % 360 - 180) / lon(j, "Sun")[1]
    P, A, C, d = cast(j, la, lo); y, m, dd, h = swe.revjul(j + IST / 24)
    return dict(when=f"{y}-{m:02d}-{dd:02d} {int(h):02d}:{int(h % 1 * 60):02d}", planets=P, angles=A, cusps=C)
def build(t, today, years):
    y, m, d, H, M, la, lo, pl = t; j = jd(y, m, d, H, M)
    P, A, C, isday = cast(j, la, lo); names = list(TEN); asp = aspects(P, names); cus = [c["lon"] for c in C]
    pasp = [dict(a=n, b=b, type=x[0], orb=round(x[1], 2)) for b in ("Asc", "MC") for n in TEN for x in [aspect(P[n]["lon"], A[b]["lon"], points=True)] if x]
    pasp += [dict(a=n, b=b, type=x[0], orb=round(x[1], 2)) for b in POINTS for n in TEN for x in [aspect(P[n]["lon"], P[b]["lon"], points=True)] if x]
    el = {k: [n for n in TEN if (P[n]["sign"] - 1) % 4 == i] for i, k in enumerate(("Fire", "Earth", "Air", "Water"))}
    mo = {k: [n for n in TEN if (P[n]["sign"] - 1) % 3 == i] for i, k in enumerate(("Cardinal", "Fixed", "Mutable"))}
    ruler = RULER[A["Asc"]["sign"] - 1]; swe.set_sid_mode(swe.SIDM_LAHIRI)
    o = dict(birth=f"{d}/{m}/{y} {H:02d}:{M:02d} {pl}", ut=round(((H + M / 60 - IST) % 24), 3), lat=la, lon=lo, place=pl, day=isday, ayanamsha=round(swe.get_ayanamsa_ut(j), 4), planets=P, angles=A, cusps=C, aspects=asp, points=pasp, elements=el, modes=mo, ruler=ruler,
             rulers=[dict(house=i + 1, sign=C[i]["sign"], ruler=RULER[C[i]["sign"] - 1], modern=MODERN.get(C[i]["sign"], ""), sits=P[RULER[C[i]["sign"] - 1]]["house"]) for i in range(12)], weights=weights(P, A, asp, ruler),
             moonphase=round((P["Moon"]["lon"] - P["Sun"]["lon"]) % 360, 1))
    on = jd(*map(int, today.split("-")), 12); o["progressed"] = progressed(P, j, on, la, lo, cus); o["transits"] = hits(P, A, *years)
    o["return"] = solar_return(P["Sun"]["lon"], years[0], m, la, lo)
    return o
def pair(a, b):
    r = []
    for x in TEN:
        for y in TEN:
            z = aspect(a["planets"][x]["lon"], b["planets"][y]["lon"], orb=5)
            if z: r.append(dict(a=x, b=y, type=z[0], orb=round(z[1], 2)))
    ca, cb = [c["lon"] for c in a["cusps"]], [c["lon"] for c in b["cusps"]]
    return dict(aspects=sorted(r, key=lambda q: q["orb"]), a_in_b={n: house(a["planets"][n]["lon"], cb) for n in TEN}, b_in_a={n: house(b["planets"][n]["lon"], ca) for n in TEN})
def sky(y0, y1):
    """sign changes, retrograde stations, new and full Moons and eclipses, for the reference tables"""
    a, b = jd(y0, 1, 1), jd(y1, 12, 31, 23); S = dict(signs=[], stations=[], moons=[], start={})
    for n in ("Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Uranus", "Neptune", "Pluto", "Chiron"):
        j = a; l, v = lon(j, n); S["start"][n] = split(l)["sign"]
        while j < b:
            l2, v2 = lon(j + .25, n)
            if int(l // 30) != int(l2 // 30): S["signs"].append(dict(planet=n, date=day(j + .125), sign=int(l2 // 30) + 1, back=v2 < 0))
            if v * v2 < 0: S["stations"].append(dict(planet=n, date=day(j + .125), retro=v2 < 0, **split(l2)))
            l, v = l2, v2; j += .25
    j = a; f = lambda j: (lon(j, "Moon")[0] - lon(j, "Sun")[0]) % 360
    p = f(j)
    while j < b:
        q = f(j + .02)
        if q < p - 180: S["moons"].append(dict(kind="new", date=day(j + .01), **split(lon(j + .01, "Moon")[0])))
        if p < 180 <= q: S["moons"].append(dict(kind="full", date=day(j + .01), **split(lon(j + .01, "Moon")[0])))
        p = q; j += .02
    ec = []; j = a
    while True:
        r = swe.sol_eclipse_when_glob(j); 
        if r[1][0] > b: break
        ec.append(dict(kind="solar", date=day(r[1][0]), **split(lon(r[1][0], "Sun")[0]))); j = r[1][0] + 10
    j = a
    while True:
        r = swe.lun_eclipse_when(j)
        if r[1][0] > b: break
        if not (r[0] & swe.ECL_PENUMBRAL): ec.append(dict(kind="lunar", date=day(r[1][0]), **split(lon(r[1][0], "Moon")[0])))
        j = r[1][0] + 10
    S["eclipses"] = sorted(ec, key=lambda e: e["date"]); return S
def eras():
    """when Uranus, Neptune, Pluto and Chiron stood in each sign, 1930 to 2050 (longest run, short returns joined)"""
    R = {}
    for n in ("Uranus", "Neptune", "Pluto", "Chiron"):
        j, e = jd(1930, 1, 1), jd(2050, 1, 1); runs = []
        while j < e:
            s = int(lon(j, n)[0] // 30) + 1
            if not runs or runs[-1][0] != s: runs.append([s, day(j), day(j)])
            runs[-1][2] = day(j); j += 3
        R[n] = runs
    return R
if __name__ == "__main__":
    d = sys.argv[1]; B = json.load(open(d + "/people.json")); today = B.pop("_today"); years = B.pop("_years", [2027, 2028]); pairs = B.pop("_pairs", [])
    O = {k: build(v, today, years) for k, v in B.items()}
    O["_pairs"] = {a + "_" + b: pair(O[a], O[b]) for a, b in pairs}
    if "--sky" in sys.argv: O["_sky"] = sky(2027, 2031); O["_eras"] = eras()
    json.dump(O, open(d + "/west.json", "w"), indent=0); print(len(B), "charts")
