"""Recounts every number used in the wow fact bank, with the astro engine and the real sky.

Run: python3 -m venv /tmp/venv && /tmp/venv/bin/pip install setuptools pyswisseph
     /tmp/venv/bin/python tarot-talk/wow-facts/check_facts.py          (about a minute, writes results.json)

Births are random moments from 1960 to 2010 at places across India (seed fixed, so results repeat).
These are shares of random births, not a survey of real people, and they say nothing about what happens to anyone.
"""
import json, os, random, sys
from collections import Counter
from datetime import datetime, timedelta
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "astro-engine", "engine"))
import swisseph as swe
from chart import (BirthData, DASHA_ORDER, DASHA_YEARS, FLAGS, SIGN_LORD, SIGNS, _planet_longitudes, navamsa_sign,
                   norm, vedic_chart)
from daily import GOCHARA_GOOD
from matching import ashtakoota, manglik
from strength import ashtakavarga

N = 20000
SEVEN = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
KENDRA = {1, 4, 7, 10}
YEAR = 365.2425


def random_birth(r):
    d = datetime(1960, 1, 1) + timedelta(minutes=r.randrange(int(51 * YEAR * 1440)))
    return BirthData(d.year, d.month, d.day, d.hour, d.minute, 5.5, r.uniform(8, 34), r.uniform(69, 95))


def tithi(jd):
    p = _planet_longitudes(jd, swe.SIDM_LAHIRI, False)
    return int(norm(p["Moon"][0] - p["Sun"][0]) // 12)


def lagna(jd, b):
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    return swe.houses_ex(jd, b.lat, b.lon, b"P", swe.FLG_SIDEREAL)[1][0]


def births(args):
    seed, n = args
    r, c, moons, sav = random.Random(seed), Counter(), [], set()
    for _ in range(n):
        b = random_birth(r)
        ch = vedic_chart(b)
        P = {p["name"]: p for p in ch["planets"]}
        S = {k: int(p["longitude"] // 30) for k, p in P.items()}
        asc = SIGNS.index(ch["lagna"]["sign"])
        moons.append(P["Moon"]["longitude"])
        sav.add(sum(ashtakavarga({**{k: S[k] for k in SEVEN}, "Lagna": asc})["sav"]))

        full = {p["house"] for p in P.values()}
        c["empty_total"] += 12 - len(full)
        c[f"empty_{12 - len(full)}"] += 1
        c["empty_7th"] += 7 not in full
        c["empty_10th"] += 10 not in full
        c["empty_5th"] += 5 not in full

        m = manglik(ch)
        c["manglik_lagna"] += m["from_lagna"]
        c["manglik_any"] += m["manglik"]
        c["manglik_uncancelled"] += m["manglik_status"] == "present"
        c["manglik_cancelled"] += m["manglik_status"] == "cancelled"

        neech = [k for k in SEVEN if P[k]["dignity"] == "debilitated"]
        c["neech"] += bool(neech)
        c["uchcha"] += any(P[k]["dignity"] == "exalted" for k in SEVEN)
        c["neech_bhanga"] += any(P[SIGN_LORD[S[k]]]["house"] in KENDRA or
                                 (SIGN_LORD[S[k]] != "Moon" and (S[SIGN_LORD[S[k]]] - S["Moon"]) % 12 in (0, 3, 6, 9))
                                 for k in neech)
        combust = any(P[k].get("combust") for k in SEVEN if k != "Moon")
        c["combust"] += combust
        c["retrograde"] += any(P[k]["retrograde"] for k in SEVEN)
        inside = sum((S[k] - S["Rahu"]) % 12 <= 6 for k in SEVEN)
        kaal = inside in (0, 7)
        c["kaal_sarp"] += kaal
        sade = (S["Saturn"] - S["Moon"]) % 12 in (11, 0, 1)
        c["born_in_sade_sati"] += sade
        c["no_fault"] += not (m["manglik"] or neech or combust or kaal or sade)
        c["no_fault_lagna_manglik"] += not (m["from_lagna"] or neech or combust or kaal or sade)
        c["gajakesari"] += (S["Jupiter"] - S["Moon"]) % 12 in (0, 3, 6, 9)
        c["budhaditya"] += S["Sun"] == S["Mercury"]

        jd = b.jd_ut()
        trop = int(swe.calc_ut(jd, swe.SUN, FLAGS)[0][0] // 30)
        c["western_sun_differs"] += trop != S["Sun"]
        t0 = tithi(jd)
        for y in (18, 19, 20, 38, 57, 76):
            c[f"tithi_same_{y}"] += min((tithi(jd + y * YEAR) - t0) % 30, (t0 - tithi(jd + y * YEAR)) % 30) <= 1
        a0 = lagna(jd, b)
        for mins in (2, 5, 10):
            a1 = lagna(jd + mins / 1440, b)
            c[f"twin_{mins}_lagna"] += int(a0 // 30) != int(a1 // 30)
            c[f"twin_{mins}_navamsa"] += navamsa_sign(a0) != navamsa_sign(a1)
    return c, moons, sav


def sky():
    """Day by day for 1950 to 2069: Saturn, Jupiter and Moon counted from each of the 12 Moon signs."""
    start = swe.julday(1950, 1, 1, 0)
    days = int(120 * YEAR)
    sat, jup, moon = [], [], []
    for i in range(days):
        p = _planet_longitudes(start + i, swe.SIDM_LAHIRI, False)
        sat.append(int(p["Saturn"][0] // 30)); jup.append(int(p["Jupiter"][0] // 30)); moon.append(int(p["Moon"][0] // 30))

    def longest_gap(track, good):
        worst = 0
        for s in range(12):
            run = 0
            for x in track:
                run = 0 if (x - s) % 12 + 1 in good else run + 1
                worst = max(worst, run)
        return round(worst / YEAR, 2)

    share = lambda track, good: round(100 * sum((x - s) % 12 + 1 in good for x in track for s in range(12)) / (12 * days), 1)
    starts = sum(moon[i] == 7 and moon[i - 1] != 7 for i in range(1, days))
    return {"saturn_sade_sati_pct": share(sat, {12, 1, 2}), "saturn_good_pct": share(sat, GOCHARA_GOOD["Saturn"]),
            "jupiter_good_pct": share(jup, GOCHARA_GOOD["Jupiter"]),
            "jupiter_longest_wait_years": longest_gap(jup, GOCHARA_GOOD["Jupiter"]),
            "saturn_longest_wait_years": longest_gap(sat, GOCHARA_GOOD["Saturn"]),
            "chandrashtama_per_year": round(starts / 120, 1),
            "chandrashtama_days_each": round(sum(x == 7 for x in moon) / starts, 2)}


def main():
    procs = min(4, os.cpu_count() or 1)
    chunks = [(100 + i, N // 20) for i in range(20)]
    with Pool(procs) as pool:
        s = pool.apply_async(sky)
        parts = pool.map(births, chunks, chunksize=1)
        s = s.get()
    c, moons, sav = Counter(), [], set()
    for a, m, v in parts:
        c.update(a); moons += m; sav |= v
    total = sum(n for _, n in chunks)
    pct = {k: round(100 * v / total, 1) for k, v in sorted(c.items()) if k != "empty_total"}

    r = random.Random(7); r.shuffle(moons)
    g = [ashtakoota(moons[i], moons[i + 1]) for i in range(0, total, 2)]
    guna = {"pairs": len(g), "pass_18_pct": round(100 * sum(x["total_of_36"] >= 18 for x in g) / len(g), 1),
            "above_30_pct": round(100 * sum(x["total_of_36"] >= 30 for x in g) / len(g), 1),
            "nadi_dosha_pct": round(100 * sum(x["kootas"]["nadi"] == 0 for x in g) / len(g), 1),
            "highest": max(x["total_of_36"] for x in g)}
    subs = {l: round(19 * DASHA_YEARS[l] / 120, 2) for l in DASHA_ORDER}
    out = {"births": total, "ashtakavarga_totals": sorted(sav), "share_pct": pct,
           "average_empty_houses": round(c["empty_total"] / total, 2), "guna_milan": guna, "sky_1950_2069": s,
           "dasha_total_years": sum(DASHA_YEARS.values()), "saturn_19_years_split": subs}
    json.dump(out, open(os.path.join(HERE, "results.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
