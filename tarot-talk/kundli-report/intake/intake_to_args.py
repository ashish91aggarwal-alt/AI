"""Turn one row of the "TT Kundli intake responses" Google Sheet into a kundli report run.

Usage (Claude reads the row with the Google Sheets connector, saves it as JSON {header: value}, then):
  python3 intake_to_args.py row.json --out-json /tmp/intake_<name>.json
prints the make_report.js / kundli.sh arguments on one line and writes the full intake profile (all life facts,
used by Sakshi's guide) to --out-json. Client data never goes into the repo: keep row.json and the profile in /tmp.

Question titles must match create_intake_form.gs.
"""
from __future__ import annotations

import json
import re
import shlex
import sys
from datetime import date, datetime


def _date(v: str) -> str | None:
    v = (v or "").strip()
    for f in ("%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%d-%m-%Y", "%d %b %Y", "%d %B %Y"):
        try:
            return datetime.strptime(v, f).date().isoformat()
        except ValueError:
            pass
    return None


def _time(v: str) -> str | None:
    v = (v or "").strip()
    for f in ("%H:%M:%S", "%H:%M", "%I:%M:%S %p", "%I:%M %p"):
        try:
            return datetime.strptime(v, f).strftime("%H:%M")
        except ValueError:
            pass
    return None


def _many(v: str) -> list:
    return [x.strip() for x in re.split(r",\s*(?=[A-Z])", v or "") if x.strip()]


WORK = {"Job": "job", "Own business": "business", "Business with partners": "business", "Self-employed or freelance": "business",
        "Rebuilding after a business closed": "business", "Student": "student", "Homemaker": "homemaker", "Not working": "notworking",
        "Retired": "notworking"}
REL = {"Single": "single", "In a relationship": "committed", "Engaged": "committed", "Married": "married"}
REL_OTHER = {"Separated": "separated", "Divorced": "separated", "Widowed": "widowed"}   # no spouse now; sensitive: never raised
KIDS = {"None": "no", "Yes": "yes", "Planning": "planning", "Trying for a long time": "planning"}


OVERDO = {"Shopping or comfort spending": "shopping", "Anger or fights": "anger", "Overthinking": "overthinking", "Overeating": "overeating",
          "Overworking": "overworking", "Too much phone or social media": "phone", "Gambling or betting": "gambling", "Ego clashes": "ego"}
MONEY_CONTROL = {"Yes": "yes", "Shared with family": "shared", "No, someone else decides": "no"}


def _tried(v: str) -> list:
    """'Hanuman Chalisa on Tuesdays - helped' per line -> [(text, helped|no change|worse|None)]"""
    out = []
    for line in re.split(r"[\n;]+|,\s+(?=[A-Z])", v or ""):
        line = line.strip(" -•\t")
        if not line:
            continue
        low = line.lower()
        out.append(_one(line))
    return out[:5]


NO_CHANGE = r"\bno change\b|\bnothing\b|\bdid ?n[o']?t\b|\bnot (much |really )?(help|good|work)|\bkoi (fark|farak|fayda) nahi\b|\bfark nahi\b|\bकोई (फर्क|फायदा) नहीं\b"
WORSE = r"\bworse\b|\bharm(ed)?\b|\bbad(ly)?\b|\bnuksan\b|\bनुकसान\b|\bखराब\b|\bbura\b"
HELPED = r"\bhelp(ed|s)?\b|\bbetter\b|\bgood\b|\bworked\b|\bfayda hua\b|\bfaayda\b|\bफायदा हुआ\b|\bलाभ\b|\baccha\b"


def _one(line: str) -> tuple:
    """one tried remedy -> (text, result); negations first, whole words only (review D)"""
    m = re.split(r"\s+[-–]\s+|\s*:\s+|\s*\(|,\s+(?=(?:helped|no change|worse|felt|fayda|koi|nahi)\b)", line, maxsplit=1)
    text, rest = m[0].strip(), (line[len(m[0]):] if len(m) > 1 else "").lower()
    low = rest or line.lower()
    res = "no change" if re.search(NO_CHANGE, low) else "worse" if re.search(WORSE, low) else "helped" if re.search(HELPED, low) else None
    return (text.replace("|", "/").replace(";", ","), res)


def checkin(row: dict) -> dict | None:
    """a 30-day check-in row -> outcome record args (only with the anonymous-numbers consent)"""
    g = lambda k: str(row.get(k) or "").strip()
    if not g("Anonymous numbers"):
        return None                                    # no consent: nothing is stored (the worse-signal is still shown by the CLI)
    nums = lambda s: [float(x) for x in re.findall(r"\d+(?:\.\d+)?", s)]
    done = nums(g("Days you did your steps (since you started)"))
    meas = nums(g("Money measure (optional)"))
    return {"code": g("Plan code").upper(), "day": int((nums(g("Day of check-in")) or [30])[0]),
            "before": nums(g("Scores on day 1 (0-10, one per worry)")), "after": nums(g("Scores now (0-10, one per worry)")),
            "done": round(min(1.0, done[0] / max(1, int((nums(g("Day of check-in")) or [30])[0]))), 2) if done else None, "measure": meas[0] if meas else None,
            "worse": g("Did anything get worse?")}


MONEY_WORRY = {"Income": "income", "Saving": "savings", "Spending": "kharcha", "Debt": "debt", "None": None}


def convert(row: dict, today: date | None = None) -> tuple[list, dict]:
    g = lambda k: str(row.get(k, "") or "").strip()
    today = today or date.today()
    if not g("Consent"):
        raise ValueError("no consent in this row: do not make a report")
    dob = _date(g("Date of birth"))
    if not dob:
        raise ValueError("date of birth not readable: " + g("Date of birth"))
    tsrc = g("Where does this birth time come from?")
    t = None if tsrc == "I do not know my birth time" else _time(g("Time of birth"))
    worries = [g(f"Worry {i}") for i in (1, 2, 3) if g(f"Worry {i}")]
    age = (today - date.fromisoformat(dob)).days // 365
    loans = _many(g("Loans")); health = _many(g("Health (optional)"))
    flags = [f for f, ok in (("pregnant", "Pregnant" in health), ("breastfeeding", "Breastfeeding" in health),
                             ("medical", "Under a doctor's care now" in health), ("minor", age < 18)) if ok]
    crisis = g("Are you going through something very hard right now?") == "Yes"
    args = ["--name", g("Full name"), "--date", dob, "--place", g("Place of birth (city, state, country)").split(",")[0],
            "--live-place", g("Where do you live now (city, country)").split(",")[0], "--scope", "complete"]
    if t:
        args += ["--time", t]
    if g("Gender") in ("Female", "Male"):
        args += ["--gender", g("Gender").lower()]
    if REL.get(g("Relationship")):
        args += ["--relation", REL[g("Relationship")]]
    if WORK.get(g("Work")):
        args += ["--work", WORK[g("Work")]]
    if KIDS.get(g("Children")):
        args += ["--kids", KIDS[g("Children")]]
    debt = "yes" if loans and loans != ["None"] else "no"
    args += ["--debt", debt]                       # debt=no also drops the Debt area in the engine (Batch A2)
    # the main money worry becomes an area word the engine reads (Batch A2: 'Saving' must reach Savings)
    mw = MONEY_WORRY.get(g("Main money worry"))
    if mw == "debt" and debt == "no":
        mw = None                                  # 'Debt' picked but no loan ticked: trust the loans answer, Sakshi asks
    probs = worries + ([mw] if mw and mw not in [w.lower() for w in worries] else [])
    if probs:
        args += ["--problems", ", ".join(probs)]
    notes = " ".join(worries) + (" I am going through something very hard right now." if crisis else "")
    if notes.strip():
        args += ["--notes", notes]
    args += ["--preference", "secular" if g("Remedy style").startswith("I prefer non-religious") else "both",
             "--faith", "hindu" if g("Faith") in ("Hindu", "Sikh", "Jain") else "other",
             "--minutes", g("Minutes a day for remedies") or "15",
             "--budget", "free" if g("Budget for remedies") == "Free only" else "small"]
    if flags:
        args += ["--flags", ",".join(flags)]
    # Batch D1: remedies already tried, habits overdone (her own words for the balance layer), money control
    tried = _tried(g("Remedies you have already tried"))
    if tried:
        args += ["--tried", "; ".join(f"{t}|{r}" if r else t for t, r in tried)]
    over = [OVERDO[x] for x in _many(g("Habits you feel you overdo (optional)")) if x in OVERDO]
    if over:
        args += ["--overdo", ",".join(over)]
    mc = MONEY_CONTROL.get(g("Do you decide how your own money is spent?"))
    if mc:
        args += ["--money-control", mc]
    if g("Anonymous numbers (optional)"):
        args += ["--consent-outcomes", "yes"]
    profile = {
        "name": g("Full name"), "age": age, "gender": g("Gender"), "birth_time_source": tsrc, "time_known": bool(t),
        "lives_in": g("Where do you live now (city, country)"), "crisis_now": crisis,
        "relationship": g("Relationship"), "married_since": g("If married: since which year"),
        "lives_with": _many(g("Who do you live with")), "children": g("Children"), "children_ages": g("If you have children: their ages"),
        "mother": g("Mother"), "father": g("Father"), "siblings": _many(g("Brothers and sisters")),
        "work": g("Work"), "job": {"field": g("Job: field or role"), "years": g("Job: years in this line"), "manages": g("Job: do you manage people")},
        "business": {"kind": g("Business: what kind"), "since": g("Business: since which year"), "partners": g("Business: partners"),
                     "staff": g("Business: do you manage staff"), "closed": g("If your business closed: which year")},
        "studies": {"what": g("Studies: what are you studying"), "exam": g("Studies: preparing for an exam (which)")},
        "income_from": _many(g("Income comes from")), "loans": loans, "money_worry": g("Main money worry"),
        "home": g("Home"), "home_plans": _many(g("Home plans")), "open_matters": _many(g("Open matters (optional)")), "health": health,
        "worries": [{"text": g(f"Worry {i}"), "good_outcome": g(f"Worry {i}: what would a good outcome look like")} for i in (1, 2, 3) if g(f"Worry {i}")],
        "life_events": [g(f"Life event {i}") for i in (1, 2, 3) if g(f"Life event {i}")],
        "remedy_style": g("Remedy style"), "faith": g("Faith"), "minutes": g("Minutes a day for remedies"), "budget": g("Budget for remedies"),
        "anything_else": g("Anything else Sakshi should know"),
        "money_control": g("Do you decide how your own money is spent?"),
        "daily_name": g("Name you use every day (exact spelling, optional)"), "phone": g("Mobile number (optional)"), "vehicle": g("Vehicle number (optional)")}
    # life-context tags: what the chart questions may assume (the guide gate checks questions against these)
    tags = {f"work:{WORK.get(profile['work'], 'unknown')}", f"relation:{REL.get(profile['relationship'], REL_OTHER.get(profile['relationship'], 'unknown'))}"}
    if profile["work"] in ("Business with partners",) or ("partner" in profile["business"]["partners"].lower() and not profile["business"]["partners"].lower().startswith("no")): tags.add("business:partners")
    if profile["work"] == "Rebuilding after a business closed" or profile["business"]["closed"]: tags.add("business:closed")
    if "In-laws" in profile["lives_with"]: tags.add("lives_with:in_laws")
    if "My parents" in profile["lives_with"]: tags.add("lives_with:parents")
    if profile["children"] in ("Yes",): tags.add("kids:yes")
    if profile["mother"] == "Passed away": tags.add("mother:passed")
    if profile["father"] == "Passed away": tags.add("father:passed")
    if profile["mother"] == "Living": tags.add("mother:living")
    if profile["father"] == "Living": tags.add("father:living")
    if "None" in profile["siblings"]: tags.add("siblings:none")
    elif profile["siblings"]: tags.add("siblings:some")
    # guide v2 (8 Dec): facts the consultation questions may or may not assume (review of DESIGN_v2_questions.md)
    if profile["children"] in ("Planning", "Trying for a long time"): tags.add("kids:planning")   # never raised by Sakshi unless the client does
    if profile["children"] == "None": tags.add("kids:no")
    if profile["job"]["manages"] == "Yes": tags.add("job:manages")
    if profile["business"]["staff"] == "Yes": tags.add("business:staff")
    if profile["work"] == "Retired": tags.add("work:retired")
    if "Pregnant" in health: tags.add("health:pregnant")
    if g("Do you decide how your own money is spent?") == "No, someone else decides": tags.add("money_control:no")
    if not loans or loans == ["None"]: tags.add("loans:no")
    if loans and loans != ["None"]: tags.add("loans:yes")
    profile["tags"] = sorted(tags)
    if g("Do you decide how your own money is spent?") == "No, someone else decides":
        profile.setdefault("ask_first", []).append("They said someone else decides their money: ask privately whether they are safe at home before any money step.")
    if g("Main money worry") == "Debt" and debt == "no":
        profile.setdefault("ask_first", []).append("Main money worry is Debt but no loan was ticked: ask what the debt is before the reading.")
    return args, profile


if __name__ == "__main__":
    row = json.load(open(sys.argv[1], encoding="utf-8"))
    if "--checkin" in sys.argv:                     # a 30-day check-in row -> the private outcome store (D4)
        import os
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "astro-engine", "engine"))
        import outcomes as OC
        c = checkin(row) or {}
        worse = str(row.get("Did anything get worse?") or "").strip()
        if worse and not re.match(r"^(no|nahi|none|nothing|-)\W*$", worse, re.I):     # a safety signal: never silent
            print("!!! ACT NOW: the client says something got worse: " + worse + " -> Sakshi messages them today; stop new steps.", file=sys.stderr)
        if not c:
            print("no anonymous-numbers consent: nothing stored"); sys.exit(0)
        OC.record_checkin(c["code"], c["day"], c["before"], c["after"], c["done"], c["measure"], consent=True)
        print("stored check-in for", c["code"])
        sys.exit(0)
    out = sys.argv[sys.argv.index("--out-json") + 1] if "--out-json" in sys.argv else None
    args, profile = convert(row)
    if out:
        json.dump(profile, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        args += ["--intake", out]
    print(" ".join(shlex.quote(a) for a in args))
    for q in profile.get("ask_first", []):
        print("ASK FIRST:", q, file=sys.stderr)
