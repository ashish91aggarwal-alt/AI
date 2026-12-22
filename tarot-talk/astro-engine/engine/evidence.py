"""Shared evidence helpers for the career and wealth readings (audit 2026-12-19).

Every reading is a list of evidence items. One item = one chart fact, read by one rule, counted once:
  id      unique key of the fact (a fact may appear in only one dimension; tests enforce this)
  dim     the question it answers (e.g. "retention")
  sign    +1 helps, -1 hurts (for "debt_creation" +1 means MORE tendency to create debt)
  weight  1 = minor rule, 2 = major rule (whole numbers only: no decimals the texts do not give)
  layer   classical      = a rule stated in a text we hold (ref is a corpus ref, checked by tests)
          classical-gen  = a general classical principle whose exact verse is not in our corpus yet
          interpretation = our reading of a classical significance for modern money or work
          practical      = a fact about the person's situation (intake), not the chart
          policy         = a house rule (e.g. no speculation advice); never presented as astrology
  ref     corpus reference string, or None
  fact    the underlying chart fact (e.g. "lord12@place"); one fact may be read in ONE dimension only (tests enforce)
  text    plain words

Ratings are bands, never decimals: Strong / Mixed / Weak (or High / Medium / Low for tendencies).
A rating that changes when the birth time moves by the check window is marked time-sensitive.
"""
from __future__ import annotations

import dataclasses
from datetime import timedelta

NAT_MALEFIC = {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}
KENDRA, KONA, DUSTHANA = {1, 4, 7, 10}, {1, 5, 9}, {6, 8, 12}
LAYERS = ("classical", "classical-gen", "interpretation", "practical", "policy")


def ev(id_, dim, sign, weight, layer, ref, text, **extra):
    assert sign in (-1, 0, 1) and weight in (1, 2) and layer in LAYERS, (id_, sign, weight, layer)
    return {"id": id_, "dim": dim, "sign": sign, "weight": weight, "layer": layer, "ref": ref, "text": text, **extra}


def net(items):
    return sum(i["sign"] * i["weight"] for i in items)


def band(items, hi="Strong", mid="Mixed", lo="Weak", cut=2):
    """Net of signed weights: >= cut -> hi, <= -cut -> lo, else mid. No item at all -> 'No indication'."""
    if not items:
        return "No indication"
    n = net(items)
    return hi if n >= cut else lo if n <= -cut else mid


def shift(b, minutes: int):
    """The same birth moved by `minutes` (local clock), for the birth-time check."""
    from chart import BirthData
    t = b.utc() + timedelta(hours=b.tz_hours) + timedelta(minutes=minutes)
    return dataclasses.replace(b, year=t.year, month=t.month, day=t.day, hour=t.hour, minute=t.minute)


MAX_LAT = 66.0


def check_latitude(b):
    """Shadbala, KP and several engine modules use Placidus cusps, which do not exist beyond the polar circles.
    Say so plainly instead of crashing deep inside swisseph (review round 3)."""
    if abs(b.lat) > MAX_LAT:
        raise ValueError(f"birth latitude {b.lat} is beyond {MAX_LAT} degrees: Placidus-based parts of the engine "
                         "(Shadbala, KP) are undefined there, so this reading is not supported")


class ChartFacts:
    """Small, explicit lookups on one chart (D1, whole-sign, Lahiri) used by the evidence rules."""

    def __init__(self, b, on: str):
        check_latitude(b)
        from analysis import analyse, aspects_of
        from chart import SIGNS, SIGN_LORD
        self.r = r = analyse(b, on)
        self.v = r["chart"]
        self.SIGNS, self.SIGN_LORD = SIGNS, SIGN_LORD
        self.asc = SIGNS.index(self.v["lagna"]["sign"])
        self.P = {p["name"]: p for p in self.v["planets"]}
        self.A = r["planets"]
        self.sign = {n: SIGNS.index(p["sign"]) for n, p in self.P.items()}
        self.house = {n: p["house"] for n, p in self.P.items()}
        self.lon = {n: p["longitude"] for n, p in self.P.items()}
        self.sav = r["ashtakavarga"]["sav"]
        self._asp = aspects_of
        sun, moon = self.P["Sun"]["longitude"], self.P["Moon"]["longitude"]
        self._set_benefics((moon - sun) % 360)

    def _set_benefics(self, el):
        mates = {q for q in self.P if q != "Mercury" and self.sign[q] == self.sign["Mercury"]}
        # natural benefics (Phaladeepika 2 / BPHS 3 convention): Jupiter, Venus; Mercury unless joined by a malefic;
        # Moon when bright (from the 8th tithi of the bright half to the 8th of the dark half: 84-276 deg from the Sun)
        self.benefic = {"Jupiter", "Venus"} | ({"Mercury"} if not (mates & NAT_MALEFIC) else set()) | ({"Moon"} if 84 <= el <= 276 else set())
        self.malefic = set(self.P) - self.benefic

    @classmethod
    def synthetic(cls, asc: int, signs: dict, *, sav=None, shadbala=None, nb=None, combust=(), moon_elong=180.0,
                  navamsa=None, deg=None):
        """A hand-built chart for condition-level tests: asc and planet signs are sign indexes 0-11 (Aries = 0).
        Planets not given are parked in the sign of the 3rd house, where no tested rule looks unless the test says so.
        Dignity follows chart.dignity; Shadbala ratio defaults to 1.0; Ashtakavarga to 28 bindus in every sign."""
        from analysis import aspects_of
        from chart import SIGNS, SIGN_LORD, dignity
        self = cls.__new__(cls)
        self.SIGNS, self.SIGN_LORD, self._asp, self.asc = SIGNS, SIGN_LORD, aspects_of, asc
        names = ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu")
        park = (asc + 2) % 12
        self.sign = {n: signs.get(n, park) for n in names}
        if "Rahu" in signs and "Ketu" not in signs:
            self.sign["Ketu"] = (signs["Rahu"] + 6) % 12
        self.house = {n: (s - asc) % 12 + 1 for n, s in self.sign.items()}
        self.lon = {n: s * 30 + (deg or {}).get(n, 10.0) for n, s in self.sign.items()}
        self.sav = list(sav) if sav else [28] * 12
        self.P = {n: {"name": n, "combust": n in combust, "navamsa": (navamsa or {}).get(n)} for n in names}
        self.A = {n: {"dignity": dignity(n, self.sign[n]) if n not in ("Rahu", "Ketu") else "",
                      "neecha_bhanga": ["x"] * (nb or {}).get(n, 0), "shadbala_ratio": (shadbala or {}).get(n, 1.0)} for n in names}
        self._set_benefics(moon_elong)
        return self

    def lord(self, h):
        return self.SIGN_LORD[(self.asc + h - 1) % 12]

    def sign_of_house(self, h):
        return (self.asc + h - 1) % 12

    def occupants(self, h):
        return [p for p, hh in self.house.items() if hh == h]

    def with_(self, p):
        return [q for q in self.P if q != p and self.sign[q] == self.sign[p]]

    def aspects_sign(self, p, s):
        return s in self._asp(p, self.sign[p]) and self.sign[p] != s

    def aspected_by(self, h):
        s = self.sign_of_house(h)
        return [q for q in self.P if self.aspects_sign(q, s)]

    def linked(self, p, q):
        """Conjunction, sign exchange or mutual aspect (the three classical relations used for yogas)."""
        if p == q:
            return False
        sp, sq = self.sign[p], self.sign[q]
        if sp == sq:
            return True
        own = lambda x: [i for i in range(12) if self.SIGN_LORD[i] == x]
        if sp in own(q) and sq in own(p):
            return True
        return self.aspects_sign(p, sq) and self.aspects_sign(q, sp)

    def dignity(self, p):
        return self.A.get(p, {}).get("dignity") or self.P[p].get("dignity", "")

    def nb_count(self, p):
        return len(self.A.get(p, {}).get("neecha_bhanga") or [])

    def uncancelled_debility(self, p, nb_min=2):
        return self.dignity(p) == "debilitated" and self.nb_count(p) < nb_min

    def combust(self, p):
        return bool(self.P[p].get("combust"))

    def combust_eff(self, p):
        """Combust and actually weakened: Venus and Saturn keep strength when combust (Uttara Kalamrita 4.15)."""
        return self.combust(p) and p not in ("Venus", "Saturn")

    def dispositor(self, p):
        return self.SIGN_LORD[self.sign[p]]

    def hora(self, p):
        """Hora (D2) lord by Brihat Jataka 1.11: odd signs Sun then Moon, even signs Moon then Sun."""
        first = (self.lon[p] % 30) < 15
        odd = self.sign[p] % 2 == 0          # Aries (index 0) is the 1st, an odd sign
        return "Sun" if first == odd else "Moon"

    def alone(self, p):
        """No other planet in its sign (the viparita verse asks for lords 'free from other planets')."""
        return not self.with_(p)
