"""One way of work, 50 years, date by date.

    python3 path_report.py --date YYYY-MM-DD --time HH:MM --lat .. --lon .. --tz 5.5 \
        --pack /tmp/work/pack.json --plan /tmp/work/plan_ops.json --today YYYY-MM-DD --out /tmp/work/ops.content.json

Then:  python3 checks.py --profile path ops.content.json pack.json decl.json
       python3 design.py ops.content.json pack.json "Operations 50-Year Plan <Name>.pdf"

Owner's rules for this report (2026-12-11):
- no rupee forecasts (nobody can tell 10 lakh from 10 crore); money is shown as easier / mixed / harder periods and debt dates
- no page of "what each planet wants": every row is a dated period, what is running in it, the chance for THIS work, and what to do
- health names the body area tradition links to the running period and the test that checks it; never a disease forecast
- everything date-wise: main and sub periods, sub-sub periods for the first five years, slow-planet sign changes

Chance = this person's own 50 years ranked against each other (top third = good chance, middle = mixed, bottom = hard),
from the engine's work score for this way of work plus the area scores (dasha chain + slow transits). Not proven to beat chance.
plan.json (client file, outside the repo): {"path": "ops", "name": "..", "details": "..", "stages": [{"from": "2027-01", "to": "2036-11",
  "kind": "job|own|deal|build|slow|retire", "title": "..", "what": ".."}], "flow": "how money comes", "debt_until": 2031}
"""
from __future__ import annotations
import argparse, json, os, sys
from datetime import datetime, timedelta
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "astro-engine", "engine"))
import swisseph as swe
from chart import BirthData, vedic_chart, vimshottari, SIGNS, SIGN_LORD, _planet_longitudes
from timeline import Person

MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
ORD = {1: "1st", 2: "2nd", 3: "3rd"}
o = lambda n: ORD.get(n, f"{n}th")
HOUSE = {1: "you and your name", 2: "earnings and savings", 3: "effort, selling and media", 4: "home, property and land",
         5: "deals, ideas and children", 6: "debt, service work and competition", 7: "clients, partners and contracts",
         8: "sudden changes and other people's money", 9: "luck, bosses and mentors", 10: "career and position",
         11: "gains, income and network", 12: "expenses, foreign work and rest"}
KEY_HOUSES = {"ops": {10, 6, 3, 11, 2}, "property": {4, 11, 2, 7, 3}, "accounts": {6, 10, 2, 11, 3}}
AREA_W = {"ops": {"career_job": .5, "money_debt": .25, "business_loss": .25},
          "property": {"property_home": .4, "business_loss": .3, "money_debt": .3},
          "accounts": {"career_job": .5, "money_debt": .3, "business_loss": .2}}
DO = {  # stage kind -> chance band -> what to do (plain)
    "job": {"good": "Good time to get the job you want, a bigger role or a raise; take charge of a new process or site.",
            "mixed": "Do the job well, learn one new system, keep side work small.",
            "hard": "Hold on to a steady job; no switch for a raise; avoid fights with seniors; no loans."},
    "own": {"good": "Sign new client companies, raise fees, hire one person.",
            "mixed": "Serve the clients you have, collect dues on time.",
            "hard": "No new staff or office lease; give no credit; collect dues."},
    "deal": {"good": "Take more listings and close deals; add one new area.",
             "mixed": "Rentals and management fees; keep listings steady.",
             "hard": "Rentals only; pay no token money and give no credit."},
    "build": {"good": "Start one small project from savings and buyers' advances.",
              "mixed": "Finish running work; buy no new land.",
              "hard": "No new project; no land on loans."},
    "slow": {"good": "Hand daily work to your team; take paid advice work.",
             "mixed": "Keep a few loyal clients; cut long hours.",
             "hard": "Protect savings; start nothing new."},
    "retire": {"good": "Live on savings and rent; small paid advice work.",
               "mixed": "Live on savings and rent; keep costs steady.",
               "hard": "Protect savings; lend to nobody."}}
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


def d(s): return datetime.fromisoformat(s[:10])
def fmt(t): return f"{t.day} {MON[t.month - 1]} {t.year}"
def mfmt(y, m): return f"{MON[m - 1]} {y}"


def band(p): return "good" if p >= 67 else "mixed" if p >= 34 else "hard"
WORD = {"good": "Good chance", "mixed": "Mixed", "hard": "Hard"}
REL = {"good": "better than the rest", "mixed": "average", "hard": "weaker than the rest"}


def ingresses(start: int, end: int, tz=5.5):
    out, prev, last = [], None, {}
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
    path = plan["path"]
    v = vedic_chart(b)
    P = {p["name"]: p for p in v["planets"]}
    asc = SIGNS.index(v["lagna"]["sign"]); moon_s = int(P["Moon"]["longitude"] // 30)
    house = {n: (int(p["longitude"] // 30) - asc) % 12 + 1 for n, p in P.items()}
    rules = {n: [h for h in range(1, 13) if SIGN_LORD[(asc + h - 1) % 12] == n] for n in P}
    birth = b.utc().replace(tzinfo=None)
    t0 = datetime.fromisoformat(today); Y0 = t0.year + (1 if t0.month >= 12 else 0); Y1 = Y0 + 49
    by = b.year
    # ---- monthly scores against the person's own 50 years
    per = Person(b, today)
    months = [(y, m) for y in range(Y0, Y1 + 1) for m in range(1, 13)]
    areas = sorted(set(AREA_W[path]) | {"health", "family_peace", "money_debt", "mental_peace"})
    raw = {a: [per.score(a, datetime(y, m, 15))[1] for y, m in months] for a in areas}
    def pct(vals): s = sorted(vals); return [100 * sum(1 for x in s if x <= v) / len(s) for v in vals]
    P_ = {a: pct(raw[a]) for a in areas}
    lp = {r["year"]: r["score"] for r in pack["life_path"]["years"][path]}
    lp_m = pct([lp.get(y, 50) for y, m in months])
    combo = [0.5 * lp_m[i] + 0.5 * sum(w * P_[a][i] for a, w in AREA_W[path].items()) for i in range(len(months))]
    work = pct(combo)
    idx = {ym: i for i, ym in enumerate(months)}
    vd0 = vimshottari(P["Moon"]["longitude"], birth, levels=1)
    md_of = [next((m["lord"] for m in vd0["mahadashas"] if d(m["start"]) <= datetime(y, mm, 15) < d(m["end"])), "") for y, mm in months]
    rel = [0.0] * len(months)
    for L_ in set(md_of):
        ii_ = [i for i, x in enumerate(md_of) if x == L_]
        pr = pct([combo[i] for i in ii_])
        for i, v_ in zip(ii_, pr): rel[i] = v_
    def span_idx(a, z): return [idx[(y, m)] for (y, m) in months if datetime(y, m, 15) >= a and datetime(y, m, 1) < z]
    def avg(arr, ii): return sum(arr[i] for i in ii) / len(ii) if ii else 50
    yp = {r["year"]: r for r in pack["year_plan"]}
    stages = plan["stages"]
    def stage_at(t):
        k = f"{t.year}-{t.month:02d}"
        return next((s for s in stages if s["from"] <= k <= s["to"]), stages[-1])
    def active(lord):
        r = rules.get(lord) or []
        if not r:
            disp = SIGN_LORD[int(P[lord]["longitude"] // 30)]
            r = rules.get(disp, [])
            rs = f"no sign; acts for {disp}, its sign lord, who rules " + " and ".join(f"{o(h)} ({HOUSE[h]})" for h in r)
        else:
            rs = " and ".join(f"{o(h)} ({HOUSE[h]})" for h in r)
        dig = P[lord].get("dignity") or ""
        dg = {"debilitated": ", weak sign", "exalted": ", strongest sign", "own": ", own sign"}.get(dig, "")
        from analysis import aspects_of
        seen = sorted({(sg - asc) % 12 + 1 for sg in aspects_of(lord, int(P[lord]["longitude"] // 30))} - {house[lord]})
        key = sorted((set(r) | {house[lord]}) & KEY_HOUSES[path]); look = [h for h in seen if h in KEY_HOUSES[path] and h not in key]
        tie = (f"; touches this work through the {', '.join(o(h) for h in key)} house" if key else "") + (f"; looks at your {', '.join(o(h) for h in look)} ({', '.join(HOUSE[h] for h in look)})" if look else "")
        tie = tie or "; little direct link to this work"
        return f"{lord}: rules {rs}; sits in the {o(house[lord])} ({HOUSE[house[lord]]}{dg}){tie}"
    def flags_in(a, z):
        f = set()
        for y in range(a.year, z.year + 1):
            for x in (yp.get(y) or {}).get("flags", []):
                if any(k in x for k in ("Sade Sati", "8th from Moon", "4th from Moon", "Sankata")): f.add(x.split(" (")[0])
        return sorted(f)
    def best_months(ii, n=3, worst=False):
        s = sorted(ii, key=lambda i: work[i], reverse=not worst)[:n]
        return ", ".join(mfmt(*months[i]) for i in sorted(s))
    # ---- periods
    vd = vimshottari(P["Moon"]["longitude"], birth, levels=3)
    T0, T1 = datetime(Y0, 1, 1), datetime(Y1 + 1, 1, 1)
    ads, pds = [], []
    for md in vd["mahadashas"]:
        for ad in md["sub"]:
            a, z = d(ad["start"]), d(ad["end"])
            if z <= T0 or a >= T1: continue
            ads.append((md["lord"], ad["lord"], max(a, T0), min(z, T1)))
            for pd in ad["sub"]:
                pa, pz = d(pd["start"]), d(pd["end"])
                if pz > T0 and pa < datetime(Y0 + 5, 1, 1): pds.append((md["lord"], ad["lord"], pd["lord"], max(pa, T0), pz))
    mds = [(m["lord"], max(d(m["start"]), T0), min(d(m["end"]), T1)) for m in vd["mahadashas"] if d(m["end"]) > T0 and d(m["start"]) < T1]
    def do_text(st, bd, a, z):
        t = DO[st["kind"]][bd]
        fl = flags_in(a, z)
        if fl: t += f" Careful time ({', '.join(fl)}): no big buys, no loans."
        return t
    ad_rows, ad_info = [], []
    for md, ad, a, z in ads:
        ii = span_idx(a, z); bd = band(avg(work, ii)); rb = band(avg(rel, ii)); st = stage_at(a + (z - a) / 2)
        ad_info.append((md, ad, a, z, ii, bd, st))
        ad_rows.append([f"<b>{fmt(a)}</b> to {fmt(z)}", f"{a.year - by}", f"{md} / {ad}", active(ad),
                        f"<b>{WORD[bd]}</b> for your 50 years; {REL[rb]} in the {md} period" + (f"<br>Best months: {best_months(ii)}" if len(ii) >= 3 else ""), do_text(st, rb, a, z)])
    pd_rows = []
    for md, ad, pdl, a, z in pds:
        ii = span_idx(a, z); bd = band(avg(work, ii)) if ii else "mixed"; rb = band(avg(rel, ii)) if ii else "mixed"; st = stage_at(a)
        pd_rows.append([f"{fmt(a)} to {fmt(z)}", f"{ad} / {pdl}", f"<b>{WORD[bd]}</b>; {REL[rb]} in the {md} period", do_text(st, rb, a, z)])
    md_rows = []
    for l, a, z in mds:
        ii = span_idx(a, z); bd = band(avg(work, ii))
        md_rows.append([f"<b>{fmt(a)}</b> to {fmt(z)}", f"{a.year - by} to {z.year - by}", f"<b>{l}</b>", active(l), f"<b>{WORD[bd]}</b>"])
    # ---- transits
    TR = []
    for e in ingresses(Y0, Y1):
        hl = (e["sign"] - asc) % 12 + 1; hm = (e["sign"] - moon_s) % 12 + 1
        note = {"Saturn": {12: "Sade Sati phase 1 begins", 1: "Sade Sati phase 2 (over the Moon)", 2: "Sade Sati phase 3", 8: "Saturn 8th from the Moon: delays", 4: "Saturn 4th from the Moon: home pressure"}.get(hm, ""),
                "Jupiter": {2: "Jupiter 2nd from the Moon: money support", 5: "Jupiter 5th from the Moon: good for plans", 7: "Jupiter 7th from the Moon: clients and partners",
                            9: "Jupiter 9th from the Moon: luck", 11: "Jupiter 11th from the Moon: gains"}.get(hm, ""),
                "Rahu": {3: "Rahu 3rd from the Moon: push and selling", 6: "Rahu 6th from the Moon: beats competition", 11: "Rahu 11th from the Moon: gains"}.get(hm, "")}[e["planet"]]
        work_note = "directly on this work's houses" if hl in KEY_HOUSES[path] else ""
        TR.append([f"<b>{fmt(e['date'])}</b>", e["planet"], SIGNS[e["sign"]] + (" (goes back, retrograde)" if e["back"] else ""), f"{o(hl)} ({HOUSE[hl]})", "; ".join(x for x in (note, work_note) if x) or "-"])
    # ---- health
    def health_planets(ad):
        l = ad
        return [l] if (set(rules.get(l, [])) & {1, 6, 8} or P[l].get("dignity") == "debilitated" or house[l] in (6, 8, 12) or l in ("Rahu", "Ketu")) else []
    h_rows = []
    for md, ad, a, z, ii, bd, st in ad_info:
        hp = health_planets(ad)
        hb = band(100 - avg(P_["health"], ii))
        if not hp and hb != "good": continue
        bits, tests = [], []
        for l in hp or [md]:
            why = []
            if set(rules.get(l, [])) & {1, 6, 8}: why.append("rules your " + ", ".join(o(h) for h in sorted(set(rules[l]) & {1, 6, 8})))
            if P[l].get("dignity") == "debilitated": why.append("weak sign")
            if house[l] in (6, 8, 12): why.append(f"sits in the {o(house[l])}")
            area = BODY[l][0] + (f"; {SIGN_BODY[int(P[l]['longitude'] // 30)]}" if l not in ("Rahu", "Ketu") else "")
            for h in sorted(set(rules.get(l, [])) & {6, 8}): area += f"; {SIGN_BODY[(asc + h - 1) % 12]}"
            bits.append(f"<b>{l}</b> ({', '.join(why) or 'running period'}): {area}"); tests += BODY[l][1]
        h_rows.append([f"{fmt(a)} to {fmt(z)}", f"{md} / {ad}", {"good": "<b>More care</b>", "mixed": "Usual", "hard": "Lighter"}[hb], "; ".join(bits), ", ".join(list(dict.fromkeys(tests))[:4])])
    screen = [["From 30", "Blood pressure and sugar (HbA1c) every year. India's national screening for these starts at 30."],
              ["From 40", "Cholesterol (lipid profile) every year; eye test with eye pressure every 2 years."],
              ["From 45 to 50", "Ask the doctor about a bowel (colon) screening test."],
              ["From 50", "Talk to the doctor about a prostate check."],
              ["From 65", "Bone strength and balance; vaccines the doctor advises (flu, pneumonia)."]]
    # ---- family, milestones, money
    fam = []
    for y in range(Y0, Y1 + 1):
        for c in (yp.get(y) or {}).get("child", []): fam.append([str(y), "Your child", c])
    for md, ad, a, z, ii, bd, st in ad_info:
        fb = band(avg(P_["family_peace"], ii))
        if fb == "good": fam.append([f"{fmt(a)} to {fmt(z)}", "Family", "Easier family time: good for family events, house moves, travel with parents"])
        if fb == "hard": fam.append([f"{fmt(a)} to {fmt(z)}", "Family", "Family needs more time: plan care for parents, talk things through at home"])
    fam.sort(key=lambda r: r[0][-4:] if not r[0][:4].isdigit() else r[0][:4])
    buy = []
    for y in range(Y0, Y1 + 1):
        r = yp.get(y) or {}
        if r.get("property_months"):
            buy.append([str(y), ", ".join(MON[m - 1] for m in r["property_months"]), "BUY year" if "BUY" in r.get("actions", []) else "good months only", ", ".join(x.split(" (")[0] for x in r.get("flags", [])) or "-"])
    mil = []
    for s in stages:
        a = datetime.fromisoformat(s["from"] + "-01"); z = datetime.fromisoformat(s["to"] + "-28")
        ii = span_idx(a, z)
        good = [i for i in ii if work[i] >= 67]
        first = mfmt(*months[good[0]]) if good else "none in your top third"
        mil.append([f"<b>{mfmt(a.year, a.month)}</b> to {mfmt(z.year, z.month)}", s["title"], s["what"], first, best_months(ii, 4) if ii else "-"])
    money_rows = []
    for md, ad, a, z, ii, bd, st in ad_info:
        mb = band(avg(P_["money_debt"], ii))
        txt = {"good": "Easier money: save hard, clear dues, build the reserve", "mixed": "Steady: keep the saving plan",
               "hard": "Money tight: cut costs, no loans, no lending, no guarantees"}[mb]
        if plan.get("debt_until") and a.year <= plan["debt_until"]: txt += f". Debt: keep paying; target fully clear by {plan['debt_until']}"
        money_rows.append([f"{fmt(a)} to {fmt(z)}", f"{md} / {ad}", f"<b>{WORD[mb]}</b>", txt])
    # ---- year by year
    yr = []
    for y in range(Y0, Y1 + 1):
        ii = [idx[(y, m)] for m in range(1, 13)]
        bd = band(avg(work, ii)); rb = band(avg(rel, ii)); mid = datetime(y, 7, 1)
        run = next((f"{m_} / {a_}" for m_, a_, a, z in ads if a <= mid < z), "")
        trs = [e for e in TR if e[0].replace("<b>", "").replace("</b>", "").endswith(str(y))]
        tx = lambda e: f"{e[1]} enters {e[2].split(' (')[0]} {e[0].replace('<b>', '').replace('</b>', '')}"
        ev = [f"{ad} sub-period from {fmt(a)}" for md, ad, a, z in ads if a.year == y and a > T0]
        ev += [tx(e) for e in trs if e[1] in ("Saturn", "Rahu") and "retrograde" not in e[2]]
        r = yp.get(y) or {}
        ev += r.get("child", [])
        if r.get("property_months"): ev.append("buying months: " + ", ".join(MON[m - 1] for m in r["property_months"]))
        ev += [tx(e) for e in trs if e[1] == "Jupiter" and "retrograde" not in e[2]]
        st = stage_at(mid)
        yr.append([f"<b>{y}</b>", str(y - by), run, f"<b>{WORD[bd]}</b>; {REL[rb]}", "; ".join(ev[:4]) or "-", do_text(st, rb, datetime(y, 1, 1), datetime(y, 12, 31))])
    goods = sorted([x for x in ad_info if x[5] == "good"], key=lambda x: -avg(work, x[4]))[:3]
    hards = sorted([x for x in ad_info if x[5] == "hard"], key=lambda x: avg(work, x[4]))[:3]
    band_row = next((x for x in pack["bands"] if x["key"] == path), {})
    name = {"ops": "Operations", "property": "Property", "accounts": "Accounts"}.get(path, path)
    pages = [
        {"kick": "The answer", "title": plan.get("headline", f"{name}: your 50 years, date by date"),
         "lead": f"In the chart test this way of work is <b>{band_row.get('vs_top', '')}</b> and ranks <b>#{band_row.get('money_rank', '-')}</b> for money. {plan.get('flow', '')}",
         "blocks": [{"type": "table", "head": ["When", "Stage", "What"], "widths": [150, 150, None],
                     "rows": [[f"{s['from']} to {s['to']}", f"<b>{s['title']}</b>", s["what"]] for s in stages]},
                    {"type": "cards", "cols": 2, "items": [
                        {"h": "Best periods for this work", "color": "green", "body": "<br>".join(f"<b>{fmt(a)} to {fmt(z)}</b> ({md} / {ad})" + (f": careful inside ({', '.join(flags_in(a, z))})" if flags_in(a, z) else "") for md, ad, a, z, *_ in goods) or "-"},
                        {"h": "Hardest periods for this work", "color": "bad", "body": "<br>".join(f"<b>{fmt(a)} to {fmt(z)}</b> ({md} / {ad})" for md, ad, a, z, *_ in hards) or "-"}]},
                    {"type": "note", "text": "Good chance, Mixed and Hard compare your own 50 years with each other: the top third, the middle and the bottom third. 'Better than the rest' compares a sub-period with the rest of its own main period, and decides what to do in it. No rupee amounts: nobody can say from a chart whether you will make 10 lakh or 10 crore. Astrological timing is traditional guidance and is not proven to beat chance."}]},
        {"kick": "Big periods", "title": "The main periods (mahadasha) and what each brings to this work",
         "blocks": [{"type": "table", "head": ["Dates", "Age", "Period", "What is running", "Chance"], "widths": [120, 50, 60, None, 80], "rows": md_rows}]}]
    for k in range(0, len(ad_rows), 6):
        pages.append({"kick": "Period by period", "title": f"Sub-periods {ad_rows[k][0].split('</b>')[0][3:][-4:]} to {ad_rows[min(k + 5, len(ad_rows) - 1)][0][-4:]}",
                      "blocks": [{"type": "table", "head": ["Dates", "Age", "Period", "What is running", "Chance for this work", "What to do"],
                                  "widths": [92, 30, 70, None, 100, 150], "font": 8.6, "rows": ad_rows[k:k + 6]}]})
    for k in range(0, len(pd_rows), 10):
        pages.append({"kick": "The next five years", "title": f"Small periods, {Y0} to {Y0 + 4}" + (" (cont.)" if k else ""),
                      "lead": "" if k else "The first five years decide the debt and the base. Each small period (pratyantar) lasts weeks to months.",
                      "blocks": [{"type": "table", "head": ["Dates", "Period", "Chance", "What to do"], "widths": [150, 110, 90, None], "font": 8.8, "rows": pd_rows[k:k + 10]}]})
    for k in range(0, len(TR), 20):
        pages.append({"kick": "Transit calendar", "title": "When the slow planets change sign" + (" (cont.)" if k else ""),
                      "blocks": [{"type": "table", "head": ["Date", "Planet", "Enters", "House from your lagna", "For you"], "widths": [90, 60, 80, 190, None], "font": 8.6, "rows": TR[k:k + 20]}]})
    pages.append({"kick": "Milestones", "title": "When to make each move",
                  "blocks": [{"type": "table", "head": ["Stage dates", "Move", "What it needs", "First good month", "Best months"], "widths": [110, 100, None, 80, 140], "font": 8.8, "rows": mil},
                             {"type": "table", "head": ["Year", "Good months to buy property", "Year type", "Careful flags"], "widths": [50, 170, 110, None], "font": 8.8, "rows": buy}]})
    pages.append({"kick": "Money and debt", "title": "Easier and harder money periods, by date",
                  "blocks": [{"type": "table", "head": ["Dates", "Period", "Money", "What to do"], "widths": [150, 80, 90, None], "font": 8.6, "rows": money_rows[:18]}]})
    if len(money_rows) > 18:
        pages.append({"kick": "Money and debt", "title": "Money periods (cont.)",
                      "blocks": [{"type": "table", "head": ["Dates", "Period", "Money", "What to do"], "widths": [150, 80, 90, None], "font": 8.6, "rows": money_rows[18:]}]})
    pages.append({"kick": "Health", "title": "Which body area to watch in which period, and the test for it",
                  "lead": "Tradition links each period to parts of the body. This is not a forecast of illness: it tells you which test to keep up to date in that period.",
                  "blocks": [{"type": "table", "head": ["Dates", "Period", "Care", "Body area (tradition)", "Test to keep up to date"], "widths": [130, 70, 60, None, 160], "font": 8.4, "rows": h_rows[:16]}]})
    pages.append({"kick": "Health", "title": "Health (cont.) and the checks every adult needs",
                  "blocks": ([{"type": "table", "head": ["Dates", "Period", "Care", "Body area (tradition)", "Test to keep up to date"], "widths": [130, 70, 60, None, 160], "font": 8.4, "rows": h_rows[16:]}] if len(h_rows) > 16 else [])
                  + [{"type": "table", "head": ["Age", "Standard checks (ask your doctor)"], "widths": [90, None], "rows": screen},
                     {"type": "note", "text": "See a doctor for any symptom, whatever the period says."}]})
    pages.append({"kick": "Family", "title": "Family dates",
                  "blocks": [{"type": "table", "head": ["When", "Who", "What"], "widths": [150, 80, None], "font": 9, "rows": fam[:26]}]})
    for k in range(0, len(yr), 10):
        pages.append({"kick": "Year by year", "title": f"{yr[k][0][3:7]} to {yr[min(k + 9, len(yr) - 1)][0][3:7]}",
                      "blocks": [{"type": "table", "head": ["Year", "Age", "Running", "Chance", "Dates that year", "What to do"], "widths": [36, 28, 80, 90, None, 150], "font": 8.2, "rows": yr[k:k + 10]}]})
    pages.append({"kick": "How we checked", "title": "How this report was made and checked",
                  "blocks": [{"type": "list", "items": [
                      "Every date comes from the engine: Vimshottari periods to three levels and the exact day each slow planet changes sign (Lahiri, IST).",
                      "Chance for this work = the engine's 50-year work score for this way of work (chart strength, yogas, KP, Jaimini, real life) plus the area scores of each month, ranked against your own 50 years.",
                      "Gates passed before sending: every chart fact declared used or not, plain words, no decimal scores, no 'best' year inside a careful transit without saying so, no illness or fear forecasts, no rupee forecasts, client data kept out of the public code.",
                      "Legal deadlines and your real numbers always come before good dates.",
                      "Astrological timing is traditional guidance. Tests on public birth data have not shown it beats chance."]},
                     {"type": "cta", "h": "Talk to Sakshi", "body": "WhatsApp 70429 07118 · guidance from ₹99"}]})
    return {"title": f"{name}<br>50-Year Plan", "subtitle": f"{Y0} to {Y1}: every period dated, what it brings to {name.lower()} work, and what to do",
            "person": plan.get("name", ""), "details": plan.get("details", ""), "footer": f"{name} 50-Year Plan · {plan.get('name', '')}",
            "date": fmt(t0), "pages": pages}


def main():
    ap = argparse.ArgumentParser()
    for k in ("date", "time", "pack", "plan", "out"): ap.add_argument("--" + k, required=True)
    ap.add_argument("--lat", type=float, required=True); ap.add_argument("--lon", type=float, required=True)
    ap.add_argument("--tz", type=float, default=5.5); ap.add_argument("--today", default=datetime.now().date().isoformat())
    a = ap.parse_args()
    if os.path.abspath(a.out).startswith(REPO + os.sep): sys.exit("refused: client output must stay outside the repo")
    y, m, dd = map(int, a.date.split("-")); hh, mm = map(int, a.time.split(":"))
    b = BirthData(y, m, dd, hh, mm, a.tz, a.lat, a.lon)
    c = build(b, json.load(open(a.pack)), json.load(open(a.plan)), a.today)
    json.dump(c, open(a.out, "w"), ensure_ascii=False, indent=1)
    print(a.out, len(c["pages"]), "pages")


if __name__ == "__main__":
    main()
