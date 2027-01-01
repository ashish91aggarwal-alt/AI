"""One way of work, 50 years, date by date. Every sentence comes from a named rule.

    python3 path_report.py --date YYYY-MM-DD --time HH:MM --lat .. --lon .. --tz 5.5 \
        --pack /tmp/work/pack.json --plan /tmp/work/plan_ops.json --today YYYY-MM-DD --out /tmp/work/ops.content.json

Then:  python3 checks.py --profile path ops.content.json pack.json decl.json
       python3 design.py ops.content.json pack.json "Operations 50-Year Plan <Name>.pdf"

Owner's rules for this report:
- 14 Dec 2026: no suggestion that is not evident from the engine. Every sentence is made through
  rules/path_rules.py Trace.say(rule_id, text); the gate fails any word that no rule made. So the plan file holds
  no text of its own (no headline, flow, stage "what" or readings file) and the session writes no readings.
- 11 Dec 2026: no rupee forecasts; no planet-by-planet page; health as body area + test, never an illness forecast;
  everything by date.

plan.json (client file, outside the repo): {"path": "ops", "name": "..", "details": "Born .., .., .. · Libra lagna"}
"""
from __future__ import annotations
import argparse, json, os, re, sys
from datetime import datetime, timedelta
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "astro-engine", "engine"))
sys.path.insert(0, os.path.join(HERE, "..", "astro-engine", "rules"))
import swisseph as swe
from chart import BirthData, vedic_chart, vimshottari, SIGNS, SIGN_LORD, _planet_longitudes
from timeline import Person
from path_rules import Trace, RULES

FREE_TEXT_KEYS = ("headline", "flow", "readings_file", "stages", "readings")   # owner 14 Dec: no hand-written lines
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
KEY_HOUSES, AREA_W, PATHWORD = {}, {}, {}
# every line of the career_fit catalogue (audit part 2): the same houses and areas for every line, so no line is
# favoured by its table. A convention, not a classical rule.
from life_path import ALIAS as LP_ALIAS, PROF as LP_PROF
# part 3: property lines no longer get the 4th house and a property weight of their own (that was an occupation-specific
# asset reading); home and property are read for everyone in the money and property pages.
for _k in LP_PROF:
    KEY_HOUSES.setdefault(_k, {10, 11, 2, 6, 7})
    AREA_W.setdefault(_k, {"career_job": .4, "money_debt": .3, "business_loss": .3})
    PATHWORD.setdefault(_k, LP_PROF[_k]["name"].split(",")[0].lower() + " work")
# old plan keys (ops, property, accounts...) read exactly as the catalogue line they stand for: before audit part 2 they
# carried hand-set houses and weights of their own (review finding), which favoured those lines' timing.
for _old, _new in LP_ALIAS.items():
    KEY_HOUSES[_old], AREA_W[_old], PATHWORD[_old] = KEY_HOUSES[_new], AREA_W[_new], PATHWORD[_new]
# BPHS house significations, in plain words (rule BPHS.house)
YOUR = {1: "you yourself: your health, energy and name", 2: "your earnings, savings and family money", 3: "your own effort, selling and short trips",
        4: "your home, property, land and vehicles", 5: "your plans, deals and children", 6: "debts, service jobs and competitors",
        7: "clients, partners and contracts", 8: "sudden changes and other people's money (loans, insurance, inheritance)",
        9: "luck, bosses, mentors and long trips", 10: "your career and position at work", 11: "your income, gains and network of contacts",
        12: "your spending, foreign links and rest"}
SHORT = {1: "your health and name", 2: "your earnings and savings", 3: "your effort and selling", 4: "your home and property",
         5: "your plans and children", 6: "debts and competitors", 7: "clients and partners", 8: "sudden changes and loans",
         9: "luck and bosses", 10: "your career", 11: "your income and contacts", 12: "your spending and foreign links"}
# Gochara (rule GOCHARA.lagna): good houses per slow planet, and what happens elsewhere
GOOD_H = {"Saturn": {3, 6, 11}, "Rahu": {3, 6, 11}, "Jupiter": {2, 5, 7, 9, 11}}
ELSE = {"Saturn": "these matters slow down and need patience", "Jupiter": "these matters get less support than usual",
        "Rahu": "these matters can take sudden or confusing turns"}
SADE = {12: "first part of Sade Sati", 1: "middle part of Sade Sati", 2: "last part of Sade Sati", 4: "Saturn 4th from your Moon", 8: "Saturn 8th from your Moon"}
# Body parts (rule BODY.karaka) and the test that checks each (rule OWNER.health_test)
BODY = {"Sun": ("heart, eyes and blood pressure", ["blood pressure", "eye test"]),
        "Moon": ("sleep, mood and body fluids", ["sleep hours", "thyroid (TSH)"]),
        "Mars": ("blood pressure, blood and inflammation", ["blood pressure", "blood count (CBC)"]),
        "Mercury": ("skin, nerves and digestion", ["vitamin B12", "skin check"]),
        "Jupiter": ("liver, weight and sugar", ["liver test (LFT)", "sugar (HbA1c)", "cholesterol (lipid profile)"]),
        "Venus": ("kidneys, urine and sugar", ["kidney test (creatinine)", "urine test", "sugar (HbA1c)"]),
        "Saturn": ("joints, knees, teeth and back", ["vitamin D", "dental check", "back and knee care"]),
        "Rahu": ("allergies and stress", ["allergy history", "a counsellor if stress builds"]),
        "Ketu": ("skin and small cuts or injuries", ["tetanus shot up to date", "skin check"])}
SIGN_BODY = ["head", "face and throat", "shoulders, arms and lungs", "chest and stomach", "heart and spine", "intestines and digestion",
             "kidneys and lower back", "bladder and private parts", "hips, thighs and liver", "knees and bones", "calves and circulation", "feet and sleep"]
STARS = {1: "one of the hardest times of your life for this work", 2: "a slow time for this work", 3: "an average time for this work",
         4: "a good time for this work", 5: "one of the best times of your life for this work"}


def ORDW(n): return f"{n}" + ("th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th"))
def joinand(xs): return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]
def d(s): return datetime.fromisoformat(s[:10])
def fmt(t): return f"{t.day} {MON[t.month - 1]} {t.year}"
def mfmt(y, m): return f"{MON[m - 1]} {y}"
def band(p): return "good" if p >= 67 else "mixed" if p >= 34 else "hard"
def score5(p): return 1 + min(4, int(p // 20))


def ingresses(start: int, end: int, tz=5.5):
    out, prev = [], None
    t = datetime(start, 1, 1)
    while t.year <= end:
        jd = swe.julday(t.year, t.month, t.day, 12 - tz)
        L = _planet_longitudes(jd, swe.SIDM_LAHIRI, False)
        cur = {p: int(L[p][0] // 30) for p in ("Saturn", "Jupiter", "Rahu")}
        if prev:
            for p in cur:
                if cur[p] != prev[p]:
                    back = (p != "Rahu" and (cur[p] - prev[p]) % 12 == 11) or (p == "Rahu" and (cur[p] - prev[p]) % 12 == 1)
                    out.append({"date": t, "planet": p, "sign": cur[p], "back": back})
        prev = cur; t += timedelta(days=1)
    return out


def build(b: BirthData, pack: dict, plan: dict, today: str) -> dict:
    bad = [k for k in FREE_TEXT_KEYS if k in plan]
    if bad:
        raise SystemExit(f"refused: plan holds hand-written text {bad}. Owner, 14 Dec 2026: every line must come from an engine rule.")
    T = Trace(); S = T.say
    path = plan["path"]; PW = PATHWORD.get(path, "work")
    v = vedic_chart(b)
    P = {p["name"]: p for p in v["planets"]}
    asc = SIGNS.index(v["lagna"]["sign"]); moon_s = int(P["Moon"]["longitude"] // 30)
    house = {n: (int(p["longitude"] // 30) - asc) % 12 + 1 for n, p in P.items()}
    rules = {n: [h for h in range(1, 13) if SIGN_LORD[(asc + h - 1) % 12] == n] for n in P}
    birth = b.utc().replace(tzinfo=None)
    t0 = datetime.fromisoformat(today); Y0 = t0.year + (1 if t0.month >= 12 else 0); Y1 = Y0 + 49
    by = b.year
    def age(t): return t.year - by - (1 if (t.month, t.day) < (b.month, b.day) else 0)
    # ---- monthly scores against the person's own 50 years (rule ENG.work_score)
    per = Person(b, today)
    months = [(y, m) for y in range(Y0, Y1 + 1) for m in range(1, 13)]
    areas = sorted(set(AREA_W[path]) | {"health", "family_peace", "money_debt", "mental_peace"})
    raw = {a: [per.score(a, datetime(y, m, 15))[1] for y, m in months] for a in areas}
    def pct(vals): s = sorted(vals); return [100 * sum(1 for x in s if x <= v_) / len(s) for v_ in vals]
    P_ = {a: pct(raw[a]) for a in areas}
    lpk = LP_ALIAS.get(path, path)     # old path keys (ops, property) map to catalogue lines
    lp = {r["year"]: r["score"] for r in pack["life_path"]["years"][lpk]}
    lp_m = pct([lp.get(y, 50) for y, m in months])
    combo = [0.5 * lp_m[i] + 0.5 * sum(w * P_[a][i] for a, w in AREA_W[path].items()) for i in range(len(months))]
    work = pct(combo)
    idx = {ym: i for i, ym in enumerate(months)}
    vd0 = vimshottari(P["Moon"]["longitude"], birth, levels=1)
    md_of = [next((m["lord"] for m in vd0["mahadashas"] if d(m["start"]) <= datetime(y, mm, 15) < d(m["end"])), "") for y, mm in months]
    rel = [0.0] * len(months)
    for L_ in set(md_of):
        ii_ = [i for i, x in enumerate(md_of) if x == L_]
        for i, v_ in zip(ii_, pct([combo[i] for i in ii_])): rel[i] = v_
    def span_idx(a, z): return [idx[(y, m)] for (y, m) in months if datetime(y, m, 15) >= a and datetime(y, m, 1) < z]
    def avg(arr, ii): return sum(arr[i] for i in ii) / len(ii) if ii else 50
    yp = {r["year"]: dict(r) for r in pack["year_plan"]}
    CAREFUL = ("Sade Sati", "8th from Moon", "4th from Moon", "Sankata")
    def _careful(y): return any(any(k in x for k in CAREFUL) for x in (yp.get(y) or {}).get("flags", []))
    for y_, r_ in yp.items():
        if r_.get("property_months") and (_careful(y_) or y_ - by >= 75): r_["property_months"] = []
    from analysis import aspects_of
    def links(l): return set(rules.get(l) or []) | {house[l]} | {(sg - asc) % 12 + 1 for sg in aspects_of(l, int(P[l]["longitude"] // 30))}

    # ---- chart sentences
    def lord_line(lord):
        """BPHS.dasha_lord + BPHS.dignity: what a period lord looks after and where it sits, in this chart."""
        r = rules.get(lord) or []
        if not r:
            disp = SIGN_LORD[int(P[lord]["longitude"] // 30)]
            look = S("BPHS.dasha_lord", f"{lord} has no house of its own and works through {disp}, which looks after {joinand([SHORT[h] for h in rules.get(disp, [])])}.")
        else:
            look = S("BPHS.dasha_lord", f"In your chart {lord} looks after {joinand([SHORT[h] for h in r])}.")
        dig = P[lord].get("dignity") or ""
        st = {"debilitated": "It is weak and sits", "exalted": "It is at its strongest and sits", "own": "It is strong and sits"}.get(dig, "It sits")
        sit = S("BPHS.dignity" if dig in ("debilitated", "exalted", "own") else "BPHS.dasha_lord", f"{st} with {SHORT[house[lord]]}.")
        lk = sorted(links(lord) & KEY_HOUSES[path], key=lambda h: (h not in (set(r) | {house[lord]}), h))
        tie = S("BPHS.dasha_lord", f"For your {PW} this period works on {joinand([SHORT[h] for h in lk[:2]])}." if lk
                else f"It has little direct link to your {PW}.")
        return " ".join([look, sit, tie])
    def job_or_own(lord):
        """SIG.service_trade: 6th = service, 7th = own trade or partners."""
        L = links(lord)
        if lord in ("Rahu", "Ketu"):
            L |= links(SIGN_LORD[int(P[lord]["longitude"] // 30)])
        if 6 in L and 7 not in L: return "job", S("SIG.service_trade", f"{lord} is linked to the house of service and not to the house of trade: the chart favours a job in this period.")
        if 7 in L and 6 not in L: return "own", S("SIG.service_trade", f"{lord} is linked to the house of trade and partners and not to the house of service: the chart favours your own work or a partnership in this period.")
        return "either", S("SIG.service_trade", f"{lord} is linked to {'both the house of service and the house of trade' if 6 in L else 'neither the house of service nor the house of trade'}: the chart does not choose between a job and your own work in this period.")
    BAND_DO = {"good": f"Good time to start or expand your {PW}.", "mixed": f"Keep your {PW} going as it is; expand in a better period.",
               "hard": f"Start nothing new in your {PW}; no new loan and no switch."}
    def do_line(bd): return S("ENG.band_action", BAND_DO[bd])
    def flags_in(a, z):
        f = set()
        for y in range(a.year, z.year + 1):
            for x in (yp.get(y) or {}).get("flags", []):
                if any(k in x for k in CAREFUL): f.add(x.split(" (")[0])
        return sorted(f)
    PLAIN = {"Sade Sati": "Sade Sati (Saturn over your Moon)", "Saturn 8th from Moon": "Saturn 8th from your Moon",
             "Saturn 4th from Moon": "Saturn 4th from your Moon", "Yogini Sankata": "a crisis year in the Yogini cycle"}
    def careful_line(fl):
        if not fl: return ""
        rule = "YOGINI.sankata" if all("Sankata" in f for f in fl) else "GOCHARA.moon"
        return S(rule, f"Careful time ({', '.join(PLAIN.get(f, f) for f in fl)}): no big purchase and no new loan.")
    def best_months(ii, n=3):
        s = sorted(ii, key=lambda i: work[i], reverse=True)[:n]
        return ", ".join(mfmt(*months[i]) for i in sorted(s))
    def outlook(p_all):
        q = score5(p_all)
        return S("ENG.work_score", f"{q} out of 5: {STARS[q]}.")

    # ---- periods
    vd = vimshottari(P["Moon"]["longitude"], birth, levels=3)
    T0, T1 = datetime(Y0, 1, 1), datetime(Y1 + 1, 1, 1)
    ads = []
    for md in vd["mahadashas"]:
        for ad in md["sub"]:
            a, z = d(ad["start"]), d(ad["end"])
            if z <= T0 or a >= T1: continue
            ads.append((md["lord"], ad["lord"], max(a, T0), min(z, T1)))
    mds = [(m["lord"], max(d(m["start"]), T0), min(d(m["end"]), T1)) for m in vd["mahadashas"] if d(m["end"]) > T0 and d(m["start"]) < T1]
    ad_info = []
    for md, ad, a, z in ads:
        ii = span_idx(a, z); ad_info.append((md, ad, a, z, ii, band(avg(work, ii)), band(avg(rel, ii))))
    md_rows, moves = [], []
    for l, a, z in mds:
        ii = span_idx(a, z)
        kind, jo = job_or_own(l)
        md_rows.append([f"<b>{fmt(a)}</b> to {fmt(z)}", f"{age(a)} to {age(z)}", f"<b>{l}</b>", lord_line(l) + " " + jo, outlook(avg(work, ii))])
        good = [i for i in ii if work[i] >= 67]
        moves.append([f"<b>{fmt(a)}</b> to {fmt(z)}", f"<b>{l}</b>", jo,
                      mfmt(*months[good[0]]) if good else S("ENG.work_score", "None in your top third."), best_months(ii, 4) if ii else "-"])
    # ---- slow-planet transits (GOCHARA.lagna, GOCHARA.moon)
    WIN = []
    evs = ingresses(Y0, Y1)
    L0 = _planet_longitudes(swe.julday(Y0, 1, 1, 6.5), swe.SIDM_LAHIRI, False)
    for pl in ("Saturn", "Jupiter", "Rahu"):
        es = [{"date": T0, "planet": pl, "sign": int(L0[pl][0] // 30), "back": False}] + [e for e in evs if e["planet"] == pl]
        for k, e in enumerate(es):
            end = es[k + 1]["date"] if k + 1 < len(es) else T1
            WIN.append((e["date"], end, pl, (e["sign"] - asc) % 12 + 1, (e["sign"] - moon_s) % 12 + 1, e["back"]))
    WIN.sort(key=lambda w: w[0])
    def slow_line(pl, hl):
        return S("GOCHARA.lagna", f"{pl} in the part of your chart for {SHORT[hl]}: " + ("a supportive time for these matters." if hl in GOOD_H[pl] else ELSE[pl] + "."))
    def slow_at(t):
        out = []
        for pl in ("Saturn", "Jupiter", "Rahu"):
            w = [x for x in WIN if x[2] == pl and x[0] <= t]
            if w: out.append(slow_line(pl, w[-1][3]))
        return out
    # ---- remedies (ENG.balance, REM.universe, VASTU.zone16)
    from remedy_universe import PLANET as RU, NAKSHATRA, ZONE_REMEDY, NAVAGRAHA_STOTRA, nakshatra_mantra
    import problem_reading as PRD, balance as BAL
    from domain_model import DOMAINS as _DM
    from vastu16 import PLANET_ZONE, MAIN, degrees
    _ks = [k for k in _DM if any(w in k for w in ("career", "debt", "money", "business", "saving"))]
    _ctx = PRD._context(b, t0.date().isoformat())
    DEC = BAL.decide(_ctx, {k: PRD.domain_reading(b, k, t0, None, _ctx) for k in _ks}, "", t0, None, b)
    def rem_line(l):
        dd = DEC.get(l) or {"action": "protect", "prayer_ok": False, "daan_ok": False}; r = RU[l]
        if not dd["prayer_ok"]:
            return S("ENG.balance", f"{l}: close to enough already; no extra remedy, only steady conduct.") + " " + S("REM.universe", f"Seva for {l}: {r['seva'].split(',')[0]}.")
        t = S("ENG.balance", f"{l}: {'build up' if dd['action'] == 'strengthen' else 'calm down'}.") + " " + S("REM.universe", f"{r['stotra'].split(';')[0]} on {r['day']}.")
        t += " " + (S("ENG.balance", f"Give {r['daan'].split(',')[0]} on {r['day']}.") if dd["daan_ok"]
                    else S("ENG.balance", "Do not give away its things: that would weaken a planet you need."))
        vz = PLANET_ZONE.get(l)
        if vz and dd.get("action") == "strengthen":
            t += " " + S("VASTU.zone16", f"Home: {MAIN[vz[0]]} ({degrees(vz[0])}): {(vz[1] or '').split('. ')[0].rstrip('.')}.")
        return t
    # ---- money (ENG.money_role, MONEY.channels)
    from money_map import money_pages, LEAK_VIA
    # ---- timeline: one row per sub-period
    tl = []
    for md, ad, a, z, ii, bd, rb in ad_info:
        fl = flags_in(a, z)
        run = [f"<b>{md} / {ad}</b> period"] + slow_at(a + (z - a) / 3)
        s_w = score5(avg(work, ii)); s_m = score5(sum((P_["money_debt"][i] + work[i]) / 2 for i in ii) / len(ii)) if ii else 3
        expect = S("ENG.work_score", f"Work {s_w}/5, money {s_m}/5.") + " " + lord_line(ad)
        do = [do_line(bd)]
        kind, jo = job_or_own(ad)
        if kind != "either": do.append(jo)
        dont = []
        if fl: dont.append(careful_line(fl))
        h = house.get(ad, 0)
        if h in (6, 8, 12) or set(rules.get(ad, [])) & {6, 8, 12}:
            lh = h if h in LEAK_VIA and h in (6, 8, 12) else min(set(rules.get(ad, [])) & {6, 8, 12})
            dont.append(S("MONEY.channels", f"{ad} is linked to a house of loss: extra spending goes to {LEAK_VIA[lh]}."))
        if not dont: dont.append(S("REPORT.explain", "No extra caution from the chart."))
        tl.append([f"<b>{fmt(a)}</b> to {fmt(z)}<br>age {age(a)}", "<br>".join(run), expect, " ".join(do), " ".join(dont), rem_line(ad)])
    # ---- health (ENG.health, BODY.karaka, OWNER.health_test)
    def health_planets(l):
        return [l] if (set(rules.get(l, [])) & {1, 6, 8} or P[l].get("dignity") == "debilitated" or house[l] in (6, 8, 12) or l in ("Rahu", "Ketu")) else []
    themes = {}
    for md, ad, a, z, ii, bd, rb in ad_info:
        if band(100 - avg(P_["health"], ii)) != "good": continue
        l = (health_planets(ad) or [md])[0]
        ar = [BODY[l][0]] + ([SIGN_BODY[int(P[l]['longitude'] // 30)]] if l not in ("Rahu", "Ketu") else [])
        if l not in themes:
            themes[l] = [S("BODY.karaka", f"{joinand(list(dict.fromkeys(ar)))}."), S("OWNER.health_test", ", ".join(BODY[l][1][:3]) + "."), []]
        themes[l][2].append(f"{MON[a.month - 1]} {a.year}")
    hrows = [[f"<b>{l}</b>", area, tests, ", ".join(ps)] for l, (area, tests, ps) in themes.items()]
    # ---- family and child dates
    fam = []
    for y in range(Y0, Y1 + 1):
        for c in (yp.get(y) or {}).get("child", []):
            if "fund" in c: continue   # saving advice, not a calendar fact
            fam.append([str(y), "Your child", S("ENG.year_plan", c[0].upper() + c[1:] + ".")])
    for md, ad, a, z, ii, bd, rb in ad_info:
        fb = band(avg(P_["family_peace"], ii))
        if fb == "good": fam.append([f"{fmt(a)} to {fmt(z)}", "Family", S("ENG.family", "Easier family time.")])
        if fb == "hard": fam.append([f"{fmt(a)} to {fmt(z)}", "Family", S("ENG.family", "Family matters need more time.")])
    fam.sort(key=lambda r: int(r[0][-4:]))
    buy = []
    for y in range(Y0, Y1 + 1):
        r = yp.get(y) or {}
        if r.get("property_months"):
            buy.append([str(y), ", ".join(MON[m - 1] for m in r["property_months"]), S("ENG.year_plan", "Buying months.")])
    band_row = next((x for x in pack["bands"] if x["key"] == LP_ALIAS.get(path, path)), {})
    name = {"ops": "Operations", "property": "Property", "accounts": "Accounts"}.get(path) or LP_PROF[LP_ALIAS.get(path, path)]["name"].split(",")[0]
    goods = sorted([x for x in ad_info if x[5] == "good"], key=lambda x: -avg(work, x[4]))[:3]
    hards = sorted([x for x in ad_info if x[5] == "hard"], key=lambda x: avg(work, x[4]))[:3]
    def per_line(x, care):
        md, ad, a, z, ii = x[:5]
        fl = flags_in(a, z) if care else []
        return f"<b>{fmt(a)} to {fmt(z)}</b> ({md} / {ad}, {score5(avg(work, ii))} out of 5)" + (" " + careful_line(fl) if fl else "")
    lead = S("ENG.work_score", f"In the chart test, {PW} is rated {band_row.get('verdict', '')}; this {band_row.get('stability', '')}." + (f" It is read on {band_row['read_on']} only, so this is not a full fit." if band_row.get("scope") in ("partial", "thin") else ""))
    if band_row.get("base_good_pct") is not None:   # the line's own base rate, so it is not read as this chart's message
        lead += " " + S("ENG.work_score", f"For comparison, this kind of work is rated good in {band_row['base_good_pct']}% of random charts.")
    pages = [
        {"kick": "The answer", "title": f"{name}: your 50 years, period by period", "lead": lead,
         "blocks": [{"type": "table", "head": ["Main period", "Lord", "Job or own work (chart)", "First good month", "Best months"],
                     "widths": [130, 60, None, 80, 130], "font": 8.6, "rows": moves},
                    {"type": "cards", "cols": 2, "items": [
                        {"h": "Best periods for this work", "color": "green", "body": "<br>".join(per_line(x, True) for x in goods) or "-"},
                        {"h": "Hardest periods for this work", "color": "bad", "body": "<br>".join(per_line(x, False) for x in hards) or "-"}]},
                    {"type": "note", "text": S("REPORT.explain", "Every line in this report comes from a named rule of the engine; the last page lists each rule and its source. Each period gets one score out of 5 for this work, against all the periods of your own next 50 years: 5 is one of your best times, 1 one of your hardest.") + " " + S("OWNER.no_rupees", "No rupee amounts: a chart shows the channels and the timing, not the size.")}]},
        {"kick": "Big periods", "title": "The main periods of the next 50 years",
         "blocks": [{"type": "table", "head": ["Dates", "Age", "Period", "What this period means for you", "Score for this work"], "widths": [110, 50, 55, None, 80], "rows": md_rows}]}]
    for k in range(0, len(tl), 3):
        pages.append({"kick": "Timeline", "title": f"{tl[k][0].split('</b>')[0][3:]} onwards" + (" (cont.)" if k else ""),
                      "lead": "" if k else S("REPORT.explain", "One row per period: what is running, what to expect, what to do, what not to do, and the remedy."),
                      "blocks": [{"type": "table", "head": ["When", "What is running", "What to expect", "Do", "Don't", "Remedy"],
                                  "widths": [70, 110, None, 110, 110, 130], "font": 7.8, "rows": tl[k:k + 3]}]})
    pages.append({"kick": "Milestones", "title": "Property buying months",
                  "lead": S("ENG.year_plan", "Buying months are dropped in careful years and after age 75."),
                  "blocks": [{"type": "table", "head": ["Year", "Months", "Note"], "widths": [70, 200, None], "rows": buy or [["-", "-", "-"]]}]})
    for k in range(0, len(fam), 24):
        pages.append({"kick": "Family", "title": "Family and child dates" + (" (cont.)" if k else ""),
                      "blocks": [{"type": "table", "head": ["When", "Who", "What"], "widths": [150, 80, None], "font": 8.6, "rows": fam[k:k + 24]}]})
    pages += money_pages(S=S, work=work, P=P, house=house, rules=rules, SHORT=SHORT, ad_info=ad_info, P_money=P_["money_debt"],
                         score5=score5, fmt=fmt, join=joinand, wealth=pack.get("wealth"))
    ru_rows = []
    for l in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"):
        dx = DEC.get(l); r = RU[l]; zc = PLANET_ZONE[l][0]; kp, av, col = ZONE_REMEDY[zc]
        if not dx: continue
        act = {"strengthen": "Build up", "calm": "Calm down", "protect": "Leave as it is", "channel": "Use it well"}.get(dx["action"], dx["action"])
        if not dx["prayer_ok"]:
            what = S("ENG.balance", "Close to the right level already, so no mantra or giving.") + " " + S("REM.universe", f"Seva: {r['seva']}.")
            left = S("ENG.balance", "Mantra and giving away its things: not needed, and too much of a planet is also harmful.")
        else:
            what = (S("REM.universe", f"Stotra: {r['stotra']}.") + "<br>" + S("REM.universe", f"Mantra: {r['beej']}.") + "<br>"
                    + S("REM.universe", f"Navagraha verse: {NAVAGRAHA_STOTRA[l]}") + (("<br>" + S("ENG.balance", f"Give: {r['daan']} on {r['day']}.")) if dx["daan_ok"] else ""))
            left = S("ENG.balance", ("Giving away its things is left out: " + (dx["why"][0].rstrip(".") if dx["why"] else "it would weaken a planet you need") + ".") if not dx["daan_ok"] else "Costly items are left out.")
        zone = (S("VASTU.zone16", f"{MAIN[zc]} ({degrees(zc)}). Keep: {kp}. Avoid: {av}.") if dx["action"] == "strengthen" and dx["prayer_ok"]
                else S("VASTU.zone16", f"{MAIN[zc]} ({degrees(zc)}). Keep it clean and tidy; add nothing for this planet."))
        ru_rows.append([f"<b>{l}</b><br>{act}", what, left, zone])
    nki = int(P["Moon"]["longitude"] // (360 / 27)); nk = NAKSHATRA[nki]
    rlead = (S("ENG.balance", "Each planet is first judged: build it up, calm it down, or leave it. A weak planet you need is never weakened further by giving its things away.")
             + " " + S("REM.universe", f"Your birth star is {nk[0]}: its deity is {nk[1]} and its tree is {nk[2]}; caring for that tree and saying '{nakshatra_mantra(nki)}' on your birth-star day are traditional remedies."))
    for k_ in range(0, len(ru_rows), 5):
        pages.append({"kick": "Remedies", "title": "Your remedy set, planet by planet" + (" (cont.)" if k_ else ""), "lead": rlead if not k_ else "",
                      "blocks": [{"type": "table", "head": ["Planet", "What to do", "Left out, and why", "Home zone (Vastu, compass)"],
                                  "widths": [70, None, None, 150], "font": 8.2, "rows": ru_rows[k_:k_ + 5]},
                                 {"type": "note", "text": S("SAFETY.remedy", "Safety: no fasting if pregnant, diabetic, on medicine, elderly or unwell; some trees (Aak, Kuchla) have poisonous parts, so keep them from children and pets. Remedies are tradition, not treatment.")}]})
    # connected layer (owner, 21 Dec 2026): remedy paths for money and the periods ahead, BPHS 24 lords of the work and money
    # houses, the birth star's class, and the weighed book rules for work and money; every line made by a named rule
    cn = pack.get("connected") or {}
    def hs(t):
        t = re.sub(r"\b(\d{1,2}(?:st|nd|rd|th)) \(([a-z ,]+)\) house\b", r"\1 house (the house of \2)", str(t))
        return hs2(t)
    def hs2(t): return re.sub(r"\brules your (\d{1,2}(?:st|nd|rd|th))(?! house)", r"rules your \1 house", re.sub(r"\band (\d{1,2}(?:st|nd|rd|th))\b(?! house)", r"and \1 house", str(t)))
    def path_card(x):
        st = "<br>".join(S("REMEDY.path", hs(q["text"]).rstrip(".") + "." + (f" ({q['day']})" if q.get("day") else "")) for q in x.get("steps", []))
        body = [S("REMEDY.path", hs(x.get("chart") or x.get("lead") or "")), S("REMEDY.path", hs(x.get("mechanism", ""))),
                S("REMEDY.path", hs(x.get("why_mode", "")).rstrip(".") + ".") if x.get("why_mode") else "", st,
                S("REMEDY.path", "What to expect: " + x["expect"].rstrip(".") + ".") if x.get("expect") else "",
                S("REMEDY.path", x["check"]) if x.get("check") else "", S("REMEDY.path", x["fallback"]) if x.get("fallback") else ""]
        return {"h": f"{x['planet']}: {x.get('goal', '')}", "color": "bad" if x.get("mode") == "settle" else "green", "body": "<br>".join(b_ for b_ in body if b_)}
    rp = cn.get("remedy_paths") or {}
    pcards = [path_card(x) for x in (rp.get("wealth") or []) + (rp.get("foresee") or [])]
    for k_ in range(0, len(pcards), 4):
        pages.append({"kick": "Remedies", "title": "Remedy paths: money and the periods ahead" + (" (cont.)" if k_ else ""),
                      "lead": "" if k_ else S("REMEDY.path", "A remedy path starts from a goal, finds the planet that carries it in your chart, and works through the people that planet and its house stand for."),
                      "blocks": [{"type": "cards", "cols": 2, "items": pcards[k_:k_ + 4]}]})
    lore_ = cn.get("lore") or {}
    lrows = [[S("BPHS.lord_verse", f"Lord of the {ORDW(x['lord_of'])} house ({x['planet']}) in the {ORDW(x['in_house'])} house."),
              S("BPHS.lord_verse", " ".join(l_["text"] for l_ in x["lines"]))]
             for x in lore_.get("house_lord_verses") or [] if x["lord_of"] in (2, 6, 7, 10, 11)]
    SCN = {"parashari": "Parashari", "nadi": "Nadi", "jaimini": "Jaimini", "lal_kitab": "Lal Kitab", "nakshatra": "birth-star", "modern": "modern", "engine": "the engine's own wealth"}
    bk = [[S("BOOKS.weighed", f"{x['name']}:"), S("BOOKS.weighed", " ".join(x["en"]) + ((" If this does not match your life, the other reading is: " + " ".join(x["fallback_en"])) if x.get("fallback_en") else ""))
           + ((" " + S("BOOKS.schools", f"{len(x['schools_agree'])} schools read this on their own and agree ({', '.join(SCN.get(q, q) for q in x['schools_agree'])}).")) if len(x.get("schools_agree") or []) >= 2 else "")]
          for x in (pack.get("books_weighed") or {}).get("client") or []]
    scl = ((lore_.get("star_class_work") or {}).get("classes") or [])
    blocks_ = []
    if lrows: blocks_.append({"type": "table", "head": ["Work and money houses", "What BPHS 24 says"], "widths": [170, None], "font": 8.6, "rows": lrows})
    if bk: blocks_.append({"type": "table", "head": ["Part of life", "Where the books lean for your chart"], "widths": [120, None], "font": 8.6, "rows": bk})
    if scl and scl[0].get("work"): blocks_.append({"type": "note", "text": S("BS.star_class", f"Your birth star {lore_.get('birth_star')} is a {scl[0]['class']} star; {scl[0]['source']} says such stars suit {scl[0]['work']}.")})
    ISSUE = {"chandrabala": "the Moon's sign counted from yours", "tarabala": "the star counted from yours", "weekday": "the weekday", "yoga": "the yoga of the day"}
    def mdate(y): return datetime.strptime(y["date"], "%Y-%m-%d").strftime("%a %d %b %Y") + (f", {y['window'].split(' ')[0]}" if y.get("window") else "")
    mrows = []
    for e, x in (cn.get("muhurta") or {}).items():
        if x.get("dates"):
            mrows.append([S("MUHURTA.start", x["en"].capitalize()), S("MUHURTA.start", "; ".join(mdate(y) for y in x["dates"]) + ".")])
        elif x.get("second"):
            mrows.append([S("MUHURTA.start", x["en"].capitalize()), S("MUHURTA.start", f"No day in the next {x['days']} days passes every check. Nearest days that miss one smaller check: " +
                                                               "; ".join(f"{mdate(y)} ({ISSUE.get(y['only_issue'], y['only_issue'])} is weak)" for y in x["second"]) + ".")])
    # owner, 22 Dec 2026 ("add all"): slow planets now, who helps, and the rulebook's practical step for work and money
    nrows = [[S("TRANSIT.gochara", f"{x['planet']} now ({x['area']})"), S("TRANSIT.gochara", x.get("use") or x.get("care") or "")]
             for x in cn.get("transits") or [] if x.get("use") or x.get("care")]
    wh = (cn.get("life_story") or {}).get("who_helps") or {}
    if wh.get("who"):
        nrows.append([S("LIFE.who_helps", "Who helps"), S("LIFE.who_helps", f"{wh['who'][0].upper() + wh['who'][1:]}, because {wh['why_who'][0].lower() + wh['why_who'][1:]}. "
                                                         f"The channel now is {wh['channel']}, because {wh['why_channel'][0].lower() + wh['why_channel'][1:]}.")])
    for k_, a_ in ((cn.get("rulebook") or {}).get("areas") or {}).items():
        if a_.get("practical"):
            nrows.append([S("AREA.practice", a_["title"]), S("AREA.practice", "Practical step: " + a_["practical"].rstrip(".") + ".")])
    if nrows: blocks_.append({"type": "table", "head": ["Now", "What it means for you"], "widths": [150, None], "font": 8.6, "rows": nrows})
    if mrows: blocks_.append({"type": "table", "head": ["To", "Good start dates, next 90 days"], "widths": [150, None], "font": 8.6, "rows": mrows})
    if blocks_:
        pages.append({"kick": "From the books", "title": "What the classical books say about your work and money",
                      "lead": S("REPORT.explain", "These lines are what the books say for your chart; they are tendencies, not dates."), "blocks": blocks_})
    pages.append({"kick": "Health", "title": "The body areas to watch, each once",
                  "lead": S("ENG.health", "These are the periods the engine marks for more care.") + " " + S("OWNER.health_test", "This is not a forecast of illness: it names the body area and the test to keep up to date.") + " " + S("SAFETY.remedy", "See a doctor for any symptom, whatever the period says."),
                  "blocks": [{"type": "table", "head": ["Planet", "Body area", "Tests", "Periods that start in"], "widths": [60, None, 170, 150], "font": 9, "rows": hrows or [["-", "-", "-", "-"]]}]})
    used = sorted(T.used().items())
    rrows = [[f"<b>{k}</b>", RULES[k]["source"], RULES[k]["says"], str(n)] for k, n in used]
    for k in range(0, len(rrows), 9):
        pages.append({"kick": "How we checked", "title": "Where each line comes from" + (" (cont.)" if k else ""),
                      "lead": "" if k else S("REPORT.explain", "Every sentence in this report was made by one of the rules below. A line that no rule makes cannot pass the report gate, so nothing here is a personal suggestion."),
                      "blocks": [{"type": "table", "head": ["Rule", "Source", "What it allows the report to say", "Lines"], "widths": [90, 170, None, 40], "font": 7.8, "rows": rrows[k:k + 9]}]})
    pages[-1]["blocks"] += [{"type": "list", "items": [
                                 S("REPORT.explain", "Every date comes from the engine: the main and sub periods (Vimshottari) and the day each slow planet changes sign (Lahiri, IST)."),
                                 S("REPORT.explain", "Astrological timing is traditional guidance; tests on public birth data have not shown it beats chance.")]},
                            {"type": "cta", "h": "Talk to Sakshi", "body": "WhatsApp 70429 07118 · guidance from ₹99"}]
    return {"title": f"{name}<br>50-Year Plan", "subtitle": f"{Y0} to {Y1}: each period once, with its dates, what the chart says, and what to do",
            "person": plan.get("name", ""), "details": plan.get("details", ""), "footer": f"{name} 50-Year Plan · {plan.get('name', '')}",
            "date": fmt(t0), "pages": pages, "trace": T.items}


def main():
    ap = argparse.ArgumentParser()
    for k in ("date", "time", "pack", "plan", "out"): ap.add_argument("--" + k, required=True)
    ap.add_argument("--lat", type=float, required=True); ap.add_argument("--lon", type=float, required=True)
    ap.add_argument("--tz", type=float, default=5.5); ap.add_argument("--today", default=datetime.now().date().isoformat())
    a = ap.parse_args()
    if os.path.abspath(a.out).startswith(REPO + os.sep): sys.exit("refused: client output must stay outside the repo")
    y, m, dd = map(int, a.date.split("-")); hh, mm = map(int, a.time.split(":"))
    b = BirthData(y, m, dd, hh, mm, a.tz, a.lat, a.lon)
    pk = json.load(open(a.pack))
    import full_check as FC         # owner, 1 Jan 2027: no plan from a pack made without all 22 checks
    FC.require(pk.get("full_check"))
    c = build(b, pk, json.load(open(a.plan)), a.today)
    json.dump(c, open(a.out, "w"), ensure_ascii=False, indent=1)
    print(a.out, len(c["pages"]), "pages,", len(c["trace"]), "traced lines")


if __name__ == "__main__":
    main()
