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

# Plain sentences (owner, 2026-12-11: no keyword labels like "10th (career and position)"; describe what the person will see)
YOUR = {1: "you yourself: your health, energy and name", 2: "your earnings, savings and family money", 3: "your own effort, selling and short trips",
        4: "your home, property, land and vehicles", 5: "your plans, deals and children", 6: "debts, service jobs and competitors",
        7: "clients, partners and contracts", 8: "sudden changes and other people's money (loans, insurance, inheritance)",
        9: "luck, bosses, mentors and long trips", 10: "your career and position at work", 11: "your income, gains and network of contacts",
        12: "your spending, foreign links and rest"}
SAT = {1: "Work feels heavy and slow, and you carry more responsibility. Steady effort pays off later; rest well and do not rush decisions.",
       2: "Money comes slowly and family costs rise. Save every month and lend to nobody.",
       3: "Hard work and selling start to pay. A good time to build a fixed routine and a small team.",
       4: "Home and property matters move slowly: repairs, moves or parents' needs take time. Buy nothing in a hurry.",
       5: "Plans move slowly. Stay away from speculation and quick-money schemes.",
       6: "A good time to clear debts and beat competitors through discipline.",
       7: "Deals and contracts take longer and partners ask for more. Put everything in writing.",
       8: "Delays and surprises with loans, insurance or family money. Keep cash aside.",
       9: "Support from seniors comes slowly. Win trust through steady work.",
       10: "Work gets heavier. Position is built the hard way: more responsibility first, reward later.",
       11: "Slow but steady gains. One of the better Saturn times for income.",
       12: "Costs rise, and work may pull you to travel or far places. Cut waste."}
JUP = {1: "Confidence and goodwill grow. A good time to start something important.", 2: "Earnings and savings get support.",
       3: "Lots of work for smaller rewards. Keep going.", 4: "Good for home, property papers and peace in the family.",
       5: "Good ideas come; good for children's matters and learning.", 6: "Loans are easy to get: do not take them. Good for service jobs.",
       7: "Good clients and fair agreements come.", 8: "Money goes on family needs; be careful with money matters.",
       9: "Help comes from seniors and mentors; good for learning and long trips.", 10: "Chances of a new job, a promotion or a bigger role.",
       11: "Income and help from contacts grow. A good time to ask for more.", 12: "Money goes out on family, travel or good causes. Keep a budget."}
RAH = {1: "Restless energy and big ambitions. Check facts before big moves.", 2: "Tempting money offers: check them twice. Watch your words at home.",
       3: "One of Rahu's best places: boldness, selling and online work pay.", 4: "An unsettled feeling at home. Check property papers carefully.",
       5: "Avoid shortcuts, betting and speculation.", 6: "You beat rivals and clear problems. Good for jobs.",
       7: "Unusual clients come. Avoid unclear partnerships.", 8: "Unexpected events. Keep insurance and papers in order.",
       9: "Doubts about mentors and old beliefs. Trust proven advice.", 10: "A strong push for status and change at work. Go after it, with care.",
       11: "Gains from large networks, technology and new fields.", 12: "Hidden costs and foreign links. Watch spending and sleep."}
SLOW = {"Saturn": SAT, "Jupiter": JUP, "Rahu": RAH}
FROM_MOON = {"Saturn": {12: "This is also the first part of Sade Sati: a slow, testing time; no big buys or loans.",
                        1: "This is also the middle part of Sade Sati, the heaviest part: protect health, cash and sleep.",
                        2: "This is also the last part of Sade Sati: pressure eases, but keep spending tight.",
                        8: "Saturn is also 8th from your Moon: payments and plans get delayed; keep a buffer.",
                        4: "Saturn is also 4th from your Moon: home and mind feel pressure; keep life simple."},
             "Jupiter": {2: "Jupiter is also in a good place from your Moon, which helps money.", 5: "Jupiter is also in a good place from your Moon, which helps plans.",
                         7: "Jupiter is also in a good place from your Moon, which helps with clients.", 9: "Jupiter is also in a good place from your Moon, which brings luck.",
                         11: "Jupiter is also in a good place from your Moon, which helps gains."},
             "Rahu": {3: "Rahu is also in a good place from your Moon.", 6: "Rahu is also in a good place from your Moon.", 11: "Rahu is also in a good place from your Moon."}}
SHORT = {1: "your health and name", 2: "your earnings and savings", 3: "your effort and selling", 4: "your home and property",
         5: "your plans and children", 6: "debts and competitors", 7: "clients and partners", 8: "sudden changes and loans",
         9: "luck and bosses", 10: "your career", 11: "your income and contacts", 12: "your spending and foreign links"}
PATHWORD = {"ops": "operations work", "property": "property work", "accounts": "accounts work"}


def joinand(xs): return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def d(s): return datetime.fromisoformat(s[:10])
def fmt(t): return f"{t.day} {MON[t.month - 1]} {t.year}"
def mfmt(y, m): return f"{MON[m - 1]} {y}"


def band(p): return "good" if p >= 67 else "mixed" if p >= 34 else "hard"
WORD = {"good": "Good chance", "mixed": "Mixed", "hard": "Hard"}
REL = {"good": "better than the rest", "mixed": "average", "hard": "weaker than the rest"}
STARS = {1: "one of the hardest times of your life for this work", 2: "a slow time for this work", 3: "an average time for this work",
         4: "a good time for this work", 5: "one of the best times of your life for this work"}


def score5(p): return 1 + min(4, int(p // 20))


def outlook(p_all, rb, md, span):
    """One plain line: a score out of 5 against all periods of the next 50 years, plus where it sits inside its main period."""
    q = score5(p_all)
    if rb == "good": tail = (", but still the best part of" if q <= 2 else ", and the best part of") + f" the {md} years"
    elif rb == "hard": tail = (", but the slowest part of" if q >= 4 else ", and the slowest part of") + f" the {md} years"
    else: tail = ""
    return f"{q} out of 5: {STARS[q]}{tail}."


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
    RD = json.load(open(plan["readings_file"])) if plan.get("readings_file") else {}   # session-written readings, one per period (client file)
    v = vedic_chart(b)
    P = {p["name"]: p for p in v["planets"]}
    asc = SIGNS.index(v["lagna"]["sign"]); moon_s = int(P["Moon"]["longitude"] // 30)
    house = {n: (int(p["longitude"] // 30) - asc) % 12 + 1 for n, p in P.items()}
    rules = {n: [h for h in range(1, 13) if SIGN_LORD[(asc + h - 1) % 12] == n] for n in P}
    birth = b.utc().replace(tzinfo=None)
    t0 = datetime.fromisoformat(today); Y0 = t0.year + (1 if t0.month >= 12 else 0); Y1 = Y0 + 49
    by = b.year
    def age(t): return t.year - by - (1 if (t.month, t.day) < (b.month, b.day) else 0)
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
    yp = {r["year"]: dict(r) for r in pack["year_plan"]}
    def _careful(y): return any(any(k in x for k in ("Sade Sati", "8th from Moon", "4th from Moon", "Sankata")) for x in (yp.get(y) or {}).get("flags", []))
    for y_, r_ in yp.items():
        if r_.get("property_months") and (_careful(y_) or y_ - by >= 75): r_["property_months"] = []
    stages = plan["stages"]
    def stage_at(t):
        k = f"{t.year}-{t.month:02d}"
        return next((s for s in stages if s["from"] <= k <= s["to"]), stages[-1])
    from analysis import aspects_of
    def active(lord, md=None):
        r = rules.get(lord) or []
        head = (f"{md}'s main period, {lord}'s sub-period. " if md else f"{lord}'s main period. ")
        if not r:
            disp = SIGN_LORD[int(P[lord]["longitude"] // 30)]
            look = f"{lord} has no house of its own and works through {disp}, which looks after {joinand([SHORT[h] for h in rules.get(disp, [])])}."
        else:
            look = f"In your chart {lord} looks after {joinand([SHORT[h] for h in r])}."
        dig = P[lord].get("dignity") or ""
        st = {"debilitated": "It is weak and sits", "exalted": "It is at its strongest and sits", "own": "It is strong and sits"}.get(dig, "It sits")
        sit = f" {st} with {SHORT[house[lord]]}."
        seen = {(sg - asc) % 12 + 1 for sg in aspects_of(lord, int(P[lord]["longitude"] // 30))} - {house[lord]}
        link = sorted((set(r) | {house[lord]} | seen) & KEY_HOUSES[path], key=lambda h: (h not in (set(r) | {house[lord]}), h))
        tie = (f" For your {PATHWORD.get(path, 'work')} this period works on {joinand([SHORT[h] for h in link[:2]])}." if link
               else f" It has little direct link to your {PATHWORD.get(path, 'work')}.")
        return head + look + sit + tie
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
    def do_text(st, bd, a, z, key=None):
        t = (RD.get(key) or {}).get(path) or DO[st["kind"]][bd]
        fl = flags_in(a, z)
        if fl: t += f" Careful time ({', '.join(fl)}): no big buys, no loans."
        return t
    ad_rows, ad_info = [], []
    for md, ad, a, z in ads:
        ii = span_idx(a, z); bd = band(avg(work, ii)); rb = band(avg(rel, ii)); st = stage_at(a + (z - a) / 2)
        ad_info.append((md, ad, a, z, ii, bd, st))
        ad_rows.append([f"<b>{fmt(a)}</b> to {fmt(z)}", f"{age(a)}", f"{md} / {ad}", (RD.get(f"{md}/{ad}") or {}).get("why") or active(ad, md),
                        f"<b>{WORD[bd]}</b> for your 50 years; {REL[rb]} in the {md} period" + (f"<br>Best months: {best_months(ii)}" if len(ii) >= 3 else ""), do_text(st, rb, a, z, f"{md}/{ad}")])
    pd_rows = []
    for md, ad, pdl, a, z in pds:
        ii = span_idx(a, z); bd = band(avg(work, ii)) if ii else "mixed"; rb = band(avg(rel, ii)) if ii else "mixed"; st = stage_at(a)
        pd_rows.append([f"{fmt(a)} to {fmt(z)}", f"{ad} / {pdl}", f"<b>{WORD[bd]}</b>; {REL[rb]} in the {md} period", do_text(st, rb, a, z)])
    md_rows = []
    for l, a, z in mds:
        ii = span_idx(a, z); bd = band(avg(work, ii))
        rd = RD.get(l) or {}
        md_rows.append([f"<b>{fmt(a)}</b> to {fmt(z)}", f"{age(a)} to {age(z)}", f"<b>{l}</b>", (rd.get("why", "") + " " + rd.get(path, "")).strip() or active(l), f"<b>{score5(avg(work, ii))} out of 5</b>"])
    # ---- transits
    TR, WIN = [], []
    evs = ingresses(Y0, Y1)
    for pl in ("Saturn", "Jupiter", "Rahu"):
        es = [e for e in evs if e["planet"] == pl]
        L0 = _planet_longitudes(swe.julday(Y0, 1, 1, 6.5), swe.SIDM_LAHIRI, False)
        es = [{"date": T0, "planet": pl, "sign": int(L0[pl][0] // 30), "back": False}] + es
        for k, e in enumerate(es):
            end = es[k + 1]["date"] if k + 1 < len(es) else T1
            hl = (e["sign"] - asc) % 12 + 1; hm = (e["sign"] - moon_s) % 12 + 1
            txt = (f"{pl} goes back for a while into the part of your chart for {YOUR[hl]}. " if e["back"] else f"{pl} is in the part of your chart for {YOUR[hl]}. ") + SLOW[pl][hl]
            extra = FROM_MOON[pl].get(hm, "")
            if extra: txt += " " + extra
            if hl in KEY_HOUSES[path]: txt += f" This touches your {PATHWORD.get(path, 'work')} directly."
            WIN.append((e["date"], end, pl, txt, hl, e["back"]))
            if e["date"] > T0: TR.append([f"<b>{fmt(e['date'])}</b>", pl, f"moves into the part of your chart for {YOUR[hl]}" + (" (going back for a while)" if e["back"] else "")])
    WIN.sort(key=lambda w: w[0])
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
            if set(rules.get(l, [])) & {1, 6, 8}: why.append("looks after " + joinand([{1: "your own body", 6: "illness and recovery", 8: "long-term health"}[h] for h in sorted(set(rules[l]) & {1, 6, 8})]))
            if P[l].get("dignity") == "debilitated": why.append("is weak")
            if house[l] in (6, 8, 12): why.append({6: "sits where illness and recovery are read", 8: "sits where long-term health is read", 12: "sits where rest, sleep and hospital costs are read"}[house[l]])
            ar = [BODY[l][0]] + ([SIGN_BODY[int(P[l]['longitude'] // 30)]] if l not in ("Rahu", "Ketu") else [])
            ar += [SIGN_BODY[(asc + h - 1) % 12] for h in sorted(set(rules.get(l, [])) & {6, 8})]
            area = joinand(list(dict.fromkeys(ar)))
            reason = (f"In your chart {l} " + joinand(why) + ". ") if why else ""
            bits.append(f"{l} runs this time. {reason}Tradition links it to {area}."); tests += BODY[l][1]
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
        rkey = run.replace(" / ", "/")
        trs = [e for e in TR if e[0].replace("<b>", "").replace("</b>", "").endswith(str(y))]
        tx = lambda e: f"{e[0].replace('<b>', '').replace('</b>', '')}: {e[1]} {e[2]}"
        ev = [f"{fmt(a)}: {ad}'s sub-period starts" for md, ad, a, z in ads if a.year == y and a > T0]
        ev += [tx(e) for e in trs if e[1] in ("Saturn", "Rahu") and "going back" not in e[2]]
        r = yp.get(y) or {}
        ev += r.get("child", [])
        if r.get("property_months"): ev.append("buying months: " + ", ".join(MON[m - 1] for m in r["property_months"]))
        ev += [tx(e) for e in trs if e[1] == "Jupiter" and "going back" not in e[2]]
        st = stage_at(mid)
        yr.append([f"<b>{y}</b>", str(y - by), run, f"<b>{WORD[bd]}</b>; {REL[rb]}", "; ".join(ev[:4]) or "-", do_text(st, rb, datetime(y, 1, 1), datetime(y, 12, 31), rkey)])
    goods = sorted([x for x in ad_info if x[5] == "good"], key=lambda x: -avg(work, x[4]))[:3]
    hards = sorted([x for x in ad_info if x[5] == "hard"], key=lambda x: avg(work, x[4]))[:3]
    # ---------- timeline: one row per sub-period, every system that runs, expect / do / don't / remedy (owner, 12 Dec 2026)
    sys.path.insert(0, os.path.join(REPO, "tarot-talk", "astro-engine", "rules"))
    from remedy_systems import STOTRAS
    from remedy_universe import PLANET as RU, NAKSHATRA, ZONE_REMEDY, NAVAGRAHA_STOTRA, nakshatra_mantra
    import problem_reading as PRD, balance as BAL
    from domain_model import DOMAINS as _DM
    _ks = [k for k in _DM if any(w in k for w in ("career", "debt", "money", "business", "saving"))]
    _ctx = PRD._context(b, t0.date().isoformat())
    DEC = BAL.decide(_ctx, {k: PRD.domain_reading(b, k, t0, None, _ctx) for k in _ks}, "", t0, None, b)
    def rem_line(l):
        """Remedy for a planet as the balance engine decides it: strengthen, calm or conduct only; daan only when allowed."""
        d = DEC.get(l) or {"action": "protect", "prayer_ok": False, "daan_ok": False}; r = RU[l]
        if not d["prayer_ok"]:
            return f"{l}: close to enough already; no extra remedy, just steady conduct (serve {r['seva'].split(',')[0]})."
        t = f"{l} ({'build up' if d['action'] == 'strengthen' else 'calm down'}): {r['stotra'].split(';')[0]} on {r['day']}."
        t += f" Give {r['daan'].split(',')[0]} on {r['day']}." if d["daan_ok"] else " Do not give away its things: that would weaken it further or it rules what you want to grow."
        return t
    from vastu16 import PLANET_ZONE, MAIN, degrees
    from money_map import LEAK_VIA
    PLAIN = {"Sade Sati": "Sade Sati (Saturn over your Moon)", "Saturn 8th from Moon": "Saturn in a testing spot from your Moon",
             "Saturn 4th from Moon": "Saturn unsettling home and mind", "Yogini Sankata": "a crisis-cycle year (Yogini)"}
    def first(t): return (t or "").split(". ")[0].rstrip(".") + "." if t else ""
    def slow_at(t):
        out = []
        for pl in ("Saturn", "Jupiter", "Rahu"):
            w = [x for x in WIN if x[2] == pl and x[0] <= t]
            if w: out.append(f"{pl}: {SHORT[w[-1][4]]}")
        return out
    tl = []
    for md, ad, a, z, ii, bd, st in ad_info:
        fl = flags_in(a, z)
        run = [f"<b>{md} / {ad}</b> period"] + slow_at(a + (z - a) / 3) + [PLAIN.get(f, f) for f in fl]
        s_w = score5(avg(work, ii)); s_m = score5(sum((P_["money_debt"][i] + work[i]) / 2 for i in ii) / len(ii)) if ii else 3
        rd = RD.get(f"{md}/{ad}") or {}
        expect = f"Work {s_w}/5, money {s_m}/5. " + first(rd.get("why") or active(ad, md))
        do = first(rd.get(path)) or DO[st["kind"]][bd]
        dont = []
        if fl: dont.append("No big buys, no new loans")
        if bd == "hard": dont.append("no job switch or new venture")
        h = house.get(ad, 0)
        if h in LEAK_VIA and (set(rules.get(ad, [])) | {h}) & {6, 8, 12}: dont.append(LEAK_VIA[h][1].split(";")[0].rstrip("."))
        dont = "; ".join(dont) + "." if dont else "Nothing special beyond your usual rules."
        vz = PLANET_ZONE.get(ad)
        dd_ = DEC.get(ad) or {}
        rem = rem_line(ad) + (f" <b>Home:</b> {MAIN[vz[0]]} ({degrees(vz[0])}): {first(vz[1])}" if vz and dd_.get("action") == "strengthen" and dd_.get("prayer_ok") else "")
        tl.append([f"<b>{fmt(a)}</b> to {fmt(z)}<br>age {age(a)}", "<br>".join(run), expect, do, dont, rem])
    band_row = next((x for x in pack["bands"] if x["key"] == path), {})
    name = {"ops": "Operations", "property": "Property", "accounts": "Accounts"}.get(path, path)
    # ---------- one card per sub-period: every fact appears once, inside the period it belongs to
    HB = {}   # health notes by period start, only where the engine says more care
    for md, ad, a, z, ii, bd, st in ad_info:
        if band(100 - avg(P_["health"], ii)) != "good": continue
        hp = health_planets(ad) or [md]
        l = hp[0]
        ar = [BODY[l][0]] + ([SIGN_BODY[int(P[l]['longitude'] // 30)]] if l not in ("Rahu", "Ketu") else [])
        HB[a] = (l, joinand(list(dict.fromkeys(ar))), ", ".join(BODY[l][1][:3]))
    seen_health = {}
    def short(pl, hl, back):
        first = SLOW[pl][hl].split(". ")[0].rstrip(".")
        return f"{pl} {'goes back to' if back else 'moves to'} the part of your chart for {SHORT[hl]}: {first.lower() if first[:2] not in ('A ', 'An') else first[0].lower() + first[1:]}"
    cards, done_old = [], False
    for md, ad, a, z, ii, bd, st in ad_info:
        if age(a) >= 80:
            if done_old: continue
            done_old = True
            z = T1; ii = span_idx(a, z); bd = band(avg(work, ii)); key = md
            head = f"{fmt(a)} to {fmt(z - timedelta(days=1))} · {md} main period · age {age(a)} and after"
        else:
            key = f"{md}/{ad}"
            head = f"{fmt(a)} to {fmt(z)} · {md} / {ad} · age {age(a)}"
        rb = band(avg(rel, ii))
        rd = RD.get(key) or {}
        mdspan = next((f"{a_.year} to {z_.year}" for l_, a_, z_ in mds if l_ == md), "")
        items = [f"<b>How good for this work:</b> {outlook(avg(work, ii), rb, md, mdspan)}" + (f" Strongest months inside this period: {best_months(ii)}." if len(ii) >= 3 else ""),
                 f"<b>What to do:</b> {do_text(st, rb, a, z, key)}"]
        ev = [f"{fmt(w[0])}: {short(w[2], w[4], w[5])}" for w in WIN if a <= w[0] < z and w[0] > T0 and w[2] in ("Saturn", "Rahu")]
        ev += [f"{fmt(w[0])}: {short(w[2], w[4], w[5])}" for w in WIN if a <= w[0] < z and w[0] > T0 and w[2] == "Jupiter" and not w[5]]
        if ev: items.append("<b>Dates inside:</b> " + "; ".join(ev[:6]) + ("; and more" if len(ev) > 6 else "") + ".")
        bm = [f"{MON[m - 1]} {y}" for y in range(a.year, z.year + 1) for m in (yp.get(y) or {}).get("property_months", []) if a <= datetime(y, m, 15) < z]
        if bm: items.append(f"<b>Good months to buy property</b> (from savings only): {', '.join(bm)}.")
        kids = [c for y in range(a.year, z.year + 1) for c in (yp.get(y) or {}).get("child", []) if a <= datetime(y, 4, 1) < z and "college fees" not in c and "last years" not in c]
        if kids: items.append(f"<b>Your child:</b> {'; '.join(kids)}.")
        if a in HB:
            l, area, tests = HB[a]
            if l in seen_health: items.append(f"<b>Health:</b> the same care as in {seen_health[l]}: {area}.")
            else:
                items.append(f"<b>Health:</b> more care than usual. {l} runs this time, and tradition links it to {area}. Keep these tests up to date: {tests}.")
                seen_health[l] = f"the {md} / {ad} period"
        cards.append({"type": "card", "h": head, "body": rd.get("why") or active(ad, md), "items": items,
                      "color": {"good": "green", "mixed": "gold", "hard": "bad"}[bd]})
    # ---------- next five years: only the moments when something changes
    nx = []
    prev = None
    for md, ad, pdl, a, z in pds:
        if a >= datetime(Y0 + 5, 1, 1): continue
        ii = span_idx(a, z); b_ = band(avg(rel, ii)) if ii else "mixed"
        if a > T0 and (pdl == ad or b_ != prev):
            nx.append((a, f"{ad} / {pdl} period", {"good": "Better for this work than the months around it. ", "mixed": "", "hard": "Slower for this work than the months around it. "}[b_] + (RD.get(f"{md}/{ad}", {}).get(path, "") if pdl == ad else DO[stage_at(a)["kind"]][b_])))
        prev = b_
    for w in WIN:
        if T0 < w[0] < datetime(Y0 + 5, 1, 1):
            nx.append((w[0], f"{w[2]} {'goes back' if w[5] else 'moves'}", SLOW[w[2]][w[4]]))
    for y in range(Y0, Y0 + 5):
        r = yp.get(y) or {}
        for c in r.get("child", []):
            if "last years" not in c: nx.append((datetime(y, 4, 1), "Your child", c[0].upper() + c[1:] + "."))
    nx.sort(key=lambda x: x[0])
    def care(t):
        f = flags_in(t, t)
        return f" Careful time ({', '.join(f)}): no big buys, no loans." if f else ""
    nx_rows = [[f"<b>{fmt(t)}</b>", w, t_ + (care(t) if w != "Your child" else "")] for t, w, t_ in nx]
    # ---------- health: each body theme once, with its periods
    themes = {}
    for a, (l, area, tests) in HB.items():
        themes.setdefault(l, [area, tests, []])[2].append(f"{MON[a.month - 1]} {a.year}")
    hrows = [[f"<b>{l}</b>", area, tests, ", ".join(ps)] for l, (area, tests, ps) in themes.items()]
    band_row = next((x for x in pack["bands"] if x["key"] == path), {})
    name = {"ops": "Operations", "property": "Property", "accounts": "Accounts"}.get(path, path)
    goods = sorted([x for x in ad_info if x[5] == "good"], key=lambda x: -avg(work, x[4]))[:3]
    hards = sorted([x for x in ad_info if x[5] == "hard"], key=lambda x: avg(work, x[4]))[:3]
    pages = [
        {"kick": "The answer", "title": plan.get("headline", f"{name}: your 50 years, date by date"),
         "lead": f"In the chart test this way of work is <b>{band_row.get('vs_top', '')}</b> and ranks <b>#{band_row.get('money_rank', '-')}</b> for money. {plan.get('flow', '')}",
         "blocks": [{"type": "table", "head": ["When", "Stage", "What"], "widths": [150, 150, None],
                     "rows": [[f"{s_['from']} to {s_['to']}", f"<b>{s_['title']}</b>", s_["what"]] for s_ in stages]},
                    {"type": "cards", "cols": 2, "items": [
                        {"h": "Best periods for this work", "color": "green", "body": "<br>".join(f"<b>{fmt(a)} to {fmt(z)}</b> ({md} / {ad}, {score5(avg(work, ii_))} out of 5)" + (f": careful inside ({', '.join(flags_in(a, z))})" if flags_in(a, z) else "") for md, ad, a, z, ii_, *_ in goods) or "-"},
                        {"h": "Hardest periods for this work", "color": "bad", "body": "<br>".join(f"<b>{fmt(a)} to {fmt(z)}</b> ({md} / {ad}, {score5(avg(work, ii_))} out of 5)" for md, ad, a, z, ii_, *_ in hards) or "-"}]},
                    {"type": "note", "text": "How to read this report: each period below is written once, with why it works the way it does, what to do, the dates that fall inside it, and the health and family points that belong to it. Each period gets one score out of 5 for this work: all the periods of your next 50 years are compared with each other, so 5 means one of your best times and 1 one of your hardest. No rupee amounts: nobody can say from a chart whether you will make 10 lakh or 10 crore. Astrological timing is traditional guidance and is not proven to beat chance."}]},
        {"kick": "Big periods", "title": "The four main periods of the next 50 years",
         "blocks": [{"type": "table", "head": ["Dates", "Age", "Period", "What this period means for you", "Score for this work"], "widths": [110, 50, 55, None, 70], "rows": md_rows}]}]
    TLN = 3
    for k in range(0, len(tl), TLN):
        pages.append({"kick": "Timeline", "title": f"{tl[k][0].split('</b>')[0][3:]} onwards" + (" (cont.)" if k else ""),
                      "lead": "" if k else "Read one row at a time: what is running, what to expect, what to do, what not to do, and the remedy for that time.",
                      "blocks": [{"type": "table", "head": ["When", "What is running", "What to expect", "Do", "Don't", "Remedy"],
                                  "widths": [70, 110, None, 120, 100, 130], "font": 7.8, "rows": tl[k:k + TLN]}]})
    for k in (range(0, len(cards), 2) if plan.get("style") == "detailed" else []):
        pages.append({"kick": "Period by period", "title": f"{cards[k]['h'][:cards[k]['h'].index(' to ')].split()[-1]} to {cards[min(k + 1, len(cards) - 1)]['h'].split(' · ')[0].split()[-1]}",
                      "blocks": cards[k:k + 2]})
    for k in (range(0, len(nx_rows), 16) if plan.get("style") == "detailed" else []):
        pages.append({"kick": "The next five years", "title": f"What changes when, {Y0} to {Y0 + 4}" + (" (cont.)" if k else ""),
                      "lead": "" if k else "Only the dates when something changes: a new period, a slow planet moving, a school milestone.",
                      "blocks": [{"type": "table", "head": ["Date", "What changes", "What it means for you"], "widths": [90, 120, None], "font": 8.8, "rows": nx_rows[k:k + 16]}]})
    pages.append({"kick": "Milestones", "title": "When to make each move",
                  "blocks": [{"type": "table", "head": ["Stage dates", "Move", "What it needs", "First good month", "Best months"], "widths": [110, 100, None, 80, 140], "font": 8.8, "rows": mil}]})
    from money_map import money_pages
    pages += money_pages(work=work, P=P, house=house, rules=rules, SHORT=SHORT, ad_info=ad_info, P_money=P_["money_debt"], score5=score5,
                         fmt=fmt, stages=stages, RD=RD, plan=plan, join=joinand)
    ru_rows = []
    for l in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"):
        dx = DEC.get(l); r = RU[l]; zc = PLANET_ZONE[l][0]; kp, av, col = ZONE_REMEDY[zc]
        if not dx: continue
        act = {"strengthen": "Build up", "calm": "Calm down", "protect": "Leave as it is", "channel": "Use it well"}.get(dx["action"], dx["action"])
        if not dx["prayer_ok"]:
            what = f"Close to the right level already, so no mantra or giving. Steady conduct: serve {r['seva']}."
            left = "Mantra and giving away its things: not needed, and too much of a planet is also harmful."
        else:
            what = f"<b>Stotra:</b> {r['stotra']}<br><b>Mantra:</b> {r['beej']}<br><b>Navagraha verse:</b> <i>{NAVAGRAHA_STOTRA[l]}</i>" + (f"<br><b>Give:</b> {r['daan']} on {r['day']}" if dx["daan_ok"] else "")
            left = ("Giving away its things is left out: " + (dx["why"][0] if dx["why"] else "it would weaken a planet you need.")) if not dx["daan_ok"] else "Costly items are left out."
        zone = (f"<b>{MAIN[zc]}</b> ({degrees(zc)})<br>Keep: {kp}<br>Avoid: {av}" if dx["action"] == "strengthen" and dx["prayer_ok"]
                else f"<b>{MAIN[zc]}</b> ({degrees(zc)})<br>Keep it clean and tidy; add nothing for this planet" + (", since it is being calmed." if dx["action"] == "calm" else "."))
        ru_rows.append([f"<b>{l}</b><br>{act}", what, left, zone])
    nki = int(P["Moon"]["longitude"] // (360 / 27)); nk = NAKSHATRA[nki]
    for k_ in range(0, len(ru_rows), 5):
        pages.append({"kick": "Remedies", "title": "Your remedy set, planet by planet" + (" (cont.)" if k_ else ""),
                      "lead": f"Each planet is first judged: build it up, calm it down, or leave it. A weak planet you need is never weakened further by giving its things away. Free or cheap only. Your birth star is {nk[0]}: its deity is {nk[1]} and its tree is {nk[2]}; caring for that tree and saying '{nakshatra_mantra(nki)}' on your birth-star day are traditional remedies.",
                      "blocks": [{"type": "table", "head": ["Planet", "What to do", "Left out, and why", "Home zone (Vastu, compass)"],
                                  "widths": [70, None, None, 150], "font": 8.2, "rows": ru_rows[k_:k_ + 5]},
                                 {"type": "note", "text": "Safety: no fasting if pregnant, diabetic, on medicine, elderly or unwell; some trees (Aak, Kuchla) have poisonous parts, so keep them from children and pets. Sources: navagraha homa list (BPHS), Navadhanya temple practice, mantra tradition, nakshatra-tree lists, and the modern 16-zone Vastu school. Anything costly is left out on purpose. Remedies are tradition, not proven to change events."}]})
    pages.append({"kick": "Health", "title": "The body areas to watch, each once",
                  "lead": "Tradition links some periods to parts of the body. This is not a forecast of illness: it tells you which test to keep up to date, and when.",
                  "blocks": [{"type": "table", "head": ["Planet", "Body area (tradition)", "Tests", "Periods that start in"], "widths": [60, None, 170, 150], "font": 9, "rows": hrows},
                             {"type": "table", "head": ["Age", "Standard checks (ask your doctor)"], "widths": [90, None], "rows": screen},
                             {"type": "note", "text": "See a doctor for any symptom, whatever the period says."}]})
    pages.append({"kick": "How we checked", "title": "How this report was made and checked",
                  "blocks": [{"type": "list", "items": [
                      "Every date comes from the engine: the main, sub and small periods (Vimshottari) and the exact day each slow planet changes sign (Lahiri, IST).",
                      "Chance for this work = the engine's 50-year work score for this way of work (chart strength, yogas, KP, Jaimini, real life) plus the area scores of each month, ranked against your own 50 years.",
                      "The reading of each period was written for this chart, from the planets' houses, strength and their positions from each other, and checked against the engine's chance for that period.",
                      "Gates passed before sending: every chart fact declared used or not, plain words, no keyword labels, no decimal scores, no 'best' time inside a careful transit without saying so, no illness or fear forecasts, no rupee forecasts, client data kept out of the public code.",
                      "Legal deadlines and your real numbers always come before good dates. Astrological timing is traditional guidance; tests on public birth data have not shown it beats chance."]},
                     {"type": "cta", "h": "Talk to Sakshi", "body": "WhatsApp 70429 07118 · guidance from ₹99"}]})
    return {"title": f"{name}<br>50-Year Plan", "subtitle": f"{Y0} to {Y1}: each period once, with its dates, why it works that way, and what to do",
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
