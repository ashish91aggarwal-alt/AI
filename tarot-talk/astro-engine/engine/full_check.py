"""FULL CHECK (owner, 1 Jan 2027): "Apart from other persons chart, all shall be considered whenever we are asking
questions from the engine. Or making any report."

One pass over the fixed list of 22 checks for a birth chart and one life area. Every check always returns a row, so a
skipped or broken check is visible (`status`), never silent. The list:

   1 dispositor        2 house lords      3 navamsa           4 yogas            5 running period   6 opposite rules
   7 planet strength   8 occupants        9 aspects          10 house strength  11 role for lagna  12 karaka
  13 from Moon, Sun   14 nakshatra       15 topic varga      16 transits        17 second method   18 reality check
  19 yearly chart     20 second dasha    21 finer condition  22 muhurta

The other person's chart is the one extra, run only when the question is about that person (give it as `other`).

Each row: lean +1 supports the area, -1 goes against, 0 mixed or only information; `rests_on` is the planet (or other fact)
it depends on. `tally` counts one fact once: rows that rest on the same planet share one vote. The leans are a reading aid
with plain thresholds written below. They are engineering choices, not fitted to outcomes and not verses, and they never
change a verdict of summary_engine or a report: a clash between the two is SHOWN (`clash`).

Birth time is moved 15 minutes each way; rows whose lean changes are named. Life events are never guessed: check 18 says
"needs the person's past events" until they are given. No row predicts death or illness.

    python3 engine/full_check.py --date 1985-03-10 --time 09:20 --lat 19.07 --lon 72.88 --area career_job --today 2027-01-01
"""
from __future__ import annotations
import argparse, functools, json, os, sys
from datetime import datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "rules"))
from chart import BirthData, SIGNS, SIGN_LORD, lal_kitab_chart  # noqa: E402
import domain_model as DM  # noqa: E402

CHECKS = [("dispositor", "Dispositor"), ("house_lords", "House lords"), ("navamsa", "Navamsa"), ("yogas", "Yogas"),
          ("running_period", "Running period"), ("opposite_rules", "Opposite rules"), ("planet_strength", "Planet strength"),
          ("occupants", "Planets in the house"), ("aspects", "Aspects and hemming"), ("house_strength", "House strength"),
          ("lagna_role", "Role for the lagna"), ("karaka", "Karaka"), ("moon_sun", "From the Moon and the Sun"),
          ("nakshatra", "Nakshatra"), ("topic_varga", "Topic varga"), ("transits", "Transits"), ("second_method", "Second method"),
          ("reality", "Reality check"), ("yearly_chart", "Yearly chart"), ("second_dasha", "Second dasha"),
          ("finer_condition", "Finer planet condition"), ("muhurta", "Muhurta")]
N = len(CHECKS)
REPORT_AREAS = ("self_personality", "career_job", "business", "money_income", "savings_retention", "debt_loans", "property_home",
                "education_school", "marital_harmony", "family_harmony", "spirituality")
# areas whose first muhurta step is not in muhurta.TASK_OF
EVENT_OF = {"marriage_timing": None, "travel_foreign": "travel", "higher_education": "study_start", "entrepreneurship": "business_start",
            "status_reputation": "job_start", "leadership": "job_start", "money_income": "business_start", "relocation": "griha_pravesh"}
TRIK, GOOD_H = {6, 8, 12}, {1, 4, 5, 7, 9, 10, 11}
HARD_AREA = {"debt_loans", "expenses_losses", "legal_disputes", "enemies_competition"}   # the matter itself is a 6/8/12 house
BASE_FILE = os.path.join(HERE, "..", "rules", "full_check_base.json")
YOGINI = {"Mangala": 1, "Pingala": -1, "Dhanya": 1, "Bhramari": -1, "Bhadrika": 1, "Ulka": -1, "Siddha": 1, "Sankata": -1}  # Jyotishsar p.77-78


def _sg(x, eps):
    return 1 if x >= eps else -1 if x <= -eps else 0


def _row(lean, rests, result, **data):
    return {"status": "done", "lean": lean, "rests_on": rests, "result": result, "data": data}


def _dig(p, s):
    from chart import dignity
    return dignity(p, s)


def _dig_lean(d):
    return 1 if d in ("exalted", "own", "own_sign", "moolatrikona", "moolatrikona_sign") else -1 if d == "debilitated" else 0


class Ctx:
    def __init__(self, b, on, area):
        self.b, self.on, self.area = b, on, area
        self.d = DM.DOMAINS[area]
        self.c = DM._context(b, on)
        self.r, self.P, self.H = self.c["r"], self.c["P"], self.c["H"]
        self.prim = [int(h) for h in self.d["houses"]["primary"]]
        self.h = self.prim[0]
        self.lord = self.H[self.h]["lord"]
        ks = self.d.get("karakas") or {}
        self.kar = max(ks, key=ks.get) if ks else None
        self.pl = {p["name"]: p for p in self.c["ch"]["planets"]}
        self.ok = TRIK | GOOD_H if area in HARD_AREA else GOOD_H      # a 6th lord in the 6th is at home

    def place(self, p):
        x = self.P[p]
        return f"{p} in house {x['house']} ({x['sign']}{', ' + x['dignity'].replace('_', ' ') if x['dignity'] else ''})"


# ---------------------------------------------------------------- the checks; each takes Ctx and returns a row
def c_dispositor(x):
    chain, p = [x.lord], x.lord
    while True:
        q = _sign_lord(x.P[p]["sign"])
        if q in chain:
            break
        chain.append(q); p = q
    first = chain[1] if len(chain) > 1 else x.lord
    y = x.P[first]
    lean = _dig_lean(y["dignity"]) or (-1 if y["house"] in TRIK - ({x.h} if x.area in HARD_AREA else set()) else 1)
    return _row(lean, first, f"{x.lord}, lord of house {x.h}, " + ("is its own dispositor." if first == x.lord else f"depends on {x.place(first)}.")
                + f" Chain: {' > '.join(chain)}.", chain=chain)


def _sign_lord(sign):
    return SIGN_LORD[SIGNS.index(sign)]


def c_house_lords(x):
    rows = [f"house {h}: {x.place(x.H[h]['lord'])}" for h in x.prim]
    return _row(_sg(x.H[x.h]["parts"]["lord"], 0.15), x.lord, "; ".join(rows) + ".", score=x.H[x.h]["parts"]["lord"])


def c_navamsa(x):
    ps = list(dict.fromkeys([x.lord, x.kar] if x.kar else [x.lord]))
    out = {p: (SIGNS[x.c["vg"][p]["D9"]], _dig(p, x.c["vg"][p]["D9"])) for p in ps}
    vg = [p for p in ps if x.c["sign_of"][p] == x.c["vg"][p]["D9"]]
    lean = _dig_lean(out[x.lord][1]) or (1 if x.lord in vg else 0)
    return _row(lean, x.lord, "; ".join(f"{p} in {s}{' (' + d.replace('_', ' ') + ')' if d else ''}" for p, (s, d) in out.items())
                + (f"; same sign in both charts: {', '.join(vg)}" if vg else "") + ".")


def c_yogas(x):
    import summary_engine as SE
    by, _, reg = SE.yoga_layer(x.b, x.on, x.c)
    rows = by.get(x.area, [])
    s = sum(y["signal"] for y in rows if y["scored"])
    act = [y for y in x.r["yogas"] if x.lord in y["members"]]
    names = [f"{y['name']} ({y['kind']})" for y in rows if y["scored"]][:5]
    return _row(_sg(s, 0.05), "yogas", (f"For this area: {', '.join(names)}." if names else "No scored yoga for this area.")
                + (f" {x.lord} also takes part in: {', '.join(y['yoga'] for y in act[:4])}." if act else "")
                + f" {len(reg['present'])} yogas present in the whole chart.", signal=round(s, 3))


def c_running_period(x):
    cur = next((d for d in x.r["dasha"] if d["start"] <= x.on < d["end"]), x.r["dasha"][0])
    hit = sorted(set(cur["houses_activated"]) & set(x.prim + [int(h) for h in x.d["houses"].get("secondary", {})]))
    return _row(_sg(cur["score"], 0.3) if hit else 0, cur["ad"], f"{cur['md']} main, {cur['ad']} sub-period to {cur['end']}: {cur['verdict']}; "
                + (f"it works on house {', '.join(map(str, hit))} of this area." if hit else "it does not touch this area's houses."), **{k: cur[k] for k in ("md", "ad", "start", "end")})


def c_opposite_rules(x):
    ps = list(dict.fromkeys([x.lord] + ([x.kar] if x.kar else [])))
    up, down = [], []
    for p in ps:
        y = x.P[p]
        for n in y["strength_notes"]:
            (down if any(w in n for w in ("papa", "combust", "eclipse", "debil", "lost", "war")) else up).append(f"{p}: {n}")
        up += [f"{p}: cancelled weakness, {n}" for n in y.get("neecha_bhanga", [])]
        (down if y["F"] < 0 else up).append(f"{p}: {y['role']} for this lagna")
        if y["dignity"] == "debilitated": down.append(f"{p}: debilitated")
        if y["house"] in TRIK: down.append(f"{p}: in house {y['house']}")
    can = [y["yoga"] for y in x.r["yogas"] if y.get("cancelled_because")]
    return _row(0, None, f"For: {'; '.join(up) or 'none'}. Against: {'; '.join(down) or 'none'}." + (f" Cancelled yogas: {', '.join(can)}." if can else ""), up=up, down=down)


def c_planet_strength(x):
    y = x.P[x.lord]; S = y["S"]
    return _row(1 if S >= 1.15 else -1 if S < 0.85 else 0, x.lord, f"{x.lord}: strength {S} (1 is enough), six-fold {y['shadbala_ratio']} of what it needs"
                + (", retrograde" if y["retrograde"] else "") + (f"; {', '.join(y['strength_notes'])}" if y["strength_notes"] else "") + ".", S=S)


def c_occupants(x):
    o = [p for p in x.P if x.P[p]["house"] == x.h]
    return _row(_sg(x.H[x.h]["parts"]["occupants"], 0.15), o[0] if len(o) == 1 else "+".join(o) or None,
                f"House {x.h}: {', '.join(x.H[x.h]['occupants_detail']) or 'empty'}.")


def c_aspects(x):
    from analysis import aspects_of
    s = (x.c["asc"] + x.h - 1) % 12
    who = [p for p in x.P if p not in ("Rahu", "Ketu") and s in aspects_of(p, x.c["sign_of"][p]) and x.c["sign_of"][p] != s]
    nb = [[p for p in x.P if x.c["sign_of"][p] == (s + k) % 12] for k in (-1, 1)]
    ben, mal = {"Jupiter", "Venus", "Mercury", "Moon"}, {"Sun", "Mars", "Saturn", "Rahu", "Ketu"}
    hem = "hemmed by benefics" if all(n and set(n) <= ben for n in nb) else "hemmed by malefics" if all(n and set(n) <= mal for n in nb) else "not hemmed"
    lean = _sg(x.H[x.h]["parts"]["aspects"], 0.15) or {"hemmed by benefics": 1, "hemmed by malefics": -1}.get(hem, 0)
    return _row(lean, who[0] if len(who) == 1 else "+".join(who) or None, f"Aspects on house {x.h}: {', '.join(x.H[x.h]['aspects_detail']) or 'none'}; {hem}.")


def c_house_strength(x):
    import chart_facts as CF
    sav = x.H[x.h]["sav"]; bb = CF.bhava_bala(x.b, x.on)["houses"]
    rk = sorted(bb, key=lambda h: -bb[h]["rupas"]).index(str(x.h) if str(x.h) in bb else x.h) + 1
    return _row(1 if sav >= 30 else -1 if sav < 25 else 0, f"house {x.h}", f"House {x.h}: {sav} bindus (28 is ordinary), house strength rank {rk} of 12.", sav=sav, rank=rk)


def c_lagna_role(x):
    y = x.P[x.lord]
    tag = [t for t, k in (("maraka", "maraka"), ("badhaka", "badhaka")) if y.get(k)]
    return _row(_sg(y["F"], 0.3), x.lord, f"{x.lord}: {y['role']}{' (' + ', '.join(tag) + ')' if tag else ''}; {y['why']}.")


def c_karaka(x):
    if not x.kar:
        return _row(0, None, "No karaka is set for this area.")
    y = x.P[x.kar]; bad = y["house"] in TRIK
    return _row(-1 if y["S"] < 0.85 or (bad and y["S"] < 1.15) else 1 if y["S"] >= 1.15 and not bad else 0, x.kar, f"{x.place(x.kar)}, strength {y['S']}.")


def c_moon_sun(x):
    out, ls = [], []
    for ref in ("Moon", "Sun"):
        s = (x.c["sign_of"][ref] + x.h - 1) % 12; l = _sign_lord(SIGNS[s]); hh = (x.c["sign_of"][l] - x.c["sign_of"][ref]) % 12 + 1
        sav = x.r["ashtakavarga"]["sav"][s]
        ls.append((-1 if hh in TRIK and x.area not in HARD_AREA else 1) if not _dig_lean(x.P[l]["dignity"]) else _dig_lean(x.P[l]["dignity"]))
        out.append(f"from the {ref}, house {x.h} is {SIGNS[s]} ({sav} bindus), its lord {l} in house {hh}")
    return _row(ls[0], "Moon", "F" + "; ".join(out)[1:] + ".", sun_lean=ls[1])


def c_nakshatra(x):
    import nakshatra_lore as NL
    y = x.pl[x.lord]; t = NL.tara_of(x.pl["Moon"]["nakshatra_no"], y["nakshatra_no"])
    n = (y["nakshatra_no"] - x.pl["Moon"]["nakshatra_no"]) % 9 + 1
    nl = y["nak_lord"]
    return _row(-1 if n in (3, 5, 7) else 1 if n in (2, 4, 6, 8, 9) else 0, nl,
                f"{x.lord} in {y['nakshatra']} pada {y['pada']}, star lord {nl} ({x.P[nl]['role']}, house {x.P[nl]['house']}); tara {n} of 9 from the birth star"
                + (f" ({t['name']})" if isinstance(t, dict) and t.get("name") else "") + ".")


def c_topic_varga(x):
    v = x.d.get("varga") or ["D9", [x.h]]
    code, hs = v[0], [h for h in v[1]]
    h = x.h if x.h in hs else hs[-1]
    la = x.c["vg"]["Lagna"][code]; l = _sign_lord(SIGNS[(la + h - 1) % 12])
    s = x.c["vg"][l][code]; hh = (s - la) % 12 + 1; dg = _dig(l, s)
    if code == "D2":            # the Hora chart has two signs only: no houses to read
        return _row(0, l, f"{code}: {x.lord} in {SIGNS[x.c['vg'][x.lord]['D2']]}, {x.kar or l} in {SIGNS[x.c['vg'][x.kar or l]['D2']]} hora.", varga=code)
    return _row(_dig_lean(dg) or (-1 if hh in TRIK else 1), l, f"{code}: lagna {SIGNS[la]}; lord of house {h} is {l}, in house {hh} ({SIGNS[s]}{', ' + dg.replace('_', ' ') if dg else ''}).", varga=code)


def c_transits(x):
    import connected as CN, transits as TR
    sl = CN.slow_transits(x.b, x.on); dt = TR.double_transit(x.c["ch"], datetime.fromisoformat(x.on).replace(hour=12))
    sat = next(t for t in sl if t["planet"] == "Saturn"); jup = next(t for t in sl if t["planet"] == "Jupiter")
    ss = {12: "Sade Sati, first part", 1: "Sade Sati, middle part", 2: "Sade Sati, last part", 4: "small Saturn period (4th)", 8: "small Saturn period (8th)"}.get(sat["house_from_moon"])
    hit = sorted(set(dt) & set(x.prim))
    return _row(_sg((1 if sat["good"] else -1) + (1 if jup["good"] else -1) + (1 if hit else 0), 1), "transits",
                "; ".join(f"{t['planet']} house {t['house_from_moon']} from the Moon ({'good' if t['good'] else 'hard'})" for t in sl)
                + f"; {ss or 'no Sade Sati'}; Saturn and Jupiter together " + (f"touch house {', '.join(map(str, hit))}." if hit else "do not touch this area's main house."))


def c_second_method(x):
    import kp as KP, jaimini as J
    ev = x.d.get("kp"); parts, lean = [], 0
    if ev:
        j = KP.judge_all(x.b, x.on)["events"][ev]; lean = _sg(j["score"], 0.3)
        parts.append(f"KP ({ev.replace('_', ' ')}): cusp sub-lord {j['cusp_sub_lord']}, {j['verdict']}")
    else:
        parts.append("KP has no event rule for this area")
    ck = x.d.get("chara"); jm = J.jaimini(x.c["ch"], x.b.utc(), x.on)
    if ck and ck in x.c["chara"]:
        p = x.c["chara"][ck]; parts.append(f"Jaimini: {ck} is {x.place(p)}"); lean = lean or (-1 if x.P[p]["house"] in TRIK else 1)
    parts.append(f"Jaimini karakamsa {jm['karakamsa']}")
    lk = lal_kitab_chart(x.c["ch"])["houses"]
    parts.append(f"Lal Kitab house {x.h}: {', '.join(lk.get(str(x.h)) or lk.get(x.h) or []) or 'empty'}")
    return _row(lean, "KP" if ev else "Jaimini", "; ".join(parts) + ".")


def c_yearly_chart(x):
    import annual as AN
    y = int(x.on[:4]); v = AN.year_view(x.b, y)
    if v["return_moment_local"][:10] > x.on:
        v = AN.year_view(x.b, y - 1)
    yl, m = v["year_lord"], v["muntha_house"]; h = v["planets"][yl]["house"]
    lean = _sg((1 if m in (9, 10, 11, 1, 2, 3, 5) else -1 if m in (4, 6, 7, 8, 12) else 0) + (-1 if h in TRIK else 1), 1)   # Jyotish Navneet p.137-138
    mu = next((z for z in v["mudda_dasha"] if z["start"] <= x.on < z["end"]), None)
    return _row(lean, "year chart", f"Year from {v['return_moment_local'][:10]}: lagna {v['varsha_lagna']}, Muntha in house {m}, year lord {yl} in house {h}"
                + (f"; {mu['lord']}'s turn to {mu['end']}" if mu else "") + ".", muntha=m, year_lord=yl)


def c_second_dasha(x):
    import annual as AN, jaimini as J
    ps = AN.yogini_dasha(x.pl["Moon"]["longitude"], x.b.utc(), x.on)["periods"]
    p = next(z for z in ps if z["start"] <= x.on < z["end"]) if any(z["start"] <= x.on < z["end"] for z in ps) else ps[-1]
    cd = J.jaimini(x.c["ch"], x.b.utc(), x.on)["chara_dasha_now"]
    hh = (SIGNS.index(cd["sign"]) - x.c["asc"]) % 12 + 1 if cd else None
    return _row(YOGINI[p["yogini"]], "yogini", f"Yogini: {p['yogini']} ({p['lord']}) to {p['end']}" + (f"; Chara: {cd['sign']}, house {hh}, to {cd['end']}" if cd else "") + ".")


def c_finer_condition(x):
    import bk_avastha as BK, chart_facts as CF
    ps = list(dict.fromkeys([x.lord] + ([x.kar] if x.kar else [])))
    edge = [f"{p} at {x.c['lons'][p] % 30:.1f} degrees" for p in ps if not 1 <= x.c["lons"][p] % 30 <= 29]
    five = ("Mars", "Mercury", "Jupiter", "Venus", "Saturn"); L = x.c["lons"]
    war = [f"{p} and {q}" for i, p in enumerate(five) for q in five[i + 1:] if abs((L[p] - L[q] + 180) % 360 - 180) < 1]
    g = CF.facts(x.b, "gulika mandi upagraha", x.on)["lines"]
    li = [l["en"] for l in CF.facts(x.b, "avastha", x.on)["lines"] if l["en"].split(":")[0] in ps]
    md = BK.garvitadi_bk(x.c["ch"]).get("moods", {}).get(x.lord, [])
    own = next((l for l in li if l.startswith(x.lord)), "").lower()
    lean = -1 if any(e.startswith(x.lord) for e in edge) or "mrita" in own else 1 if "yuva" in own else 0
    return _row(lean, x.lord, " ".join(li) + f" Sign edge: {', '.join(edge) or 'none'}. Planetary war: {', '.join(war) or 'none'}. " + (g[0]["en"] if g else "")
                + (f" {x.lord}'s mood states: {', '.join(md)}." if md else ""), war=war, edge=edge)


@functools.lru_cache(maxsize=256)
def _mu(bk, ev, on, live):
    import muhurta as MU
    b = BirthData(*bk); lat, lon, tz = live or (b.lat, b.lon, b.tz_hours); st = datetime.fromisoformat(on).replace(hour=12)
    if ev == "debt_repay":
        return [(d["date"], d["vara"], d.get("window")) for d in MU.debt_repay_days(b, st, 90, 3, lat, lon, tz)["dates"]], []
    r = MU.find_muhurta(ev, [b], st, 90, lat, lon, tz, 3)
    return [(d["date"], d["vara"], (d.get("windows") or [None])[0]) for d in r["dates"]], [(d["date"], d["vara"], d["only_issue"]) for d in r.get("second_best_dates", [])[:2]]


def _bk(b):
    return (b.year, b.month, b.day, b.hour, b.minute, b.tz_hours, b.lat, b.lon)


def c_muhurta(x, live=None):
    import muhurta as MU
    ev = (MU.TASK_OF.get(x.area) or (None,))[0] or EVENT_OF.get(x.area) or "study_start"
    set_ev = x.area in MU.TASK_OF or bool(EVENT_OF.get(x.area))
    good, near = _mu(_bk(x.b), ev, x.on, tuple(live[:3]) if live else None)
    name = ev.replace("_", " ")
    txt = f"Next 90 days, {name}: " + ("; ".join(f"{d} ({v}{', ' + w if w else ''})" for d, v, w in good) if good else
                                       "no fully clean day" + (f"; nearest {', '.join(f'{d} ({v}, only issue {w})' for d, v, w in near)}" if near else "")) + "."
    return _row(0, None, txt + ("" if set_ev else " This area has no start event of its own, so days to begin learning or a new habit are shown."), event=ev, dates=[d for d, _, _ in good])


# ---------------------------------------------------------------- reality check (18)
@functools.lru_cache(maxsize=1)
def _base():
    return json.load(open(BASE_FILE))


def build_base(n=1000, seed=22):
    """house scores (analysis.analyse) of n random births, 1950-2010, India: 5% steps per house"""
    import random
    from analysis import analyse
    R = random.Random(seed); S = {h: [] for h in range(1, 13)}
    for _ in range(n):
        t = datetime(1950, 1, 1) + timedelta(minutes=R.randrange(60 * 365 * 1440))
        for h in analyse(BirthData(t.year, t.month, t.day, t.hour, t.minute, 5.5, R.uniform(9, 33), R.uniform(70, 92)), "2027-01-01")["houses"]:
            S[h["house"]].append(h["score"])
    json.dump({"n": n, "seed": seed, "what": "house score of random charts at 0, 5, ... 100 percent",
               "q": {str(h): [round(sorted(v)[min(n - 1, int(k * n / 20))], 3) for k in range(21)] for h, v in S.items()}}, open(BASE_FILE, "w"), indent=0)


def c_reality(x, rows, events=None):
    flips = {}
    for m in (-15, 15):
        t = datetime(x.b.year, x.b.month, x.b.day, x.b.hour, x.b.minute) + timedelta(minutes=m)
        y = Ctx(BirthData(t.year, t.month, t.day, t.hour, t.minute, x.b.tz_hours, x.b.lat, x.b.lon), x.on, x.area)
        flips[m] = [k for k, _ in CHECKS if k in FN and k not in ("transits",) and FN[k](y)["lean"] != rows[k]["lean"]]
    q = _base()["q"][str(x.h)]; sc = x.H[x.h]["score"]; pc = 5 * sum(sc > v for v in q[1:])
    f = sorted({k for v in flips.values() for k in v}); nm = dict(CHECKS)
    return _row(1 if pc >= 70 else -1 if pc <= 30 else 0, f"house {x.h}", f"House {x.h} scores better than about {pc}% of random charts. Birth time 15 minutes earlier or later changes: "
                + (", ".join(nm[k].lower() for k in f) or "no check") + ". " + (f"Past events given: {events}." if events else "Needs the person's past events to compare."),
                percentile=pc, flips=flips, events_given=bool(events))


FN = {k: globals()["c_" + k] for k, _ in CHECKS if k not in ("reality", "muhurta")}


def run(b: BirthData, on: str, area: str = "general", live=None, events: str | None = None, other: BirthData | None = None) -> dict:
    """All 22 checks for one life area. other = the other person's birth, only when the question is about them."""
    if area not in DM.DOMAINS:
        raise ValueError(f"unknown area: {area}")
    on = on[:10]; rows, x = {}, Ctx(b, on, area)
    steps = dict(FN, muhurta=lambda y: c_muhurta(y, live))
    for k, _ in CHECKS:
        if k == "reality":
            continue
        try:
            rows[k] = steps[k](x)
        except Exception as e:  # noqa: BLE001  a broken check is shown, never hidden
            rows[k] = {"status": "failed", "lean": 0, "rests_on": None, "result": f"{type(e).__name__}: {e}", "data": {}}
    try:
        rows["reality"] = c_reality(x, rows, events)
    except Exception as e:  # noqa: BLE001
        rows["reality"] = {"status": "failed", "lean": 0, "rests_on": None, "result": f"{type(e).__name__}: {e}", "data": {}}
    checks = [dict(no=i, key=k, name=n, **rows[k]) for i, (k, n) in enumerate(CHECKS, 1)]
    by = {}
    for c in checks:
        if c["lean"]:
            by.setdefault(c["rests_on"], []).append(c["lean"])
    once = [_sg(sum(v), 1) for v in by.values()]
    out = {"version": "full-check 1", "on": on, "area": area, "area_en": x.d["en"], "house": x.h, "lord": x.lord, "checks": checks,
           "done": sum(c["status"] == "done" for c in checks), "of": N, "failed": [c["key"] for c in checks if c["status"] != "done"],
           "tally": {"for": once.count(1), "against": once.count(-1), "split": once.count(0), "note": "checks resting on the same planet count once"},
           "depends_on_birth_time": sorted({k for v in rows["reality"]["data"].get("flips", {}).values() for k in v}),
           "reads_as": "strength to handle it, not freedom from it" if area in HARD_AREA else "support for the area",
           "needs_input": [] if events else ["past events of the person"]}
    out["complete"] = out["done"] == N
    out["lean"] = _sg(out["tally"]["for"] - out["tally"]["against"], 3)        # a clear majority only
    if other:
        o = run(other, on, area, live)
        out["other_person"] = {k: o[k] for k in ("checks", "done", "of", "failed", "tally", "lean", "complete")}
    return out


@functools.lru_cache(maxsize=64)
def _run_cached(bk, on, area, live, obk):
    return run(BirthData(*bk), on, area, live, other=BirthData(*obk) if obk else None)


def for_question(b, on, areas, live=None, other=None) -> dict:
    """the checks for the areas a question is about (the whole chart when it names none)"""
    lv = tuple(live[:3]) if live else None
    ar = [a for a in areas if a in DM.DOMAINS][:2] or ["general"]
    A = {a: _run_cached(_bk(b), on, a, lv, _bk(other) if other else None) for a in ar}
    return {"version": "full-check 1", "on": on, "private": True, "areas": A, "complete": all(v["complete"] for v in A.values()),
            "failed": {a: v["failed"] for a, v in A.items() if v["failed"]}}


def clash(fc: dict, final: float) -> bool:
    """the engine's own verdict for the area and the clear majority of the checks point opposite ways"""
    return fc["area"] not in HARD_AREA and bool(fc["lean"]) and abs(final) >= 0.05 and (final > 0) != (fc["lean"] > 0)


def for_report(b: BirthData, on, areas=REPORT_AREAS, live=None, events=None) -> dict:
    """the 22 checks for every area a report covers; gate it with require()"""
    on = on if isinstance(on, str) else on.date().isoformat()
    A = {a: run(b, on, a, live, events) for a in dict.fromkeys(areas) if a in DM.DOMAINS}
    return {"version": "full-check 1", "on": on[:10], "private": True, "areas": A, "complete": bool(A) and all(v["complete"] for v in A.values()),
            "failed": {a: v["failed"] for a, v in A.items() if v["failed"]}}


def require(fr: dict) -> dict:
    """gate: no report is written unless all 22 checks ran for every area"""
    ok = bool(fr) and fr.get("complete") and all(len(v["checks"]) == N for v in fr["areas"].values())
    if not ok:
        raise SystemExit(f"refused: the {N} checks did not all run: {(fr or {}).get('failed') or 'no full check'}")
    return fr


LEAN = {1: "supports", -1: "against", 0: "mixed / info"}


def to_md(fc: dict) -> str:
    t = fc["tally"]
    L = [f"### {fc['area_en']}: {fc['done']} of {fc['of']} checks done", "",
         f"Facts for: {t['for']}, against: {t['against']}, split: {t['split']} ({t['note']}). A for means {fc['reads_as']}.", "", "| # | Check | Lean | What it shows |", "|---|---|---|---|"]
    L += [f"| {c['no']} | {c['name']} | {LEAN[c['lean']] if c['status'] == 'done' else 'FAILED'} | {c['result'].replace('|', '/')} |" for c in fc["checks"]]
    return "\n".join(L + ["", "Still needed: " + ", ".join(fc["needs_input"]) + "." if fc["needs_input"] else ""]) + "\n"


def write_sheet(fr: dict, out_path: str) -> str:
    """the private sheet beside a report: <report>.22-checks.md"""
    p = os.path.splitext(out_path)[0] + ".22-checks.md"
    with open(p, "w") as f:
        f.write(f"# The {N} checks behind this report (private, not for the client)\n\nDate read: {fr['on']}\n\n" + "\n".join(to_md(v) for v in fr["areas"].values()))
    return p


def main(argv=None):
    if "--build-base" in (argv or sys.argv[1:]):
        return build_base()
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True); ap.add_argument("--time", required=True)
    ap.add_argument("--lat", type=float, required=True); ap.add_argument("--lon", type=float, required=True); ap.add_argument("--tz", type=float, default=5.5)
    ap.add_argument("--area", action="append", help="life area key (rules/domains.json); repeat for more"); ap.add_argument("--today"); ap.add_argument("--events")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    y, m, d = map(int, a.date.split("-")); hh, mm = map(int, a.time.split(":"))
    fr = for_report(BirthData(y, m, d, hh, mm, a.tz, a.lat, a.lon), a.today or datetime.now().date().isoformat(), a.area or ["general"], events=a.events)
    print(json.dumps(fr, ensure_ascii=False, indent=1, default=str) if a.json else "\n".join(to_md(v) for v in fr["areas"].values()))
    require(fr)


if __name__ == "__main__":
    main()
