"""
Life timeline: for each life area, how strongly it is switched on (activation)
and in which direction (good/hard) for every antardasha + pratyantar from
birth onwards. Also the fast per-date scorer used by validation.

activation(date) = dasha part (MD/AD/PD lords' relevance to the area)
                 + transit part (Jupiter+Saturn double transit, slow planets on the area)
direction(date)  = same, weighted by each lord's net effect E (sign = good/hard)
"""
from __future__ import annotations

import os
import sys
from datetime import datetime, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "rules"))
sys.path.insert(0, os.path.dirname(__file__))

import swisseph as swe
from analysis import analyse, aspects_of
from chart import BirthData, SIGNS, _planet_longitudes
from daily import dasha_at
from solver import relevance
from problems import PROBLEMS
import weights as W

AREAS = ["marriage_delay", "career_job", "business_loss", "money_debt", "health", "children",
         "property_home", "foreign_travel", "education", "legal_dispute", "mental_peace"]
AREA_NAME = {"marriage_delay": "marriage/partnership", "career_job": "career/job",
             "business_loss": "business", "money_debt": "money/debt", "health": "health",
             "children": "children", "property_home": "property/home", "foreign_travel": "foreign",
             "education": "education", "legal_dispute": "disputes/court", "mental_peace": "mind/peace"}


class Person:
    """Static chart facts computed once; per-date scoring is cheap."""

    def __init__(self, b: BirthData, on: str | None = None):
        self.b = b
        self.r = analyse(b, on or datetime.now().date().isoformat())
        ch = self.r["chart"]
        self.P = self.r["planets"]
        self.asc = SIGNS.index(ch["lagna"]["sign"])
        self.moon_sign = int(next(p for p in ch["planets"] if p["name"] == "Moon")["longitude"] // 30)
        self.moon_lon = next(p for p in ch["planets"] if p["name"] == "Moon")["longitude"]
        self.sign_of = {p["name"]: int(p["longitude"] // 30) for p in ch["planets"]}
        self.rel = {a: {p: relevance(p, self.P, self.sign_of, self.asc, PROBLEMS[a])[0] for p in self.P}
                    for a in PROBLEMS}

    def score(self, area: str, when: datetime, w=None) -> tuple[float, float]:
        w = w or W.VALIDATE
        chain = dasha_at(self.moon_lon, self.b.utc(), when, 3)
        rel = self.rel[area]
        act = sum(lw * rel[c["lord"]] for lw, c in zip(w["levels"], chain))
        dirn = sum(lw * rel[c["lord"]] * self.P[c["lord"]]["E"] for lw, c in zip(w["levels"], chain))
        # transits
        u = when
        jd = swe.julday(u.year, u.month, u.day, 12)
        T = _planet_longitudes(jd, swe.SIDM_LAHIRI, False)
        prim = set(PROBLEMS[area]["primary"])
        houses_j = {(s - self.asc) % 12 + 1 for s in {int(T["Jupiter"][0] // 30)} | aspects_of("Jupiter", int(T["Jupiter"][0] // 30))}
        houses_s = {(s - self.asc) % 12 + 1 for s in {int(T["Saturn"][0] // 30)} | aspects_of("Saturn", int(T["Saturn"][0] // 30))}
        dt = 1.0 if prim & houses_j & houses_s else 0.0
        slow = 0.0
        for g, sgn in (("Jupiter", 1), ("Saturn", -1), ("Rahu", -1)):
            s = int(T[g][0] // 30)
            for base in (self.asc, self.moon_sign):
                if (s - base) % 12 + 1 in prim:
                    slow += 0.5
                    dirn += 0.1 * sgn
        activation = w["dasha"] * act + w["double_transit"] * dt + w["slow_transit"] * slow
        return activation, dirn


def timeline(b: BirthData, today: datetime, years_after=40) -> dict:
    per = Person(b, today.date().isoformat())
    v = per.r["chart"]
    out = {}
    for area in AREAS:
        rows = []
        for md in v["vimshottari"]["mahadashas"]:
            for ad in md["sub"]:
                s, e = ad["start"], ad["end"]
                if e < f"{b.year}" or s > f"{today.year + years_after}":
                    continue
                mid = datetime.fromisoformat(s) + (datetime.fromisoformat(e) - datetime.fromisoformat(s)) / 2
                act, dirn = per.score(area, mid)
                rows.append({"md": md["lord"], "ad": ad["lord"], "start": s, "end": e,
                             "activation": round(act, 3), "direction": round(dirn, 3)})
        if not rows:
            continue
        acts = sorted(r["activation"] for r in rows)
        hi = acts[int(0.75 * (len(acts) - 1))]
        for r in rows:
            r["switched_on"] = r["activation"] >= hi
            r["reading"] = ("strong good period" if r["switched_on"] and r["direction"] > 0.2 else
                            "strong hard period" if r["switched_on"] and r["direction"] < -0.2 else
                            "active, mixed" if r["switched_on"] else "quiet")
        now = today.date().isoformat()
        out[area] = {"name": AREA_NAME[area], "periods": rows,
                     "past": [r for r in rows if r["end"] < now and r["switched_on"]],
                     "now": [r for r in rows if r["start"] <= now < r["end"]],
                     "future": [r for r in rows if r["start"] >= now and r["switched_on"]][:4]}
    return out


def timeline_report(b: BirthData, today: datetime) -> str:
    t = timeline(b, today)
    L = [f"LIFE TIMELINE / जीवन समयरेखा (as on {today.date()})", ""]
    for area, d in t.items():
        L.append(f"{d['name'].upper()}")
        for r in d["past"][-4:]:
            L.append(f"  past   {r['start'][:7]} to {r['end'][:7]} {r['md']}-{r['ad']}: {r['reading']}")
        for r in d["now"]:
            L.append(f"  NOW    {r['start'][:7]} to {r['end'][:7]} {r['md']}-{r['ad']}: {r['reading']}")
        for r in d["future"]:
            L.append(f"  ahead  {r['start'][:7]} to {r['end'][:7]} {r['md']}-{r['ad']}: {r['reading']}")
        L.append("")
    return "\n".join(L)
