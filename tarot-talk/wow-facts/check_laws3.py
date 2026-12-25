"""Fourth dig (ideas 31 to 37): where the sky meets a human life and the old stories.

Run: /tmp/venv/bin/python tarot-talk/wow-facts/check_laws3.py     (needs pyswisseph and numpy; under a minute; writes laws3.json)
"""
import collections, json, os

import numpy as np
import swisseph as swe

from check_laws2 import FLAGS, HERE, YEARS, births, gap, new_moon, pos, sign

MATHURA, AYODHYA, UJJAIN = (77.67, 27.49, 0), (82.2, 26.8, 0), (75.77, 23.18, 0)
IST = 5.5 / 24


def tithi(jd): return ((pos(jd, "Moon")[0] - pos(jd, "Sun")[0]) % 360) / 12
def event(jd, body, kind, place): return swe.rise_trans(jd, body, kind, place, 0, 0, swe.FLG_MOSEPH)[1][0]
def midday(day, place): r = event(day, 0, swe.CALC_RISE, place); return (r + event(r, 0, swe.CALC_SET, place)) / 2


def month_new_moon(y, enters):
    """New moon that opens the amanta month in which the Sun enters sign `enters` (0 = Mesh)."""
    a = new_moon(swe.julday(y, 1, 1) + (enters * 30.44 + 60) - 20); b = new_moon(a + 29.5)
    while not (sign(a, "Sun") != enters and sign(b, "Sun") == enters): a, b = b, new_moon(b + 29.5)
    return a


def night_with(tithi_index, start, place):
    """Local midnight, counted from `start`, that falls inside the given tithi (0 to 29), or the nearest one."""
    best = None
    for n in range(32):
        m = midday(np.floor(start + n) + .5 - place[0] / 360, place) + .5
        d = abs((tithi(m) - tithi_index - .5 + 15) % 30 - 15)
        if best is None or d < best[0]: best = (d, m)
    return best[1]


def janmashtami(first=1900, last=2100):
    """Amanta Shravana (Sun enters Simha), dark 8th tithi at midnight at Mathura: minutes from midnight to moonrise, lagna, nakshatra."""
    diff, lagna, moon = [], collections.Counter(), collections.Counter()
    for y in range(first, last + 1):
        mid = night_with(22, month_new_moon(y, 4), MATHURA)
        diff.append((event(mid - .4, 1, swe.CALC_RISE | swe.BIT_DISC_CENTER, MATHURA) - mid) * 1440)
        lagna[int(swe.houses_ex(mid, MATHURA[1], MATHURA[0], b"W", swe.FLG_SIDEREAL)[1][0] // 30) + 1] += 1
        moon[sign(mid, "Moon") + 1] += 1
    return {"years": len(diff), "moonrise minus midnight, minutes (median, min, max)": [round(float(f(diff))) for f in (np.median, min, max)],
            "within 60 minutes": sum(abs(d) <= 60 for d in diff), "lagna at midnight (2 = Vrishabh)": dict(lagna), "Moon sign (2 = Vrishabh)": dict(moon)}


def ram_navami(first=1900, last=2100):
    c = collections.Counter()
    for y in range(first, last + 1):
        mid = night_with(8, month_new_moon(y, 0), AYODHYA) - .5
        asc = int(swe.houses_ex(mid, AYODHYA[1], AYODHYA[0], b"W", swe.FLG_SIDEREAL)[1][0] // 30)
        c["lagna %d, Moon in %d (4 = Kark)" % (asc + 1, sign(mid, "Moon") + 1)] += 1
    return dict(c)


def mahashivratri(first=1900, last=2100):
    """Amanta Magha (Sun enters Kumbh), dark 14th tithi at midnight: how much of the Moon is lit, then and at the next dawn."""
    lit, dawn = [], []
    for y in range(first, last + 1):
        mid = night_with(28, month_new_moon(y, 10), UJJAIN)
        lit.append(swe.pheno_ut(mid, 1, swe.FLG_MOSEPH)[1] * 100)
        dawn.append(swe.pheno_ut(event(mid, 0, swe.CALC_RISE, UJJAIN), 1, swe.FLG_MOSEPH)[1] * 100)
    return {"lit at midnight % (min, median, max)": [round(float(f(lit)), 1) for f in (min, np.median, max)], "lit at dawn % (median)": round(float(np.median(dawn)), 1)}


def venus_flower(n=1000):
    off, near = collections.defaultdict(list), collections.Counter()
    for jd in births(n, 21):
        a = pos(jd, "Venus")[0]
        for y in range(1, 73):
            g = gap(pos(jd + y * 365.2564, "Venus")[0], a)
            if y % 8 == 0: off[y].append(g)
            elif y < 8: near[y] += g <= 5
    tips, jd = [], swe.julday(2020, 1, 1)
    while len(tips) < 11:   # inferior conjunctions: Venus nearest to Earth, the inner tips of the flower
        d = [pos(jd + k, "Venus") for k in (0, 1)]
        e = [((pos(jd + k, "Venus")[0] - pos(jd + k, "Sun")[0] + 180) % 360 - 180) for k in (0, 1)]
        if e[0] > 0 >= e[1] and d[0][3] < 0: tips.append((round(jd), round(pos(jd, "Venus")[0]))); jd += 300
        jd += 1
    return {"distance from birth place on 8n-th birthdays (median, max degrees)": {y: [round(float(np.median(v)), 1), round(max(v), 1)] for y, v in off.items() if y in (8, 16, 24, 32, 40, 64)},
            "births with Venus within 5 degrees at 1 to 7": dict(near), "steps between tips (degrees)": [(b[1] - a[1]) % 360 for a, b in zip(tips, tips[1:])], "days between tips": [b[0] - a[0] for a, b in zip(tips, tips[1:])]}


def thousandth_moon_age(n=400):
    """Age in years at the 1,000th full moon after birth, each full moon found in the ephemeris."""
    month, ages = 29.530588861, []
    def full(jd):
        for _ in range(9): jd -= ((pos(jd, "Moon")[0] - pos(jd, "Sun")[0]) % 360 - 180) / 12.19
        return jd
    for jd in births(n, 31):
        first = full(jd + ((180 - (pos(jd, "Moon")[0] - pos(jd, "Sun")[0])) % 360) / 12.19)
        ages.append((full(first + 999 * month) - jd) / 365.2422)
    return [round(min(ages), 2), round(max(ages), 2)]


def main():
    order = ["Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury"]
    need = {f"{order[i - 1]} last, {order[i]} first": 120 - YEARS[order[i]] - YEARS[order[i - 1]] for i in range(9)}
    seen = lambda life, i: sum(1 for k in range(9) if sum(YEARS[order[(i + j) % 9]] for j in range(1, k)) < life) if life else 0
    sun, earth, moon, au, lunar = 1391400, 12742, 3474.8, 149597871, 384400
    ay = [swe.get_ayanamsa_ut(swe.julday(y, 1, 1)) for y in (1950, 2050)]
    out = {"thousand_full_moons": {"years for 1,000": round(1000 * 29.530589 / 365.2422, 2), "youngest and oldest age at the 1,000th": thousandth_moon_age(), "Vaikhanasa Smarta Sutra 3.21 (80 years 8 months)": {"solar months": 968, "extra months at 2 in 5 years": round((80 + 8 / 12) * 2 / 5, 1), "1,000 months in years by the 62-month, 5-year cycle": round(5000 / 62, 2)}, "a year": round(365.2422 / 29.530589, 2), "by age": {a: int(a * 365.2422 / 29.530589) for a in (18, 25, 30, 35, 40, 50, 60, 70)}},
           "janmashtami_mathura": janmashtami(), "ram_navami_noon_ayodhya": ram_navami(), "mahashivratri": mahashivratri(), "venus": venus_flower(),
           "one_hundred_and_eight": {"Suns between Earth and Sun": round(au / sun, 1), "range in a year": [round(au * k / sun, 1) for k in (.9833, 1.0167)], "Moons between Earth and Moon": round(lunar / moon, 1), "range": [round(k / moon, 1) for k in (363300, 405500)], "Earths across the Sun": round(sun / earth, 1)},
           "nine_dashas_need_years": {"shortest": min(need.values()), "all": need, "most dashas anyone can touch in 70 years": max(seen(70, i) for i in range(9))},
           "sky_shift": {"years for 1 degree": round(100 / (ay[1] - ay[0]), 1), "full circle": round(36000 / (ay[1] - ay[0]))},
           "moon_nights": {"days to come back to the same star": 27.32}}
    json.dump(out, open(os.path.join(HERE, "laws3.json"), "w"), indent=1)
    print(json.dumps(out))


if __name__ == "__main__":
    main()
