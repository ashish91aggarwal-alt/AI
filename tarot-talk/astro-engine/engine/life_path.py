"""50-year life-path scoring for ANY chart and intake profile (generalised from the first client run, 2026-12-11).

Per kind of work and per year:
  natal     = work planets x planet work-fitness (career_fit + rule-based layers below) + Ashtakavarga of the work houses
              + half the work-fitness of the lords of those houses
  dasha     = MD/AD/PD lords + Yogini lord: link to the work (each planet's fitness counted once, small signed term)
  area      = engine timeline direction for the work's life areas (+ Tajika muntha)
  chara     = Jaimini chara dasha sign: is it one of the work's houses
  practical = age fit, capital need vs debt phase, time to first income, existing skill, regular income while in debt,
              Sade Sati / Saturn over the 12th / Saturn return for capital-heavy work
Year score = 0.30 natal + 0.25 dasha + 0.20 area + 0.10 chara + 0.15 practical (each scaled 0..1); years after 70 count half.
Rule-based natal layers (each with a fact id for coverage.py):
  nakshatra lord (quarter of the star lord's base fitness), lagna degree in a planet's star (+0.3 to that planet when it also
  holds 2+ of Sun/Mars/Moon), combustion and conjunction with a debilitated planet, D9 vargottama, engine yogas, KP Placidus
  occupation of 10/11 and cusp sub-lords of 2/10/11, Jaimini karakamsa, A10, AL, 10th from the Moon, aspects on 6/10/11,
  numerology birth and destiny numbers (only if profile["numerology"]; it is not jyotish).
Audit 2026-12-19: combustion is no longer subtracted twice; KP facts are used only when stable +-5 min; numerology off by
default. The practical block (age, capital, regularity, scale) is made of unvalidated priors and is reported as such.
"""
from __future__ import annotations
import itertools, json, os, random, sys
from datetime import datetime
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "rules"))
import swisseph as swe
from analysis import analyse, aspects_of
from career_fit import career_fit, SIGN_LORD
from chart import BirthData, vedic_chart, kp_chart, _planet_longitudes, SIGNS
from timeline import Person
from daily import dasha_at
from jaimini import jaimini
from annual import yogini_dasha

PL9 = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
NUM_PLANET = {1: "Sun", 2: "Moon", 3: "Jupiter", 4: "Rahu", 5: "Mercury", 6: "Venus", 7: "Ketu", 8: "Saturn", 9: "Mars"}

# kind of work: planets (first = main), life areas, houses, capital need, regularity, growth ceiling, stock, best ages, months to first income
PROF = {
 "ops": dict(name="Operations & supply chain", pl={"Saturn": .5, "Mercury": .3, "Rahu": .2}, areas=["career_job"], houses=[10, 6, 11], cap=0.0, regular=1.0, scale=.55, stock=False, age=(25, 62), t0=2),
 "ecom": dict(name="E-commerce services agency", pl={"Mercury": .4, "Rahu": .4, "Saturn": .2}, areas=["business_loss", "career_job"], houses=[3, 10, 11], cap=.1, regular=.7, scale=.8, stock=False, age=(25, 65), t0=2),
 "aitech": dict(name="AI, automation & tech services", pl={"Mercury": .4, "Rahu": .3, "Saturn": .3}, areas=["business_loss", "career_job"], houses=[3, 10, 11], cap=.1, regular=.7, scale=.85, stock=False, age=(22, 65), t0=2),
 "property": dict(name="Property: dealing, management, later building", pl={"Saturn": .6, "Mars": .4}, areas=["property_home", "business_loss"], houses=[4, 11, 10], cap=.15, regular=.4, scale=.9, stock=False, age=(28, 78), t0=10),
 "accounts": dict(name="Accounts & GST work", pl={"Mercury": .6, "Saturn": .4}, areas=["business_loss", "money_debt"], houses=[2, 10, 11], cap=.05, regular=.85, scale=.6, stock=False, age=(25, 75), t0=3),
 "astrotech": dict(name="Astrology & digital products", pl={"Ketu": .35, "Mercury": .3, "Rahu": .2, "Jupiter": .15}, areas=["business_loss"], houses=[9, 12, 10], cap=.05, regular=.5, scale=.85, stock=False, age=(25, 85), t0=3),
 "logistics": dict(name="Logistics & transport", pl={"Saturn": .5, "Moon": .3, "Rahu": .2}, areas=["business_loss", "foreign_travel"], houses=[3, 12, 10], cap=.5, regular=.7, scale=.7, stock=False, age=(25, 65), t0=4),
 "sales": dict(name="Sales / business development", pl={"Mercury": .6, "Mars": .4}, areas=["career_job"], houses=[3, 7, 10], cap=0.0, regular=.9, scale=.45, stock=False, age=(22, 55), t0=2),
 "engineering": dict(name="Engineering / hardware", pl={"Mars": .6, "Saturn": .4}, areas=["career_job"], houses=[10, 1], cap=0.0, regular=.95, scale=.4, stock=False, age=(22, 50), t0=6),
 "teaching": dict(name="Teaching & training", pl={"Jupiter": .6, "Mercury": .4}, areas=["career_job"], houses=[5, 9, 10], cap=0.0, regular=.8, scale=.5, stock=False, age=(22, 75), t0=3),
 "government": dict(name="Government / administration", pl={"Sun": .6, "Saturn": .2, "Moon": .2}, areas=["career_job"], houses=[10, 1, 11], cap=0.0, regular=1.0, scale=.4, stock=False, age=(21, 32), t0=12),
 "creative": dict(name="Design, fashion, arts, hospitality", pl={"Venus": .6, "Moon": .4}, areas=["business_loss"], houses=[1, 5, 10], cap=.2, regular=.5, scale=.7, stock=False, age=(20, 70), t0=3),
 "health": dict(name="Health, healing & care", pl={"Sun": .3, "Ketu": .4, "Moon": .3}, areas=["career_job"], houses=[6, 10, 12], cap=.1, regular=.8, scale=.6, stock=False, age=(22, 70), t0=6),
 "construction": dict(name="Construction / development", pl={"Mars": .5, "Saturn": .5}, areas=["property_home", "business_loss"], houses=[4, 10, 1], cap=1.0, regular=.3, scale=.95, stock=True, age=(35, 72), t0=12),
 "trade_stock": dict(name="Trading goods with stock", pl={"Mercury": .4, "Venus": .3, "Moon": .3}, areas=["business_loss", "money_debt"], houses=[2, 7, 11], cap=.6, regular=.4, scale=.6, stock=True, age=(22, 65), t0=2),
}
W = dict(natal=.30, dasha=.25, area=.20, chara=.10, practical=.15)


def _num(day, month, year):
    def red(n):
        while n > 9: n = sum(int(c) for c in str(n))
        return n
    return red(day), red(sum(int(c) for c in f"{day}{month}{year}"))


HOUSE_YOGA = {"Bhoomi / Griha Prapti": 4, "Uttama Griha": 4, "Bhoomi Labha": 4, "Paitrika Sampatti": 4, "Vahana": 4,
              "Duryoga": 10, "Rina (debt pattern)": 6, "Rina Mukti": 6, "Dhana Nasha": 2, "Nisswa": 2, "Swaveeryaddhana": 2, "Akasmika Dhana": 8}
HOUSE_YOGA_PREFIX = tuple(HOUSE_YOGA)


def house_yogas(b, on) -> dict:
    """house -> net bonus from yogas that are about one house (property, career, debt, money)."""
    from yoga_registry import register
    out = {}
    for y in register(b, on)["present"]:
        for k, hh in HOUSE_YOGA.items():
            if y["name"].startswith(k):
                hard = y.get("kind") == "hard" or k in ("Duryoga", "Rina (debt pattern)", "Dhana Nasha", "Nisswa")
                out[hh] = out.get(hh, 0) + (-0.15 if hard else 0.1)
    return out


def planet_fitness(b: BirthData, on: str, numerology: bool = False) -> tuple[dict, list]:
    """career_fit fitness plus every rule-based layer; returns (fitness, adjustments with fact ids)."""
    cf = career_fit(b, on)
    # centred on each planet's mean over random charts, so no planet starts ahead (review 2026-12-19, objection 6)
    from career_fit import _baseline
    base = _baseline()
    FIT = {p: x["fit"] - (base["planets"][p]["mean"] if base else 0.0) for p, x in cf["planets"].items()}
    BASE = dict(FIT)
    ADJ = []
    def adj(fid, p, v, why):
        if v: FIT[p] += v; ADJ.append((fid, p, round(v, 2), why))
    r = analyse(b, on); v = vedic_chart(b)
    P = {p["name"]: p for p in v["planets"]}; asc = SIGNS.index(v["lagna"]["sign"])
    lons = {n: P[n]["longitude"] for n in P}; lons["Asc"] = v["lagna"]["longitude"]
    # nakshatra lords
    for p in PL9:
        nl = P[p]["nak_lord"]
        if nl != p: adj(f"{p}.nakshatra", p, 0.25 * BASE[nl] * (0.5 if p in ("Rahu", "Ketu") else 1), f"{p} gives results of its star lord {nl}")
    lag_nl = v["lagna"].get("nak_lord") or P["Sun"]["nak_lord"]
    held = [p for p in ("Sun", "Moon", "Mars") if P[p]["nak_lord"] == lag_nl]
    if len(held) >= 2: adj("lagna.nakshatra", lag_nl, 0.30, f"lagna and {', '.join(held)} are in {lag_nl}'s star")
    # conjunction with a debilitated planet. Combustion is NOT added here: it is already in the planet's strength S
    # (analysis: S x combust_factor), which career_fit uses (double count removed in the 2026-12-19 audit)
    for p in PL9:
        deb = [q for q in PL9 if q != p and P[q]["house"] == P[p]["house"] and r["planets"][q].get("dignity") == "debilitated" and not r["planets"][q].get("neecha_bhanga")]
        if deb: adj(f"{p}.conj", p, -0.10, f"{p} sits with debilitated {', '.join(deb)}")
    # vargottama
    for p in PL9:
        if P[p]["sign"] == P[p]["navamsa"]: adj(f"{p}.d9", p, 0.20, f"{p} vargottama")
    # every yoga in the register (engine + extra rules), weighted by kind; popular doshas and shape patterns carry no weight
    from yoga_registry import register
    for y in register(b, on)["present"]:
        mem = [m for m in (y.get("members") or []) if m in FIT]
        nm, lv = y["name"], y.get("level", "")
        if not mem or lv in ("pattern", "popular", "cancelled"): continue
        if nm.startswith(HOUSE_YOGA_PREFIX): continue     # house-specific yogas score the work that uses that house (house_yogas), not the planet
        hard = nm.startswith(("Kemadruma", "Daridra", "Papa kartari", "Shakata", "Dainya", "Sarpa", "Duryoga", "Nirbhagya", "Nisswa", "Dhana Nasha", "Rina (debt"))
        v_ = {"strong": 0.2, "moderate": 0.12, "mild": 0.06, "rule": 0.1}.get(lv, 0.06) * (-1 if hard else 1)
        for p in mem[:3]: adj(f"yoga.{nm}", p, v_, nm)
    from yoga_registry import points
    pt = points(b)
    adj("point.Yogi point", pt["Yogi point"]["yogi_planet"], 0.15, "yogi planet (wealth helper)")
    adj("point.Duplicate Yogi", pt["Duplicate Yogi"]["planet"], 0.05, "duplicate yogi")
    adj("point.Avayogi", pt["Avayogi"]["avayogi_planet"], -0.15, "avayogi planet (spends)")
    lord = {h: SIGN_LORD[(asc + h - 1) % 12] for h in range(1, 13)}
    if P[lord[2]]["house"] == P[lord[11]]["house"] and lord[2] != lord[11]:
        for p in (lord[2], lord[11]): adj("yoga.dhana_2_11", p, 0.10, "2nd and 11th lords together")
    # KP: Placidus cusps move fast with birth time, so a KP fact is used only if it is the same 5 minutes either side
    from evidence import shift
    def _kp(bb):
        k = kp_chart(bb)
        return ({(r["planet"], r["house"]) for r in k["planets"] if r["house"] in (10, 11)},
                {(c["cusp"], c["sub_lord"]) for c in k["cusps"] if c["cusp"] in (2, 10, 11)})
    k0, km, kp_ = _kp(b), _kp(shift(b, -5)), _kp(shift(b, 5))
    for p, h in sorted(k0[0] & km[0] & kp_[0]):
        adj("kp.placidus_houses", p, 0.15 if h == 10 else 0.10, f"KP: {p} occupies the {h}th")
    for cu, sl in sorted(k0[1] & km[1] & kp_[1]):
        adj(f"kp.cusp{cu}", sl, 0.15 if cu == 10 else 0.10, f"KP: {sl} is the {cu} cusp sub-lord")
    # Jaimini
    j = jaimini(v, b.utc(), on)
    for p, h in j["houses_from_karakamsa"].items():
        if h == 1 and p in FIT: adj("jaimini.karakamsa", p, 0.08, f"{p} in the karakamsa")
    a10 = SIGNS.index(j["arudha_padas"]["A10"]["sign"]); al = SIGNS.index(j["arudha_padas"]["AL"]["sign"])
    for p in PL9:
        s = int(lons[p] // 30)
        if s == a10: adj("jaimini.A10", p, 0.10, f"{p} with the arudha of the 10th")
        if s == al: adj("jaimini.AL", p, 0.10, f"{p} with the arudha lagna")
    m10 = (int(lons["Moon"] // 30) + 9) % 12
    adj("moon.10th", SIGN_LORD[m10], 0.08, "lord of the 10th from the Moon")
    for p in PL9:
        if int(lons[p] // 30) == m10: adj("moon.10th", p, 0.05, f"{p} in the 10th from the Moon")
    # aspects on 6, 10, 11
    for h, val in ((10, 0.10), (6, 0.05), (11, 0.05)):
        hs = (asc + h - 1) % 12
        for p in PL9:
            if hs in aspects_of(p, int(lons[p] // 30)) and int(lons[p] // 30) != hs:
                adj(f"H{h}.aspects", p, val * (1 if FIT[p] > 0 else -1), f"{p} aspects house {h}")
    # numerology is another system, not jyotish: off unless the profile asks for it (audit 2026-12-19)
    if numerology:
        mul, bha = _num(b.day, b.month, b.year)
        adj("numerology.mulank", NUM_PLANET[mul], 0.05, f"birth number {mul} (numerology, not jyotish)")
        adj("numerology.bhagyank", NUM_PLANET[bha], 0.05, f"destiny number {bha} (numerology, not jyotish)")
    return FIT, ADJ


GATES = [  # job -> own work: money gates decide, the chart only colours the timing (GPT audit 2026-12-11)
 ("cash", "Side work has paid fees for 12 months running, at least half of take-home salary"),
 ("debt", "Every settlement signed and paid; no new high-cost borrowing"),
 ("reserve", "Household emergency fund of 6 months set aside"),
 ("margin", "Paying clients and a known profit on each job"),
 ("books", "Personal and business accounts separate; GST and tax filed"),
 ("legal", "Licences in place (e.g. RERA agent, GST practitioner) and employer contract allows side work"),
 ("assets", "Nothing essential (home, family money) pledged or guaranteed"),
 ("family", "Spouse agrees to the plan and the risk"),
]


def job_business_gates(done: dict | None = None) -> dict:
    """Returns the gate list with status; 'move' only when all are met. A chart period can say 'easier' or 'harder', never 'go'."""
    done = done or {}
    rows = [{"id": k, "gate": t, "met": bool(done.get(k))} for k, t in GATES]
    return {"gates": rows, "move": all(r["met"] for r in rows), "met": sum(r["met"] for r in rows), "of": len(rows)}


def run(b: BirthData, profile: dict, start=2027, years=50, runs=300, seed=11) -> dict:
    """profile: skills {prof_key: 0..1}, debt_until (year or 0), exclude [prof_keys]."""
    on = f"{start - 1}-12-01"
    FIT, ADJ = planet_fitness(b, on, numerology=bool(profile.get("numerology")))
    HY = house_yogas(b, on)
    per = Person(b, on); v = vedic_chart(b)
    asc = SIGNS.index(v["lagna"]["sign"])
    J = jaimini(v, b.utc(), on)
    YOG = yogini_dasha(per.moon_lon, b.utc(), on)["periods"]
    SAV = analyse(b, on)["ashtakavarga"]["sav"]
    lordh = {h: SIGN_LORD[(asc + h - 1) % 12] for h in range(1, 13)}
    profs = {k: v_ for k, v_ in PROF.items() if k not in profile.get("exclude", [])}
    SKILL = {k: profile.get("skills", {}).get(k, 0.2) for k in profs}
    debt_until = profile.get("debt_until", 0)
    YEARS = list(range(start, start + years))
    def yog(y):   # None past the end of the computed Yogini cycles (crashed for people born before ~1960; audit 2026-12-19)
        return next((p["lord"] for p in YOG if p["start"] <= f"{y}-07-01" < p["end"]), None)
    def chara_h(y):
        d = f"{y}-07-01"; c = next((c for c in J["chara_dasha"] if c["start"] <= d < c["end"]), None)
        return (SIGNS.index(c["sign"]) - asc) % 12 + 1 if c else None
    def sat_sign(y): return int(_planet_longitudes(swe.julday(y, 7, 1, 12), swe.SIDM_LAHIRI, False)["Saturn"][0] // 30)
    natsat = int(next(p for p in v["planets"] if p["name"] == "Saturn")["longitude"] // 30)
    A, CH = {}, {}
    for y in YEARS:
        A[y] = {a: sum(per.score(a, datetime(y, m, 15))[1] for m in (2, 5, 8, 11)) / 4
                for a in ("career_job", "business_loss", "money_debt", "property_home", "foreign_travel")}
        CH[y] = [c["lord"] for c in dasha_at(per.moon_lon, b.utc(), datetime(y, 7, 1), 3)] + [yog(y)]
    def raw_rows(FITx, pl_override=None, skill=None):
        sk_ = skill or SKILL; out = {p: [] for p in profs}
        for y in YEARS:
            age = y - b.year; mh = (age % 12) + 1
            mval = 0.3 if mh in (10, 11, 9, 1, 5) else -0.3 if mh in (6, 8, 12) else 0.0
            ch = chara_h(y); ss = sat_sign(y)
            dphase = 1.0 if y <= debt_until else 0.6 if y <= debt_until + 5 and debt_until else 0.0
            for p, P_ in profs.items():
                pl = (pl_override or {}).get(p, P_["pl"])
                nat = sum(FITx[q] * w for q, w in pl.items()) + sum(HY.get(hh, 0) for hh in P_["houses"]) / len(P_["houses"]) \
                      + (sum(SAV[(asc + h - 1) % 12] for h in P_["houses"]) / len(P_["houses"]) - 28) / 14 \
                      + 0.5 * sum(FITx[lordh[h]] for h in P_["houses"]) / len(P_["houses"])
                da = sum(lw * (pl.get(l, 0) * 2 + 0.3 * max(-1, min(1, FITx[l]))) for lw, l in zip((.45, .25, .15, .15), CH[y]) if l)
                ar = sum(A[y][a] for a in P_["areas"]) / len(P_["areas"]) + (mval if (mh in P_["houses"] or mh in (6, 8, 12)) else 0)
                cv = 0.0 if ch is None else 1.0 if ch in P_["houses"] else -0.5 if ch in (6, 8, 12) else 0.3
                a0, a1 = P_["age"]
                agefit = 1.0 if a0 <= age <= a1 else max(0.0, 1 - min(abs(age - a0), abs(age - a1)) / 8)
                capital = 1 - P_["cap"] * dphase - (0.6 if P_["stock"] else 0) * dphase
                quick = 1 - min(P_["t0"], 12) / 12 * dphase * .5
                sk = sk_[p] + (1 - sk_[p]) * min(1, (y - start) / 15)
                reg = P_["regular"] if dphase else 0.7
                sade = (0.3 if (ss - per.moon_sign) % 12 == 0 else 0.1 if (ss - per.moon_sign) % 12 in (11, 1) else 0)
                sade = sade * (1 if (P_["cap"] >= .5 or P_["stock"]) else .2) + (0.1 * (P_["cap"] >= .5) if ss == natsat else 0)
                pr = max(0, .3 * agefit + .25 * capital + .1 * quick + .15 * sk + .2 * reg - sade)
                out[p].append(dict(year=y, natal=nat, dasha=da, area=ar, chara=cv, practical=pr))
        for k in W:
            vals = [r[k] for p in out for r in out[p]]; lo, hi = min(vals), max(vals)
            for p in out:
                for r in out[p]: r[k + "_s"] = (r[k] - lo) / (hi - lo) if hi > lo else .5
        return out
    def scores(rows, Wx):
        return {p: {r["year"]: 100 * sum(Wx[k] * r[k + "_s"] for k in Wx) for r in rows[p]} for p in rows}
    def yw(y): return 1.0 if y - b.year <= 70 else 0.5
    def life_avg(sc): return {p: sum(sc[p][y] * yw(y) for y in YEARS) / sum(yw(y) for y in YEARS) for p in sc}
    rows = raw_rows(FIT); SC = scores(rows, W); LA = life_avg(SC)
    def money_index(p):
        P_ = profs[p]; earn = sum(FIT[q] * w for q, w in P_["pl"].items())
        retain = 1 - (0.5 if P_["stock"] else 0) - 0.3 * any(FIT[q] < 0 and w >= .3 for q, w in P_["pl"].items())
        return round(100 * (0.35 * LA[p] / 100 + 0.2 * min(1, max(0, earn) / 2) + 0.2 * retain + 0.1 * P_["scale"] + 0.15 * P_["regular"]), 1)
    # robustness: weights +-50%, fitness +-30%, planet shares +-30%, skills +-0.2
    rnd = random.Random(seed); wins = {}; top3 = {}
    for _ in range(runs):
        F2 = {q: f * rnd.uniform(.7, 1.3) for q, f in FIT.items()}
        po = {}
        for p, P_ in profs.items():
            sh = {q: w * rnd.uniform(.7, 1.3) for q, w in P_["pl"].items()}; t = sum(sh.values()); po[p] = {q: w / t for q, w in sh.items()}
        sk2 = {p: min(1, max(0, s + rnd.uniform(-.2, .2))) for p, s in SKILL.items()}
        Wr = {k: v_ * rnd.uniform(.5, 1.5) for k, v_ in W.items()}; t = sum(Wr.values()); Wr = {k: v_ / t for k, v_ in Wr.items()}
        la = life_avg(scores(raw_rows(F2, po, sk2), Wr)); order = sorted(la, key=lambda p: -la[p])
        wins[order[0]] = wins.get(order[0], 0) + 1
        for p in order[:3]: top3[p] = top3.get(p, 0) + 1
    return {"fitness": FIT, "adjustments": ADJ, "life": {p: {"name": profs[p]["name"], "avg": round(LA[p], 1), "money_index": money_index(p),
            "by_decade": {d: round(sum(SC[p][y] for y in YEARS if d <= y < d + 10) / 10, 1) for d in range(start, start + years, 10)}} for p in profs},
            "years": {p: [{"year": y, "score": round(SC[p][y], 1)} for y in YEARS] for p in profs},
            "dashas": {y: CH[y] for y in YEARS},
            "assumptions": "PROF's capital need, regularity, growth ceiling, best ages and months to first income are unvalidated practical "
                           "priors (not astrology, not data); the 15 kinds of work are a shortlist, not a neutral catalogue (see career_fit.WORK); "
                           "timing layers (dasha, chara, area) have not beaten chance on public data (data/public/README.md)", "gates": job_business_gates(profile.get("gates")), "robust": {"runs": runs, "wins": wins, "top3": top3}, "weights": W}


if __name__ == "__main__":
    b = BirthData(1990, 3, 15, 10, 20, 5.5, 26.91, 75.79)  # fictional sample
    out = run(b, {"skills": {"ops": .8, "ecom": .8, "aitech": .6, "accounts": .6, "astrotech": .7, "sales": .6, "trade_stock": 1.0}, "debt_until": 2031}, runs=60)
    for p, L in sorted(out["life"].items(), key=lambda kv: -kv[1]["money_index"]): print(L["money_index"], L["avg"], L["name"])
    print(out["robust"])
