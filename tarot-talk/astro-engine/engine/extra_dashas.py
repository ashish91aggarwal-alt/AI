"""
EXTRA DASHAS (BPHS 46-50): conditional nakshatra dashas, Kalachakra and Narayana dasha.

Conventions (schools differ; these follow the widely used Jagannatha Hora / Sanjay Rath readings):
- Conditional dashas count nakshatras from a seed nakshatra; the first lord is (birth nak - seed) mod n,
  except Dwadashottari (counted backwards to Revati) and Shashtihayani (nakshatra groups of 3 and 4 with Abhijit).
- Kalachakra: savya/apasavya groups by nakshatra (pattern S1, S2, S1, A1, A2, A1 repeating); each pada has a
  9-sign sequence whose years add to the pada's paramayush (checked in code); the portion of the pada the Moon
  has crossed is the portion of that span already used. Apasavya sequences are the savya ones reversed.
- Narayana: from the stronger of lagna and 7th; zodiacal for odd signs, reverse for even; movable signs run in
  order, fixed signs every 6th, dual signs by kendras; years = signs counted to the lord minus 1 (own sign 12,
  exalted lord +1, debilitated lord -1).
All of these are shown only in the astrologer appendix: Vimshottari stays the main timing system.
"""
from __future__ import annotations

from datetime import datetime, timedelta

NAK_SPAN = 360 / 27
YEAR = 365.2425
SIGNS = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagittarius",
         "Capricorn", "Aquarius", "Pisces"]
SIGN_LORD = ["Mars", "Venus", "Mercury", "Moon", "Sun", "Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Saturn", "Jupiter"]

# name: (planet order with years, seed nakshatra index 0-26, direction)
CONDITIONAL = {
    "Shodashottari": ([("Sun", 11), ("Mars", 12), ("Jupiter", 13), ("Saturn", 14), ("Ketu", 15), ("Moon", 16), ("Mercury", 17), ("Venus", 18)], 7, 1),
    "Dwadashottari": ([("Sun", 7), ("Jupiter", 9), ("Ketu", 11), ("Mercury", 13), ("Rahu", 15), ("Mars", 17), ("Saturn", 19), ("Moon", 21)], 26, -1),
    "Panchottari": ([("Sun", 12), ("Mercury", 13), ("Saturn", 14), ("Mars", 15), ("Venus", 16), ("Moon", 17), ("Jupiter", 18)], 16, 1),
    "Shatabdika": ([("Sun", 5), ("Moon", 5), ("Venus", 10), ("Mercury", 10), ("Jupiter", 20), ("Mars", 20), ("Saturn", 30)], 26, 1),
    "Chaturashiti-sama": ([(p, 12) for p in ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]], 14, 1),
    "Dwisaptati-sama": ([(p, 9) for p in ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu"]], 18, 1),
    "Shattrimsha-sama": ([("Moon", 1), ("Sun", 2), ("Jupiter", 3), ("Mars", 4), ("Mercury", 5), ("Saturn", 6), ("Venus", 7), ("Rahu", 8)], 21, 1),
}
SHASHTI = [("Jupiter", 10), ("Sun", 10), ("Mars", 10), ("Moon", 6), ("Mercury", 6), ("Venus", 6), ("Saturn", 6), ("Rahu", 6)]
SHASHTI_GROUP = [3, 4, 3, 4, 3, 4, 3, 4]        # 28 nakshatras with Abhijit, from Ashwini


def _sign(lon):
    return int(lon // 30) % 12


def _hora_lord(lagna_lon):
    s, d = _sign(lagna_lon), lagna_lon % 30
    odd = s % 2 == 0
    return ("Sun" if d < 15 else "Moon") if odd else ("Moon" if d < 15 else "Sun")


def conditions(ctx: dict) -> dict:
    """ctx: lagna_lon, lons (planet longitudes), lord_house (planet -> house), day_birth, shukla."""
    L, lons, lh = ctx["lagna_lon"], ctx["lons"], ctx["lord_house"]
    asc = _sign(L)
    nav = int((L % 30) / (30 / 9))
    nav_sign = (asc + [0, 8, 4][asc % 3] + nav) % 12          # navamsa: movable from itself, fixed from 9th, dual from 5th
    d12 = (asc + int((L % 30) / 2.5)) % 12
    hl = _hora_lord(L)
    lord1, lord7, lord10 = SIGN_LORD[asc], SIGN_LORD[(asc + 6) % 12], SIGN_LORD[(asc + 9) % 12]
    return {
        "Shodashottari": (hl == "Sun" and ctx["shukla"]) or (hl == "Moon" and not ctx["shukla"]),
        "Dwadashottari": SIGN_LORD[nav_sign] == "Venus",
        "Panchottari": asc == 3 and d12 == 3,
        "Shatabdika": nav_sign == asc,
        "Chaturashiti-sama": lh.get(lord10) == 10,
        "Dwisaptati-sama": lh.get(lord1) == 7 or lh.get(lord7) == 1,
        "Shashtihayani": _sign(lons["Sun"]) == asc,
        "Shattrimsha-sama": (hl == "Sun" and ctx["day_birth"]) or (hl == "Moon" and not ctx["day_birth"]),
    }


def _run(order, first_i, frac_left, birth: datetime, on: datetime):
    """periods from birth: the first runs for frac_left of its years, then the order repeats."""
    out, t = [], birth
    i = first_i
    yrs = order[i][1] * frac_left
    while t.year < birth.year + 120:
        end = t + timedelta(days=yrs * YEAR)
        out.append({"lord": order[i][0], "start": t.date().isoformat(), "end": end.date().isoformat()})
        t, i = end, (i + 1) % len(order)
        yrs = order[i][1]
    now = next((p for p in out if p["start"] <= on.date().isoformat() < p["end"]), None)
    return out, now


def conditional_dasha(name: str, moon_lon: float, birth: datetime, on: datetime) -> dict:
    nak = int(moon_lon // NAK_SPAN)
    frac_done = (moon_lon % NAK_SPAN) / NAK_SPAN
    if name == "Shashtihayani":
        # 28-nakshatra count with Abhijit (between Uttarashadha and Shravana)
        n28 = nak if nak < 21 else nak + 1
        if nak == 20 and frac_done > 0.75:                   # last pada of Uttarashadha is Abhijit's start
            n28 = 21
        acc, gi = 0, 0
        for gi, g in enumerate(SHASHTI_GROUP):
            if n28 < acc + g:
                break
            acc += g
        pos = (n28 - acc + frac_done) / SHASHTI_GROUP[gi]
        periods, now = _run(SHASHTI, gi, 1 - pos, birth, on)
        return {"name": name, "periods": periods, "now": now}
    order, seed, direction = CONDITIONAL[name]
    k = ((nak - seed) * direction) % 27
    first = k % len(order)
    frac_left = 1 - frac_done if direction == 1 else frac_done
    periods, now = _run(order, first, frac_left, birth, on)
    return {"name": name, "periods": periods, "now": now}


# ---------------- Kalachakra
YRS = {"Aries": 7, "Taurus": 16, "Gemini": 9, "Cancer": 21, "Leo": 5, "Virgo": 9, "Libra": 16, "Scorpio": 7,
       "Sagittarius": 10, "Capricorn": 4, "Aquarius": 4, "Pisces": 10}
A = "Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius Capricorn Aquarius Pisces".split()
_ab = dict(zip("Ar Ta Ge Cn Le Vi Li Sc Sg Cp Aq Pi".split(), A))
_s = lambda t: [_ab[x] for x in t.split()]
SAVYA1 = [_s("Ar Ta Ge Cn Le Vi Li Sc Sg"), _s("Cp Aq Pi Sc Li Vi Cn Le Ge"), _s("Ta Ar Pi Aq Cp Sg Ar Ta Ge"), _s("Cn Le Vi Li Sc Sg Cp Aq Pi")]
SAVYA2 = [_s("Sc Li Vi Cn Le Ge Ta Ar Pi"), _s("Aq Cp Sg Ar Ta Ge Cn Le Vi"), _s("Li Sc Sg Cp Aq Pi Sc Li Vi"), _s("Cn Le Ge Ta Ar Pi Aq Cp Sg")]
APA1 = [list(reversed(SAVYA2[3 - i])) for i in range(4)]          # Rohini group
APA2 = [list(reversed(SAVYA1[3 - i])) for i in range(4)]          # Mrigashira group
GROUPS = [SAVYA1, SAVYA2, SAVYA1, APA1, APA2, APA1]                # repeats every 6 nakshatras
PARAMAYUS = {0: 100, 1: 85, 2: 83, 3: 86}
for _g in (SAVYA1, SAVYA2):
    for _i, _seq in enumerate(_g):
        assert sum(YRS[x] for x in _seq) == PARAMAYUS[_i], (_i, _seq)


def kalachakra(moon_lon: float, birth: datetime, on: datetime) -> dict:
    nak = int(moon_lon // NAK_SPAN)
    pada_span = NAK_SPAN / 4
    pada = int((moon_lon % NAK_SPAN) // pada_span)
    g = GROUPS[nak % 6]
    savya = g in (SAVYA1, SAVYA2)
    seq = g[pada]
    total = sum(YRS[x] for x in seq)
    used = ((moon_lon % NAK_SPAN) % pada_span) / pada_span * total
    out, t, acc, i, first = [], birth, 0.0, 0, True
    # skip what was used before birth
    while acc + YRS[seq[i]] <= used:
        acc += YRS[seq[i]]
        i += 1
    rem = YRS[seq[i]] - (used - acc)
    p_i, s_i = pada, i
    while t.year < birth.year + 110:
        yrs = rem if first else YRS[seq[s_i]]
        end = t + timedelta(days=yrs * YEAR)
        out.append({"sign": seq[s_i], "start": t.date().isoformat(), "end": end.date().isoformat()})
        t, first = end, False
        s_i += 1
        if s_i == 9:                                    # next pada's sequence (next nakshatra's group after pada 4)
            s_i, p_i = 0, p_i + 1
            if p_i == 4:
                p_i, nak = 0, nak + 1
                g = GROUPS[nak % 6]
            seq = g[p_i]
    now = next((p for p in out if p["start"] <= on.date().isoformat() < p["end"]), None)
    return {"savya": savya, "pada": pada + 1, "deha": seq[0], "paramayus": total, "periods": out, "now": now,
            "note": "gati jumps for sub-periods not applied"}


# ---------------- Narayana dasha (Jaimini, Sanjay Rath reading)
EXALT = {"Sun": 0, "Moon": 1, "Mars": 9, "Mercury": 5, "Jupiter": 3, "Venus": 11, "Saturn": 6, "Rahu": 1, "Ketu": 7}
CO_LORD = {7: "Ketu", 10: "Rahu"}


def _lord_of(s, sign_of):
    """the stronger of the two lords for Scorpio and Aquarius: the one with company, else the one in another sign."""
    a = SIGN_LORD[s]
    b = CO_LORD.get(s)
    if not b:
        return a
    ca = sum(1 for q, x in sign_of.items() if x == sign_of[a] and q != a)
    cb = sum(1 for q, x in sign_of.items() if x == sign_of[b] and q != b)
    if sign_of[a] == s and sign_of[b] != s:
        return b
    if sign_of[b] == s and sign_of[a] != s:
        return a
    return a if ca >= cb else b


def narayana(lagna_sign: int, sign_of: dict, birth: datetime, on: datetime) -> dict:
    count = lambda s: sum(1 for q, x in sign_of.items() if x == s and q not in ("Rahu", "Ketu"))
    s1, s7 = lagna_sign, (lagna_sign + 6) % 12
    start = s1 if (count(s1), -abs(s1 - 0)) >= (count(s7), -abs(s7 - 0)) else s7
    forward = start % 2 == 0                         # odd signs (Aries=0) run zodiacally
    if start % 3 == 0:                               # movable
        step = [k for k in range(12)]
    elif start % 3 == 1:                             # fixed: every 6th
        step = [(5 * k) % 12 for k in range(12)]
    else:                                            # dual: kendras first
        step = [0, 3, 6, 9, 1, 4, 7, 10, 2, 5, 8, 11]
    order = [(start + (k if forward else -k)) % 12 for k in step]

    def years(s):
        lord = _lord_of(s, sign_of)
        ls = sign_of[lord]
        n = ((ls - s) % 12 if s % 2 == 0 else (s - ls) % 12)
        y = 12 if n == 0 else n
        if EXALT.get(lord) == ls:
            y += 1
        elif (EXALT.get(lord, -99) + 6) % 12 == ls:
            y -= 1
        return max(1, y)
    out, t = [], birth
    for cyc in range(2):
        for s in order:
            y = years(s) if cyc == 0 else 12 - years(s)
            if y <= 0:
                continue
            end = t + timedelta(days=y * YEAR)
            out.append({"sign": SIGNS[s], "start": t.date().isoformat(), "end": end.date().isoformat()})
            t = end
    now = next((p for p in out if p["start"] <= on.date().isoformat() < p["end"]), None)
    return {"start": SIGNS[start], "periods": out, "now": now}
