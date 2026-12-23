"""Tests for vargas, classical extras, Jaimini, annual, transits, matching,
KP, muhurta and texts."""
import os, sys
from datetime import datetime, timedelta
ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "engine")); sys.path.insert(0, os.path.join(ROOT, "rules"))
import swisseph as swe
from chart import BirthData, vedic_chart, _planet_longitudes, SIGNS
from vargas import VARGA_FN, vimshopaka, d10, d16, d27, d60, d24, d4
from strength import SEVEN
import classical as C
from jaimini import jaimini, arudha, rashi_aspects
from annual import yogini_dasha, solar_return, year_view
from matching import ashtakoota, NADI, GANA, YONI
from kp import sub_table, horary
from muhurta import find_muhurta
from transits import vrat_days
from texts import PH8, client_text

fails = []
def check(n, ok, info=""):
    if not ok: fails.append(f"{n}: {info}")

# vargas
check("D10 Aries0 Aries", d10(1) == 0); check("D10 Taurus0 Capricorn", d10(31) == 9)
check("D16 Taurus0 Leo", d16(31) == 4); check("D16 Gemini0 Sag", d16(61) == 8)
check("D27 Cancer0 Capricorn", d27(91) == 9); check("D60 Aries 29.9 -> Pisces", d60(29.9) == 11)
check("D24 Aries0 Leo", d24(0.5) == 4); check("D24 Taurus0 Cancer", d24(30.5) == 3)
check("D4 Aries 8 -> Cancer", d4(8) == 3)
for v, f in VARGA_FN.items():
    for x in [0, 0.001, 15, 29.999, 123.4, 359.99]:
        check(f"{v} range", 0 <= f(x) < 12, (v, x))
import random
random.seed(2)
for _ in range(50):
    l = {p: random.uniform(0, 360) for p in SEVEN}
    for p, x in vimshopaka(l).items():
        check("vimshopaka 0..20", 0 <= x["score_of_20"] <= 20, x)

b = BirthData(2000, 1, 1, 12, 0, 5.5, 28.6139, 77.2090)
v = vedic_chart(b)
lons = {p["name"]: p["longitude"] for p in v["planets"]}
sign_of = {n: int(l // 30) for n, l in lons.items()}
# Jaimini
for s in range(12):
    a = arudha(s, sign_of, lons)
    check("arudha not in own or 7th", a not in (s, (s + 6) % 12), (s, a))
check("movable aspects 3 fixed", len(rashi_aspects(0)) == 3 and 1 not in rashi_aspects(0))
check("dual aspects 3 duals", rashi_aspects(2) == {5, 8, 11})
j = jaimini(v, b.utc(), "2026-12-02")
check("7 karakas", len({k["planet"] for k in j["chara_karakas"]}) == 7)
for p in j["chara_dasha"]:
    check("chara years 1..12", 1 <= p["years"] <= 12, p)
# Chara dasha order comes from the 9th sign (BPHS 46.167, K.N. Rao), years from the sign to its lord with no exaltation change
_SIGN = {"Sun": 0, "Moon": 1, "Mars": 3, "Mercury": 11, "Jupiter": 3, "Venus": 11, "Saturn": 6, "Rahu": 2, "Ketu": 8}
_DIR = {"Aries": 1, "Taurus": -1, "Gemini": -1, "Cancer": -1, "Leo": 1, "Virgo": 1, "Libra": 1, "Scorpio": -1,
        "Sagittarius": -1, "Capricorn": -1, "Aquarius": 1, "Pisces": 1}
_YEARS = {"Aries": 3, "Taurus": 10, "Gemini": 9, "Cancer": 2, "Leo": 4, "Virgo": 6, "Libra": 5, "Scorpio": 8,
          "Sagittarius": 7, "Capricorn": 3, "Aquarius": 8, "Pisces": 8}
for i, sg in enumerate(SIGNS):
    ch = {"lagna": {"sign": sg}, "planets": [{"name": n, "longitude": x * 30 + 5.0 + k, "navamsa": "Aries"}
                                             for k, (n, x) in enumerate(_SIGN.items())]}
    cd = jaimini(ch, datetime(2000, 1, 1), "2026-12-02")["chara_dasha"]
    check(f"chara order {sg}", [p["sign"] for p in cd] == [SIGNS[(i + _DIR[sg] * k) % 12] for k in range(12)], cd)
    check(f"chara years {sg}", {p["sign"]: p["years"] for p in cd} == _YEARS, cd)
# Yogini
yd = yogini_dasha(lons["Moon"], b.utc(), "2026-12-02")
yrs = [p["years"] for p in yd["periods"][:8]]
check("yogini 8 periods sum 36", sorted(yrs) == [1, 2, 3, 4, 5, 6, 7, 8], yrs)
# solar return accuracy
jd = solar_return(b, 2030)
s_ret = _planet_longitudes(jd, swe.SIDM_LAHIRI, False)["Sun"][0]
check("solar return within 1 arcsec", abs((s_ret - lons["Sun"] + 180) % 360 - 180) * 3600 < 1)
yv = year_view(b, 2030)
check("muntha moves 1 sign/year", yv["muntha_sign"] == SIGNS[(SIGNS.index(v["lagna"]["sign"]) + 30) % 12])
check("mudda 360 days", sum(m["days"] for m in yv["mudda_dasha"]) == 360)
# matching tables complete & sane
check("27 nadi/gana/yoni", len(NADI) == len(GANA) == len(YONI) == 27)
same = ashtakoota(lons["Moon"], lons["Moon"])
# Yoni: the five friendly pairs of the common table, both ways round
def yoni(a, b):
    star = lambda y: (next(n for n, x in YONI.items() if x == y) + 0.5) * 360 / 27
    return ashtakoota(star(a), star(b))["kootas"]["yoni"]
for a, c in (("Cow", "Buffalo"), ("Cow", "Deer"), ("Cat", "Deer"), ("Cat", "Monkey"), ("Monkey", "Mongoose")):
    check(f"yoni {a}-{c} = 3", yoni(a, c) == yoni(c, a) == 3, (yoni(a, c), yoni(c, a)))
check("yoni same/enemy/unfriendly", (yoni("Cow", "Cow"), yoni("Cow", "Tiger"), yoni("Cow", "Lion")) == (4, 0, 1))
check("same moon = 28 (nadi 0)", same["total_of_36"] == 28, same["kootas"])
for _ in range(200):
    a, c = random.uniform(0, 360), random.uniform(0, 360)
    t = ashtakoota(a, c)["total_of_36"]
    check("0..36", 0 <= t <= 36, t)
# KP
st = sub_table()
check("249 subs", len(st) == 249, len(st))
h = horary(1, datetime(2026, 12, 2, 12), 28.6139, 77.2090)
check("horary 1 lagna at Aries 0", h["kp"]["cusps"][0]["longitude"] < 0.1 or h["kp"]["cusps"][0]["longitude"] > 359.9, h["kp"]["cusps"][0])
h = horary(200, datetime(2026, 12, 2, 12), 28.6139, 77.2090)
check("horary 200 lagna matches", abs(h["kp"]["cusps"][0]["longitude"] - h["lagna_degree"]) < 0.05, (h["kp"]["cusps"][0]["longitude"], h["lagna_degree"]))
# inauspicious birth: born on Amavasya 2026-12-08 noon; on eclipse 2027-08-02
ab = BirthData(2026, 12, 8, 12, 0, 5.5, 28.6139, 77.2090)
check("amavasya birth found", any("Amavasya" in x["condition"] for x in C.inauspicious_birth(ab, vedic_chart(ab))))
eb = BirthData(2027, 8, 2, 16, 0, 5.5, 28.6139, 77.2090)
check("eclipse birth found", any("eclipse" in x["condition"] for x in C.inauspicious_birth(eb, vedic_chart(eb))))
# muhurta windows avoid rahu kaal
m = find_muhurta("travel", [b], datetime(2026, 12, 2), 30)
check("muhurta gives dates or second-best", len(m["dates"]) + len(m["second_best_dates"]) > 0, m["days_rejected_by_reason"])
# vrat: one Purnima and one Amavasya in Dec 2026
vd = vrat_days(2026, 12)
check("purnima present", sum(x["vrat"] == "Purnima" for x in vd) == 1, vd)
check("amavasya present", sum(x["vrat"] == "Amavasya" for x in vd) == 1, vd)
# texts: 9 planets x 12 houses minus Sun 1-6 = 102; soften removes harsh words
check("PH8 entries 102", len(PH8) == 102, len(PH8))
for k, (vs, g) in PH8.items():
    check("no lifespan words in client text", not any(w in client_text(g) for w in ["short life", "death", "die"]), (k, g))
from texts import PH18, PH20, conj_text
from annual import ashtottari
check("21 conjunction pairs", len(PH18) == 21, len(PH18))
check("12 house-lord dashas", len(PH20) == 12)
check("conj lookup symmetric", conj_text("Venus", "Jupiter") == conj_text("Jupiter", "Venus"))
at = ashtottari(v, b.utc(), "2026-12-02")
check("ashtottari 108 years per cycle", sum(p["years"] for p in at["periods"][:8]) == 108)
from analysis import analyse
r = analyse(b, "2026-12-02")
txt = open(os.path.join(ROOT, "sample_full_report.txt")).read().lower()
check("no death words in full report", not any(w in txt for w in [" death", " die ", "मृत्यु", "short life"]))
print("FAILURES:" if fails else "ALL CHECKS PASSED")
for f in fails[:25]: print(" -", f)
sys.exit(1 if fails else 0)
