"""Money rules the older layers do not read: the Jataka Tattva debt, gain and leak rules, the ashtakavarga money tests
(Prasna Marga 32, BPHS 72, Jataka Parijata 10), livelihood by navamsa lord (Brihat Jataka 10), money periods, and
granth days for clearing a debt and for storing wealth (Kalaprakasika 21, 32).

Each rule is split into the things it asks for, so a report can say which part is met and which is not. A rule counts only
when every part holds. Where a verse can be read in two ways, `reading` says which one is used. Nothing here is a
forecast: predictive accuracy is not established.
"""
from __future__ import annotations

import os
import sys
from datetime import datetime, timedelta

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "rules")]
import swisseph as swe  # noqa: E402

import classical_match as CM  # noqa: E402
from chart import BirthData, SIGNS, _planet_longitudes, vedic_chart, vimshottari  # noqa: E402
from daily import TARA_SCORE, _jd, _local, _sun_moon, limbs, panchang  # noqa: E402
from muhurta import RIKTA, _eclipse_dates, _lagna_segments, _sky  # noqa: E402

VERSION = "money_rules 1"
LORD = ["Mars", "Venus", "Mercury", "Moon", "Sun", "Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Saturn", "Jupiter"]
DEBIL = {"Sun": 6, "Moon": 7, "Mars": 3, "Mercury": 11, "Jupiter": 9, "Venus": 5, "Saturn": 0}
CRUEL60 = {1, 2, *range(8, 13), 15, 16, *range(30, 36), 39, 40, 42, 43, 44, 48, 51, 52, 59}      # Phaladeepika 3.5, odd signs; reversed in even signs
MIN_BINDUS = [25, 22, 29, 24, 25, 34, 19, 24, 29, 36, 54, 16]                                    # Prasna Marga 32.63, houses 1 to 12
QUARTER = ["East", "South", "West", "North"]                                                     # Aries triad, Taurus triad, Gemini triad, Cancer triad
WORK = {"Sun": "perfumes, gold, wool, medicines", "Moon": "farming, water products, cattle, support of women",
        "Mars": "metals, fire, weapons, daring work", "Mercury": "writing, accounts, poetry, crafts"}         # Brihat Jataka 10.2
SAVE_STARS = {"Mrigashira", "Ardra", "Pushya", "Uttara Phalguni", "Hasta", "Anuradha", "Uttara Ashadha", "Shravana", "Dhanishta",
              "Shatabhisha", "Uttara Bhadrapada"}                                                             # Kalaprakasika 21
FIXED_KARANA = {"Kimstughna", "Shakuni", "Chatushpada", "Naga"}
ORD = lambda n: {1: "1st", 2: "2nd", 3: "3rd"}.get(n, f"{n}th")


class _Facts:
    def __init__(self, b: BirthData):
        self.lon = {p: v[0] for p, v in _planet_longitudes(b.jd_ut(), swe.SIDM_LAHIRI, b.true_node).items()}
        c = vedic_chart(b)
        self.asc = SIGNS.index(c["lagna"]["sign"])
        self.combust = {p["name"] for p in c["planets"] if p.get("combust")}
        self.sign = {p: int(x // 30) for p, x in self.lon.items()}
        self.house = {p: (s - self.asc) % 12 + 1 for p, s in self.sign.items()}
        self.nav = {p: int(x * 9 // 30) % 12 for p, x in self.lon.items()}
        self.dre = {p: (int(x // 30) + 4 * int(x % 30 // 10)) % 12 for p, x in self.lon.items()}
        self.waning = (self.lon["Moon"] - self.lon["Sun"]) % 360 >= 180

    def lord(self, h):
        return LORD[(self.asc + h - 1) % 12]

    def cruel60(self, p):
        n = int(self.lon[p] % 30 * 2) + 1
        return (n if self.sign[p] % 2 == 0 else 61 - n) in CRUEL60

    def malefic(self, p):
        return p in ("Sun", "Mars", "Saturn", "Rahu", "Ketu") or (p == "Moon" and self.waning)

    def benefic(self, p):
        return p in ("Jupiter", "Venus") or (p == "Moon" and not self.waning) or (p == "Mercury" and not any(self.malefic(q) for q in self.withp(p)))

    def withp(self, p):
        return [q for q in self.sign if q != p and self.sign[q] == self.sign[p]]

    def aspects(self, p, s):                                    # full aspects only; none for the nodes
        if p in ("Rahu", "Ketu"):
            return False
        return (s - self.sign[p]) % 12 + 1 in {"Mars": (4, 7, 8), "Jupiter": (5, 7, 9), "Saturn": (3, 7, 10)}.get(p, (7,))

    def seen_by(self, s, kind):
        return [p for p in self.sign if self.aspects(p, s) and getattr(self, kind)(p)]

    def linked(self, a, b):                                     # joined, or in mutual aspect
        return a == b or self.sign[a] == self.sign[b] or (self.aspects(a, self.sign[b]) and self.aspects(b, self.sign[a]))

    def debil(self, p):
        return DEBIL.get(p) == self.sign[p]

    def dig(self, p):
        return "debilitated" if self.debil(p) else CM.dignity_of(p, self.sign[p]) if p not in ("Rahu", "Ketu") else "neutral"


def _weight():
    """the same arithmetic as granth_readings._row for a verse that names no planet: source 1, place 1, neutral fit 0.75, no second book"""
    return round(100 * 0.75 / 1.3)


def tests(f: _Facts) -> list:
    """every rule with its parts: [{id, ref, topic, tone, gives, parts: [(what, met)], met, weight, reading}]"""
    L = f.lord
    l1, l2, l5, l9, l10, l11, l12 = (L(h) for h in (1, 2, 5, 9, 10, 11, 12))
    nl = lambda p: LORD[f.nav[p]]
    H, dus, ken = f.house, (6, 8, 12), (1, 4, 7, 10)
    badjoin = lambda p: [q for q in f.withp(p) if f.malefic(q)]
    good_see = lambda p: f.seen_by(f.sign[p], "benefic") or [q for q in f.withp(p) if f.benefic(q)]
    in2 = [p for p in H if H[p] == 2]
    n1, n11, n12 = nl(l1), nl(l11), nl(l12)
    dl2, dl11 = LORD[f.dre[l2]], LORD[f.dre[l11]]
    beside = lambda k: [p for p in f.sign if (f.sign[p] - f.sign[l11]) % 12 == k]
    from_jup = lambda *k: [p for p in f.sign if p != "Jupiter" and (f.sign[p] - f.sign["Jupiter"]) % 12 + 1 in k and f.malefic(p)]
    R = []

    def add(i, ref, topic, tone, gives, planets, parts, reading=None):
        R.append({"id": i, "ref": ref, "topic": topic, "tone": tone, "gives": gives, "parts": [[w, bool(m)] for w, m in parts],
                  "met": all(m for _, m in parts), "planets": planets, "weight": _weight(), "reading": reading})
    # debt: Jataka Tattva Q.26-34, Jataka Parijata 11.64
    J = "Jataka Tattva "
    add("jataka_tattva_Q_26", J + "Q.26", "debt", "-", "troubled by debts", [l1], [
        ("a malefic in the 2nd house", any(f.malefic(p) for p in in2)), (f"the 1st lord ({l1}) in the 12th", H[l1] == 12),
        (f"the 10th lord ({l10}) linked with the 11th lord ({l11})", f.linked(l10, l11))])
    add("jataka_tattva_Q_27", J + "Q.27", "debt", "-", "deep in debt", [l2], [
        (f"the 2nd lord ({l2}) with a malefic", badjoin(l2)), ("combust", l2 in f.combust), ("in the 2nd or 8th house", H[l2] in (2, 8))])
    add("jataka_tattva_Q_28", J + "Q.28", "debt", "-", "troubled by debts", [l2, l11], [
        (f"the 2nd lord ({l2}) debilitated", f.debil(l2)), (f"the 11th lord ({l11}) debilitated", f.debil(l11)),
        ("both in a malefic sixtieth part", f.cruel60(l2) and f.cruel60(l11))])
    add("jataka_tattva_Q_29", J + "Q.29", "debt", "-", "troubled by debts", [l1], [
        (f"the 1st lord ({l1}) with a malefic", badjoin(l1)),
        ("that malefic linked to the lord of the 6th, 8th or 12th", any(f.linked(q, L(h)) for q in badjoin(l1) for h in dus if L(h) != l1))],
        "the 1st lord is not counted as its own dusthana lord")
    add("jataka_tattva_Q_30", J + "Q.30", "debt", "-", "deep in debt", [l5], [
        (f"the 5th lord ({l5}) in the 1st house", H[l5] == 1), ("without a benefic aspect", not good_see(l5))])
    add("jataka_tattva_Q_31", J + "Q.31", "debt", "-", "immersed in debt", [n11], [
        (f"the navamsa lord of the 11th lord ({n11}) in the 6th, 8th or 12th", H[n11] in dus), ("in a malefic sixtieth part", f.cruel60(n11))])
    add("jataka_tattva_Q_32", J + "Q.32", "debt", "-", "falls into debt", [l1], [
        (f"the 1st lord ({l1}) weak, or in the 6th, 8th or 12th", l1 in f.combust or f.debil(l1) or H[l1] in dus),
        ("there with the 2nd or 7th lord", any(q in f.withp(l1) for q in (l2, L(7)))),
        (f"the 9th lord ({l9}) without a benefic aspect", not f.seen_by(f.sign[l9], "benefic"))],
        "every part is asked for together; if weakness alone is enough, the second part drops out")
    add("jataka_parijata_d_11_64", "Jataka Parijata 11.64", "debt", "-", "plunged in debt", [l2], [
        (f"the 2nd lord ({l2}) combust", l2 in f.combust), ("debilitated", f.debil(l2)), ("in a malefic sixtieth part", f.cruel60(l2))])
    add("jataka_tattva_Q_34", J + "Q.34", "repay", "+", "repays debts", [n1], [
        (f"the navamsa lord of the 1st lord ({n1}) in a gentle sixtieth part", not f.cruel60(n1)), ("aspected by Jupiter", f.aspects("Jupiter", f.sign[n1]))])
    add("jataka_tattva_Q_33", J + "Q.33", "repay", "+", "can repay debts", [LORD[f.nav[dl2]], LORD[f.nav[dl11]]], [
        (f"the navamsa lord ({LORD[f.nav[d]]}) of the drekkana lord ({d}) of the {n} lord in a kendra or trine", H[LORD[f.nav[d]]] in (1, 4, 5, 7, 9, 10))
        for n, d in (("2nd", dl2), ("11th", dl11))], "the verse also asks for a Vaiseshika amsa, which is not checked")
    # gains
    add("jataka_tattva_D_63", J + "D.63", "gain", "+", "inflow of wealth", [l2, l11], [
        (f"the 2nd lord ({l2}) in a kendra", H[l2] in ken), (f"the 11th lord ({l11}) in a kendra", H[l11] in ken)])
    add("jataka_tattva_D_66", J + "D.66", "gain", "+", "inflow of wealth", [l11], [
        (f"a benefic in the sign before the 11th lord ({l11})", any(f.benefic(p) for p in beside(11))), ("a benefic in the sign after it", any(f.benefic(p) for p in beside(1)))])
    add("jataka_tattva_P_1", J + "P.1", "gain", "+", "gains by fair means", [p for p in H if H[p] == 11] or [l11], [
        ("a planet in the 11th house", any(H[p] == 11 for p in H)), ("benefics only", not any(f.malefic(p) for p in H if H[p] == 11))])
    add("jataka_tattva_P_3", J + "P.3", "gain", "+", "much gain", [l11], [(f"the 11th lord ({l11}) in a kendra or trine", H[l11] in (1, 4, 5, 7, 9, 10))])
    # leaks: the printed word is "penniless" or "poor"; the report reads it as money slipping away
    add("jataka_tattva_D_84", J + "D.84", "leak", "-", "money does not stay", [n12, l2], [
        (f"the navamsa lord of the 12th lord ({n12}) linked with the 2nd lord ({l2})", f.linked(n12, l2))])
    add("jataka_tattva_D_85", J + "D.85", "leak", "-", "money does not stay", ["Sun"], [
        ("the Sun debilitated", f.debil("Sun")), ("in a kendra", H["Sun"] in ken), ("with a malefic", badjoin("Sun"))])
    add("jataka_tattva_D_87", J + "D.87", "leak", "-", "money does not stay", [l11], [
        (f"the 11th house or its lord ({l11}) with malefics", badjoin(l11) or any(f.malefic(p) for p in H if H[p] == 11))])
    add("jataka_tattva_D_108", J + "D.108", "leak", "-", "money does not stay", from_jup(2, 4, 5) or ["Jupiter"], [
        ("a malefic in the 2nd, 4th or 5th from Jupiter", from_jup(2, 4, 5))])
    add("jataka_tattva_D_74", J + "D.74", "leak", "-", "losses through courts", [l1, l2], [
        (f"the 1st lord ({l1}) weak", f.debil(l1) or l1 in f.combust), (f"the 2nd lord ({l2}) debilitated or aspected by a malefic", f.debil(l2) or f.seen_by(f.sign[l2], "malefic"))])
    add("jataka_tattva_D_89", J + "D.89", "leak", "+", "money spent on good causes", [l12], [
        (f"the 12th house or its lord ({l12}) linked with a benefic", any(H[p] == 12 and f.benefic(p) for p in H) or any(f.linked(p, l12) for p in f.sign if p != l12 and f.benefic(p)))])
    add("jataka_tattva_D_88", J + "D.88", "leak", "-", "money wasted in bad ways", [l12], [
        (f"the 12th house or its lord ({l12}) linked with a malefic", any(H[p] == 12 and f.malefic(p) for p in H) or any(f.linked(p, l12) for p in f.sign if p != l12 and f.malefic(p)))])
    return R


def bindu_tests(f: _Facts, sav: list) -> dict:
    """sav: the twelve sarvashtakavarga totals, Aries first"""
    h = [sav[(f.asc + i) % 12] for i in range(12)]
    s = lambda *n: sum(h[i - 1] for i in n)
    vi, th = s(2, 4, 9, 10, 11), s(6, 8, 12)
    grp = {"kin (1, 5, 9)": s(1, 5, 9), "service (2, 6, 10)": s(2, 6, 10), "support (3, 7, 11)": s(3, 7, 11), "harm (4, 8, 12)": s(4, 8, 12)}
    q = [sum(sav[i] for i in range(k, 12, 4)) for k in range(4)]
    cmp_ = lambda a, b, hi, lo, eq: hi if a > b else lo if a < b else eq
    ref = "Prasna Marga 32."
    rows = [
        {"id": "prashna_marga_b_32_50", "ref": ref + "61", "what": "houses 2, 4, 9, 10 and 11 together", "value": vi, "line": 164, "says": cmp_(vi, 164, "prosperous", "high expenses", "balanced")},
        {"id": "prashna_marga_b_32_51", "ref": ref + "62", "what": "houses 6, 8 and 12 together", "value": th, "line": 76, "says": cmp_(th, 76, "expenses exceed income", "income exceeds expenses", "equal")},
        {"id": "prashna_marga_b_32_56", "ref": ref + "67", "what": "the 11th against the 12th", "value": h[10], "line": h[11], "says": cmp_(h[10], h[11], "wealthy", "poor", "even")},
        {"id": "prashna_marga_b_32_56", "ref": ref + "67", "what": "the 11th against the 10th", "value": h[10], "line": h[9], "says": cmp_(h[10], h[9], "gains match effort", "gains are less than the effort", "even")},
        {"id": "prashna_marga_b_32_58", "ref": ref + "69", "what": "the harm group (4, 8, 12) against the support group (3, 7, 11)", "value": s(4, 8, 12), "line": s(3, 7, 11), "says": "wealthy" if s(4, 8, 12) < s(3, 7, 11) else "the verse gives no wealth"},
        {"id": "prashna_marga_b_32_58", "ref": ref + "69", "what": "the largest group: " + max(grp, key=grp.get), "value": max(grp.values()), "line": sorted(grp.values())[-2],
         "says": "gains from service" if max(grp, key=grp.get).startswith("service") else "help from kin" if max(grp, key=grp.get).startswith("kin") else "no money line"}]
    return {"houses": h, "rows": rows, "groups": grp,
            "minimum": [{"house": i + 1, "has": h[i], "least": MIN_BINDUS[i], "over": h[i] >= MIN_BINDUS[i]} for i in range(12)], "minimum_ref": ref + "63",
            "quarters": dict(zip(QUARTER, q)), "quarter": QUARTER[q.index(max(q))], "quarter_ref": "Jataka Parijata 10.67"}


def money_months(sav: list, today: datetime, n=13, tz=5.5) -> list:
    """each solar month from today with the money line its sign's total has (BPHS 72.11-29). tone None: the verse for that total is not about money"""
    out, jd = [], swe.julday(today.year, today.month, today.day, 12 - tz)
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    sun = lambda j: int(swe.calc_ut(j, swe.SUN, swe.FLG_SIDEREAL)[0][0] // 30)
    s, start = sun(jd), jd
    while sun(start - 1) == s:
        start -= 1
    while len(out) < n:
        e = start + 27
        while sun(e) == s:
            e += 1 / 24
        v = sav[s]
        say = ("+", "wealth, property and good name grow", "BPHS 72.29") if v > 40 else ("+", "wealth and enjoyment grow", "BPHS 72.29") if v > 30 else \
            ("+", "gains of wealth and grain", "BPHS 72.11-28") if v == 30 else ("-", "loss of wealth", "BPHS 72.11-28") if v in (26, 27) else \
            ("-", "losses of several kinds", "BPHS 72.11-28") if v == 28 else (None, "", "BPHS 72.11-28")
        out.append({"sign": SIGNS[s], "points": v, "start": _local(start, tz).date().isoformat(), "end": _local(e, tz).date().isoformat(), "tone": say[0], "says": say[1], "ref": say[2]})
        s, start = sun(e), e
    return out


def livelihood(f: _Facts) -> list:
    """Brihat Jataka 10.1-3: the 10th from the lagna, the Moon and the Sun; the navamsa lord of its lord names the kind of work"""
    out = []
    for ref, s in (("lagna", f.asc), ("Moon", f.sign["Moon"]), ("Sun", f.sign["Sun"])):
        l = LORD[(s + 9) % 12]
        n = LORD[f.nav[l]]
        out.append({"from": ref, "sign": SIGNS[(s + 9) % 12], "lord": l, "navamsa": SIGNS[f.nav[l]], "planet": n, "work": WORK.get(n)})
    return out


def periods(b: BirthData, today: datetime, until: int, moon_lon: float) -> list:
    """each coming sub-period with the period verses that hold in this chart (granth_readings), heaviest first"""
    import granth_readings as G
    out, on = [], today.date().isoformat()
    for m in vimshottari(moon_lon, b.utc(), levels=3)["mahadashas"]:
        for a in m["sub"]:
            if a["end"] <= on or a["start"] >= f"{until}":
                continue
            rows = [r for r in G.read(b, md=m["lord"], ad=a["lord"])["period"] if "sub-period" in r["cause"]]
            out.append({"main": m["lord"], "sub": a["lord"], "start": a["start"], "end": a["end"], "rows": rows,
                        "inner": [{"lord": p["lord"], "start": p["start"], "end": p["end"]} for p in a["sub"]]})
    return out


def _hm(t):
    return f"{t:%-I:%M %p}"


def repay_days(today: datetime, place, days=720) -> list:
    """Kalaprakasika 32: a Saturday with pradosha (the 13th lunar day at sunset) and a movable sign rising. Pradosha is taken as sunset to
    2 h 24 min after it, the usual span. Eclipse days are left out."""
    lat, lon, tz = place
    d, out, ecl = datetime(today.year, today.month, today.day), [], _eclipse_dates(today, days, tz)
    for _ in range(days):
        d += timedelta(days=1)
        if d.weekday() != 5:
            continue
        p = panchang(d, lat, lon, tz)
        if limbs(p["_set_jd"])["tithi"] != "Trayodashi" or p["date"] in ecl:
            continue
        for a, e, s in _lagna_segments(p["_set_jd"], p["_set_jd"] + 0.1, lat, lon):
            if s % 3 == 0 and (e - a) * 1440 >= 15 and limbs(a)["tithi"] == limbs(e)["tithi"] == "Trayodashi":
                pos = {q: int(v // 30) for q, v in ((q, x[0]) for q, x in _planet_longitudes((a + e) / 2, swe.SIDM_LAHIRI, False).items())}
                out.append({"date": p["date"], "time": f"{_hm(_local(a, tz))} to {_hm(_local(e, tz))}", "lagna": SIGNS[s], "star": limbs((a + e) / 2)["nakshatra"],
                            "eighth": [q for q, v in pos.items() if (v - s) % 12 == 7 and q in ("Sun", "Mars", "Saturn", "Rahu", "Ketu")]})
    return out


def store_days(birth_star: int, birth_sign: int, today: datetime, place, days=400) -> list:
    """Kalaprakasika 21 (storing wealth): star, lunar day, karana, weekday and a fixed sign rising with the 8th empty. The tara and Moon-sign
    checks for the person, and leaving out Rahu kaal, are the engine's usual muhurta checks."""
    lat, lon, tz = place
    d, out, ecl = datetime(today.year, today.month, today.day), [], _eclipse_dates(today, days, tz)
    for _ in range(days):
        d += timedelta(days=1)
        if d.weekday() not in (0, 2, 3, 4):
            continue
        p = panchang(d, lat, lon, tz)
        if p["nakshatra"] not in SAVE_STARS or p["tithi"] in RIKTA | {"Purnima"} or p["yoga_bad"] or p["date"] in ecl:
            continue
        moon = _sun_moon(p["_rise_jd"])[1]
        if TARA_SCORE[(int(moon // (360 / 27)) - birth_star) % 9] <= 0 or (int(moon // 30) - birth_sign) % 12 + 1 in (4, 8, 12):
            continue
        for a, e, s in _lagna_segments(p["_rise_jd"] + 1 / 24, p["_set_jd"], lat, lon):
            rk = p["rahu_kaal"]
            parts = [(max(a, _jd(rk["end"].replace(tzinfo=None), tz)), e), (a, min(e, _jd(rk["start"].replace(tzinfo=None), tz)))]
            a, e = max(parts, key=lambda x: x[1] - x[0]) if _local(a, tz) < rk["end"] and _local(e, tz) > rk["start"] else (a, e)
            if s % 3 != 1 or (e - a) * 1440 < 30:
                continue
            x, y = limbs(a + 1e-4), limbs(e - 1e-4)
            if any(z["nakshatra"] not in SAVE_STARS or z["bhadra"] or z["karana"] in FIXED_KARANA or z["tithi"] in RIKTA | {"Purnima"} for z in (x, y)):
                continue
            pos = _sky((a + e) / 2, lat, lon)[1]
            if any((v - s) % 12 == 7 for v in pos.values()):
                continue
            out.append({"date": p["date"], "time": f"{_hm(_local(a, tz))} to {_hm(_local(e, tz))}", "lagna": SIGNS[s], "star": x["nakshatra"], "tithi": f"{x['paksha']} {x['tithi']}"})
            break
    return out


def build(b: BirthData, sav: list, today: datetime, until=2050) -> dict:
    f, place = _Facts(b), (b.lat, b.lon, b.tz_hours)
    moon = f.lon["Moon"]
    lo, hi = (_Facts(BirthData(*(lambda t: (t.year, t.month, t.day, t.hour, t.minute))(datetime(b.year, b.month, b.day, b.hour, b.minute) + timedelta(minutes=m)), b.tz_hours, b.lat, b.lon)) for m in (-5, 5))
    T = tests(f)
    for t, x, y in zip(T, tests(lo), tests(hi)):
        t["stable"] = t["met"] == x["met"] == y["met"]
    return {"version": VERSION, "tests": T, "bindus": bindu_tests(f, sav), "months": money_months(sav, today, tz=b.tz_hours), "livelihood": livelihood(f),
            "livelihood_stable": livelihood(f) == livelihood(lo) == livelihood(hi), "periods": periods(b, today, until, moon),
            "repay_days": repay_days(today, place), "store_days": store_days(int(moon // (360 / 27)), f.sign["Moon"], today, place)}
