"""The client's own story read against the chart (owner, 17 Dec 2026, after comparing with an AI astro app).

Four parts, each built only from engine rules (career_fit rules A-D, work_mode, house and lordship tables,
Vimshottari sub-periods), so a line can always be traced:
  1. past events explained: what ran in the chart when it happened and which rule explains the outcome
  2. a concrete job list: lines of work career_fit rates good / okay, with plain role titles, and what to avoid
  3. who helps and how: the person the 11th house points to, the channel the running sub-period points to
  4. sub-period dates ahead: the day each sub-period changes and what its lord is tied to (work, money, dues,
     property), stated plainly, never as a promise

House rules kept: no health, marriage, children, family or mind timing; no guarantees; no speculation or lending;
no investment advice. A client's story is private: it is read from a file outside the repo and never stored.

Story format (one event per line, '|' separated):  when | what | line of work | outcome
  e.g.  2018-2024 | partnership business | ladies suit making | closed, debt
  what: business, partnership, job, job loss, debt, property, move ; outcome: free words (closed, failed, ok, good)
"""
from __future__ import annotations

import re
from datetime import date

from chart import BirthData, vedic_chart, SIGNS
from career_fit import career_fit, work_mode, WORK

HOUSE_AREA = {1: "self", 2: "savings and family money", 3: "own effort, short trips, messages", 4: "home, land, property",
              5: "learning, past merit", 6: "service, loans and dues", 7: "partners and clients", 8: "sudden turns, others' money",
              9: "luck, teachers, elders", 10: "work and position", 11: "gains and network", 12: "outflow, far places"}
# work keys reachable from a client's words for a line of work
LINE_WORDS = [("astro_tech", r"tarot|astrolog|akashic|occult|numerolog|healing|reiki"), ("apparel_stock", r"suit|apparel|garment|cloth|fashion|saree|kurti|boutique|textile"),
              ("luxury_goods", r"jewel|cosmetic|beauty|salon|luxury"), ("food", r"food|restaurant|dairy|cafe|sweet"),
              ("events", r"event|wedding|hotel|hospitality"), ("software", r"software|coding|developer|it company"),
              ("digital_marketing", r"marketing|content|social media|instagram"), ("accounts", r"account|gst|tax|bookkeep"),
              ("teaching", r"teach|coach|tuition|training"), ("property_broker", r"property|real estate|broker"),
              ("construction_stock", r"construction|cement|building material"), ("manufacturing", r"manufactur|factory|unit"),
              ("logistics", r"transport|logistic|courier"), ("import_export", r"import|export"),
              ("engineering", r"engineer|machine|hardware"), ("agriculture", r"farm|agri|crop"),
              ("sales_job", r"sales|business development"), ("speculation", r"share|stock market|crypto|trading in shares")]
# plain role titles per line of work, for a salaried path and an own-work path
ROLES = {
    "property_broker": (["builder's office: site administration, documentation, collections",
                         "property or rental management firm", "maintenance and facility work for housing societies"],
                        ["rental and resale help on fee, no own stock"]),
    "operations": (["operations or process executive", "MIS or systems coordinator", "supply-chain or vendor coordinator"],
                   ["process set-up for small businesses on retainer"]),
    "engineering": (["site or maintenance engineer", "machinery service or installation"], ["repair and service work"]),
    "construction_stock": (["purchase or stores role at a builder or contractor"], []),
    "manufacturing": (["production or plant administration"], []),
    "logistics": (["dispatch, fleet or warehouse coordinator"], ["transport booking on commission"]),
    "government": (["government or public-sector office work", "administration in a large firm"], []),
    "accounts": (["accounts, GST and tax filing assistant"], ["bookkeeping for small traders"]),
    "data_research": (["data or research analyst", "back-office analysis"], ["reports and research on contract"]),
    "software": (["software support or development"], ["small software jobs on contract"]),
    "ai_services": (["tech or automation support role"], ["automation for small businesses"]),
    "teaching": (["trainer or coach at an institute"], ["tuition or workshops"]),
    "sales_job": (["sales or business development role"], []),
    "digital_marketing": (["marketing or content role"], ["social media for small businesses"]),
    "travel": (["travel desk or ticketing role"], ["online travel bookings on commission"]),
    "astro_tech": (["astrology reports and guidance (tech-run)"], ["astrology reports and guidance (tech-run)"]),
}
# who a planet stands for in a person (Brihat Parashara and common practice); read as tradition, not a forecast
PERSON = {"Sun": "a senior official, boss or father-like figure", "Moon": "a caring woman or someone from the public",
          "Mars": "a brother-like man, an engineer or someone in land or property", "Mercury": "a younger contact, trader or friend",
          "Jupiter": "an older, respected man, an adviser or teacher", "Venus": "a woman or someone from a creative trade",
          "Saturn": "an older, hard-working person or someone from labour or property trades",
          "Rahu": "someone from outside your usual circle, or abroad", "Ketu": "a quiet, unusual or spiritual contact"}
CHANNEL = {1: "your own visible effort", 2: "family or people who know your word", 3: "a referral or message through a sibling, neighbour or old contact",
           4: "relatives or people near home", 5: "old students, past contacts or advisers", 6: "colleagues or work rivals",
           7: "clients or business contacts", 8: "an unexpected, behind-the-scenes source", 9: "an elder, teacher or the father's side",
           10: "an employer or senior at work", 11: "friends, elder siblings or your wider network", 12: "contacts far away or abroad"}
DUSTHANA = (6, 8, 12)


def _chart(b):
    v = vedic_chart(b)
    asc = SIGNS.index(v["lagna"]["sign"])
    P = {p["name"]: p for p in v["planets"]}
    LORD = ["Mars", "Venus", "Mercury", "Moon", "Sun", "Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Saturn", "Jupiter"]
    owns = {p: [h for h in range(1, 13) if LORD[(asc + h - 1) % 12] == p] for p in P}
    return v, P, owns, (lambda h: LORD[(asc + h - 1) % 12])


def _period_on(v, day: str):
    for m in v["vimshottari"]["mahadashas"]:
        if m["start"] <= day < m["end"]:
            for s in m.get("sub", []):
                if s["start"] <= day < s["end"]:
                    return m["lord"], s["lord"], s
            return m["lord"], None, None
    return None, None, None


def parse_story(text: str) -> list:
    out = []
    for line in text.splitlines():
        parts = [x.strip() for x in line.split("|")]
        if len(parts) < 2 or not parts[0]:
            continue
        yrs = [int(y) for y in re.findall(r"(19\d\d|20\d\d)", parts[0])]
        if not yrs:
            continue
        out.append({"from": yrs[0], "to": yrs[-1], "what": parts[1].lower(), "line": (parts[2] if len(parts) > 2 else "").lower(),
                    "outcome": (parts[3] if len(parts) > 3 else "").lower(), "raw": line.strip()})
    return out


def explain_past(b: BirthData, events: list, on: str) -> list:
    v, P, owns, lord = _chart(b)
    cf = career_fit(b, on)
    rows = {r["key"]: r for r in cf["work"]}
    mode = {n["code"]: n for n in cf["mode"]["notes"]}
    out, said = [], set()
    for e in events:
        md, ad, sub = _period_on(v, f"{e['from']}-07-01")
        why = []
        bad = any(w in e["outcome"] for w in ("close", "fail", "loss", "debt", "bankrupt", "shut", "not good", "drop", "stop", "slow", "low"))
        keys = [k for k, rx in LINE_WORDS if e["line"] and re.search(rx, e["line"])]
        rs = [rows[k] for k in keys if k in rows]
        no = [r for r in rs if r["verdict"] in ("avoid", "never")]
        yes = [r for r in rs if r["verdict"] not in ("avoid", "never")]
        for r in no:
            why.append(f"this line of work ({r['en'].lower()}) rests on {', '.join(r['planets'])}; in your chart: " + "; ".join(r["reasons"]))
        if yes:
            names = " and ".join(f"{r['en'].lower()} ({r['verdict']})" for r in yes)
            pls = sorted({p for r in yes for p in r["planets"]})
            if bad:
                why.append(f"the chart still rates {names}, so the fall came from timing or circumstance, not from the line itself")
            else:
                why.append(f"the chart rates {names}; {', '.join(pls)} support this work")
        if "partner" in e["what"] and "no_partner" in mode:
            why.append(mode["no_partner"]["en"])
        if bad and ad:
            hs = sorted(set(owns.get(ad, [])) | {P[ad]["house"]})
            if any(h in DUSTHANA for h in hs):
                why.append(f"it began in the {md}–{ad} sub-period; {ad} " + ("sits in" if P[ad]["house"] in DUSTHANA else "rules") +
                           " your " + " and ".join(f"{h}{_o(h)} house ({HOUSE_AREA[h]})" for h in hs if h in DUSTHANA))
        fresh = [w for w in why if w not in said]
        if why and not fresh:
            fresh = ["the same reasons as the event above apply here"]
        said.update(why)
        out.append({"event": e["raw"], "period": f"{md}–{ad}" if ad else md, "explained": bool(why), "why": fresh})
    return out


def _o(n):
    return "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")


def _roles(r: dict) -> tuple:
    """Role titles for a career_fit line. ROLES was written against the old line keys; the part-4 catalogue renamed some
    (aliases in work_ontology) and added many more. Old keys are found through the aliases; a line with no ROLES entry
    gets its own occupation title as the role, so no invented role is ever shown."""
    if r["key"] in ROLES:
        return ROLES[r["key"]]
    try:
        import work_ontology as WO
        for old, new in WO.aliases().items():
            if new == r["key"] and old in ROLES:
                return ROLES[old]
    except Exception:
        pass
    return ([r["en"]], [])


def jobs(b: BirthData, on: str, debt: bool = False, events: list | None = None) -> dict:
    cf = career_fit(b, on, debt)
    rows = {r["key"]: r for r in cf["work"]}
    own_keys = []
    for e in events or []:
        for k, rx in LINE_WORDS:
            if e["line"] and re.search(rx, e["line"]) and k in rows and k not in own_keys:
                own_keys.append(k)
    current = [{"line": rows[k]["en"], "verdict": rows[k]["verdict"], "planets": list(rows[k]["planets"])} for k in own_keys]
    salaried = "job" in {n["code"] for n in cf["mode"]["notes"]} or debt
    good = [r for r in cf["work"] if r["verdict"] in ("good", "okay")][:4]
    pick = []
    for r in good:
        job, own = _roles(r)
        pick.append({"line": r["en"], "verdict": r["verdict"], "planets": list(r["planets"]), "roles": job if salaried else (own or job)})
    avoid = [{"line": r["en"], "why": "; ".join(r["reasons"])} for r in cf["work"] if r["verdict"] == "avoid" and r["fail_main"]][:4]
    return {"current": current, "salaried_first": salaried, "mode_notes": [n["en"] for n in cf["mode"]["notes"]], "pick": pick, "avoid": avoid}


def who_helps(b: BirthData, on: str) -> dict:
    v, P, owns, lord = _chart(b)
    in11 = [p for p in P if P[p]["house"] == 11 and p not in ("Rahu", "Ketu")]
    who = in11[0] if in11 else lord(11)
    md, ad, sub = _period_on(v, on)
    via = P[ad]["house"] if ad else P[lord(11)]["house"]
    rahu = P["Rahu"]["house"]
    return {"who_planet": who, "who": PERSON[who], "why_who": (f"{who} sits in your 11th house (gains and network)" if in11 else f"{who} rules your 11th house (gains and network)"),
            "channel": CHANNEL[via], "why_channel": f"the running sub-period lord {ad or lord(11)} sits in your {via}{_o(via)} house",
            "sideways": CHANNEL[rahu] if rahu in (3, 11, 7, 12) and CHANNEL[rahu] != CHANNEL[via] else None, "why_sideways": f"Rahu sits in your {rahu}{_o(rahu)} house"}


AREA_OF = {10: "work", 6: "jobs and settling dues", 2: "savings", 11: "income", 4: "home and property", 9: "luck and elders' help",
           12: "spending and far places", 8: "sudden changes", 3: "own effort", 1: "self and your own plans", 5: "learning", 7: "clients and partners"}


def dates(b: BirthData, on: str, years: int = 3) -> list:
    v, P, owns, lord = _chart(b)
    end = f"{int(on[:4]) + years}{on[4:]}"
    out = []
    for m in v["vimshottari"]["mahadashas"]:
        for s in m.get("sub", []):
            if s["end"] > on and s["start"] < end:
                p = s["lord"]
                hs = sorted(set(owns.get(p, [])) | {P[p]["house"]})
                areas = [AREA_OF[h] for h in hs if h in (2, 3, 4, 6, 9, 10, 11, 12)]
                sit = P[p]["house"]
                rul = [h for h in owns.get(p, []) if h != sit]
                txt = f"{p} sits in your {sit}{_o(sit)} house ({AREA_OF[sit]})" + (
                    " and rules your " + " and ".join(f"{h}{_o(h)} ({AREA_OF[h]})" for h in rul) if rul else "") + "."
                out.append({"start": s["start"], "end": s["end"], "period": f"{m['lord']}–{p}", "lord": p,
                            "houses": hs, "areas": areas, "en": txt})
    return out


def read(b: BirthData, story_text: str = "", on: str | None = None, debt: bool = False) -> dict:
    on = on or date.today().isoformat()
    ev = parse_story(story_text) if story_text else []
    return {"past": explain_past(b, ev, on) if ev else [], "jobs": jobs(b, on, debt, ev), "who": who_helps(b, on),
            "dates": dates(b, on), "note": "Traditional reading from the chart rules; guidance, not a guarantee."}


if __name__ == "__main__":
    import json, sys
    a = sys.argv[1:]
    y, mo, d = map(int, a[0].split("-")); hh, mm = map(int, a[1].split(":"))
    b = BirthData(y, mo, d, hh, mm, 5.5, float(a[2]), float(a[3]))
    txt = open(a[4]).read() if len(a) > 4 else ""
    print(json.dumps(read(b, txt, debt="--debt" in a), ensure_ascii=False, indent=1))
