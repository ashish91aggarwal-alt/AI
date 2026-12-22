"""50-year life-path view for ANY chart (rebuilt in the career/wealth audit, part 2, 2026-12-19).

run(): every line of the career_fit catalogue, with
  level   = the line's career_fit place among random charts (rel): the only thing that separates one line from another
  years   = the level, moved up or down within the line by how strongly the running main/sub/sub-sub dasha lords carry
            the line's planets, measured against that line's own 50-year average (timing never lifts one line above another)
  robust  = part 4: whether each occupation keeps its own verdict over the birth-time window and the alternative
            readings (work_profile.robust); no "wins": first place depends on which occupations are listed
There is no money score (see profession_money.py) and no practical prior (age windows, capital, regularity, growth
ceilings were unsourced and made teaching, design and property win most random charts; removed).

planet_fitness() and house_yogas() are the old rule-layer fitness (nakshatra lords, yogas, yogi point, KP, Jaimini,
aspects, optional numerology) kept for older callers. Their weights have no source and they are not used by run().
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

# Kinds of work: the full career_fit catalogue (audit part 2). The old 15-way PROF shortlist, its age windows, capital,
# regularity, growth ceilings and months-to-first-income were unsourced priors that made the same three paths win most
# random charts; they are gone. PROF is kept as a view of the catalogue for older readers.
from career_fit import WORK as _WORK
PROF = {k: {"name": en, "pl": dict(w), "stock": stock, "never": never} for k, en, _hi, w, stock, never in _WORK}
# old PROF keys still accepted in a profile (skills, exclude): mapped to the nearest catalogue line
# part 4: plus the ontology's aliases (apparel_stock/apparel_commission -> apparel, property_broker -> real_estate, ...)
from work_ontology import aliases as _onto_aliases
ALIAS = {"ops": "operations", "ecom": "digital_marketing", "aitech": "ai_services", "property": "real_estate",
         "astrotech": "astro_tech", "creative": "visual_arts", "health": "nursing_care", "trade_stock": "import_export",
         **_onto_aliases()}
TIER = {"good": 0, "okay": 1, "not now": 2, "avoid": 3, "never": 4, "not assessable": 5}
DASHA_W = (0.5, 0.3, 0.2)   # main, sub and sub-sub period: a convention (the main period rules the sub), stated as such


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
    # centred among random charts, so no planet starts ahead (part 4: the placed score z, from work_profile)
    FIT = {p: x["z"] for p, x in cf["planets"].items()}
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


def run(b: BirthData, profile: dict, start=2027, years=50, runs=None, seed=None) -> dict:
    """50-year view of every line of work (rebuilt in audit part 2; same output keys as before).

    Between lines, only the chart decides: each line's level is its career_fit place among random charts (`rel`), so no
    line starts ahead. Within a line, years differ by how strongly the running dasha lords (main, sub, sub-sub) carry
    that line's planets, measured against the same line's own 50-year average, so timing never moves one line above
    another. Robustness: each occupation's own verdict over the intake window (default +-15 min) and the alternative readings (work_profile.robust).
    profile: exclude [keys], debt (bool), time_uncertainty_min (default 15; the same window career_robust uses),
    skills (kept for older callers; not scored: a skill is not in the chart).
    runs and seed are accepted for older callers and ignored."""
    on = f"{start - 1}-12-01"
    excl = {ALIAS.get(k, k) for k in profile.get("exclude", [])}
    debt = bool(profile.get("debt") or (profile.get("debt_until", 0) or 0) >= start)
    cf = career_fit(b, on, debt=debt)
    rows = {w["key"]: w for w in cf["work"] if w["key"] not in excl}
    per = Person(b, on)
    YEARS = list(range(start, start + years))
    CH = {y: [c["lord"] for c in dasha_at(per.moon_lon, b.utc(), datetime(y, 7, 1), 3)] for y in YEARS}
    def link(k, y):
        sh = PROF[k]["pl"]
        return sum(w_ * sh.get(l, 0.0) for w_, l in zip(DASHA_W, CH[y]))
    out_years, life = {}, {}
    for k, w in rows.items():
        L = [link(k, y) for y in YEARS]
        m = sum(L) / len(L)
        sd = (sum((x - m) ** 2 for x in L) / len(L)) ** .5 or 1.0
        lvl = 50 + 10 * max(-3.0, min(3.0, w["rel"]))
        sc = {y: round(lvl + 10 * max(-2.0, min(2.0, (x - m) / sd)), 1) for y, x in zip(YEARS, L)}
        out_years[k] = [{"year": y, "score": sc[y]} for y in YEARS]
        life[k] = {"name": w["en"], "avg": round(sum(sc.values()) / len(sc), 1), "level": round(lvl, 1), "verdict": w["verdict"],
                   "money_index": None, "time_stable": w.get("time_stable"), "rank_key": [TIER[w["verdict"]], k], "tied_with": [t for t in w.get("tied_with", []) if t not in excl],
                   "by_decade": {d: round(sum(sc[y] for y in YEARS if d <= y < d + 10) / 10, 1) for d in range(start, start + years, 10)}}
    # rank_key (part 4 review 2): by verdict, then name; never by score.
    # robustness (part 4): each occupation's own verdict over the intake's birth-time window and the alternative
    # readings (work_profile.robust, the same check as career_robust). No "wins": first place depends on the catalogue.
    import work_profile as WP
    u = int(profile.get("time_uncertainty_min", 15) or 0)
    R = WP.robust(b, on, u)
    held = {k: x["share_same"] for k, x in R["occupations"].items() if k not in excl}
    stable = {k: x["stable"] for k, x in R["occupations"].items() if k not in excl}
    unreadable = sorted(k for k, x in R["occupations"].items() if k not in excl and x.get("not_assessable"))
    shifts = R["times"]
    return {"fitness": {p: x.get("z", 0.0) for p, x in cf["planets"].items()}, "adjustments": [],
            "life": life, "years": out_years, "dashas": {y: CH[y] for y in YEARS},
            "robust": {"runs": R["cells"], "held": held, "stable": stable, "not_assessable": unreadable, "uncertainty_min": u, "times": shifts, "variants": R["variants"],
                       "how": f"birth time moved -{u}..+{u} min in 5-min steps (plus the ends) x {len(R['variants'])} readings"},
            "weights": {"dasha_levels": DASHA_W},
            "assumptions": "levels between lines come only from career_fit's chart reading (neutral against random charts); timing "
                           "only moves years within a line; dasha level weights 0.5/0.3/0.2 are a convention; timing layers have not "
                           "beaten chance on public data (data/public/README.md); no money score per line (see profession_money.py)",
            "gates": job_business_gates(profile.get("gates")), "model": "life_path v2 (audit part 2, 2026-12-19)"}


if __name__ == "__main__":
    b = BirthData(1990, 3, 15, 10, 20, 5.5, 26.91, 75.79)  # fictional sample
    out = run(b, {})
    for p, L in sorted(out["life"].items(), key=lambda kv: kv[1]["rank_key"]): print(L["level"], L["verdict"], L["name"])
    print(out["robust"])
