"""
RULE SCREEN: test single classical timing rules against public data.

For each event and rule: is the rule ON in the event month (observed), versus
how often it is ON in that person's months within +-8 years (expected).
Summed over events: O vs E, ratio O/E, z-score. Done for the real chart and
for a random-birth-time twin, in two halves (A/B) of the people.
A rule is kept only if real beats random and O/E > 1 in both halves.
"""
from __future__ import annotations

import json, math, os, random, sys
from datetime import datetime
from functools import lru_cache
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "rules"))
import swisseph as swe
from chart import BirthData, vedic_chart, SIGN_LORD, _planet_longitudes
from analysis import aspects_of

SIGNS = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio",
         "Sagittarius", "Capricorn", "Aquarius", "Pisces"]
AREA_HOUSE = {"marriage": 7, "child_birth": 5, "job_start": 10, "promotion": 10, "degree": 4,
              "marriage_end": 7, "career_end": 10}
KARAKA = {"marriage": "Venus", "child_birth": "Jupiter", "job_start": "Saturn", "promotion": "Sun", "degree": "Mercury",
          "marriage_end": "Venus", "career_end": "Saturn"}


@lru_cache(maxsize=None)
def transit_signs(y, m):
    jd = swe.julday(y, m, 15, 12)
    T = _planet_longitudes(jd, swe.SIDM_LAHIRI, False)
    return {p: int(T[p][0] // 30) for p in ("Jupiter", "Saturn", "Rahu")}


class Chart:
    def __init__(self, b: BirthData):
        v = vedic_chart(b)
        self.asc = SIGNS.index(v["lagna"]["sign"])
        self.sign = {p["name"]: SIGNS.index(p["sign"]) for p in v["planets"]}
        self.moon = self.sign["Moon"]
        self.lon = {p["name"]: p["longitude"] for p in v["planets"]}
        self.asc_lon = v["lagna"]["longitude"]
        self.ads = [(ad["start"][:7], ad["end"][:7], md["lord"], ad["lord"])
                    for md in v["vimshottari"]["mahadashas"] for ad in md["sub"]]

    def lord(self, h):
        return SIGN_LORD[(self.asc + h - 1) % 12]

    def house_of(self, p):
        return (self.sign[p] - self.asc) % 12 + 1

    def dasha(self, ym):
        for s, e, md, ad in self.ads:
            if s <= ym < e:
                return md, ad
        return None, None

    def rules(self, area, y, m):
        """Return dict rule_name -> bool for this month."""
        h = AREA_HOUSE[area]
        hs = (self.asc + h - 1) % 12              # the area's sign (from lagna)
        hm = (self.moon + h - 1) % 12             # same house from Moon
        md, ad = self.dasha(f"{y:04d}-{m:02d}")
        if ad is None:
            return {}
        T = transit_signs(y, m)
        jup = {T["Jupiter"]} | aspects_of("Jupiter", T["Jupiter"])
        sat = {T["Saturn"]} | aspects_of("Saturn", T["Saturn"])
        L = self.lord(h)

        def touches(p):  # planet occupies or aspects the area sign natally
            return self.sign[p] == hs or hs in aspects_of(p, self.sign[p])
        r = {
            "AD lord = house lord": ad == L,
            "MD lord = house lord": md == L,
            "AD or MD lord = house lord": L in (md, ad),
            "AD lord = karaka": ad == KARAKA[area],
            "AD lord sits in house": self.house_of(ad) == h,
            "AD lord occupies/aspects house": touches(ad),
            "AD lord = lagna lord": ad == self.lord(1),
            "AD lord is Rahu/Ketu": ad in ("Rahu", "Ketu"),
            "Jupiter transit on house (lagna)": hs in jup,
            "Jupiter transit on house (Moon)": hm in jup,
            "Saturn transit on house (lagna)": hs in sat,
            "Double transit on house (lagna)": hs in jup and hs in sat,
            "Double transit on house (Moon)": hm in jup and hm in sat,
            "Jupiter transit over natal house lord": T["Jupiter"] == self.sign[L],
            "Rahu transit on house (lagna)": T["Rahu"] == hs,
        }
        return r


def months(y0, y1):
    for y in range(y0, y1 + 1):
        for m in range(1, 13):
            yield y, m


def score_person(args):
    b, events = args
    out = {}
    rnd = random.Random(f"{b.year}{b.month}{b.day}{b.lat}")
    fake = BirthData(b.year, b.month, b.day, rnd.randint(0, 23), rnd.randint(0, 59), b.tz_hours, b.lat, b.lon)
    for tag, bb in (("real", b), ("rand", fake)):
        c = Chart(bb)
        for ev in events:
            area = ev["type"]
            if area not in AREA_HOUSE:
                continue
            y, m = int(ev["date"][:4]), int(ev["date"][5:7])
            on = c.rules(area, y, m)
            if not on:
                continue
            cnt = {}; n = 0
            for yy, mm in months(y - 8, y + 8):
                rr = c.rules(area, yy, mm)
                if not rr:
                    continue
                n += 1
                for k, v in rr.items():
                    cnt[k] = cnt.get(k, 0) + v
            for k, v in on.items():
                key = (tag, area, k)
                o, e, var = out.get(key, (0, 0.0, 0.0))
                p = cnt[k] / n
                out[key] = (o + v, e + p, var + p * (1 - p))
    return out


def merge(results):
    tot = {}
    for r in results:
        for k, (o, e, v) in r.items():
            a = tot.get(k, (0, 0.0, 0.0))
            tot[k] = (a[0] + o, a[1] + e, a[2] + v)
    return tot


def table(tot):
    rows = []
    areas = sorted({k[1] for k in tot})
    for area in areas:
        for rule in sorted({k[2] for k in tot if k[1] == area}):
            o, e, v = tot.get(("real", area, rule), (0, 0, 0))
            o2, e2, v2 = tot.get(("rand", area, rule), (0, 0, 0))
            if e < 3:
                continue
            rows.append({"area": area, "rule": rule, "O": o, "E": round(e, 1),
                         "ratio": round(o / e, 3) if e else 0, "z": round((o - e) / math.sqrt(v), 2) if v else 0,
                         "rand_ratio": round(o2 / e2, 3) if e2 else 0, "rand_z": round((o2 - e2) / math.sqrt(v2), 2) if v2 else 0})
    return rows


def run_screen(people, workers=None):
    """people: list of (BirthData, events). Returns per-half tables + combined."""
    half = {"A": [], "B": []}
    for i, p in enumerate(people):
        half["A" if i % 2 == 0 else "B"].append(p)
    res = {}
    with Pool(workers or os.cpu_count()) as pool:
        for h, ps in half.items():
            res[h] = merge(pool.imap_unordered(score_person, ps, chunksize=4))
    allt = {}
    for h in res.values():
        for k, val in h.items():
            a = allt.get(k, (0, 0.0, 0.0)); allt[k] = (a[0] + val[0], a[1] + val[1], a[2] + val[2])
    return {"A": table(res["A"]), "B": table(res["B"]), "all": table(allt)}
