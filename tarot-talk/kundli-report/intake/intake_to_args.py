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
KIDS = {"None": "no", "Yes": "yes", "Planning": "planning", "Trying for a long time": "planning"}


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
        "anything_else": g("Anything else Sakshi should know")}
    # life-context tags: what the chart questions may assume (the guide gate checks questions against these)
    tags = {f"work:{WORK.get(profile['work'], 'unknown')}", f"relation:{REL.get(profile['relationship'], profile['relationship'].lower() or 'unknown')}"}
    if profile["work"] in ("Business with partners",) or "partner" in profile["business"]["partners"]: tags.add("business:partners")
    if profile["work"] == "Rebuilding after a business closed" or profile["business"]["closed"]: tags.add("business:closed")
    if "In-laws" in profile["lives_with"]: tags.add("lives_with:in_laws")
    if "My parents" in profile["lives_with"]: tags.add("lives_with:parents")
    if profile["children"] in ("Yes",): tags.add("kids:yes")
    if profile["mother"] == "Passed away": tags.add("mother:passed")
    if profile["father"] == "Passed away": tags.add("father:passed")
    if "None" in profile["siblings"]: tags.add("siblings:none")
    if loans and loans != ["None"]: tags.add("loans:yes")
    profile["tags"] = sorted(tags)
    if g("Main money worry") == "Debt" and debt == "no":
        profile["ask_first"] = ["Main money worry is Debt but no loan was ticked: ask what the debt is before the reading."]
    return args, profile


if __name__ == "__main__":
    row = json.load(open(sys.argv[1], encoding="utf-8"))
    out = sys.argv[sys.argv.index("--out-json") + 1] if "--out-json" in sys.argv else None
    args, profile = convert(row)
    if out:
        json.dump(profile, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        args += ["--intake", out]
    print(" ".join(shlex.quote(a) for a in args))
    for q in profile.get("ask_first", []):
        print("ASK FIRST:", q, file=sys.stderr)
