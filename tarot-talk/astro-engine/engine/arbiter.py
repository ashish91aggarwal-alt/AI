"""
Person-level remedy arbiter (re-review MUST 5, Dec 2026).

Takes the life plan (already safety-gated per area) and the client's circumstances, and returns ONE
manageable plan:
  - time budget: daily minutes (default 20); steps beyond it move to 'later', best tiers kept first
  - money budget: free / small / any (default small); costly items dropped with the reason
  - preference: both (default) / secular (no worship or tradition) / devotional; other faiths get
    'a prayer from your own tradition' in place of Hindu stotras
  - contraindications: fasting, food or drink rules, fire and water offerings, animal feeding are
    checked against pregnancy, breastfeeding, minors, medical conditions and eating problems
  - conflicts: if one area calms a planet and another strengthens it, both directions are dropped for
    that planet and only 'good whatever its state' lines stay
  - frequency: one-time steps, daily, weekly; each practice gets a review day and stop rules
Must-know safety lines are never dropped, never counted against the budget.
"""
from __future__ import annotations

import re

MAX_PRACTICES = 2                                       # owner rule P2: never more than 2 remedies (prayers) at a time
DEFAULT = {"minutes_per_day": 20, "budget": "small", "preference": "both", "faith": "hindu"}
COST_OK = {"free": 0, "small": 1, "any": 2}
MIN = {"practical": 10, "devotional": 10, "tradition": 5, "teacher": 15}
REVIEW_DAYS = 30
STOP_RULES = ["Review on day 30: keep what helped, drop what did not.",
              "Stop any practice that adds stress, costs more than planned, or takes time from treatment, work or family.",
              "No practice replaces a doctor, lawyer or financial adviser."]

CONTRA = [  # (pattern, blocked when profile has any of, reason)
    (r"\bfast(ing|s)?\b(?! decision)|upvas|\bvrat\b|nirjala|ekadashi|\broza\b|one meal|skip (a )?meal|no salt|only (fruit|milk|water)",
     {"pregnant", "breastfeeding", "minor", "medical", "eating"},
     "fasting is not advised with pregnancy, breastfeeding, age under 18, a medical condition or an eating problem"),
    (r"copper (vessel|water)|\bherbs?\b|ayurved|\btulsi|kadha|raw garlic|\bdetox|\bcleanse|\bneem\b|ashwagandha|giloy|triphala|"
     r"turmeric milk|haldi doodh|\bhoney\b", {"medical", "pregnant", "breastfeeding", "eating", "minor"},
     "special food or drink rules need your doctor's OK with a medical condition, pregnancy, breastfeeding, age under 18 or an eating problem"),
    (r"\blamp|\bdiya|\bfire|\bhavan|\bhoma|\bincense|\bdhoop", {"minor"}, "fire rituals only with an adult present"),
    (r"cold (bath|shower|water)|ice bath|breath[- ]?hold|kumbhaka|bhastrika|kapalbhati", {"pregnant", "medical"},
     "cold-water and breath-holding practices need your doctor's OK in pregnancy or with a medical condition"),
    (r"\bjog|\brun\b|running|\bhiit\b|vigorous|heavy (lifting|weights)", {"pregnant", "medical"},
     "vigorous exercise only as your doctor advises in pregnancy or with a medical condition; walking is the safe start"),
]
WORSHIP = {"devotional", "tradition", "teacher"}


DAILY = r"daily|every day|each day|most days|each morning|every morning|at night|before bed|at sunrise|each evening|a day\b"
WEEKLY = r"weekly|each week|every week|once a week|\bday a week|on (mon|tues|wednes|thurs|fri|satur|sun)days?|(mon|tues|wednes|thurs|fri|satur|sun)days"
MONTHLY = r"monthly|each month|every month|once a month"
# one-time tasks: done once and reviewed later, never a daily or weekly habit (case T1: 'keep a will' went daily)
ONCE = (r"\b(a will|your will|will up to date|nominee|nomination|health check|check-?ups?|screening|"
        r"insurance cover|term cover|term insurance|open (a|an) |set up (a|an) |register (a|an|your) |book (a|an) )")
RITUAL = (r"stotra|stotram|mantra|chalisa|\bpuja|worship|sahasranama|gayatri|arghya|\btemple|peepal|\bdiya|\blamp|"
          r"\bjapa|\bpaath\b|saptashati|havan|homa|\bvrat\b|\bfast(ing)?\b(?! decision)|\bgive .* on (mon|tues|wednes|thurs|fri|satur|sun)day|"
          r"\bwear |gemstone|rudraksha|yantra|tilak|\bdaan\b|offering|offer (water|flowers|food|prayers?|milk|sweets|arghya)")


def _freq(x):
    h = ((x.get("how") or "") + " " + x.get("text", "")).lower()
    if "worth exploring" in h or re.search(ONCE, h):
        return "once"                                   # a career idea, not a habit
    if re.search(DAILY, h):
        return "daily"
    if re.search(WEEKLY, h):
        return "weekly"
    if re.search(MONTHLY, h):
        return "monthly"
    if x.get("role") == "area":       # real-world steps are one-time unless they read as a habit
        if re.match(r"(list|see|call|file|book|visit|get|collect|write|prepare|register|agree|choose|check|consult|open|set up|take a|ask|report|talk to)\b", x.get("text", "").lower()):
            return "once"
        habit = r"\b(regular|regularly|keep|routine|habit|limit|avoid|each|every|always|stay|track)\b"
        return "daily" if re.search(habit, re.split(r"[;(]", x.get("text", "").lower())[0]) else "once"
    t = x.get("text", "").lower()
    log = re.search(r"\b(write down|note|track|log|record) (every|each|all)\b", t)          # an ongoing log, not a setup
    if not log and re.match(r"(set|write|make a|choose|list|draw up|plan|donate|book|get|mend|settle|reconnect|repay|"
                            r"separate|fix|close old|a single (file|folder)|a written plan|an emergency buffer|open) ", t):
        return "once"                                   # a one-time setup step, then reviewed on day 30
    if x.get("dim") in ("speech", "conduct", "thoughts", "emotions", "values", "desires", "persona", "habits", "food", "clothing"):
        return "daily"                                  # a way of living, kept every day (it costs no extra time)
    if log or re.search(r"\b(every|each|no|not|never|avoid|drop|don't|always|when|whenever|pause|cut|limit|mornings?|meals?|food|"
                        r"portions|clothes|sleep|water|walk|walking|refuse|let go|on waking|before (the )?phone|before sending|"
                        r"end to the|count to|re-check|credit in front|\d+ ?(am|pm))\b", t) or \
            re.match(r"(keep|one|be|speak|stay|respect|build|eat|sleep|drink|walk|treat|honour|honor|listen|work|live|decide) ", t):
        return "daily"                                  # an ongoing rule, conduct or log ('write down every comfort expense')
    if x.get("kind") == "devotional" or x.get("dim") == "worship" or re.search(r"stotra|chalisa|sahasranama|japa|mantra|prayer", t):
        return "daily"                                  # a practice with no day named stays daily, inside the daily minutes
                                                        # (so a weekly default cannot slip extra prayers past the time budget)
    return "weekly"                                     # default, not daily (handover A3; a weekly step is lighter)


def minutes(x):
    """rough daily minutes a step takes; conduct rules ('avoid', 'keep', 'say') cost almost no time"""
    t = ((x.get("text") or "") + " " + (x.get("how") or "")).lower().strip()
    m = re.search(r"(\d+)\s*(min|minutes)", t)
    if m:
        return min(60, int(m.group(1)))
    if re.search(r"\bwalk|exercise|jog|yoga|strength|sport|swim|dance", t):
        return 30
    if re.search(r"stotra|chalisa|sahasranama|saptashati|path\b|japa|mantra", t):
        return 15
    if re.search(r"^(avoid|no |never|keep|be |say|speak|appreciate|accept|refuse|treat|protect|respect|question|notice|decide|ask|let |give credit|pause|count to|write down every|re-read every|note every|track every)", t):
        return 2
    return MIN.get(x.get("kind", "practical"), 10)


def is_ritual(x):
    """a line is a ritual if its main clause is one; a practical line with a side note on tradition
    ('Time outdoors in sport; khadira is ...') stays practical, and safety rules about rituals are not rituals"""
    t = ((x.get("text") or "") + " " + (x.get("how") or "")).lower()
    if re.match(r"(offerings and rituals never|no ritual|never )", t):
        return False
    if x.get("kind", "practical") == "practical":
        t = re.split(r"[;(]", t)[0]
    return bool(re.search(RITUAL, t))


def arbitrate(lp: dict, profile: dict | None = None, faults: list | None = None) -> dict:
    pf = dict(DEFAULT, **{k: v for k, v in (profile or {}).items() if v is not None})
    pf["faith"] = str(pf["faith"]).strip().lower() or "hindu"
    pf["preference"] = str(pf["preference"]).strip().lower()
    flags = {k for k in ("pregnant", "breastfeeding", "minor", "medical", "eating") if pf.get(k)}
    max_cost = COST_OK.get(pf["budget"], 1)
    dropped, kept = [], []

    # planet direction conflicts across areas
    acts = {}
    for ap in lp["areas"]:
        for p in ap["planets"]:
            a = p["action"]
            kind = "calm" if a.startswith("calm") else "strengthen" if a.startswith("strengthen") else "other"
            acts.setdefault(p["planet"], set()).add(kind)
    conflict = {p for p, s in acts.items() if {"calm", "strengthen"} <= s}

    def check(x):
        t = x.get("text", "") + " " + (x.get("how") or "")
        if x.get("cost", 0) > max_cost and x.get("role") != "area":
            return "costs more than your chosen budget"      # real-world steps (doctor, lawyer) are never budgeted away
        if pf["preference"] == "secular" and is_ritual(x):
            return "you asked for a plan without worship or ritual"
        if pf["faith"] != "hindu" and is_ritual(x):
            return "a Hindu practice; a prayer or reflection from your own tradition is suggested instead"
        if x.get("planet") in conflict and x.get("direction") in ("calm", "strengthen"):
            return f"{x['planet']} is calmed in one problem and strengthened in another, so neither is done"
        for pat, bad, why in CONTRA:
            if flags & bad and re.search(pat, t.lower()):
                return why
        return None

    def strip_tradition(x):
        """secular or other-faith client: a practical line keeps its main clause and loses a Hindu side note"""
        if (pf["preference"] == "secular" or pf["faith"] != "hindu") and x.get("kind", "practical") == "practical":
            parts = re.split(r"\s*;\s*", x["text"])
            keep = [parts[0]] + [q for q in parts[1:] if not re.search(RITUAL, q.lower()) and not re.search(r"\bon (mon|tues|wednes|thurs|fri|satur|sun)days?\b|samidh|\bgiving\b", q.lower())]
            if len(keep) < len(parts):
                return dict(x, text="; ".join(keep))
        return x

    def cheap(x):
        if x.get("role") == "area" and x.get("cost", 0) > max_cost:
            t = x["text"].lower()
            hint = (" (free legal aid: NALSA helpline 15100)" if re.search(r"lawyer|legal", t) else
                    " (government hospitals and health centres cost little or nothing)" if re.search(r"doctor|medical|check-up|hospital", t) else
                    " (look for free or low-cost options first)")
            return dict(x, text=x["text"] + hint)
        return x

    cands = []
    for s in lp["start_with"]["steps"]:
        cands.append(dict(s, slot="step"))
    for h in lp["start_with"]["habits"]:
        cands.append(dict(h, slot="habit"))
    for p in lp["start_with"]["practices"]:
        cands.append(dict(p, slot="practice"))
    seen = set()
    for x in cands:
        if x.get("id") in seen:
            continue
        seen.add(x.get("id"))
        why = check(x)
        if why:
            dropped.append({"text": x["text"], "why": why})
            if pf["faith"] != "hindu" and is_ritual(x) and pf["preference"] != "secular" and "own tradition" not in seen:
                seen.add("own tradition")
                kept.append(dict(x, id="own_tradition", text="A short daily prayer or quiet reflection from your own tradition",
                                 how="10 minutes", tier="P", kind="devotional", freq="daily", minutes=10))
            continue
        kept.append(dict(cheap(strip_tradition(x)), freq=_freq(x), minutes=minutes(x)))

    # backfill: if the start list is thin (after the filters), add the best practical lines each problem
    # already chose (live by), so a secular or restricted plan is not left near-empty
    have = {x.get("id") for x in kept} | {x["text"] for x in kept}
    for ap in lp["areas"]:
        for x in ap["live_by"]:
            if len(kept) >= 9:
                break
            if x.get("id") in have or x["text"] in have or check(x):
                continue
            have.add(x.get("id"))
            kept.append(dict(x, slot="habit", freq=_freq(x), minutes=minutes(x)))
    # B7 (owner rule P2): at most 2 prayers or rituals in the plan at once, across all areas; the cards' prayers
    # (chosen by need in the balance layer) come first, the rest wait for day 30
    order = "ASBCPD"
    daily, later, used = [], [], 0
    PRAY = r"\bprayer\b|stotra|chalisa|sahasranama|suktam|aarti|hridayam|japa|mantra|\bpuja\b|namah"
    pr = [x for x in kept if x.get("kind") in WORSHIP or x.get("dim") == "worship" or is_ritual(x) or re.search(PRAY, x.get("text", "").lower())]
    pr.sort(key=lambda x: (x.get("role") != "fault", order.index(x.get("tier", "P")) if x.get("tier", "P") in order else 9))
    for x in pr[MAX_PRACTICES:]:
        kept.remove(x)
        later.append({"text": x["text"], "id": x.get("id"), "role": x.get("role"), "fault": x.get("fault"),
                      "why": f"at most {MAX_PRACTICES} prayers at a time; swap one in only if a first one stops fitting"})
    dev_first = pf["preference"] == "devotional"
    for x in sorted([k for k in kept if k["freq"] == "daily"],
                    key=lambda k: (not (dev_first and k.get("slot") == "practice"), order.index(k.get("tier", "P")))):
        left = pf["minutes_per_day"] - used
        if x["minutes"] <= left:
            daily.append(x); used += x["minutes"]
        elif (left >= 10 and x["minutes"] >= 20) or (not daily and left >= 2):   # a long habit fits as a shorter start
            daily.append(dict(x, how=f"start with {left} minutes a day", minutes=left)); used += left
        else:
            later.append({"text": x["text"], "id": x.get("id"), "role": x.get("role"), "fault": x.get("fault"),
                          "why": f"over your {pf['minutes_per_day']} minutes a day; add after day 30 if the first steps are easy"})
    def filt(lst):
        out = []
        for x in lst:
            why = check(dict(x, kind=x.get("kind", "practical")))
            if why:
                dropped.append({"text": x["text"], "why": why})
            else:
                out.append(cheap(strip_tradition(x)))
        return out
    areas = [dict(ap, do_first=filt(ap["do_first"]), live_by=filt(ap["live_by"]), practice=filt(ap["practice"]),
                  optional=filt(ap["optional"]), lal_kitab=filt(ap.get("lal_kitab", []))) for ap in lp["areas"]]
    by_dim = []
    for d in lp["by_dimension"]:
        items = filt(d["items"])
        if items:
            by_dim.append(dict(d, items=items))
    uniq, seen_t = [], set()
    for x in dropped:
        if x["text"] not in seen_t:
            seen_t.add(x["text"]); uniq.append(x)
    dropped = uniq
    plan = {
        "areas": areas, "by_dimension": by_dim,
        "must": lp["must"],
        "once": [x for x in kept if x["freq"] == "once"],
        "daily": daily, "daily_minutes": used,
        "weekly": [x for x in kept if x["freq"] in ("weekly", "monthly")],
        "later": later, "dropped": dropped, "conflicts": sorted(conflict),
        "review_day": REVIEW_DAYS, "evidence_used": lp["evidence_used"], "stop_rules": STOP_RULES, "profile_used": {k: pf[k] for k in DEFAULT} | {"flags": sorted(flags)},
    }
    plan["fallback"] = fallback(plan, areas, pf, faults or [])
    return plan


PRO = {  # professional escalation per group of problems (stage 2), standard practice in India
    "money": "Free help first: your district's Financial Literacy Centre (run by the lead bank) or a Centre for Financial Literacy gives free counselling, including on debt; a paid adviser only if still needed",
    "work": "Ask a mentor or career counsellor to review your plan; get one skill certified",
    "relations": "Try counselling (individual or couple); many hospitals and NGOs offer low-cost sessions",
    "health": "See a doctor again and say plainly that the problem has not improved; ask about the next step or a specialist",
    "home": "Get the papers checked by a lawyer or a registered property consultant; free legal aid: NALSA 15100",
    "mind_learning": "Talk to a teacher, counsellor or mentor about what is blocking you",
}
NEVER = ["Never move to costly pujas, gemstones or paying someone to 'remove a dosha' because steps did not work yet.",
         "If anything gets worse (health, money, safety), stop the new steps and get professional help first."]


def fallback(plan, areas, pf, faults=()):
    """what to do if the problems have not improved by day 30, then day 60 (owner request, Dec 2026).
    Order: first check the plan was actually done; then add professional help; then swap in the next-best
    steps not used yet; tradition comes last and only if the client wants it. Never escalate cost or ritual."""
    import life_plan as _LP
    used = {x["text"] for x in plan["once"] + plan["daily"] + plan["weekly"]}
    nxt, seen = [], set(used)
    for c in faults:                                  # unused fault remedies first: they target the cause
        for x in c["remedies"][2:]:
            t = x["text"][0].upper() + x["text"][1:] + f" ({c['planet']} card)"
            if x["text"] not in seen and t not in seen and len(nxt) < 4:
                seen.add(t); nxt.append(t); x["in_plan"] = "fallback"
    for ap in areas:
        for x in ap["do_first"][1:] + ap["live_by"]:
            if x["text"] not in seen and len(nxt) < 4:
                seen.add(x["text"]); nxt.append(x["text"])
    seen |= {x["text"] for x in plan["later"]}            # 'Add later' already lists these
    groups = list(dict.fromkeys(_LP._group(ap["area"]) for ap in areas))
    pros = [PRO[g] for g in groups if g in PRO]
    alt_practice = []
    if pf["preference"] != "secular":
        for ap in areas:
            for x in ap["practice"] + ap["optional"]:
                if x["text"] not in seen and len(alt_practice) < 2:
                    seen.add(x["text"]); alt_practice.append(x["text"])
    lk = [] if pf["preference"] == "secular" or pf["faith"] != "hindu" else \
        list(dict.fromkeys([t for c in faults for t in c.get("lal_kitab", [])] +
                           [f"{x['planet']} in house {x['lk_house']}: {x['text']}" for ap in areas for x in ap.get("lal_kitab", [])]))[:3]
    return {
        "how_to_judge": "On day 1 and day 30, rate each problem from 0 (worst) to 10 (best) and tick how many days you did the daily steps.",
        "stages": [
            {"when": "Day 30, if a problem improved by 2 points or more", "do": ["Keep the same plan; do not add anything (owner rule: no excess).",
                                                                        "After two steady months, make it lighter: keep one step and one prayer as maintenance."]},
            {"when": "Day 30, if you did the steps on fewer than 2 days in 3", "do": [
                "Do not change the plan yet: a plan not done cannot be judged.",
                "Keep only the top 2 steps, tie each to a fixed time (if-then plan), and try 30 more days."]},
            {"when": "Day 30, if you did the steps and nothing improved (fallback plan 2, days 31-60)", "do":
                pros + (["Swap daily steps one at a time for these: " + "; ".join(nxt[:3])] if nxt else [])
                + [f"Swap in this tradition step instead of the current one: {t}" for t in alt_practice[:1]]},
            {"when": "Day 60, still no change (fallback plan 3, days 61-90)", "do":
                ["Book a full review with Sakshi: re-check the birth time and the reading, and share your day-1 and day-60 ratings.",
                 "Get a second professional opinion on the main problem (doctor, lawyer, counsellor or financial adviser)."]
                + (["Next steps to add: " + "; ".join(nxt[3:5])] if nxt[3:5] else [])
                + (["Lal Kitab, optional and free or low cost: " + "; ".join(t for t in lk if not re.search(r"\bgold\b|\bsilver\b|costs a little", t.lower()))]
                   if [t for t in lk if not re.search(r"\bgold\b|\bsilver\b|costs a little", t.lower())] else [])
                + [f"Optional practice: {t}" for t in alt_practice[1:2]]},
        ],
        "never": NEVER,
    }
