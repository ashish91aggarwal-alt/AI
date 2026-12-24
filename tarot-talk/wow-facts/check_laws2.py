"""Third dig (ideas 21 to 30): laws of the sky and of the system, each tested by computation.

Run: /tmp/venv/bin/python tarot-talk/wow-facts/check_laws2.py     (needs pyswisseph and numpy; about two minutes; writes laws2.json)
Signs are sidereal (Lahiri). The long scan covers 2990 BC to 2990 AD in the built-in Moshier ephemeris.
"""
import collections, json, math, os, random, sys
from multiprocessing import Pool

import numpy as np
import swisseph as swe

HERE = os.path.dirname(os.path.abspath(__file__))
FLAGS = swe.FLG_MOSEPH | swe.FLG_SIDEREAL | swe.FLG_SPEED
P = dict(Sun=0, Moon=1, Mercury=2, Venus=3, Mars=4, Jupiter=5, Saturn=6, Rahu=swe.MEAN_NODE)
LORDS = ["Mars", "Venus", "Mercury", "Moon", "Sun", "Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Saturn", "Jupiter"]
YEARS = dict(Ketu=7, Venus=20, Sun=6, Moon=10, Mars=7, Rahu=18, Jupiter=16, Saturn=19, Mercury=17)
START, END, STEP = swe.julday(-2990, 1, 1), swe.julday(2990, 1, 1), 5
swe.set_sid_mode(swe.SIDM_LAHIRI)


def pos(jd, p): return swe.calc_ut(jd, P[p], FLAGS)[0]
def sign(jd, p): return int(pos(jd, p)[0] // 30)
def gap(a, b): return abs((a - b + 180) % 360 - 180)


def births(n, seed):
    r = random.Random(seed)
    return [r.uniform(swe.julday(1940, 1, 1), swe.julday(2010, 1, 1)) for _ in range(n)]


def sun_house_clock(n=2000):
    """House of the Sun (whole sign) at sunrise, midday, sunset and midnight in four Indian cities."""
    out, cities = collections.defaultdict(collections.Counter), [(77.2, 28.6), (72.8, 19.0), (80.27, 13.08), (88.36, 22.57)]
    for i, jd in enumerate(births(n, 7)):
        lon, lat = cities[i % 4]
        day = math.floor(jd) + .5 - lon / 360
        rise, sett = (swe.rise_trans(day, 0, k | swe.BIT_HINDU_RISING, (lon, lat, 0), 0, 0, swe.FLG_MOSEPH)[1][0]
                      for k in (swe.CALC_RISE, swe.CALC_SET))
        for name, t in (("sunrise", rise), ("midday", (rise + sett) / 2), ("sunset", sett), ("midnight", (rise + sett) / 2 + .5)):
            asc = swe.houses_ex(t, lat, lon, b"W", swe.FLG_SIDEREAL)[1][0]
            out[name][(sign(t, "Sun") - int(asc // 30)) % 12 + 1] += 1
    return {k: dict(v) for k, v in out.items()}


def both_home(n=1000, within=15):
    """Birthdays from 1 to 99 on which Jupiter and Saturn are both within 15 degrees of their birth places."""
    c = collections.Counter()
    for jd in births(n, 5):
        a = {p: pos(jd, p)[0] for p in ("Jupiter", "Saturn")}
        c.update(y for y in range(1, 100) if all(gap(pos(jd + y * 365.2564, p)[0], v) <= within for p, v in a.items()))
    return dict(c)


def retrograde_near(n=20000):
    out = {}
    for p in ("Mars", "Jupiter", "Saturn"):
        retro, direct, opposite, opposite_retro = [], [], 0, 0
        for jd in births(n, 11):
            q = pos(jd, p); e = (q[0] - pos(jd, "Sun")[0]) % 360
            (retro if q[3] < 0 else direct).append(q[2])
            if 178 < e < 182: opposite += 1; opposite_retro += q[3] < 0
        out[p] = {"mean distance retrograde (AU)": round(float(np.mean(retro)), 2), "mean distance direct (AU)": round(float(np.mean(direct)), 2),
                  "opposite the Sun": opposite, "of these retrograde": opposite_retro}
    return out


def lordship():
    out = {}
    for p in dict.fromkeys(LORDS):
        own = [s for s in range(12) if LORDS[s] == p]
        n = lambda houses: sum(any((s - asc) % 12 + 1 in houses for s in own) for asc in range(12))
        out[p] = {"lagnas where it rules 1, 5 or 9": n((1, 5, 9)), "lagnas where it rules 6, 8 or 12": n((6, 8, 12))}
    return out


def new_moon(jd):
    for _ in range(9): jd -= ((pos(jd, "Moon")[0] - pos(jd, "Sun")[0] + 180) % 360 - 180) / 12.19
    return jd


def diwali(first=1900, last=2100):
    """The new moon that opens the lunar month in which the Sun enters Vrischika (Diwali amavasya): signs of Sun and Moon."""
    c = collections.Counter()
    for y in range(first, last + 1):
        a = new_moon(swe.julday(y, 9, 20)); b = new_moon(a + 29.5)
        while not (sign(a, "Sun") != 7 and sign(b, "Sun") == 7): a, b = b, new_moon(b + 29.5)
        c["Sun in sign %d, Moon in sign %d (7 = Tula)" % (sign(a, "Sun") + 1, sign(a, "Moon") + 1)] += 1
    return dict(c)


def slow_signs(span):
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    return [(sign(j, "Jupiter"), sign(j, "Saturn"), sign(j, "Rahu")) for j in np.arange(*span, STEP)]


def repeats(args):
    """Years (other than the birth year) in which all seven planets and Rahu stand in the same signs as at birth."""
    jd, days = args
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    mine, found = {p: sign(jd, p) for p in P}, set()
    for d in days:
        for k in range(STEP):
            if all(sign(d + k, p) == mine[p] for p in ("Sun", "Mars", "Venus", "Mercury")) and any(sign(d + k + h, "Moon") == mine["Moon"] for h in (0, .5, 1)):
                found.add(round((d + k - jd) / 365.25))
    return sorted(y for y in found if y)


def long_scan(n=1000):
    edges = START + np.round(np.linspace(0, END - START, 49) / STEP) * STEP
    with Pool(4) as pool:
        S = np.array(sum(pool.map(slow_signs, list(zip(edges[:-1], edges[1:]))), []))
        T = START + STEP * np.arange(len(S))
        B = births(n, 3)
        slow = [T[(S == [sign(jd, p) for p in ("Jupiter", "Saturn", "Rahu")]).all(1)] for jd in B]
        rep = pool.map(repeats, list(zip(B, slow)))
    trio = [min(abs(d - jd) / 365.25 for d in days if abs(d - jd) > 3650) for jd, days in zip(B, slow) if (abs(days - jd) > 3650).any()]
    exalt = {"Sun": 0, "Mars": 9, "Venus": 11}; counts = collections.Counter()
    for d in T[(S[:, 0] == 3) & (S[:, 1] == 6)]:
        for k in range(STEP):
            hit = [p for p, s in exalt.items() if sign(d + k, p) == s]
            counts["days with Guru and Shani both exalted"] += 1
            counts["and %d of Sun, Mangal, Shukra exalted too" % len(hit)] += 1
    return {"births": n, "births whose sky never repeats in the scan": sum(not r for r in rep),
            "nearest repeats (years)": sorted(min(map(abs, r)) for r in rep if r),
            "soonest that Guru, Shani and Rahu alone repeat (years)": round(min(trio), 1), "five exalted": dict(counts)}


def main():
    speed = ["Saturn", "Jupiter", "Mars", "Sun", "Venus", "Mercury", "Moon"]
    out = {"sun_house_is_a_clock": sun_house_clock(), "guru_and_shani_both_home_on_birthday": both_home(),
           "retrograde_is_near": retrograde_near(), "lordship": lordship(), "diwali_1900_2100": diwali(),
           "weekdays_from_24_hours_of_7_planets": [speed[(3 + 24 * d) % 7] for d in range(7)],
           "breaths": {"arc minutes in the zodiac": 360 * 60, "breaths a day (6 x 60 x 60)": 6 * 60 * 60, "breaths a minute": 21600 / 1440},
           "dasha_years_a_in_b": {"Shani in Shukra": YEARS["Saturn"] * YEARS["Venus"] / 120, "Shukra in Shani": YEARS["Venus"] * YEARS["Saturn"] / 120},
           "same_sky_and_five_exalted": long_scan()}
    json.dump(out, open(os.path.join(HERE, "laws2.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
