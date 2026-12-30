"""Tajika depth on top of engine/annual.py: month entry chart (masa pravesh), tri-pataki chakra, pancha-vargiya bala on
the year chart (and the year lord chosen by it, Samjna Tantra 1.63-64), and patyayini dasha with sub-periods.

All outputs are data plus neutral lines. Timing here is tentative (blind tests found no timing method that beat
chance) and no line speaks of health, marriage, children, family or mind.
Sources: Tajika Neelakanthi (rules/corpus/tajika_neelakanthi.json) 1.61-1.64 (year lord, pancha-vargiya),
3.64-3.68 (patyayini), 3.69-3.71 (month and day entry charts).

year_no: a number below 200 is the completed age (year = birth year + year_no); otherwise the calendar year of the
solar return, as in annual.varshaphal(b, year).
"""
from __future__ import annotations

from datetime import datetime, timedelta

import swisseph as swe

from chart import BirthData, SIGNS, SIGN_LORD, _planet_longitudes, vedic_chart
from annual import varshaphal, solar_return, tajika_yogas, _tajika_link, DEEPTAMSA, pick_year_lord
from points_more import patyayini as _patyayini_raw
from rare_more import tajika_balas as _tajika_balas
from strength import SEVEN

YEAR_DAYS = 365.2425
NAT_BEN = ("Jupiter", "Venus", "Mercury", "Moon")
NAT_MAL = ("Sun", "Mars", "Saturn", "Rahu", "Ketu")
TENTATIVE = "tentative, for preparation only"


def _year(b: BirthData, year_no: int) -> int:
    return b.year + year_no if year_no < 200 else year_no


def _local_from_jd(jd: float, tz: float) -> datetime:
    y, m, d, h = swe.revjul(jd + tz / 24)
    return datetime(y, m, d) + timedelta(hours=h)


# ------------------------------------------------ month entry (masa pravesh), Samjna Tantra 3.69-71
def _sun_at(target: float, jd: float) -> float:
    for _ in range(60):
        s = _planet_longitudes(jd, swe.SIDM_LAHIRI, False)["Sun"][0]
        d = (target - s + 180) % 360 - 180
        if abs(d) < 1e-6:
            break
        jd += d / 0.9856
    return jd


def masa_pravesh(b: BirthData, year_no: int, month_no: int) -> dict:
    """month_no 1..12: the moment the Sun reaches the natal Sun + (month_no - 1) signs inside the Tajika year;
    month 1 is the year entry itself. Chart cast for the birth place."""
    assert 1 <= month_no <= 12
    year = _year(b, year_no)
    natal_sun = _planet_longitudes(b.jd_ut(), swe.SIDM_LAHIRI, False)["Sun"][0]
    jd0 = solar_return(b, year)
    jd = _sun_at((natal_sun + 30 * (month_no - 1)) % 360, jd0 + 30.44 * (month_no - 1))
    local = _local_from_jd(jd, b.tz_hours)
    mb = BirthData(local.year, local.month, local.day, local.hour, local.minute, b.tz_hours, b.lat, b.lon, second=local.second)
    vc = vedic_chart(mb)
    yv = varshaphal(b, year)
    ml = SIGNS.index(vc["lagna"]["sign"])
    muntha = SIGNS.index(yv["muntha_sign"])
    mh = (muntha - ml) % 12 + 1
    yogas = [{k: v for k, v in y.items() if k in ("yoga", "between", "house_matter", "meaning")} for y in tajika_yogas(vc)]
    line = (f"Month {month_no} of the Tajika year {year} begins {local:%Y-%m-%d %H:%M}: month lagna {SIGNS[ml]} "
            f"(lord {SIGN_LORD[ml]}); the year's muntha falls in its house {mh}; {TENTATIVE}.")
    return {"year": year, "month_no": month_no, "entry_local": local.isoformat(timespec="minutes"),
            "month_lagna": SIGNS[ml], "month_lagna_lord": SIGN_LORD[ml], "year_lord": yv["year_lord"],
            "muntha_house_in_month_chart": mh,
            "planets": {p["name"]: {"sign": p["sign"], "house": p["house"]} for p in vc["planets"]},
            "tajika_yogas": yogas, "line": line, "tentative": True,
            "source": "Tajika Neelakanthi, Samjna Tantra 3.69-71", "status": "rule: Sun at natal degree + one sign a month"}


def masa_all(b: BirthData, year_no: int) -> list:
    return [masa_pravesh(b, year_no, m) for m in range(1, 13)]


# ------------------------------------------------ tri-pataki chakra
# One common reading (books differ; verify before relying on it): the year lagna heads the chakra; natal planets
# move on by the remainder of the completed years: Moon by (years mod 9) signs, the other planets by (years mod 4),
# Rahu and Ketu by (years mod 4) backwards. A sign is in vedha with the year lagna when it is the lagna or in a
# kendra from it (the lines of the three flags cross there).
TRIPATAKI_STEP = {"Moon": (9, 1), "Sun": (4, 1), "Mars": (4, 1), "Mercury": (4, 1), "Jupiter": (4, 1),
                  "Venus": (4, 1), "Saturn": (4, 1), "Rahu": (4, -1), "Ketu": (4, -1)}


def tripataki(b: BirthData, year_no: int) -> dict:
    year = _year(b, year_no)
    age = year - b.year
    natal = vedic_chart(b)
    yv = varshaphal(b, year)
    vl = SIGNS.index(yv["varsha_lagna"])
    pos = {}
    for p in natal["planets"]:
        n, d = TRIPATAKI_STEP[p["name"]]
        pos[p["name"]] = (SIGNS.index(p["sign"]) + d * (age % n)) % 12
    vedha_signs = {(vl + k) % 12 for k in (0, 3, 6, 9)}
    ben = [p for p, s in pos.items() if s in vedha_signs and p in NAT_BEN]
    mal = [p for p, s in pos.items() if s in vedha_signs and p in NAT_MAL]
    tone = "smoother" if len(ben) > len(mal) else "more effort" if len(mal) > len(ben) else "mixed"
    line = (f"Tri-pataki for the year {year}: {', '.join(ben) or 'no benefic'} and {', '.join(mal) or 'no malefic'} "
            f"in vedha with the year lagna {SIGNS[vl]}; tradition reads a {tone} year; {TENTATIVE}.")
    return {"year": year, "age": age, "year_lagna": SIGNS[vl], "positions": {p: SIGNS[s] for p, s in pos.items()},
            "vedha_signs": [SIGNS[s] for s in sorted(vedha_signs)], "benefic_vedha": ben, "malefic_vedha": mal,
            "tone": tone, "line": line, "tentative": True,
            "conf": "uncertain: progression steps and vedha lines as commonly taught; books differ",
            "source": "Tajika tradition (tri-pataki chakra)"}


# ------------------------------------------------ pancha-vargiya bala on the year chart
def year_lord_grade(points: float) -> str:
    """How much a year lord can deliver, by its pancha-vargiya points of 20 (Hayanaratna 2.5): up to 6 little,
    up to 12 middling, above 12 full (the author, for the ruler of the year); under 5 powerless (Hillaja)."""
    return "powerless" if points < 5 else "little" if points <= 6 else "middling" if points <= 12 else "full"


def link_points(P: dict, a: str, b: str) -> dict | None:
    """How strong a Tajika link is, of 20, by the swifter planet's own orb: an ithasala is fuller the closer it is, an
    ishrafa the farther it has gone; and Yadava's rule of 12 days for each degree still to go. None when there is no link
    (Hayanaratna 3.3-3.4: Balabhadra; Tajikayogasudhanidhi 6.35). Not tested as timing."""
    l = _tajika_link(P, a, b, "swifter")
    if not l:
        return None
    orb, gap = DEEPTAMSA[l["fast"]], l["gap"]
    return {"points": round(20 * ((orb - gap) if l["applying"] else gap) / orb, 2), "applying": l["applying"],
            "days": None if not l["applying"] else round(12 * l["to_go"]) if l["to_go"] > 0 else 0}


def moon_rule(vc: dict, tri_rashi_lord: str) -> tuple:
    """Who acts when the Moon is chosen year lord (Hayanaratna 5.9: Tajikamuktavali-tippani 4.6-8, Tejahsimha 14.3): the Moon
    itself if it is also the tri-rashi lord; else the planet in applying ithasala with the Moon (closest first, our tie-break); else the lord of the
    Moon's sign (the Moon itself in Cancer). -> (planet, why)"""
    if tri_rashi_lord == "Moon":
        return "Moon", "also the tri-rashi lord"
    P = {p["name"]: p for p in vc["planets"] if p["name"] in DEEPTAMSA}
    links = [(l["gap"], q) for q in P if q != "Moon" and (l := _tajika_link(P, "Moon", q)) and l["applying"]]
    if links:
        return min(links)[1], "the Moon's closest ithasala"
    return SIGN_LORD[int(P["Moon"]["longitude"] // 30)], "lord of the Moon's sign"


def year_balas(b: BirthData, year_no: int, way: str = "tajika") -> dict:
    """The year chart's strengths and the year lord by five-fold strength (Samjna Tantra 1.63-64; annual.pick_year_lord).
    way "tajika" (leads): the texts' own friendships, decanates and hadda table, as in annual.varshaphal; way "engine":
    natural friendships and Parashari decanates (fallback, rules/variants.py tajika_five_fold)."""
    year = _year(b, year_no)
    yv = varshaphal(b, year)
    tb = _tajika_balas(yv["_birth"], way)
    pv = tb["Pancha Vargeeya Bala"]["planets"]
    vl = SIGNS.index(yv["varsha_lagna"])
    P = {p["name"]: p for p in yv["_chart"]["planets"]}
    cands = yv["year_lord_candidates"]
    lord = pick_year_lord(yv["_birth"], cands, lambda p: (vl - int(P[p]["longitude"] // 30)) % 12 + 1 not in (2, 6, 8, 12), way)
    acting, why = moon_rule(yv["_chart"], cands["tri_rashi_pati"]) if lord == "Moon" else (lord, "")
    old = yv["year_lord_shadbala"]
    return {"year": year, "pancha_vargiya": pv, "harsha": tb["Harsha Bala"]["planets"],
            "dwadasha_vargiya": tb["Dwadasha Vargeeya Bala"]["planets"],
            "year_lord_by_pancha_vargiya": lord, "year_lord_shadbala": old, "same_lord": lord == old,
            "year_lord_grade": year_lord_grade(pv[lord]["vimshopaka_of_20"]),
            "acting_lord": acting, "acting_why": why,            # differs from the year lord only when the Moon is chosen
            "line": f"Year {year}: year lord by pancha-vargiya bala {lord} (fallback by shadbala: {old}).",
            "source": "Tajika Neelakanthi, Samjna Tantra 1.61-1.64; rare_more.tajika_balas; grade and Moon rule Hayanaratna 2.5, 5.9",
            "conf": tb["Pancha Vargeeya Bala"]["conf"]}


# ------------------------------------------------ patyayini dasha (Samjna Tantra 3.64-68)
def patyayini_dasha(b: BirthData, year_no: int) -> dict:
    """calls points_more.patyayini on the year chart, then scales the days so they share the whole year (3.64-66:
    each period = patyamsha x year / largest krishamsha; the raw function divides by 30) and adds sub-periods (3.68:
    same proportions, starting with the major period's own lord, same order)."""
    year = _year(b, year_no)
    yv = varshaphal(b, year)
    vc = yv["_chart"]
    start = datetime.fromisoformat(yv["return_moment_local"])
    lons = {p["name"]: p["longitude"] for p in vc["planets"] if p["name"] in SEVEN}
    raw = _patyayini_raw(lons, vc["lagna"]["longitude"], start)
    tot = sum(x["days"] for x in raw) or 1
    shares = [(x["lord"], x["days"] / tot) for x in raw]
    out, t = [], start
    for i, (lord, sh) in enumerate(shares):
        days = sh * YEAR_DAYS
        end = t + timedelta(days=days)
        subs, ts = [], t
        for k in range(len(shares)):
            sl, ssh = shares[(i + k) % len(shares)]
            se = ts + timedelta(days=days * ssh)
            if ssh > 0:
                subs.append({"lord": sl, "start": ts.date().isoformat(), "end": se.date().isoformat()})
            ts = se
        if days > 0:
            out.append({"lord": lord, "start": t.date().isoformat(), "end": end.date().isoformat(),
                        "days": round(days, 1), "sub": subs})
        t = end
    lines = [f"Patyayini period of {p['lord']}: {p['start']} to {p['end']}; {TENTATIVE}." for p in out]
    return {"year": year, "periods": out, "lines": lines, "raw_days_sum": round(tot, 1), "tentative": True,
            "source": "Tajika Neelakanthi, Samjna Tantra 3.64-3.68 (points_more.patyayini, rescaled)",
            "status": "rule; ties (3.67) not resolved by strength"}


def tajika_more(b: BirthData, year_no: int, way: str = "tajika") -> dict:
    return {"tripataki": tripataki(b, year_no), "balas": year_balas(b, year_no, way),
            "patyayini": patyayini_dasha(b, year_no), "months": masa_all(b, year_no)}
