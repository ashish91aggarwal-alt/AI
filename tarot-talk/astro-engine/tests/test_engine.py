"""Verification tests for the calculation engine.

1. Planet longitudes vs an independent ephemeris (astropy built-in,
   ERFA/VSOP-based, fully separate code from Swiss Ephemeris).
2. Ascendant vs a hand-written spherical-astronomy formula.
3. KP sub-lord table boundaries vs the standard published KP table.
4. Nakshatra / pada / navamsa boundary rules.
5. Vimshottari dasha: totals, ordering, balance.
"""
import math
import random
import sys
from datetime import datetime, timedelta

sys.path.insert(0, "engine")
import swisseph as swe
from chart import (BirthData, vedic_chart, kp_lords, nakshatra_info,
                   navamsa_sign, vimshottari, DASHA_ORDER, current_dasha)

import warnings
warnings.filterwarnings("ignore")
from astropy.time import Time
from astropy.coordinates import (get_body, GeocentricTrueEcliptic,
                                 solar_system_ephemeris)
import astropy.units as u

fails = []


def check(name, ok, info=""):
    if not ok:
        fails.append(f"{name}: {info}")


def angdiff(a, b):
    return abs((a - b + 180) % 360 - 180)


# ---- 1. planets vs NASA JPL DE421 (independent ephemeris), apparent
# geocentric ecliptic longitude of date; astropy does light deflection,
# aberration, precession and nutation.
import de421, numpy as np
from jplephem.ephem import Ephemeris
from astropy.coordinates import SkyCoord, CartesianRepresentation, ICRS
eph = Ephemeris(de421)
EMRAT = 81.30056
C_KM_D = 299792.458 * 86400

def bary(name, jd_tdb):
    if name == "moon":
        em = eph.position("earthmoon", jd_tdb)
        mo = eph.position("moon", jd_tdb)
        return em + mo * EMRAT / (1 + EMRAT)
    return eph.position(name, jd_tdb)

def earth_bary(jd_tdb):
    return eph.position("earthmoon", jd_tdb) - eph.position("moon", jd_tdb) / (1 + EMRAT)

random.seed(7)
worst = {}
for _ in range(60):
    y = random.randint(1901, 2049)
    dt = datetime(y, random.randint(1, 12), random.randint(1, 28),
                  random.randint(0, 23), random.randint(0, 59))
    jd = swe.julday(dt.year, dt.month, dt.day, dt.hour + dt.minute / 60)
    t = Time(dt, scale="utc")
    jt = t.tdb.jd
    E = earth_bary(jt)
    for name, pid in [("sun", swe.SUN), ("moon", swe.MOON),
                      ("mars", swe.MARS), ("mercury", swe.MERCURY),
                      ("jupiter", swe.JUPITER), ("venus", swe.VENUS),
                      ("saturn", swe.SATURN)]:
        # light-time iteration
        lt = 0.0
        for _ in range(3):
            P = bary(name, jt - lt)
            lt = np.linalg.norm(P - E) / C_KM_D
        P = bary(name, jt - lt)
        c = SkyCoord(CartesianRepresentation(P.flatten() * u.km), frame=ICRS())
        ref = c.transform_to(GeocentricTrueEcliptic(equinox=t, obstime=t)).lon.deg
        # same TT instant for both (removes Delta-T model differences)
        ours = swe.calc(t.tt.jd, pid, swe.FLG_MOSEPH)[0][0]
        d = angdiff(ours, ref) * 3600
        worst[name] = max(worst.get(name, 0), d)
for name, arcsec in worst.items():
    lim = 10 if name == "moon" else 2   # Moshier Moon spec ~ few arcsec
    check(f"planet {name}", arcsec < lim, f"{arcsec:.1f} arcsec")
print("max diff vs NASA JPL DE421 (arcsec):",
      {k: round(float(v), 2) for k, v in worst.items()})


# ---- 2. ascendant vs formula
def asc_formula(jd, lat, lon):
    T = (jd - 2451545.0) / 36525
    gmst = (280.46061837 + 360.98564736629 * (jd - 2451545)
            + 0.000387933 * T * T) % 360
    eps_mean = 23.439291 - 0.0130042 * T
    # nutation from swiss (both small terms; use swe for eps true & dpsi)
    nut = swe.calc_ut(jd, swe.ECL_NUT)[0]
    eps, dpsi = nut[0], nut[2]
    last = math.radians((gmst + dpsi * math.cos(math.radians(eps)) + lon) % 360)
    e = math.radians(eps)
    phi = math.radians(lat)
    asc = math.degrees(math.atan2(math.cos(last),
                       -(math.sin(last) * math.cos(e)
                         + math.tan(phi) * math.sin(e))))
    return asc % 360

worst_asc = 0
for _ in range(200):
    jd = 2415020 + random.random() * 50000
    lat = random.uniform(-55, 60)
    lon = random.uniform(-180, 180)
    ours = swe.houses_ex(jd, lat, lon, b"P")[1][0]
    worst_asc = max(worst_asc, angdiff(ours, asc_formula(jd, lat, lon)) * 3600)
check("ascendant", worst_asc < 5, f"{worst_asc:.2f} arcsec")
print("max ascendant diff vs formula (arcsec):", round(worst_asc, 2))

# ---- 3. KP sub-lord table (standard KP 249-sub table, Aries rows)
def deg(d, m, s=0): return d + m / 60 + s / 3600
kp_rows = [  # (start, end, star, sub)
    (deg(0, 0), deg(0, 46, 40), "Ketu", "Ketu"),
    (deg(0, 46, 40), deg(3, 0), "Ketu", "Venus"),
    (deg(3, 0), deg(3, 40), "Ketu", "Sun"),
    (deg(3, 40), deg(4, 46, 40), "Ketu", "Moon"),
    (deg(4, 46, 40), deg(5, 33, 20), "Ketu", "Mars"),
    (deg(5, 33, 20), deg(7, 33, 20), "Ketu", "Rahu"),
    (deg(7, 33, 20), deg(9, 20), "Ketu", "Jupiter"),
    (deg(9, 20), deg(11, 26, 40), "Ketu", "Saturn"),
    (deg(11, 26, 40), deg(13, 20), "Ketu", "Mercury"),
    (deg(13, 20), deg(15, 33, 20), "Venus", "Venus"),
]
for a, z, star, sub in kp_rows:
    mid = (a + z) / 2
    r = kp_lords(mid)
    check(f"KP {a:.4f}", r["star_lord"] == star and r["sub_lord"] == sub, r)
# count subs around the zodiac: 9 per nakshatra = 243 (+6 sign splits = 249)
subs = set()
step = 1 / 3600
x = 0.0
prev = None
changes = 0
while x < 360:
    k = (kp_lords(x)["sub_lord"], int(x // 30), int(x // (360 / 27)))
    if k != prev:
        changes += 1
        prev = k
    x += step * 10
check("KP 249 subs", changes == 249, changes)
print("KP sub divisions found:", changes)

# ---- 4. nakshatra / pada / navamsa
check("Ashwini 1", nakshatra_info(0.1)["nakshatra"] == "Ashwini")
check("Revati 4", nakshatra_info(359.9) == {**nakshatra_info(359.9),
      "nakshatra": "Revati", "pada": 4})
check("Rohini pada 4", nakshatra_info(deg(50, 30))["pada"] == 4)
check("Rohini pada 3", nakshatra_info(deg(49, 59))["pada"] == 3)
check("navamsa Aries0", navamsa_sign(0.5) == 0)
check("navamsa Taurus0 -> Capricorn", navamsa_sign(30.5) == 9)
check("navamsa Gemini0 -> Libra", navamsa_sign(60.5) == 6)
check("navamsa Cancer0 -> Cancer", navamsa_sign(90.5) == 3)
check("navamsa Pisces end -> Pisces", navamsa_sign(359.9) == 11)

# ---- 5. dasha
birth = datetime(2000, 1, 1, 6, 30)
d = vimshottari(deg(13, 20) + 0.0001, birth)       # start of Bharani -> Venus
check("dasha lord", d["birth_dasha_lord"] == "Venus")
check("dasha full balance", abs(d["balance_years"] - 20) < 0.01)
d = vimshottari(deg(6, 40), birth)                  # middle of Ashwini
check("dasha half Ketu", abs(d["balance_years"] - 3.5) < 1e-6)
md = d["mahadashas"]
check("dasha order", [x["lord"] for x in md] == DASHA_ORDER)
span = (datetime.fromisoformat(md[-1]["end"])
        - datetime.fromisoformat(md[0]["start"])).days / 365.25
check("dasha 120y", abs(span - 120) < 0.01, span)
for m in md:
    check("antar starts at MD", m["sub"][0]["start"] == m["start"])
    check("antar ends at MD", m["sub"][-1]["end"] == m["end"])
    check("antar first lord", m["sub"][0]["lord"] == m["lord"])
check("current dasha", len(current_dasha(d, "2010-06-01")) == 2)

print()
print("FAILURES:" if fails else "ALL CHECKS PASSED")
for f in fails:
    print(" -", f)
sys.exit(1 if fails else 0)
