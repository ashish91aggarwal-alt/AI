"""Works out the extra facts the health course prints: Ashtakavarga, Shadbala, planetary ages, Gulika, D3, D30, sub-periods, slow transits,
one yearly chart and one question chart. Reads ../basic/people.json, writes health.json and adds the two extra charts to charts.json.
Run with a Python that has pyswisseph:   python health.py"""
import sys, os, json
from datetime import datetime, timedelta
H = os.path.dirname(os.path.abspath(__file__)); E = os.path.join(H, "../../astro-engine")
sys.path[:0] = [os.path.join(E, "engine"), os.path.join(E, "rules"), os.path.join(H, "../kit")]
import swisseph as swe
from chart import BirthData, vedic_chart, kp_chart, SIGNS, _planet_longitudes
from strength import shadbala, ashtakavarga, d3, d30, AV
from classical import upagrahas
import annual, charts as kitcharts, score as kitscore

TODAY = "2026-12-22"; kitcharts.TODAY = TODAY
CASES = "harish kavita geeta dev suresh anita om nisha meera arjun".split()
AGES = ["infant", "youth", "adult", "old", "worn"]
people = {k: v for k, v in json.load(open(H + "/../basic/people.json")).items() if k != "_today"}
charts = {k: v for k, v in json.load(open(H + "/../basic/charts.json")).items()}
bd = lambda t: BirthData(t[0], t[1], t[2], t[3], t[4], 5.5, t[5], t[6], place=t[7])
out = {}
for n in CASES:
    b = bd(people[n]); c = vedic_chart(b); L = int(c["lagna"]["longitude"] // 30); lon = {p["name"]: p["longitude"] for p in c["planets"]}
    so = {p: int(lon[p] // 30) for p in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")} | {"Lagna": L}
    av = ashtakavarga(so); sb = shadbala(b)["planets"]; hs = lambda s: (s - L) % 12 + 1
    byh = lambda row: [row[(L + h) % 12] for h in range(12)]
    ages = {p: AGES[int(lon[p] % 30 // 6) if so[p] % 2 == 0 else 4 - int(lon[p] % 30 // 6)] for p in so if p != "Lagna"}
    g = upagrahas(b, c)["Gulika"]; t30 = d30(c["lagna"]["longitude"]); t3 = d3(c["lagna"]["longitude"])
    ads = [[m["lord"], s["lord"], str(s["start"])[:10], str(s["end"])[:10]] for m in c["vimshottari"]["mahadashas"] for s in m["sub"] if str(s["end"])[:10] > TODAY and str(s["start"])[:10] < "2032-01-01"]
    out[n] = dict(L=L, deg=round(c["lagna"]["longitude"] % 30, 1), third=int(c["lagna"]["longitude"] % 30 // 10) + 1, sav=byh(av["sav"]), bav={p: byh(av["bav"][p]) for p in av["bav"]}, sign_of=so,
        shad={p: [round(sb[p]["rupas"], 1), sb[p]["required_rupas"], round(sb[p]["ratio"], 2)] for p in sb}, ages=ages, gulika=[SIGNS.index(g["sign"]), g["house"]],
        d30=dict(L=t30, p={p: [d30(x), (d30(x) - t30) % 12 + 1] for p, x in lon.items()}), d3=dict(L=t3, p={p: [d3(x), (d3(x) - t3) % 12 + 1] for p, x in lon.items()}), ads=ads,
        lon={p: round(x % 30, 1) for p, x in lon.items()})
# Saturn, Jupiter and Rahu by sign, 2026 to 2031
def ingress(p, a, z):
    res = []; t = a; s0 = None
    while t < z:
        l = _planet_longitudes(swe.julday(t.year, t.month, t.day, 6.5), swe.SIDM_LAHIRI, False)[p][0]; s = int(l // 30)
        if s != s0: res.append([s, t.date().isoformat()]); s0 = s
        t += timedelta(days=1)
    return res
sky = {p: ingress(p, datetime(2026, 1, 1), datetime(2031, 12, 31)) for p in ("Saturn", "Jupiter", "Rahu")}
v = annual.varshaphal(bd(people["harish"]), 2026)
rb = v["_birth"]; year = {k: v[k] for k in ("age", "return_moment_local", "varsha_lagna", "muntha_sign", "muntha_house", "year_lord", "year_lord_candidates")}
charts["harishyear"] = kitcharts.build((rb.year, rb.month, rb.day, rb.hour, rb.minute, rb.lat, rb.lon, "Patna"))
charts["question"] = kitcharts.build((2026, 12, 21, 11, 10, 28.6139, 77.209, "Delhi"))
kp = kp_chart(bd(people["harish"]))
json.dump({k: charts[k] for k in CASES + ["harishyear", "question"]}, open(H + "/charts.json", "w"), indent=0)
json.dump({k: kitscore.chart(charts[k]) for k in CASES + ["harishyear", "question"]}, open(H + "/score.json", "w"))
json.dump(dict(cases=out, sky=sky, year=year, AV=AV), open(H + "/health.json", "w"), indent=0)
S = [s[:3] for s in SIGNS]
for n, o in out.items():
    print("\n==", n, S[o["L"]], o["deg"], "third", o["third"], "SAV", o["sav"], sum(o["sav"]), "gulika h", o["gulika"][1])
    print("Sat bav", o["bav"]["Saturn"], "Moon bav", o["bav"]["Moon"], "| D30 L", S[o["d30"]["L"]], {p[:2]: x[1] for p, x in o["d30"]["p"].items()})
    print("shad", {p[:2]: x for p, x in o["shad"].items()}, "| ages", {p[:2]: a for p, a in o["ages"].items()}); print("ads", [(a[:2], b[:2], x) for a, b, x, _ in o["ads"]][:9])
print(sky, year); q = charts["question"]; print(q["lagna"], [(p["name"][:2], p["house"], p["sign"][:3], p["deg"], p["retrograde"]) for p in q["planets"]])
print([(p["name"][:2], p["house"], p["sign"][:3]) for p in charts["harishyear"]["planets"]], charts["harishyear"]["lagna"])
print({k: (type(x).__name__, str(x)[:400]) for k, x in kp.items()})
