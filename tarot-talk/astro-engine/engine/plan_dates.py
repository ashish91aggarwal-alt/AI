"""Dated triggers for a remedy plan (remedy handover Batch C, Dec 2026). Owner rule P3: every plan has a fallback and
named strategy-change triggers, with real dates.

What it gives (all dates IST, from today forward, within HORIZON days):
  - sub-period change: step down the ending sub-lord (light maintenance if it also runs the major period), and re-plan
    the new sub-lord as a swap, never an addition (its action and dose from the balance layer)
  - major-period change, when it falls inside the horizon
  - Saturn: Sade Sati phases (12th, 1st, 2nd from the Moon), dhaiya (4th, 8th from the Moon), the 8th or 12th from
    the lagna; Rahu / Ketu: over the natal Moon sign or the 8th / 12th from the lagna; and when each leaves
  - reviews: day 30 from the start; a fixed date restarts the count (the next review is 30 days after it)
Classical basis: Sade Sati and dhaiya from the Moon sign (Phaladeepika 26); sub-period lords as the timing of a
remedy (BPHS dasha chapters). Our own tests found timing does not beat chance: these dates are when to re-check
the plan, never a forecast."""
from datetime import date, datetime, timedelta

import transits as TR

HORIZON = 730                     # two years ahead
REVIEW_DAYS = 30
SIGNS = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]

SATURN_FROM_MOON = {12: "Sade Sati, phase 1 (Saturn in the 12th from your Moon)", 1: "Sade Sati, phase 2 (Saturn over your Moon)",
                    2: "Sade Sati, phase 3 (Saturn in the 2nd from your Moon)", 4: "Saturn dhaiya (4th from your Moon)",
                    8: "Saturn dhaiya (8th from your Moon)"}
LAGNA_HOUSE = {8: "your 8th house (sudden change)", 12: "your 12th house (expenses, sleep, letting go)"}


def _n(sign, base):
    return (SIGNS.index(sign) - SIGNS.index(base)) % 12 + 1


def _d(s):
    return date.fromisoformat(str(s)[:10])


def _fmt(d):
    return d.strftime("%-d %b %Y")


def _sign_at(planet, d):
    lons = TR.L(TR._jd(datetime(d.year, d.month, d.day, 12)))
    return SIGNS[int(lons[planet][0] // 30)]


def _saturn_hits(sign, moon, lag):
    fm, fl = _n(sign, moon), _n(sign, lag)
    return ([SATURN_FROM_MOON[fm]] if fm in SATURN_FROM_MOON else []) + ([f"Saturn in {LAGNA_HOUSE[fl]}"] if fl in LAGNA_HOUSE else [])


def _node_hits(rahu_sign, moon, lag):
    ketu = SIGNS[(SIGNS.index(rahu_sign) + 6) % 12]
    out = []
    for node, sg in (("Rahu", rahu_sign), ("Ketu", ketu)):
        if sg == moon:
            out.append(f"{node} over your Moon sign")
        if _n(sg, lag) in LAGNA_HOUSE:
            out.append(f"{node} in {LAGNA_HOUSE[_n(sg, lag)]}")
    return out


def _segments(planet, t0, end):
    """[(start_date, sign)] from today to the horizon, one per sign stay"""
    segs = [(t0, _sign_at(planet, t0))]
    for x in TR.ingress_and_stations(datetime(t0.year, t0.month, t0.day), days=(end - t0).days):
        if x["planet"] == planet and x["event"].startswith("enters "):
            segs.append((_d(x["when"]), x["event"][len("enters "):]))
    return segs


def _now_phase(ctx, t0, moon, lag):
    """slow-planet phases already running today"""
    return _saturn_hits(_sign_at("Saturn", t0), moon, lag) + _node_hits(_sign_at("Rahu", t0), moon, lag)


def triggers(ctx, today, dec, keys, readings, faults):
    """-> {"start", "events": [{date, kind, what, plain, do, resets}], "reviews": [date, ...], "now": [...]}
    'resets' marks a fixed date that restarts the review count; a brief retrograde step back does not.
    The wording is advice for a re-check, never a forecast of what will happen."""
    v = ctx["r"]["chart"]
    t0 = today.date() if isinstance(today, datetime) else today
    end = t0 + timedelta(days=HORIZON)
    moon, lag = ctx["P"]["Moon"]["sign"], v["lagna"]["sign"]
    carded = {c["planet"]: c for c in faults}
    money = any(k in ("savings_retention", "expenses_losses", "money_income", "debt_loans") for k in keys)
    import fault_funnel as FF
    events = []

    def act_line(p):
        d = dec.get(p) or {}
        prayer = (carded.get(p) or {}).get("worship") if d.get("prayer_ok") else None
        a = d.get("action", "protect")
        conduct = FF.PRESSURE_CONDUCT[p][a if a in FF.PRESSURE_CONDUCT[p] else "protect"][0]
        word = {"calm": "calm it", "strengthen": "build it gently", "channel": "channel it", "protect": "protect it, do not build it"}.get(a, "protect it")
        press = max([-r["planets"][p]["c"] for r in readings.values() if p in r.get("planets", {})] + [0.0])
        return word, conduct, prayer, press

    # every sub-period change inside the horizon; a major-period change is one line, not two
    mds = v["vimshottari"]["mahadashas"]
    for i, m in enumerate(mds):
        if m["end"] <= t0.isoformat() or m["start"] > end.isoformat():
            continue
        for j, ad in enumerate(m["sub"]):
            sd = _d(ad["start"])
            if not (t0 < sd <= end):
                continue
            word, conduct, prayer, press = act_line(ad["lord"])
            if j == 0:
                pm = mds[i - 1]["lord"] if i > 0 else None
                events.append({"date": sd, "kind": "dasha", "resets": True, "what": f"{m['lord']} major period begins",
                               "plain": f"A new long phase of your chart begins ({m['lord']}): a full re-check with Sakshi",
                               "do": [f"Full re-plan with Sakshi: the {pm} steps end; {m['lord']} ({word}): {conduct.lower()}."]})
                continue
            prev_lord = m["sub"][j - 1]["lord"]
            do = [f"{m['lord']} still runs the major period until {_fmt(_d(m['end']))}: keep only a light {m['lord']} step (one weekly item), do not stop it."
                  if prev_lord == m["lord"] else f"Step {prev_lord}'s remedy down; keep one light {m['lord']} step for the major period."]
            if press > 0.15 or prayer:
                do.append(f"{ad['lord']} now runs the sub-period ({word}): swap in {conduct.lower()}"
                          + (f"; prayer: {prayer.rstrip('.').lower()}" if prayer else "") + ", in place of one current step, never in addition.")
            else:
                do.append(f"{ad['lord']} now runs the sub-period and supports your questions ({word}): no new remedy; its conduct: {conduct.lower()}.")
            swaps = press > 0.15 or bool(prayer)
            events.append({"date": sd, "kind": "dasha", "resets": True, "what": f"{m['lord']}–{ad['lord']} sub-period begins",
                           "plain": f"Your chart moves into a new phase ({ad['lord']}): re-check the plan" + (", swap one step" if swaps else ""), "do": do})
    # slow planets: a phase starts or ends; a retrograde step back is a note that does not restart the count
    for planet, hits_of in (("Saturn", lambda sg: _saturn_hits(sg, moon, lag)), ("Rahu", lambda sg: _node_hits(sg, moon, lag))):
        segs = _segments(planet, t0, end)
        stepped = False
        for k in range(1, len(segs)):
            dt, sg = segs[k]
            prev_sg = segs[k - 1][1]
            old, new = hits_of(prev_sg), hits_of(sg)
            if stepped:                                   # back to the sign it stepped out of: the phase simply continues
                stepped = False
                if sg == segs[k - 2][1]:
                    events.append({"date": dt, "kind": "transit", "resets": False, "what": f"{planet} returns to {sg} after its step back",
                                   "plain": None, "do": ["No change to the plan."]})
                    continue
            nxt = segs[k + 1] if k + 1 < len(segs) else None
            if nxt and nxt[1] == prev_sg and (nxt[0] - dt).days < 365 and k >= 2:
                if set(old) != set(new):                   # a brief retrograde step into another sign and back
                    stepped = True
                    events.append({"date": dt, "kind": "transit", "resets": False,
                                   "what": f"{planet} briefly steps into {sg} until {_fmt(nxt[0])}" + (f" ({', '.join(new)} for a while)" if new else ""),
                                   "plain": None, "do": ["A brief step back, not a new phase: keep the plan as it is."]})
                    continue
            if set(old) == set(new):
                continue
            began = [h for h in new if h not in old]
            ended = [h for h in old if h not in new]
            do, what = [], []
            if ended:
                what.append(" and ".join(ended) + " ends")
                do.append("At this re-check: see whether a step added for that phase, or a restraint step, can be made lighter.")
            if began:
                what.append(" and ".join(began) + " begins")
                if planet == "Saturn":
                    do.append("Re-plan as a swap, not an addition; no extra ritual. Saturn conduct: be punctual, finish pending work, pay helpers fully and on time.")
                    if money and any("12th" in h for h in began):
                        do.append("At this re-check: if your money measure slipped, make the emergency buffer larger before any other saving step.")
                else:
                    do.append("In this phase, wait a day before any big or tempting decision; no new ritual.")
            plain = ("Saturn starts a slower phase for you: re-check the plan" if planet == "Saturn" and began else
                     "Saturn's slower phase for you ends: see if a step can be lighter" if planet == "Saturn" else
                     "Rahu and Ketu move into a new phase for you: re-check the plan" if began else
                     "Rahu and Ketu move off a sensitive point for you: see if a restraint step can relax")
            events.append({"date": dt, "kind": "transit", "resets": True, "what": "; ".join(what) + f" ({planet} enters {sg})",
                           "plain": plain, "do": do})
    events = sorted([e for e in events if t0 < e["date"] <= end], key=lambda e: e["date"])
    # reviews every REVIEW_DAYS; a resetting fixed date restarts the count; none within 10 days before a fixed date
    fixed = [e["date"] for e in events if e["resets"]]
    reviews, cur = [], t0 + timedelta(days=REVIEW_DAYS)
    while len(reviews) < 6 and cur <= end:
        f = next((f for f in fixed if f < cur and (not reviews or f > reviews[-1]) and f > t0), None)
        if f and f > (reviews[-1] if reviews else t0):
            cur = f + timedelta(days=REVIEW_DAYS)
            fixed = [x for x in fixed if x > f]
            continue
        if not any(0 <= (x - cur).days <= 10 for x in fixed):
            reviews.append(cur)
        cur += timedelta(days=REVIEW_DAYS)
    return {"start": t0, "events": events, "reviews": reviews, "now": _now_phase(ctx, t0, moon, lag)}


MONEY_MEASURE = {
    "savings_retention": ("the share of your income you saved this month", "5% or more saved two months running (then aim for 10%)"),
    "expenses_losses": ("what went on wants this month, from your spending log", "wants spending down two months running"),
    "money_income": ("your income this month, and the job or client applications you made each week", "income up, or your set number of applications made every week, two months running"),
    "debt_loans": ("your total debt, and whether any new borrowing happened", "total debt down two months running, with no new borrowing"),
}


def shape_fallback(fb, dated, dec, faults, keys, plan_steps):
    """Batch C: C1 no adding on improvement, taper after 2 steady months; C2 one swap at a time, next cause or a
    direction change; C3 dated triggers merged with the review count; C4 money measured in money"""
    import fault_funnel as FF
    fb = dict(fb)
    # C4: the real measure first, for money questions
    mm = [MONEY_MEASURE[k] for k in keys if k in MONEY_MEASURE]
    if mm:
        fb["measure"] = {"main": mm[0][0], "working": mm[0][1],
                         "also": "On day 1 and at each review: a 0-10 rating for each worry, and how many days you did each step."}
        fb["how_to_judge"] = ("Main measure: " + mm[0][0] + ". Working means " + mm[0][1] + ". Also rate each worry 0-10 on day 1 and at each review, "
                              "and tick how many days you did each step. Trust the money number over the feeling.")
        trig = ["Worse: any new borrowing, a credit-card balance carried over, or savings taken out for wants. Then stop new steps and "
                "get free help first: your district's Financial Literacy Centre (run by the lead bank) or a Centre for Financial Literacy gives free counselling, including on debt."]
    else:
        fb["measure"] = {"main": "a 0-10 rating for each worry", "working": "up by 2 points or more", "also": "how many days you did each step"}
        trig = []
    for p, d in dec.items():
        if d.get("excess"):
            trig.append(f"Too much {p} again: if {', '.join(d['excess'])} keeps going two weeks running, drop anything {p}-flavoured from the plan and tighten the limit you set.")
    fb["triggers"] = trig
    # C2: the next cause, one swap at a time
    live = ("once", "daily", "weekly", "monthly")
    in_plan = {c["planet"] for c in faults if c.get("worship_in_plan") in live or any(x.get("in_plan") in live for x in c.get("remedies", []))}
    ranked = sorted([(d.get("need", 0), p) for p, d in dec.items() if p not in in_plan and d.get("pressure", 0) > 0.15], reverse=True)
    swap = []
    if ranked:
        p = ranked[0][1]
        a = dec[p]["action"] if dec[p]["action"] in FF.PRESSURE_CONDUCT[p] else "protect"
        swap.append(f"Test the next cause, {p}: swap ONE current step for this: {FF.PRESSURE_CONDUCT[p][a][0].lower()}.")
    built = sorted([p for p in in_plan if dec.get(p, {}).get("action") == "strengthen"], key=lambda p: -dec[p].get("need", 0))
    if built:
        p = built[0]
        swap.append(f"Or change direction for {p}: stop building it and channel it instead: {FF.PRESSURE_CONDUCT[p]['channel'][0].lower()}.")
    st = []
    for x in fb["stages"]:
        x = dict(x)
        if x["when"].startswith("Day 30, if a problem improved"):
            x["when"] = "At a review, if it is working (see the measure)"
            x["do"] = ["Keep the same plan; do not add anything.",
                       "After two steady months, make it lighter: keep one step and one prayer as maintenance."]
        elif "nothing improved" in x["when"]:
            trad = [y for y in x["do"] if y.startswith("Swap in this tradition step")]
            x["do"] = ([y for y in x["do"] if not y.startswith("Swap daily steps") and y not in trad] + swap[:1]
                       + (["Change one thing only; judge it at the next review."] if swap else
                          ["No new cause to test yet: keep the plan steady and bring your measure to the next review."]))
            x["later_options"] = swap[1:] + [y.replace("Swap in this tradition step instead of the current one: ", "If you want a different prayer: ") for y in trad]
        elif x["when"].startswith("Day 60"):
            x["do"] = [y.replace("Next steps to add: ", "Next step to swap in (one, in place of a current step): ") for y in x["do"]]
        rv = dated["reviews"]                      # named by order, not day count: a fixed date can move them
        x["when"] = x["when"].replace("Day 30", "First review (" + _fmt(rv[0]) + ")" if rv else "First review").replace(
            "Day 60", "Second review (" + _fmt(rv[1]) + ")" if len(rv) > 1 else "Second review").replace(
            "(fallback plan 2, days 31-60)", "(fallback plan 2)").replace("(fallback plan 3, days 61-90)", "(fallback plan 3)")
        x["do"] = [y.replace("your day-1 and day-60 ratings", "your day-1 and latest ratings") for y in x["do"]]
        st.append(x)
    fb["stages"] = st
    # C3: dated triggers and the review dates
    fb["dated"] = [{"date": e["date"].isoformat(), "what": e["what"], "plain": e.get("plain"), "do": e["do"], "resets": e.get("resets", True)}
                   for e in dated["events"]]
    fb["reviews"] = [d.isoformat() for d in dated["reviews"]]
    fb["start"] = dated["start"].isoformat()
    fb["now_phase"] = dated["now"]
    return fb
