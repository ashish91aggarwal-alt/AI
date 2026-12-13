"""
Problem readings for a client: the same chart read separately for each problem the person brings
(money, health, marriage ...), in plain words, with a remedy plan per problem and one person-level plan (arbiter.py).

Feeds the kundli report ("Your questions" part). Gems are never printed in a report (report rule);
the avoid list still says which gems must not be worn.

CLI:
  python3 problem_reading.py --date 1990-03-15 --time 10:20 --lat 26.91 --lon 75.79 --tz 5.5 \
      --problems "money, debt, health" [--gender male|female] [--today 2026-12-05] [--json]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(__file__))
from chart import BirthData                                  # noqa: E402
import safety_gate as SG                                     # noqa: E402
import arbiter as AR                                         # noqa: E402
import balance as BAL                                        # noqa: E402
import remedy_audit as RAUD                                   # noqa: E402
import plan_dates as PD                                      # noqa: E402
import plan_safety as PS                                     # noqa: E402
import fault_funnel as FF                                    # noqa: E402
from domain_model import DOMAINS, PLANETS, domain_reading, _context   # noqa: E402
import life_plan as LP                                                                # noqa: E402

HOUSE_SHORT = {1: "self and body", 2: "money and family", 3: "effort and siblings", 4: "home and peace",
               5: "children and intellect", 6: "debts, illness and rivals", 7: "marriage and partners",
               8: "sudden events", 9: "luck and father", 10: "career and status", 11: "income and gains",
               12: "expenses and foreign lands"}
ORD = {1: "1st", 2: "2nd", 3: "3rd"}

# simple words a client uses -> area keys (checked before the keyword lists in domains.json)
ALIASES = {
    "money": ["money_income", "savings_retention"], "paisa": ["money_income", "savings_retention"],
    "income": ["money_income"], "earning": ["money_income"], "kamai": ["money_income"],
    "savings": ["savings_retention"], "saving": ["savings_retention"], "bachat": ["savings_retention"],
    "money not staying": ["savings_retention", "expenses_losses"], "paisa nahi tikta": ["savings_retention", "expenses_losses"],
    "debt": ["debt_loans"], "loan": ["debt_loans"], "karz": ["debt_loans"], "emi": ["debt_loans"],
    "expenses": ["expenses_losses"], "kharcha": ["expenses_losses"], "loss": ["expenses_losses"],
    "job": ["career_job"], "career": ["career_job"], "naukri": ["career_job"], "promotion": ["career_job"],
    "business": ["business"], "dhandha": ["business"], "vyapar": ["business"],
    "respect": ["status_reputation"], "izzat": ["status_reputation"], "status": ["status_reputation"],
    "love": ["love_romance"], "relationship": ["love_romance"], "pyaar": ["love_romance"],
    "marriage": ["marriage_timing"], "shaadi": ["marriage_timing"], "rishta": ["marriage_timing"],
    "married life": ["marital_harmony"], "husband": ["marital_harmony"], "wife": ["marital_harmony"],
    "children": ["children_conception", "children_wellbeing"], "child": ["children_wellbeing"],
    "pregnancy": ["children_conception"], "santan": ["children_conception"],
    "health": ["health_physical"], "sehat": ["health_physical"], "mental health": ["mental_health"], "mental": ["mental_health"],
    "depression": ["mental_health"], "tension": ["mental_health"], "overthinking": ["mental_health"],
    "stress": ["mental_health"], "mind": ["mental_health"], "anxiety": ["mental_health"], "sleep": ["sleep_recovery"],
    "family": ["family_harmony"], "parivar": ["family_harmony"], "in-laws": ["in_laws"],
    "mother": ["mother"], "father": ["father"], "siblings": ["siblings"], "friends": ["friends_networks"],
    "property": ["property_home"], "house": ["property_home"], "ghar": ["property_home"], "car": ["vehicles_comforts"],
    "studies": ["education_school"], "exam": ["education_school"], "padhai": ["education_school"],
    "higher studies": ["higher_education"], "phd": ["higher_education"],
    "luck": ["luck_fortune"], "bhagya": ["luck_fortune"], "spiritual": ["spirituality"],
    "court": ["legal_disputes"], "case": ["legal_disputes"], "enemies": ["enemies_competition"],
    "competition": ["enemies_competition"], "foreign": ["travel_foreign"], "abroad": ["travel_foreign"],
    "videsh": ["travel_foreign"], "government": ["government_authority"], "speech": ["speech_communication"],
    "confidence": ["self_personality"], "suicide": ["mental_health"], "self harm": ["mental_health"],
    "khudkushi": ["mental_health"], "marna chahta": ["mental_health"], "want to die": ["mental_health"], "general": ["general"], "overall": ["general"],
    # areas added after the completeness review (Dec 2026)
    "divorce": ["separation_divorce"], "talaq": ["separation_divorce"], "separation": ["separation_divorce"],
    "sasural": ["in_laws"], "saas": ["in_laws"], "in laws": ["in_laws"],
    "elder parents": ["elder_care"], "parents health": ["elder_care"], "grief": ["grief_loss"], "loss of loved one": ["grief_loss"],
    "lonely": ["loneliness"], "akelapan": ["loneliness"], "addiction": ["addiction_recovery"], "nasha": ["addiction_recovery"],
    "sharab": ["addiction_recovery"], "alcohol": ["addiction_recovery"], "neend": ["sleep_recovery"], "insomnia": ["sleep_recovery"],
    "weight": ["fitness_nutrition"], "fitness": ["fitness_nutrition"], "burnout": ["burnout_stress"], "work stress": ["burnout_stress"],
    "abuse": ["domestic_safety"], "violence": ["domestic_safety"], "maarpeet": ["domestic_safety"],
    "fraud": ["fraud_cyber"], "scam": ["fraud_cyber"], "dhokha": ["fraud_cyber"], "insurance": ["insurance_protection"],
    "tax": ["tax_compliance"], "gst": ["tax_compliance"], "jaydad": ["inheritance_disputes"], "property dispute": ["inheritance_disputes"],
    "construction": ["home_construction"], "renovation": ["home_construction"], "rent": ["rental_tenancy"], "kiraya": ["rental_tenancy"],
    "shifting": ["relocation"], "transfer": ["relocation"], "pr": ["immigration_settlement"], "visa": ["immigration_settlement"],
    "settle abroad": ["immigration_settlement"], "startup": ["entrepreneurship"], "leadership": ["leadership"],
    "sales": ["sales_negotiation"], "instagram": ["public_image_online"], "social media": ["public_image_online"],
    "image": ["public_image_online"], "upsc": ["competitive_exams"], "neet": ["competitive_exams"], "jee": ["competitive_exams"],
    "art": ["creative_expression"], "music": ["creative_expression"], "purpose": ["purpose_meaning"],
    "community": ["community_belonging"], "seva": ["service_giving"], "daan": ["service_giving"], "pet": ["pets_animals"],
    "productivity": ["productivity_time"], "procrastination": ["productivity_time"],
}


# money phrases a client types (case T1: 'money not saving' missed Savings). They refine the keyword result only for a
# money question: when the keywords find a non-money area ('save my marriage', 'income tax notice'), the keywords win.
MONEY_AREAS = {"money_income", "savings_retention", "expenses_losses", "debt_loans"}
PHRASES = [
    (r"(money|paisa|paise|salary|income)\b.*\b(not sav|no sav|nahi bach|not stay|nahi tik)|\b(can'?t|cannot|unable to|not able to) save\b"
     r"|\bno savings?\b|\bsavings?\b|\bbachat\b|paisa nahi bacht", ["savings_retention"]),
    (r"salary (finishes|ends|is gone|khatam)|salary.*month end|mahine ke ant", ["savings_retention", "expenses_losses"]),
    (r"overspend|spend(ing)? (too much|on (shopping|comfort))|\bkharch", ["expenses_losses"]),
    (r"\b(income|kamai|earning|salary)\b.*\b(stuck|low|less|not (growing|increasing)|ruki|kam)\b", ["money_income"]),
    (r"\b(debt|loan|karz|karza|emi|udhaar|credit card dues?)\b", ["debt_loans"]),
]


def _keywords(part: str) -> list:
    """the longest matching keyword wins ('mental health' over 'health'); top two areas"""
    hits = []
    for k, d in DOMAINS.items():
        if k.startswith("_"):
            continue
        # whole words only ('car' must not match 'career'); Devanagari keywords match as plain text
        best = max((len(w) for w in d.get("keywords", []) if w and (re.search(r"(?<!\w)" + re.escape(w) + r"(?!\w)", part) if w.isascii() else w in part)), default=0)
        if best:
            hits.append((best, k))
    return [k for _, k in sorted(hits, key=lambda x: -x[0])][:2]


def resolve(problems: str, relation: str | None = None, debt: str | None = None) -> list:
    """free text ('money, shaadi, sehat') -> ordered unique area keys.
    'marriage' means married-life harmony for someone already married, not marriage timing.
    debt='no' (the client said there is no debt) drops the Debt area, whatever the words matched."""
    out = []
    no_debt = str(debt or "").lower() == "no"
    for part in [p.strip().lower() for p in re.split(r"[,;/\n]+", problems) if p.strip()]:
        keys = [part] if part in DOMAINS else ALIASES.get(part)
        if not keys:
            kw = _keywords(part)
            ph = []
            for rx, ks in PHRASES:
                if re.search(rx, part):
                    ph += [k for k in ks if k not in ph]
            if ph and (not kw or set(kw) & MONEY_AREAS):        # a money question: phrases first, other keyword areas kept
                keys = (ph + [k for k in kw if k not in ph and not (no_debt and k == "debt_loans")])[:2]
            else:
                keys = kw
            if no_debt and keys and all(k == "debt_loans" for k in keys):
                keys = [k for k in kw if k != "debt_loans"] or keys   # 'loan for house' with no debt: keep the house
        # 'business loss' or 'money loss' is about money, not bereavement: grief only with words about a death
        if "grief_loss" in (keys or []) and not re.search(r"grief|death|died|passed away|loved one|bereave|shok|मृत्यु|शोक", part):
            keys = [k for k in keys if k != "grief_loss"]
        if relation == "married":
            keys = ["marital_harmony" if k == "marriage_timing" else k for k in (keys or [])]
        for k in keys or []:
            if k not in out:
                out.append(k)
    if no_debt:
        out = [k for k in out if k != "debt_loans"]
    return out


# C5: words that say the client finds the area hard now ('when will I marry' alone does not)
HARD_WORDS = re.compile(r"\b(not|no|nahi|stuck|hard|problem|problems|issue|issues|loss|losses|delay|delayed|fight|fights|worry|worried|"
                        r"struggl\w*|trouble|kam|less|low|unable|can't|cannot|finish(es)?|debt|tension|stress)\b", re.I)


def _tone(score):
    return "good" if score >= 0.15 else "care" if score <= -0.15 else "mixed"


def _links(why):
    """technical reasons -> short plain phrases"""
    out = []
    for w in why:
        sup = "(supporting)" in w
        w = w.replace(" (supporting)", "")
        m = re.match(r"(rules|sits in|aspects) (\d+)", w)
        if m:
            verb, h = m.group(1), int(m.group(2))
            if not sup or verb == "rules":
                out.append(f"{ {'rules': 'rules', 'sits in': 'sits in', 'aspects': 'looks at'}[verb]} your "
                           f"{ORD.get(h, str(h) + 'th')} house ({HOUSE_SHORT[h]})")
        elif w.startswith("karaka") or w.startswith("chara karaka"):
            out.append("is a natural signifier of this area")
        elif w.startswith("via dispositor"):
            out.append("acts through " + w.split()[-1])
    return out[:2]


def _condition(row, karaka_why):
    bits = []
    dign = [w for w in karaka_why if w in ("exalted", "own", "moolatrikona", "debilitated")]
    if dign:
        bits.append({"exalted": "exalted (very strong)", "own": "in its own sign", "moolatrikona": "in its best sign",
                     "debilitated": "debilitated (weak)"}[dign[0]])
    elif row["S"] < 0.9:
        bits.append("weak")
    elif row["S"] > 1.2:
        bits.append("strong")
    if any(w.startswith("combust") for w in karaka_why):
        bits.append("too close to the Sun")
    role = {"yogakaraka": "the best planet for your lagna", "auspicious": "a helpful planet for your lagna",
            "benefic": "a helpful planet for your lagna", "malefic": "a difficult planet for your lagna",
            "neutral": "neutral for your lagna", "mixed": "mixed for your lagna"}.get(row["role"])
    if 1 in row["owns"]:
        role = "your lagna lord"
    if row["role"] == "node":
        role = "a shadow planet that gives its sign lord's results"
    return ", ".join(bits), role


def cause_line(planet, row, helps: bool, main: bool = True):
    links = _links(row["why_relevant"])
    if planet in ("Rahu", "Ketu"):          # node co-lordship is a school-specific convention
        links = [l.replace("rules your", "co-rules your", 1) for l in links]
    cond, role = _condition(row, row["why_karaka"])
    s = planet + " " + (" and ".join(links) if links else "is linked to this area")
    s += f". It is {role}" if role else ""
    s += f", {cond}" if cond else ""
    s += ". So it " + ("supports this area." if helps else "is the main pressure here now." if main else "also presses on this area.")
    return s


def _item_text(i):
    k, p = i["kind"], i["planet"]
    if k == "practical":
        return i["what"][0].upper() + i["what"][1:] + "."
    if k == "domain":
        return f"{i['what']} ({i['how']})" if i["how"] else i["what"]
    if k == "mantra":
        return f"{p} mantra {i['what']}, 108 times a day" + (" as a calming (shanti) practice" if "shanti" in i["how"] else "")
    if k == "daan":
        return f"Small offering for {p}: {i['what']}, {i['how']}"
    if k == "behaviour":
        return f"For {p}: " + i["what"].replace("; avoid: ", ". Avoid ").replace("channel ", "")
    if k == "puja_stotra":
        return f"For {p}: {i['what']} ({i['how'].split(' (')[0]})"
    return i["what"]


def reading(b: BirthData, keys: list, today: datetime, gender=None, text: str = "", profile: dict | None = None) -> dict:
    """text = the client's own words (safety gate reads them first); profile = time, budget, preference, health flags"""
    gate = SG.scan(text)
    if gate["mode"] == "stop":                     # crisis or danger now: no chart, no remedies
        return {"safety_first": True, "mode": "stop", "must": gate["lines"], "areas": [], "start_with": None,
                "life_plan": [], "research": [], "plan": None,
                "note": "Your safety comes first. When you are safe and ready, the chart reading can wait for another day."}
    profile = dict(profile or {}, **gate["profile"])
    ctx = _context(b, today.date().isoformat())
    areas, R = [], {}
    for k in keys:
        R[k] = domain_reading(b, k, today, gender, ctx)
    sensitive = bool(gate["lines"]) or any(k in ("mental_health", "grief_loss", "addiction_recovery", "domestic_safety") for k in keys)
    faults = FF.cards(ctx, R, sensitive=sensitive, relation=(profile or {}).get("relation"),
                      debt=("debt_loans" in keys or (profile or {}).get("debt") == "yes"))   # chart fault -> remedy funnel
    # Batch B: one balance decision per planet (excess, enough line, dose, own lord, cross-area, friend/enemy, cap)
    dec = BAL.decide(ctx, R, text, today, gender, b)
    for c in faults:
        d = dec.get(c["planet"])
        if not d:
            continue
        c["balance"] = d
        if not d["prayer_ok"]:
            if c.get("worship"):
                c["held_worship"] = c["worship"]
            c["worship"] = None                    # no prayer that would add more of this planet, or more than the need
            ws = [w for w in d["why"] if not w.startswith("it also rules")]
            c["no_worship"] = ("No prayer for " + c["planet"] + " now: " + ("; ".join(ws) if ws else
                               "its pull here is small, so good conduct is enough") + ".")
        if d["excess"] and c["planet"] in BAL.FEEDS:   # B1: nothing that adds more of it (fragrance and decor for Venus ...)
            c["remedies"] = [x for x in c["remedies"] if not re.search(BAL.FEEDS[c["planet"]], x["text"].lower())] or c["remedies"][:1]
        adds = []
        if d["excess"]:                            # B1: restraint first, then an outlet for the same energy
            adds = [FF.PRESSURE_CONDUCT[c["planet"]]["calm"][0], FF.PRESSURE_CONDUCT[c["planet"]]["channel"][0]]
        elif d["action"] == "channel":
            adds = [FF.PRESSURE_CONDUCT[c["planet"]]["channel"][0]]
        norm = lambda t: FF.re.sub(r"\W+", " ", t.lower()).strip()
        for pos, ch in zip((0, 2), adds):            # restraint first, the card's own first step second, the outlet third
            if all(norm(ch) != norm(x["text"]) for x in c["remedies"]):
                c["remedies"].insert(min(pos, len(c["remedies"])), {"axis": "mind", "text": ch, "fault": "balance"})
    fid = {c["planet"]: c["id"] for c in faults}
    said = set()                                   # every explanation is given once across all questions
    def once(key, full, short=None):
        if key in said:
            return short
        said.add(key)
        return full
    for k in keys:
        r = R[k]
        d = DOMAINS[k]
        pr = [x["planet"] for x in r["drivers"][:3] if x["planet"] in fid and any(t["area"] == k for c in faults if c["planet"] == x["planet"] for t in c["touches"])]
        causes = []
        if pr:
            causes.append("Pressed by " + ", ".join(f"{p} ({fid[p]})" for p in pr) + ".")
        causes += [once(("p", x["planet"]), cause_line(x["planet"], x, False, i == 0), f"Also pressed by {x['planet']} (explained above).")
                   for i, x in enumerate(r["drivers"][:2]) if x["planet"] not in fid]
        causes += [once(("s", x["planet"]), cause_line(x["planet"], x, True), f"Helped by {x['planet']} (explained above).")
                   for x in r["supports"][:1]]
        for pt in r.get("patterns", [])[:3]:
            nm = "Obstruction planet" if pt["name"] == "Badhaka lord" else "Pattern: " + pt["name"]
            w_ = pt['why'].replace('_', ' ')
            causes.append(once(("pt", pt["name"], w_), f"{nm}. {w_[0].upper() + w_[1:]}.", None))
        if r.get("varga_note"):
            v = r["varga_note"].split()[0]
            causes.append(once(("v", v), f"Birth-time check: the {v} chart changes if the birth time is off by a few minutes, so this reading leaves it out.", None))
        for c in (r["corroboration"]["checks"] + r["corroboration"]["notes"])[:2]:
            causes.append(once(("c", c["why"]), "Extra chart check: " + c["why"][0].upper() + c["why"][1:] + ".", None))
        causes = [x for x in causes if x]
        if r["score_mode"] != "scored":
            causes = []                           # the chart is not used to judge a care-only or safety question
        drv = {x["planet"] for x in r["drivers"]}
        sup = {x["planet"] for x in r["supports"]}
        md, ad = r["running_dasha"][0], r["running_dasha"][1]
        role = lambda p: "a pressure planet here" if p in drv else "a support here" if p in sup else "not central here"
        roles = [f"{x} is {role(x)}" for x in dict.fromkeys((md, ad)) if role(x) != "not central here"]
        now = ((", ".join(roles) + ". ") if roles else "") + (("This period presses on this area, so go steady and keep the practical steps going."
                  if r["dasha_activation"] < -0.15 else
                  "This period helps this area; use it for steady effort." if r["dasha_activation"] > 0.15 else
                  "This period is mixed for this area."))
        pp = r["corroboration"].get("period")
        if pp and pp["relation"] == "friction" and "period_friction" not in said:   # said once, not in every question
            said.add("period_friction")
            now += " " + pp["note"][0].upper() + pp["note"][1:] + "."
        items = [i for i in r["plan"]["items"] if i["kind"] != "gem"]
        helps = [_item_text(i) for i in items if i["kind"] in ("practical", "domain")][:3]
        # one of each kind keeps the daily load small: the top mantra, conduct, offering and stotra
        practice, seen = [], set()
        for i in items:
            if i["kind"] in ("mantra", "behaviour", "daan", "puja_stotra") and i["kind"] not in seen:
                seen.add(i["kind"]); practice.append(_item_text(i))
        tone = _tone(r["score"]) if r["score_mode"] == "scored" else r["score_mode"]
        sd = r["sides"]
        both = None
        if r["score_mode"] == "scored":
            both = (f"Both sides: {sd['constructive']['what']}: {sd['constructive']['level']}"
                    + (f" ({', '.join(sd['constructive']['planets'])})" if sd['constructive']['planets'] else "")
                    + f"; {sd['adverse']['what']}: {sd['adverse']['level']}"
                    + (f" ({', '.join(sd['adverse']['planets'])})" if sd['adverse']['planets'] else "") + ".")
        areas.append({"key": k, "title": d["en"], "hi": d["hi"], "tone": tone, "score": r["score"],
                      "confidence": r["confidence"], "parent": d.get("parent"), "both_sides": both,
                      "sides": [{"what": sd["constructive"]["what"], "level": sd["constructive"]["level"]},
                                {"what": sd["adverse"]["what"], "level": sd["adverse"]["level"]}] if r["score_mode"] == "scored" else None,
                      "now": now, "causes": causes, "helps": helps[:1], "faults": [c["id"] for c in faults if any(t["area"] == k for t in c["touches"])][:3],
                      "avoid": [a.replace("no ", "Do not wear ", 1) for a in r["plan"]["avoid"]
                                if "harmful planet" in a or "nodes never" in a or "safety gate" in a][:4],
                      "care": d.get("sensitive"),
                      # C5: the client asked because it is hard; if the chart reads it as supportive, say so and go by her life
                      "mismatch": ("Your chart reads this area as supportive, but you say it is hard right now; the plan goes by what you live."
                                   if tone == "good" and HARD_WORDS.search(text or "") else None)})
    lp0 = LP.life_plan(b, keys, today, gender)
    # a real-world step for a question wins over a card step on the same theme (e.g. exercise), so it is said once
    step_themes = set().union(*[FF._theme(x["text"]) for ap in lp0["areas"] for x in ap["do_first"]]) if lp0["areas"] else set()
    for c in faults:
        keep = [x for x in c["remedies"] if not (FF._theme(x["text"]) & step_themes)]
        c["remedies"] = keep or c["remedies"][:1]
    # the daily plan draws its habits from the fault cards (each fault its own advice) and its practices from
    # the worship line of the two most important faults; real-world steps still come from each problem
    RAUD.gate_cards(faults, dec)                    # batch F re-review: card habits, Lal Kitab and worship lines obey the balance decision
    habits = []
    for c in faults:
        for i, x in enumerate(c["remedies"][:3 if (c.get("balance") or {}).get("excess") else 2]):
            habits.append(dict(id=f"{c['id']}_{i}", text=x["text"][0].upper() + x["text"][1:], how="", tier="P", kind="practical",
                               planet=c["planet"], direction="both", dim=x["axis"], role="fault", fault=c["id"],
                               cost=1 if "affordable" in x["text"] else 0, evidence=["practical_advice"]))
    keep_w = BAL.practice_order(faults, dec)          # B3/B6/B7: prayers only at full need, larger need first, at most 2
    practices = [dict(id=f"{c['id']}_w", text=c["worship"], tier="D", kind="devotional", planet=c["planet"],
                      how="" if re.search(r"days?\b", c["worship"].lower()) or not c.get("day") else f"on {c['day']}s",   # its own day: weekly, light
                      direction="both", dim="worship", role="fault", fault=c["id"], cost=0, evidence=["tradition"])
                 for c in faults if c["id"] in keep_w]
    # the life plan's own planet items follow the same decision: no prayer or daan the balance rules out
    ex_feed = [BAL.FEEDS[p] for p, d in dec.items() if d["excess"] and p in BAL.FEEDS]
    def _bal_ok(x):
        if any(re.search(f, x["text"].lower()) for f in ex_feed):
            return False                                  # B1: a line that feeds a planet in excess, whatever its tag
        d = dec.get(x.get("planet"))
        if not d:
            return True
        if x.get("dim") == "worship" or x.get("kind") == "devotional":
            return d["prayer_ok"]
        if x.get("dim") == "giving":
            return d["daan_ok"] or (d["action"] in ("strengthen", "protect") and x.get("direction") != "calm")
        if x.get("direction") == "strengthen":
            return d["action"] == "strengthen"
        return True
    for ap in lp0["areas"]:
        for slot in ("live_by", "optional", "lal_kitab", "practice"):
            held = [x for x in ap.get(slot, []) if not _bal_ok(x)]
            ap[slot] = [x for x in ap.get(slot, []) if _bal_ok(x)]
            if slot == "practice":                       # a prayer at low need is kept as optional, never pushed
                ap["optional"] = ap.get("optional", []) + [x for x in held if not dec.get(x.get("planet"), {}).get("excess")
                                                           and not any(re.search(f, x["text"].lower()) for f in ex_feed)]
    for dd in lp0["by_dimension"]:
        dd["items"] = [x for x in dd["items"] if _bal_ok(x)]
    # a client comes for remedies: when no planet needs a prayer (all needs small), the question's own classical
    # practice is offered instead (Rin Mochan for debt, Sri Suktam for savings ...), one only, never one that feeds
    # a planet the client already has too much of
    if not practices:
        for ap in lp0["areas"]:
            cand = ap.get("practice", []) + [y for y in ap.get("optional", []) if y.get("dim") == "worship" or y.get("kind") == "devotional"]
            cand = sorted(cand, key=lambda y: not re.search(r"days?\b", (y["text"] + " " + (y.get("how") or "")).lower()))  # a weekly day first: light
            x = next((x for x in cand
                      if dec.get(x.get("planet"), {"prayer_ok": True})["prayer_ok"] or x.get("planet") is None
                      and not (x.get("planet") is None and dec.get("Venus", {}).get("excess") and re.search(r"lakshmi|suktam|kanakadhara", x["text"].lower()))), None)
            if x:
                practices = [dict(x, id=x.get("id") or f"area_{ap['area']}_w", role="area_practice", kind="devotional", dim="worship")]
                break
    lp0["start_with"] = dict(lp0["start_with"], habits=habits[:6], practices=practices)
    lp = AR.arbitrate(lp0, profile, faults)
    if "debt_loans" not in keys and (profile or {}).get("debt") != "yes":   # no debt: no debt wording in any step (review, Batch A)
        def _nd(o):
            if isinstance(o, str):
                return re.sub(r";\s*Rin Mochan Mangal Stotra when in debt", "", o)
            if isinstance(o, list):
                return [_nd(v) for v in o]
            if isinstance(o, dict):
                return {k: _nd(v) for k, v in o.items()}
            return o
        lp = _nd(lp)
    # traditional layer kept visible (owner: Rin Mochan, daan etc. must not vanish): each planet card gets its daan
    # (giving away its items calms a pressing planet; the lagna lord is never weakened, so it gets service instead),
    # each question gets its classical stotra. Skipped when the client chose a secular plan.
    secular = (profile or {}).get("preference") == "secular" or (profile or {}).get("faith") == "other"
    import remedy_catalog as RC                 # the catalog source itself, never a compiled copy
    _cat = RC.R
    for c in faults:
        d = c.get("balance") or {}
        if d and c.get("kind") != "pressure" and not d["daan_ok"] and not (c.get("is_lagna_lord") and d["action"] in ("strengthen", "protect")):
            c["daan"] = None                        # Batch B: daan only for a calmed planet at full dose that is not the area's own lord
            c["no_daan"] = ("No daan for this planet: " + ("its pull here is small, so good conduct is enough." if d["action"] == "calm" and d["dose"] == "conduct"
                            else "it also rules or signifies what you asked about, so it is calmed by prayer only." if d["own_lord"]
                            else "it needs good use, not giving away."))
            continue
        if c.get("kind") == "pressure":             # no-fault pressure card: conduct and prayer only, never daan
            c["daan"] = None
            c["no_daan"] = ("No daan for this planet: it is calmed by prayer and conduct only, so nothing it also gives you is given away."
                            if c.get("action") == "calm" else "No daan for this planet: it needs steady, good use, not giving away.")
            continue
        want = "both" if c.get("is_lagna_lord") or d.get("action") == "strengthen" else "calm"
        g = [e for e in _cat if e["planet"] == c["planet"] and e["dim"] == "giving" and e["direction"] == want
             and (want == "calm" or c["planet"] not in RAUD._planet_items(e["text"].lower()))]   # a protected planet: service, never its own things
        c["daan"] = None if secular or not g else g[0]["text"]

    def fmt(x):
        if x.get("role") == "fault":              # the step in full, tagged with its card; the card marks it as planned
            c = next((f for f in faults if f["id"] == x.get("fault")), None)
            return x["text"].rstrip(".") + (f" ({c['planet']} card)" if c else "")
        h = x.get("how") or ""
        return x["text"] + (f" ({h})" if h and h.split()[0].lower().rstrip("s") not in x["text"].lower() else "")
    by_key = {ap["area"]: ap for ap in lp["areas"]}
    for a in areas:
        ap = by_key[a["key"]]                       # match by key, never by position
        a["must"] = ap["must"]
        a["do_first"] = [fmt(x) for x in ap["do_first"]]
        # planet remedies live once, on the fault cards; per problem only real-world steps are listed
        a["live_by"], a["practice"], a["optional"], a["lal_kitab"] = [], [], [], []
        if not secular and a["tone"] not in ("safety_only",):
            a["practice"] = [x for x in (f"{r['name']} ({r['how']})" if r.get("how") else r["name"] for r in (DOMAINS[a["key"]].get("remedies") or []))
                             if not any(re.search(f, x.lower()) for f in ex_feed)][:2]          # B1: not a line that feeds an excess planet
    life = [{"dim": d["en"], "hi": d["hi"], "layer": d["layer_en"], "items": [fmt(x) for x in d["items"]]} for d in lp["by_dimension"]]
    start = {"once": [fmt(x) for x in lp["once"]], "daily": [fmt(x) for x in lp["daily"]],
             "weekly": [fmt(x) for x in lp["weekly"]], "daily_minutes": lp["daily_minutes"],
             "later": [dict(x, text=fmt(x)) for x in lp["later"]], "dropped": lp["dropped"], "review_day": lp["review_day"], "stop_rules": lp["stop_rules"],
             "fallback": lp["fallback"],
             "profile": lp["profile_used"]}
    research = [{"claim": v["claim"], "cite": v["cite"], "url": v["url"], "tier": v["tier"]}
                for k, v in lp["evidence_used"].items()]
    nums = set(re.findall(r"\b(?:1930|181|14416)\b", " ".join(gate["lines"])))   # one line per helpline
    must = gate["lines"] + [m for m in lp["must"] if m not in gate["lines"] and not (nums & set(re.findall(r"\b(?:1930|181|14416)\b", m)))]
    planned = {x["id"]: x["freq"] for x in lp["once"] + lp["daily"] + lp["weekly"] if x.get("role") == "fault"}
    planned.update({x["id"]: "add-later" for x in lp["later"] if x.get("role") == "fault" and x.get("id")})
    for c in faults:
        for i, x in enumerate(c["remedies"]):
            if f"{c['id']}_{i}" in planned:
                x["in_plan"] = planned[f"{c['id']}_{i}"]
        if f"{c['id']}_w" in planned:
            c["worship_in_plan"] = planned[f"{c['id']}_w"]
    # Batch C: fallback with real dates (sub-period and slow-transit changes), money measured in money, one swap at a time
    if start.get("fallback"):
        start["fallback"] = PD.shape_fallback(start["fallback"], PD.triggers(ctx, today, dec, keys, R, faults), dec, faults, keys, start)
    # Batch D2: buffer before a transfer, never borrow for a step, free help first; money she does not control waits
    start = PS.money_safety(start, keys, profile or {})
    # one more pass: a real-world step is listed once: in the plan, or under one question
    seen_steps = {re.sub(r"\W+", " ", t.lower()).strip() for t in start["once"] + start["daily"] + start["weekly"]}
    for a in areas:
        keep = []
        for t in a["do_first"]:
            n = re.sub(r"\W+", " ", t.lower()).strip()
            if n not in seen_steps:
                seen_steps.add(n); keep.append(t)
        a["do_first"] = keep
    md0, ad0 = R[keys[0]]["running_dasha"][0], R[keys[0]]["running_dasha"][1]

    import jyotish_diagnosis as JD                 # the chart's own answer per worry: build / leak / obstruct / burn + remedies
    for a in areas:
        a["jyotish"] = RAUD.reconcile(JD.diagnose(ctx["r"], a["key"], gender), dec, JD.DEITY)   # batch F: one decision for all remedy lines
    RAUD.one_lal_kitab(areas, faults, dec)         # A5 in the engine; never empty afterwards
    from muhurta import task_days                  # good days to act on the step a worry asks for (elective, not a forecast)
    live = (profile or {}).get("live")
    for a in areas:
        try:
            td = task_days(b, a["key"], today, live=live)
        except Exception as e:                     # never silent: Sakshi's copy shows the error
            a["task_days_error"] = f"{type(e).__name__}: {e}"
            td = None
        if td and td["dates"]:
            a["task_days"] = td
    chart_faults = {p: [[t, f] for t, f in FF.detect(p, ctx)] for p in ctx["P"]}
    try:                                            # Sakshi's consultation guide (personality, past checks, not-asked areas)
        from consult_guide import guide_data
        wp = {l["planet"] for a in areas for l in ((a.get("jyotish") or {}).get("lines") or [])}
        guide = guide_data(b, ctx["r"], ctx, keys, today, gender, wp)
    except Exception as e:
        guide = {"error": f"{type(e).__name__}: {e}"}
    try:                                            # why this remedy, why not the usual ones (owner 8 Dec 2026)
        import remedy_why as RW
        wpl = [l["planet"] for a in areas for l in ((a.get("jyotish") or {}).get("lines") or [])]
        ll = ctx["r"]["houses"][1]["lord"] if "houses" in ctx["r"] else None
        why_not = RW.explain(dec, None, list(dict.fromkeys(wpl + ([ll] if ll else []))), {p: [[t, f] for t, f in FF.detect(p, ctx)] for p in ctx["P"]})
    except Exception as e:
        why_not = {"error": f"{type(e).__name__}: {e}"}
    return {"guide": guide, "safety_first": bool(gate["lines"]), "mode": gate["mode"], "faults": faults, "balance": dec, "why_not": why_not, "chart_faults": chart_faults,
            "tried": PS.weigh_tried(b, (profile or {}).get("tried") or [], keys, today, dec),
            "version": PS.version(), "period_lords": [md0, ad0], "gender": gender,
            "live_place": ((profile or {}).get("live") or (None,) * 4)[3],
            "period": f"Your period now: {md0} major period, {ad0} sub-period.", "areas": areas, "must": must, "start_with": start, "life_plan": life, "research": research,
            "note": "A traditional reading to guide reflection and steady effort, not a forecast.",
            "traditions": _traditions(b, ctx, dec, keys, today)}


def _traditions(b, ctx, dec, keys, today):
    try:                                            # batch F: Jaimini / KP deities, eclipse days, extra free practices (Sakshi copy)
        import remedy_universe as RUV
        from chart import vedic_chart
        return RUV.traditions_block(b, vedic_chart(b), dec, keys, today)
    except Exception as e:
        return {"error": f"{type(e).__name__}: {e}"}


LIFE_HOUSE_AREA = {2: "savings_retention", 4: "property_home", 5: "children_wellbeing", 6: "health_physical",
                   9: "luck_fortune", 10: "career_job", 11: "money_income", 12: "travel_foreign"}


def life_tones(b: BirthData, today: datetime, gender=None, relation=None) -> dict:
    """one verdict per house-based life area from the deep model, so the report's life-areas chapter
    and its questions can never disagree (owner: one engine, one priority order)."""
    ctx = _context(b, today.date().isoformat())
    m = {**LIFE_HOUSE_AREA, 7: "marital_harmony" if relation == "married" else "love_romance" if relation == "committed" else "marriage_timing"}
    out = {}
    for h, k in m.items():
        r = domain_reading(b, k, today, gender, ctx)
        sd = r["sides"]
        out[str(h)] = {"key": k, "title": DOMAINS[k]["en"], "mode": r["score_mode"], "confidence": r["confidence"],
                       "tone": _tone(r["score"]) if r["score_mode"] == "scored" else r["score_mode"],
                       "helps": sd["constructive"]["what"] if r["score_mode"] == "scored" else None,
                       "presses": sd["adverse"]["what"] if r["score_mode"] == "scored" else None}
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True); ap.add_argument("--time", required=True)
    ap.add_argument("--lat", type=float, required=True); ap.add_argument("--lon", type=float, required=True)
    ap.add_argument("--tz", type=float, default=5.5); ap.add_argument("--problems", default="")
    ap.add_argument("--life-tones", action="store_true", help="only the per-house life-area verdicts")
    ap.add_argument("--gender"); ap.add_argument("--today"); ap.add_argument("--json", action="store_true")
    ap.add_argument("--notes", default="", help="client's own words; read by the safety gate first")
    ap.add_argument("--minutes", type=int, default=20); ap.add_argument("--budget", default="small", choices=["free", "small", "any"])
    ap.add_argument("--preference", default="both", choices=["both", "secular", "devotional"]); ap.add_argument("--faith", default="hindu")
    ap.add_argument("--flags", default="", help="comma list: pregnant, breastfeeding, minor, medical, eating")
    ap.add_argument("--relation", default=None, help="single, committed or married (spouse steps only for married)")
    ap.add_argument("--debt", default=None, help="yes or no (debt steps only when yes or a debt question)")
    ap.add_argument("--live", default=None, help="lat,lon,tz,name of where the person lives now (times for good days); default birth place")
    ap.add_argument("--tried", default="", help="remedies already tried: 'text|helped; text|no change; text|worse'")
    ap.add_argument("--overdo", default="", help="comma list from the intake: shopping, anger, overthinking, overeating, overworking, phone, gambling, ego")
    ap.add_argument("--money-control", default=None, choices=["yes", "shared", "no"], help="does the client decide how her own money is spent")
    ap.add_argument("--consent-outcomes", default="no", choices=["yes", "no"], help="store anonymised day-1/day-30 numbers (D4)")
    a = ap.parse_args(argv)
    y, m, d = map(int, a.date.split("-")); hh, mm = map(int, a.time.split(":"))
    b = BirthData(y, m, d, hh, mm, a.tz, a.lat, a.lon)
    today = datetime.fromisoformat(a.today) if a.today else datetime.now()
    if a.life_tones:
        print(json.dumps(life_tones(b, today.replace(hour=12), a.gender, a.relation), ensure_ascii=False))
        return 0
    keys = resolve(a.problems, a.relation, a.debt)
    overdo = [PS.OVERDO[w.strip().lower()] for w in a.overdo.split(",") if w.strip().lower() in PS.OVERDO]
    text = a.problems + " " + a.notes + "".join(". " + o for o in overdo)
    profile = {"minutes_per_day": a.minutes, "budget": a.budget, "preference": a.preference, "faith": a.faith, "relation": a.relation, "debt": a.debt,
               **{f.strip(): True for f in a.flags.split(",") if f.strip()}, "money_control": a.money_control,
               "tried": [{"text": t.split("|")[0].strip(), "result": (t.split("|") + [""])[1].strip().lower() or None}
                         for t in a.tried.split(";") if t.split("|")[0].strip()]}
    if a.live:
        la, lo, tzl, nm = (a.live.split(",", 3) + [""])[:4]
        profile["live"] = (float(la), float(lo), float(tzl), nm.strip() or None)
    if SG.scan(text)["mode"] == "stop":
        keys = keys or ["mental_health"]
    if not keys:
        print(json.dumps({"error": f"no life area matched '{a.problems}'", "areas_available": [k for k in DOMAINS if not k.startswith('_')]}))
        return 2
    out = reading(b, keys, today.replace(hour=12), a.gender, text, profile)
    if out.get("mode") != "stop" and a.consent_outcomes == "yes":                  # D4: consented, anonymised, outside the repo
        import outcomes as OC
        try:
            code = OC.new_code()
            if OC.record_plan(code, OC.pattern(out, _context(b, today.date().isoformat())), out["version"], True):
                out["plan_code"] = code
        except Exception as e:
            out["plan_code_error"] = f"{type(e).__name__}: {e}"[:160]
    if out.get("mode") != "stop":
        out["life_tones"] = life_tones(b, today.replace(hour=12), a.gender, a.relation)
    if a.json:
        print(json.dumps(out, ensure_ascii=False, indent=1))
    elif out["mode"] == "stop":
        for m in out["must"]: print("!!", m)
        print(out["note"])
    else:
        for m in out["must"]: print("!!", m)
        for x in out["areas"]:
            print(f"\n## {x['title']} — {x['tone']}\n{x['now']}")
            for c in x["causes"]: print(" -", c)
            for h in x["must"]: print(" !!", h)
            for h in x["do_first"]: print(" 1.", h)
            for h in x["live_by"]: print(" 2.", h)
            for h in x["practice"]: print(" 3.", h)
            for h in x["optional"]: print(" 4. (tradition)", h)
            for h in x.get("lal_kitab", []): print(" 5. (Lal Kitab)", h)
            for v in x["avoid"]: print(" !", v)
        sw = out["start_with"]
        print("\nOnce:"); [print(" -", s) for s in sw["once"]]
        print(f"Daily ({sw['daily_minutes']} min):"); [print(" -", s) for s in sw["daily"]]
        print("Weekly:"); [print(" -", s) for s in sw["weekly"]]
        for x in sw["dropped"]: print(" x", x["text"], "->", x["why"])
        fb = sw["fallback"]
        print("\nIf it does not improve:", fb["how_to_judge"])
        for st in fb["stages"]:
            print(" *", st["when"]); [print("    -", t) for t in st["do"]]
        for t in fb["never"]: print(" !", t)
        print("\nYour life plan:")
        for d in out["life_plan"]:
            print(f" {d['dim']}: " + " | ".join(d["items"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
