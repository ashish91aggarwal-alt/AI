"""
REPORT PACK: everything the deep model knows about a chart, in one JSON, for the report's chart chapters.

Why: the client report used to compute its chart chapters (strength, yogas, year, transits) with a simpler JS
model, so they could disagree with the questions. With this pack every chapter reads one model.
Client text is plain and safe; anything for the consultant only sits under "astrologer".

python3 engine/report_pack.py --date 1990-03-15 --time 10:20 --lat 26.91 --lon 75.79 --tz 5.5 [--relation married] [--today ...]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "rules"))

from chart import BirthData, SIGNS                     # noqa: E402
from analysis import analyse                           # noqa: E402
import classical as C                                  # noqa: E402
import classical_links as CL                           # noqa: E402
import notes_layer as NL                               # noqa: E402
from jaimini import jaimini                            # noqa: E402
from annual import year_view, yogini_dasha, ashtottari  # noqa: E402
from vargas import vimshopaka                          # noqa: E402
from strength import shadbala, SEVEN                   # noqa: E402
from transits import over_natal, double_transit, eclipses_on_natal  # noqa: E402
from muhurta import remedy_timing                      # noqa: E402
from kp import judge_all                               # noqa: E402
from domain_model import _context                      # noqa: E402
from daily import VEDHA, NO_VEDHA_PAIRS                # noqa: E402

PL = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
HOUSE_KEY = ["self, body and personality", "family, savings and speech", "courage, siblings and skills",
             "home, mother, property and peace", "children, learning and creativity", "daily work, debts, health habits and rivals",
             "marriage, partners and clients", "sudden change, joint money and research", "luck, father, teachers and faith",
             "career, status and authority", "gains, friends and wishes", "expenses, foreign lands, sleep and letting go"]
SHORT = [h.split(",")[0].split(" and ")[0] for h in HOUSE_KEY]
KIND = {1: "angle", 4: "angle", 7: "angle", 10: "angle", 5: "trine", 9: "trine", 6: "hard", 8: "hard", 12: "hard",
        2: "neutral", 3: "growth", 11: "growth"}


YOGA_MEANING = {   # plain meaning a client can use; the name match is by prefix
    "Raja yoga": "a combination for rise in status and responsibility; it shows mostly in the periods of its planets",
    "Viparita raja yoga": "trouble turning into gain: you tend to recover well and rise after setbacks",
    "Sarala": "a resilient streak: trouble turns into gain after struggle",
    "Harsha": "rivals and setbacks tend to lose their hold over time",
    "Vimala": "careful spending and clean living bring steady comfort",
    "Dhana yoga": "a money-making combination; it delivers in proportion to the strength of its planets and your effort",
    "Lakshmi yoga": "a classical wealth and fortune combination",
    "Gajakesari": "wisdom and good name; people tend to trust your judgement",
    "Budhaditya": "sharp intelligence and clear communication",
    "Chandra-Mangal": "drive to earn; mind and action work together",
    "Shasha": "Saturn-type leadership: discipline, organisation and authority over people and systems",
    "Ruchaka": "Mars-type leadership: courage, energy and command",
    "Bhadra": "Mercury-type gifts: intelligence, speech and business sense",
    "Hamsa": "Jupiter-type gifts: wisdom, ethics and respect",
    "Malavya": "Venus-type gifts: charm, comfort and artistic taste",
    "Neecha bhanga": "a weakness that is repaired: results come after effort and often grow stronger with age",
    "Parivartana": "two planets exchange signs, so their two life areas support each other",
    "Sunapha": "self-earned resources and a capable mind",
    "Anapha": "good conduct and a steady, self-contained mind",
    "Durudhara": "support around the mind: resources and good people around you",
    "Adhi yoga": "helpful planets around the Moon: support and steady progress",
    "Vesi": "a planet before the Sun: steady, truthful effort",
    "Vasi": "a planet after the Sun: generosity and good skill",
    "Ubhayachari": "planets on both sides of the Sun: capable and well supported in action",
    "Paasha": "many ties and responsibilities; skilled at building networks",
    "Mala": "a pleasant, well-supported life pattern",
    "Sarpa": "life asks for patience and fair means; effort beats shortcuts",
    "Kemadruma": "the mind can feel alone at times; staying connected with people helps",
    "Daridra tendency": "money needs careful planning; a tendency, not a fate",
    "Pravrajya": "a pull towards spiritual life and simplicity",
    "Mangal dosha": "a popular rule, not in BPHS; it is not a reason to fear or delay marriage",
    "Kaal Sarp": "a modern popular idea, not in the classical texts; no costly puja is needed",
    "Guru-chandal": "a popular rule (Jupiter with Rahu), not in BPHS: keep advice and faith grounded, and check facts before trusting a guru or scheme",
}


def yoga_meaning(name: str) -> str:
    for k, m in YOGA_MEANING.items():
        if name.startswith(k) or k in name:
            return m
    return ""


def ordn(n):
    return f"{n}{'st' if n == 1 else 'nd' if n == 2 else 'rd' if n == 3 else 'th'}"


AREA = ["your own life path", "family money and speech", "courage and skills", "home and peace of mind", "children and learning",
        "daily work, health habits and debts", "marriage and partnerships", "sudden changes and joint money", "luck, teachers and faith",
        "career and status", "gains and friendships", "expenses and foreign links"]


def lord_text(h: int, k: int) -> str:
    """BPHS 24 principle in plain words: the lord of house h carries h's matters into house k."""
    a, b = AREA[h - 1], ("your own effort and personality" if k == 1 else AREA[k - 1])
    if h == k:
        return f"Its lord sits at home, so {a} stay steady and self-supporting."
    hard_h, hard_k = h in (6, 8, 12), k in (6, 8, 12)
    if hard_h and hard_k:
        return f"Its lord sits in another hard house (the {ordn(k)}): tradition reads trouble cancelling trouble, so problems around {a} tend to resolve after struggle (viparita)."
    if hard_h:
        return f"Its lord sits in your {ordn(k)} house, so the strain of {a} touches {b}; keep that area organised."
    if hard_k and h == 1:
        return {6: "You are drawn to service, hard work and solving problems; effort shapes your path.",
                8: "Your path has ups and downs and sudden turns; adaptability is your strength.",
                12: "You are drawn to faraway places, spending on others and quiet inner work; guard your expenses."}[k]
    if hard_k:
        return {6: f"{a.capitalize()} come through effort, service and handling rivals or loans.",
                8: f"{a.capitalize()} go through ups and downs and sudden turns; plan for change.",
                12: f"{a.capitalize()} link to {b}: they may cost money or take you away from home, and can grow abroad or behind the scenes."}[k]
    if k in (1, 4, 7, 10):
        return f"Its lord sits in a strong angle house (the {ordn(k)}), so {a} show up openly in {b}."
    if k in (5, 9):
        return f"Its lord sits in a blessed house (the {ordn(k)}), so {a} grow through {b}."
    if k in (3, 11):
        return f"Its lord sits in a growth house (the {ordn(k)}), so {a} improve steadily through {b}."
    return f"Its lord sits in your {ordn(k)} house, so {a} are tied to {b}."


TAJ_RANK = ["Kuttha", "Ithasala", "Duhphali-kuttha", "Nakta", "Yamaya", "Dutthottha-davira", "Tambira", "Radda", "Manau",
            "Ishrafa", "Durupha"]
TAJ_NET = {"Kuttha": "are well placed to succeed", "Ithasala": "are coming together", "Duhphali-kuttha": "come with effort, carried by the stronger side",
           "Nakta": "come through a go-between", "Yamaya": "come through an elder or authority", "Dutthottha-davira": "come with help from others",
           "Tambira": "are delayed, then come", "Radda": "start but are held back", "Manau": "are promised but obstructed; expect delay",
           "Ishrafa": "have passed their peak", "Durupha": "are not supported this year"}


def _taj(ts):
    """one net verdict per pair of planets (Kamboola only adds 'the Moon helps'); chart-wide yogas kept as they are."""
    pairs, wide = {}, []
    for t in ts:
        if not t["between"] or t["yoga"] in ("Khallasara", "Gairi-kamboola"):
            wide.append({"yoga": t["yoga"], "between": list(t["between"]), "houses": [t["house_matter"]], "meaning": t["meaning"]})
            continue
        k = tuple(t["between"])
        g = pairs.setdefault(k, {"yogas": set(), "houses": set()})
        g["yogas"].add(t["yoga"]); g["houses"].add(t["house_matter"])
    out = []
    for k, g in pairs.items():
        main = next((y for y in TAJ_RANK if y in g["yogas"]), None)
        if not main:
            continue
        m = "these matters " + TAJ_NET[main]
        if "Kamboola" in g["yogas"] and main not in ("Ishrafa", "Durupha"):
            m += "; the Moon helps"
        out.append({"yoga": main, "between": list(k), "houses": sorted(g["houses"]), "meaning": m, "rank": TAJ_RANK.index(main)})
    out.sort(key=lambda x: x["rank"])
    return out[:2] + [w for w in wide if w["yoga"] in ("Ikkavala", "Induvara")]


def _sahams_good(yv):
    """a saham counts as supported only if its house is good AND its sign lord in the year chart is not in 6/8/12."""
    yp = yv["planets"]
    vl = SIGNS.index(yv["varsha_lagna"])
    good = []
    for k, x in yv["sahams"].items():
        lord = SIGN_LORD_[SIGNS.index(x["sign"])]
        lh = yp.get(lord, {}).get("house") or ((SIGNS.index(yp[lord]["sign"]) - vl) % 12 + 1 if lord in yp else 0)
        if x["reading"] == "supported this year" and lh not in (6, 8, 12) and "health" not in k:
            good.append(k.split(" (")[1].rstrip(")"))
    return good[:3]


SIGN_LORD_ = ["Mars", "Venus", "Mercury", "Moon", "Sun", "Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Saturn", "Jupiter"]


def strength_word(s):
    return "strong" if s >= 1.2 else "good" if s >= 1.0 else "average" if s >= 0.85 else "weak"



def _phases(b, today):
    """Per life area: the sub-period now, the next one, and the next one the timeline model reads as good.
    Traditional reading only: the owner's blind test found dasha timing no better than chance."""
    try:
        from timeline import timeline
        t = timeline(b, today, years_after=25)
    except Exception:
        return {}
    out = {}
    for area, d in t.items():
        rows = d["periods"]; now = d["now"][0] if d["now"] else None
        if not now:
            continue
        i = rows.index(now)
        nxt = rows[i + 1] if i + 1 < len(rows) else None
        good = next((r for r in rows[i + 1:] if r["reading"] == "strong good period"), None)
        f = lambda r: r and {"md": r["md"], "ad": r["ad"], "start": r["start"][:10], "end": r["end"][:10], "reading": r["reading"], "direction": r["direction"]}
        out[area] = {"name": d["name"], "now": f(now), "next": f(nxt), "next_good": f(good)}
    return out

def _mechanism(b, today):
    """Each planet's full working (drishti, lordship, conjunctions, dashas) and the period plan (MD/AD/PD with
    per-area readings), from planet_mechanism.py. Empty on any failure so the rest of the report still builds."""
    try:
        from planet_mechanism import mechanism, period_plan
        from timeline import Person
        per = Person(b, today.date().isoformat())
        return {"mechanism": mechanism(b, today, per), "period_plan": period_plan(b, today, per)}
    except Exception as e:  # noqa: BLE001
        return {"mechanism": None, "period_plan": None, "mechanism_error": str(e)}


def _career(b, today, debt):
    """Which work fits and which to avoid, from career_fit.py. None on failure."""
    try:
        from career_fit import career_fit
        return career_fit(b, today.date().isoformat(), debt=bool(debt))
    except Exception as e:  # noqa: BLE001
        return {"error": str(e)}


def _classical(r, lagna_ok, nav_ok=True):
    """Book rules that agree on this chart (engine/classical_match.py): client lines plus the log for Sakshi.
    nav_ok=False (D9 shaky with the birth-time margin) skips navamsa/drekkana rules."""
    import classical_match as CM
    c = CM.Chart.from_analysis(r)
    x = CM.read(c, lagna_ok=lagna_ok, nav_ok=nav_ok)
    held = [{"key": e["key"], "held": e["held"], "books": e["books"], "refs": [q["ref"] for q in e["rules"]]} for e in x["all"] if e.get("held")]
    p = CM.read_period(c, lagna_ok=lagna_ok, nav_ok=nav_ok)
    p_held = [{"key": e["key"], "held": e["held"], "books": e["books"], "refs": [q["ref"] for q in e["rules"]]} for e in p["all"] if e.get("held")]
    return {"client": x["client"], "held": held, "clashes": x["clashes"], "matched": x["matched"], "lagna_used": x["lagna_used"],
            "nav_used": nav_ok, "period": {"md": p["md"], "ad": p["ad"], "client": p["client"], "held": p_held, "matched": p["matched"]}}


CLIENT_AXES = ["money", "status", "fortune", "mind", "temper", "courage", "rivals", "faith", "speech", "property",
               "spending", "friends", "conduct"]          # health, looks, marriage, children, family: never to clients
AXIS_NAME = {"money": ("Money", "धन"), "status": ("Standing", "पद-प्रतिष्ठा"), "fortune": ("Luck and effort", "भाग्य"),
             "mind": ("Learning", "बुद्धि"), "temper": ("Temper", "स्वभाव"), "courage": ("Drive", "साहस"),
             "rivals": ("Rivals", "शत्रु"), "faith": ("Faith", "धर्म"), "speech": ("Speech", "वाणी"),
             "property": ("Property", "संपत्ति"), "spending": ("Giving and spending", "दान-खर्च"),
             "friends": ("People around you", "मित्र"), "conduct": ("Conduct", "आचरण")}


BANNED_THEMES = ("health", "looks", "marriage", "children", "family", "longevity", "mind")


def _coded(v: dict, gender, lagna_ok=True, today=None, b=None):
    """All 38,280 coded book rules run on this chart (engine/coded_eval.py), weighed and resolved
    (engine/coded_weigh.py): conflicting readings keep the weaker side as a fallback (owner, 16 Dec 2026).
    Client lines only for allowed parts of life, only where this chart leans clearly away from most charts.
    17 Dec: also per planet (cards and the strength used for remedies) and per coming sub-period."""
    import coded_eval as CE, coded_weigh as CW
    c = CE.FullChart.from_vedic(v, female=(gender == "female") if gender else None)
    if not lagna_ok:
        c.lagna_lon = None
    else:   # owner, 22 Dec 2026 ("merge everything with respective weights"): Bhava Kutuhalam avastha rules count too
        import bk_avastha as BK   # (needs the lagna and the time from sunrise, so only with a stable lagna)
        BK.attach(c, b, v)
    F = None
    if b is not None:   # birth facts (star, tithi, vara...) so the birth-star results count too (owner, 22 Dec 2026)
        import birth_facts as BF
        F = BF.facts(b)
    res = CW.read_chart(c, facts=F)
    # parallel paths (owner, 22 Dec 2026): each school reads the chart alone, then the schools are weighed together;
    # a client line whose part of life the schools together read the other way is held back
    PA = None
    try:
        import paths as PTH
        wl = None
        if b is not None and today is not None:
            import wealth as WL
            wl = WL.wealth(b, today.isoformat() if hasattr(today, "isoformat") else str(today))
        PA = PTH.read(c, F, wl)
    except Exception as e:  # noqa: BLE001
        PA = {"error": f"{type(e).__name__}: {e}"}
    D = json.load(open(os.path.join(HERE, "..", "rules", "classical_placements.json")))
    V, PV = D["vocab"], D["period_vocab"]
    ok = lambda k, VV=V: k in VV and VV[k].get("client") and VV[k]["theme"] not in BANNED_THEMES
    lines = []
    for ax in CLIENT_AXES:
        a = res["axes"].get(ax)
        if not a or (a["strength"] or 0) < 1.0:
            continue
        lead = [k for k in a["keys"] if "(fallback)" not in k and ok(k)][:2]
        if not lead:
            continue
        cm = (((PA or {}).get("axes") or {}).get(ax) or {}).get("combined") or {}
        if cm.get("lean") in ("+", "-") and cm["lean"] != a["lead"]:
            continue                       # the schools together read this part of life the other way
        fb = [k for k in (a["fallback"] or {}).get("keys", []) if "(fallback)" not in k and ok(k)][:1]
        lines.append({"schools_agree": cm.get("agree") or [], "schools_firm": bool(cm.get("firm")), "axis": ax, "name": AXIS_NAME[ax][0], "name_hi": AXIS_NAME[ax][1], "tone": a["lead"],
                      "strength": a["strength"], "en": [V[k]["en"] for k in lead], "hi": [V[k]["hi"] for k in lead],
                      "fallback_en": [V[k]["en"] for k in fb], "fallback_hi": [V[k]["hi"] for k in fb],
                      "rules": sum(len(res["traits"][k]["primary"]) for k in lead if k in res["traits"])})
    lines.sort(key=lambda x: -x["strength"])
    # per planet: tilt against random charts, and up to two client lines (with the other reading as fallback)
    fired = CE.run(c, domains={"natal", "lal_kitab"})["true"]
    z = CW.planet_z(fired, c)
    pt = CW.planet_traits(fired, c)
    base = CW.base_rates()
    # each line goes to the one planet whose rules carry it most, so no line repeats across planet cards,
    # and only lines stronger than in most charts are kept
    best = {}
    for p, T in pt.items():
        for k, t in T.items():
            if not ok(k) or t["tone"] == "~" or V[k]["tone"] != t["tone"]:
                continue
            b = base.get(k, {})
            rel = t["score"] / max(b.get("p80") or 0.5, 0.5)
            if rel >= 1.0 and rel > best.get(k, (0, None))[0]:
                best[k] = (rel, p)
    planets = {}
    for p, T in pt.items():
        mine = sorted([(rel, k) for k, (rel, q) in best.items() if q == p], reverse=True)[:2]
        out = []
        for _, k in mine:
            t = T[k]
            fbk = [q for q in V[k].get("opposes", []) if ok(q) and q in T and T[q]["tone"] == V[q]["tone"]][:1]
            out.append({"en": V[k]["en"], "hi": V[k]["hi"], "tone": t["tone"], "rules": len(t["primary"]),
                        "fallback_en": [V[q]["en"] for q in fbk]})
        planets[p] = {"z": z.get(p, 0.0), "lines": out}
    # coming sub-periods (about 3 years): the period chapters of the books, weighed per sub-period
    periods = []
    try:
        import datetime as _dt
        t0 = (today or _dt.date.today()).isoformat()
        t1 = ((today or _dt.date.today()) + _dt.timedelta(days=3 * 365)).isoformat()
        subs = [(m["lord"], s["lord"], s["start"], s["end"]) for m in v["vimshottari"]["mahadashas"]
                for s in m.get("sub", []) if s["end"] > t0 and s["start"] < t1]
        okp = lambda k: (k in PV and PV[k].get("client") and PV[k]["theme"] not in BANNED_THEMES)
        # the books praise most periods, so each sub-period is read against all 81 of this chart
        allp = CW.period_reads(c, [(m, a, "", "") for m in CW.PLANETS7 for a in CW.PLANETS7])
        mean = {}
        for r in allp:
            for k, t in r["traits"].items():
                mean[k] = mean.get(k, 0.0) + (t["score"] if t["tone"] in ("+", "-") and okp(k) and t["tone"] == PV[k]["tone"] else 0.0) / 81
        for r in CW.period_reads(c, subs):
            ls = []
            for k, t in r["traits"].items():
                if okp(k) and t["tone"] == PV[k]["tone"] and t["score"] > 1.5 * mean.get(k, 0.0):
                    ls.append((t["score"] - mean.get(k, 0.0), {"en": PV[k]["en"], "hi": PV[k]["hi"], "tone": t["tone"],
                               "fallback": bool(t.get("fallback"))}))
            ls.sort(key=lambda x: -x[0])
            periods.append({"md": r["md"], "ad": r["ad"], "start": r["start"], "end": r["end"], "lines": [x for _, x in ls[:3]]})
    except Exception:  # noqa: BLE001
        periods = []
    return {"client": lines, "paths": PA, "fired": res["fired"], "unknown": res["unknown"], "not_holding": res["not_holding"],
            "axes": res["axes"], "planets": planets, "periods": periods}


def _safe_coded(v, gender, lagna_ok, today=None, b=None):
    try:
        return _coded(v, gender, lagna_ok, today, b)
    except Exception as e:  # noqa: BLE001
        return {"error": str(e), "client": []}


def calc_tables(b: BirthData, v: dict, lons: dict, r: dict, unstable: list) -> dict:
    """Pure calculations for the report's Part 2 (AstroSage-style calculation block): Shodashvarga signs,
    the Navamsa chart, Ashtakavarga (BAV per planet, SAV), and KP cusps and planets. No readings."""
    from vargas import VARGA_FN
    from chart import kp_chart
    ab = {"Sun": "Su", "Moon": "Mo", "Mars": "Ma", "Mercury": "Me", "Jupiter": "Ju", "Venus": "Ve", "Saturn": "Sa", "Rahu": "Ra", "Ketu": "Ke"}
    L = dict(lons); L["Lagna"] = v["lagna"]["longitude"]
    order = ["Lagna", "Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
    varga = {p: {d: SIGNS[f(L[p])] for d, f in VARGA_FN.items()} for p in order if p in L}
    d9l = SIGNS.index(varga["Lagna"]["D9"])
    houses = [{"sign": (d9l + i) % 12 + 1, "planets": [ab[p] for p in order[1:] if p in varga and SIGNS.index(varga[p]["D9"]) == (d9l + i) % 12]} for i in range(12)]
    av = r.get("ashtakavarga") or {}
    k = kp_chart(b)
    import swisseph as swe
    from chart import SIGN_LORD, NAK_SPAN
    from matching import VARNA, YONI, GANA, NADI, vashya_group
    from daily import panchang as _pg
    from annual import yogini_dasha
    asc = v["lagna"]["longitude"]; asc_i = int(asc // 30); moon = L["Moon"]; mi = int(moon // 30); nk = int(moon // NAK_SPAN)
    pl = {x["name"]: x for x in v["planets"]}
    # planet details (two phone-width tables)
    planets = [[n, pl[n]["sign"], pl[n]["degree_in_sign"], pl[n]["house"], "R" if pl[n].get("retrograde") else "", pl[n]["nakshatra"], pl[n]["pada"], pl[n]["nak_lord"],
                ", ".join(x for x in [(pl[n].get("dignity") or "").replace("moolatrikona_sign", "moolatrikona"), "combust" if pl[n].get("combust") else ""] if x)]
               for n in order[1:] if n in pl]
    # house lords: sign on each house, its lord, the house the lord sits in
    hl = [[h, SIGNS[(asc_i + h - 1) % 12], SIGN_LORD[(asc_i + h - 1) % 12], pl[SIGN_LORD[(asc_i + h - 1) % 12]]["house"]] for h in range(1, 13)]
    # Moon chart and Bhava Chalit (Parashara equal bhava: each bhava 15 deg either side of its middle, the 1st middle at the lagna degree)
    moon_houses = [{"sign": (mi + i) % 12 + 1, "planets": [ab[n] for n in order[1:] if n in pl and int(L[n] // 30) == (mi + i) % 12]} for i in range(12)]
    chalit_of = {n: int(((L[n] - asc + 15) % 360) // 30) + 1 for n in order[1:] if n in L}
    chalit = [{"sign": (asc_i + i) % 12 + 1, "planets": [ab[n] for n in order[1:] if chalit_of.get(n) == i + 1]} for i in range(12)]
    moved = [[n, pl[n]["house"], chalit_of[n]] for n in order[1:] if n in pl and pl[n]["house"] != chalit_of[n]]
    # Avakahada chakra (from the Moon)
    VN = {4: "Brahmin", 3: "Kshatriya", 2: "Vaishya", 1: "Shudra"}
    avak = [["Varna", VN[VARNA[mi]]], ["Vashya", vashya_group(moon)], ["Yoni", YONI[nk]], ["Gana", GANA[nk]], ["Nadi", NADI[nk]],
            ["Sign lord (Moon sign)", SIGN_LORD[mi]], ["Nakshatra lord", pl["Moon"]["nak_lord"]], ["Nakshatra and pada", f"{pl['Moon']['nakshatra']} {pl['Moon']['pada']}"]]
    # birth place, ayanamsa, sunrise, sunset, karana
    swe.set_sid_mode(swe.SIDM_LAHIRI); ay = swe.get_ayanamsa_ut(b.jd_ut())
    pg = _pg(datetime(b.year, b.month, b.day), b.lat, b.lon, b.tz_hours)
    birth = [["Latitude, longitude", f"{b.lat:.2f}, {b.lon:.2f}"], ["Time zone", f"UTC{'+' if b.tz_hours >= 0 else ''}{b.tz_hours:g}"],
             ["Ayanamsa (Lahiri)", f"{int(ay)}°{int(ay % 1 * 60):02d}'{int(ay * 3600 % 60):02d}\""],
             ["Sunrise, sunset (birth day)", f"{pg['sunrise']:%H:%M}, {pg['sunset']:%H:%M}"], ["Karana", pg["karana"]]]
    yd = yogini_dasha(moon, b.utc(), b.utc().date().isoformat())["periods"]
    sig = [[c, ", ".join(x["L1_planets_in_star_of_occupants"]) or "-", ", ".join(x["L2_occupants"]) or "-", ", ".join(x["L3_planets_in_star_of_owner"]) or "-", x["L4_owner"]]
           for c, x in sorted(k["significators"].items(), key=lambda t: int(t[0]))]
    return {"vargas": varga, "unstable": unstable, "d9_houses": houses, "planets": planets, "house_lords": hl,
            "moon_houses": moon_houses, "chalit_houses": chalit, "chalit_moved": moved, "avakahada": avak, "birth": birth,
            "yogini": [[y["yogini"], y["lord"], y["start"], y["end"]] for y in yd if y["end"] > b.utc().date().isoformat() and int(y["start"][:4]) < b.year + 100],
            "kp_significators": sig,
            "bav": av.get("bav"), "sav": av.get("sav"),
            "kp_cusps": [[c["cusp"], c["sign"], c["degree"], c["star_lord"], c["sub_lord"]] for c in k["cusps"]],
            "kp_planets": [[x["planet"], x["sign"], x["star_lord"], x["sub_lord"]] for x in k["planets"]]}


# ================= v5 deep layer (16 Dec 2026): the engine modules built on 15-16 Dec, for the v5 kundli report
# Each part is data plus rule-made lines; the JS report decides where a line goes (one home per fact) and strips sources.
# Client-facing parts follow the owner's rules: timing only for areas whose summary_engine.client_rule is "gates",
# KP windows only when client_ok, book remedies free (daan only when the balance says daan_ok), no gems or costly puja.
_V5_AREAS = {"career_job": "work", "business": "work", "status_reputation": "work", "money_income": "money",
             "savings_retention": "money", "debt_loans": "money", "property_home": "family",
             "education_school": "growth", "higher_education": "growth", "travel_foreign": "growth"}
_V5_KP = {"job_career": "work", "business_gain": "work", "property_home": "family", "foreign_travel_settle": "growth",
          "education": "growth", "loan_repay": "money"}
_V5_KP_EN = {"job_career": "job and career matters", "business_gain": "business gains", "property_home": "property and home",
             "foreign_travel_settle": "travel or settling abroad", "education": "studies", "loan_repay": "clearing loans"}
_V5_SKIP_REMEDY = __import__("re").compile(r"\bvrat|\bfast|eat only|\bcow\b|brahmin|gold|silver|\bgem|homa|yagya|priest|\bchild\b|son\b|daughter|wife|husband", __import__("re").I)


def _v5_windows(b, today, debt, years=25):
    """summary_engine windows for the gates areas only, trimmed to what the report shows; plus Sade Sati / dhaiya detail."""
    import summary_engine as SE
    S = SE.summarise(b, today)
    on = today.date().isoformat()
    lim = f"{today.year + years}-12-31"
    areas = []
    for a in S["areas"]:
        d = a.get("domain")
        if d not in _V5_AREAS or a.get("client_rule") != "gates" or a.get("mode") != "scored" or (d == "debt_loans" and not debt):
            continue
        ws = []
        for t in a.get("timing") or []:
            if t["end"][:10] <= on or t["start"][:10] > lim:
                continue
            st = t.get("strongest_stretch") or {}
            ag = t.get("agreement") or {}
            ws.append({"md": t["md"], "ad": t["ad"], "start": t["start"][:10], "end": t["end"][:10], "reading": t["reading"],
                       "transit_rating": t.get("transit_rating"), "double_transit": t.get("double_transit") or [],
                       "stretch": {"lord": st.get("lord"), "start": st.get("start"), "end": st.get("end"), "role": st.get("role")} if st.get("lord") else None,
                       "agree": {"count": ag.get("count"), "of": ag.get("of"),
                                 "systems": [x["system"] for x in ag.get("systems", []) if x.get("agrees")]} if ag else None})
        areas.append({"domain": d, "area": _V5_AREAS[d], "en": a["en"], "hi": a.get("hi"), "verdict": a.get("verdict"),
                      "client_rule": a["client_rule"], "tier": a.get("tier"), "windows": ws})
    ss = S.get("sade_sati") or {}
    keep = lambda rows: [{"from": r["from"], "to": r["to"], "running_now": r.get("running_now"), "load": r.get("load"),
                          "phases": [{k: ph.get(k) for k in ("phase", "sign", "from", "to", "saturn_bindus", "sav", "load", "saturn_reduced_bindus")} for ph in r.get("phases", [])]}
                         for r in rows or []]
    return {"areas": areas, "sade_sati": keep(ss.get("sade_sati_detail")), "dhaiya": keep(ss.get("dhaiya_detail")),
            "saturn_pinda": ss.get("saturn_shodhya_pinda"), "caveat": S.get("caveat")}


def _v5_rest(b, today, debt, live):
    """everything in the v5 layer except the summary windows (runs beside them)."""
    import re
    from datetime import date as _date, timedelta as _td
    out = {}
    on = today.date().isoformat()
    nY = today.year + 1
    # 1.2 birth shanti: free or cheap lines only; sensitive conditions go to the astrologer appendix
    try:
        import birth_shanti as BS
        sh = []
        for x in BS.birth_shanti(b):
            lines = [r["text"] for r in x["remedies"] if r["cost"] in ("free", "cheap") and not r["text"].startswith("Astrologer may")
                     and not _V5_SKIP_REMEDY.search(r["text"]) and not re.search(r"parent|father|mother", r["text"], re.I)]
            sh.append({"condition": x["condition"], "condition_hi": x["condition_hi"], "sensitive": bool(x["sensitive"]),
                       "free": lines[:3], "refs": x.get("refs", [])})
        out["shanti"] = sh
    except Exception as e:  # noqa: BLE001
        out["shanti_error"] = str(e)
    # 1.5 numbers (tier C): Lo Shu planes, birth-day compound, personal numbers today
    try:
        import numbers_more as NM
        nr = NM.numbers_report(b.year, b.month, b.day, today.date())
        bc = nr.get("birth_day_compound")
        out["numbers"] = {"planes_complete": nr["lo_shu"]["planes_complete"], "planes_empty": nr["lo_shu"]["planes_empty"],
                          "birth_day_compound": bc if bc and bc.get("advisable") else None,
                          "personal": {k: nr["personal"][k] for k in ("personal_year", "personal_month", "year_theme", "month_theme")}}
    except Exception as e:  # noqa: BLE001
        out["numbers_error"] = str(e)
    # second check: KP windows for client-allowed events (marriage, children, health are never asked)
    try:
        import kp_timing as KT
        kp = {}
        for ev, area in _V5_KP.items():
            if ev == "loan_repay" and not debt:
                continue
            w = KT.kp_windows(b, ev, today, years=10, limit=4)
            if not w["lines"] or not all(x["client_ok"] for x in w["lines"]):
                continue
            kp[ev] = {"area": area, "what": _V5_KP_EN[ev], "verdict": w["promise"]["verdict"],
                      "windows": [{k: x[k] for k in ("dasha", "bhukti", "antara", "start", "end", "rank")} for x in w["windows"][:2]]}
        out["kp"] = kp
    except Exception as e:  # noqa: BLE001
        out["kp_error"] = str(e)
    # Tajika month entry charts whose month starts in next calendar year
    try:
        import tajika_more as TM
        from annual import MUNTHA_GOOD
        ms = []
        for y in (nY - 1, nY):
            for m in TM.masa_all(b, y):
                if m["entry_local"][:4] == str(nY):
                    h = m["muntha_house_in_month_chart"]
                    ms.append({"entry": m["entry_local"], "year": m["year"], "month_no": m["month_no"], "month_lagna": m["month_lagna"],
                               "muntha_house": h, "area": HOUSE_KEY[h - 1],
                               "reading": "growth" if h in MUNTHA_GOOD else "effort"})
        out["masa"] = sorted(ms, key=lambda x: x["entry"])
        yr = today.year if (today.month, today.day) >= (b.month, b.day) else today.year - 1
        tp = TM.tripataki(b, yr + 1)
        yb = TM.year_balas(b, yr + 1)
        pd = TM.patyayini_dasha(b, yr + 1)
        out["tajika_astro"] = {"year": yr + 1, "tripataki": {"tone": tp["tone"], "year_lagna": tp["year_lagna"], "malefic_vedha": tp["malefic_vedha"], "benefic_vedha": tp["benefic_vedha"]},
                               "pancha_vargiya": {p: x["vimshopaka_of_20"] for p, x in yb["pancha_vargiya"].items()},
                               "year_lord_by_bala": yb.get("year_lord_by_pancha_vargiya"), "year_lord_shadbala": yb.get("year_lord_shadbala"),
                               "patyayini": [[x["lord"], x["start"], x["end"]] for x in pd["periods"]]}
    except Exception as e:  # noqa: BLE001
        out["masa_error"] = str(e)
    # 8.2 / 8.3 book remedies: free (daan only when daan_ok), per planet and for the running period
    try:
        import remedy_texts as RT
        bal = RT._balance(b, on, "career_job")
        keep = lambda L: [{"en": x["en"].split(": ", 1)[1] if x["en"].startswith("For ") else x["en"], "planet": x["planet"], "kind": x["kind"],
                           "daan": x["daan"], "id": x["id"]} for x in L if not x["costly"] and (x["free"] or x["daan"]) and not _V5_SKIP_REMEDY.search(x["en"])]
        br = {p: keep(RT.book_remedies(b, planet=p, today=on, balance=bal, max_lines=6))[:3] for p in PL}
        per = RT.book_remedies_full(b, today=on, balance=bal, max_lines=6)
        out["book_remedies"] = {"planets": br, "period": [x for x in keep(per["lines"]) if x["kind"] == "dasha"][:2],
                                "period_lords": per["period"]}
    except Exception as e:  # noqa: BLE001
        out["book_remedies_error"] = str(e)
    # 8.4 muhurta: property dates for all; repay dates and days not to borrow only for the debt profile
    try:
        import muhurta as MU
        lat, lon, tz = (live or (b.lat, b.lon, b.tz_hours))[:3]
        fm = MU.find_muhurta("property_purchase", [b], today, 60, lat, lon, tz, limit=3)
        mu = {"property": [{"date": x["date"], "vara": x["vara"], "nakshatra": x["nakshatra"], "tithi": x["tithi"], "window": (x["windows"] or [None])[0]} for x in fm["dates"]]}
        if debt:
            dr = MU.debt_repay_days(b, today, 60, 3, lat, lon, tz)
            mu["repay"] = [{"date": x["date"], "vara": x["vara"], "window": x["window"], "kind": x["kind"]} for x in dr["dates"]]
            la = MU.loan_avoid_days(today, 60, lat, lon, tz)
            mu["loan_avoid"] = la["avoid_days"]
        import connected as CN
        mu["starts"] = CN.muhurta_dates(b, today.date().isoformat(), 90, 3, lat, lon, tz)   # owner, 21 Dec 2026: connect everything
        out["muhurta"] = mu
    except Exception as e:  # noqa: BLE001
        out["muhurta_error"] = str(e)
    # 9.2 astrologer: reduced ashtakavarga, Jaimini sign votes now, KP reader fallbacks, variants that apply
    try:
        from av_reduced import av_reduced
        ar = av_reduced(b)
        out["av_reduced"] = {"reduced_total": {p: x["reduced_total"] for p, x in ar["planets"].items()},
                             "shodhya_pinda": {p: x["shodhya_pinda"] for p, x in ar["planets"].items()}, "reduced_sav": ar["reduced_sav"]}
    except Exception as e:  # noqa: BLE001
        out["av_reduced_error"] = str(e)
    try:
        from jaimini_score import dasha_scores
        js = dasha_scores(b, today, 1)
        jv = {}
        for name, rows in js["systems"].items():
            now = next((r for r in rows if r["start"] <= on < r["end"]), None)
            if now:
                top = sorted(((d, v) for d, v in now["votes"].items() if d in _V5_AREAS and abs(v) >= 0.2), key=lambda t: -abs(t[1]))[:4]
                jv[name] = {"sign": now["sign"], "end": now["end"], "house": now["house_from_lagna"], "quality": now["quality"], "votes": top}
        out["jaimini_votes"] = jv
    except Exception as e:  # noqa: BLE001
        out["jaimini_votes_error"] = str(e)
    try:
        import kp as KPm
        ja = KPm.judge_all(b, on)["events"]
        out["kp_fallback"] = [{"event": e, "engine": j["verdict"], "reader": j["fallback"]["verdict"]} for e, j in ja.items() if j.get("fallback")]
        import variants as VA
        from links import mulank, bhagyank
        app = []
        if any(x["event"] in ("marriage", "children", "education", "business_gain", "loan_repay") for x in out["kp_fallback"]):
            ids = {"marriage": "kp_marriage_deny", "children": "kp_children_deny", "education": "kp_education", "business_gain": "kp_business", "loan_repay": "kp_debt_repay"}
            app += [ids[x["event"]] for x in out["kp_fallback"] if x["event"] in ids]
        import swisseph as swe
        from chart import _planet_longitudes
        L = _planet_longitudes(b.jd_ut(), swe.SIDM_LAHIRI, False)
        if ((L["Moon"][0] - L["Sun"][0]) % 360) < 180:
            app.append("dasha_choice")
        if mulank(b.day) in (4, 7) or bhagyank(b.year, b.month, b.day) in (4, 7):
            app.append("number_4_7_planets")
        out["variants"] = [{"id": i, "primary": VA.BY_ID[i]["primary"]["rule"], "fallback": VA.BY_ID[i]["fallbacks"][0]["rule"]} for i in app if i in VA.BY_ID]
    except Exception as e:  # noqa: BLE001
        out["variants_error"] = str(e)
    return out


def v5_start(b, today, debt=False, live=None):
    """start the v5 layer in two worker processes (the slow summary beside the rest), so it runs while pack() works.
    Returns a handle for v5_collect, or None when processes cannot start (v5_collect then runs it inline)."""
    try:
        from concurrent.futures import ProcessPoolExecutor
        ex = ProcessPoolExecutor(2)
        return ex, ex.submit(_v5_windows, b, today, debt), ex.submit(_v5_rest, b, today, debt, live)
    except Exception:  # noqa: BLE001
        return None


def v5_collect(h, b, today, debt=False, live=None) -> dict:
    """the v5 layer as one dict; never raises (a failed part leaves an *_error key)."""
    res = {}
    if h is None:
        for name, fn, args in (("rest", _v5_rest, (b, today, debt, live)), ("windows", _v5_windows, (b, today, debt))):
            try:
                res.update(fn(*args))
            except Exception as e:  # noqa: BLE001
                res[name + "_error"] = str(e)
        return res
    ex, f1, f2 = h
    for name, f in (("rest", f2), ("windows", f1)):
        try:
            res.update(f.result())
        except Exception as e:  # noqa: BLE001
            res[name + "_error"] = str(e)
    ex.shutdown()
    return res


def _connected(b, on, lagna_ok=True):
    """Scout-adopted readings (engine/nakshatra_lore.py) and remedy paths (engine/remedy_path.py) via engine/connected.py
    (owner, 21 Dec 2026: connect everything with the kundli, padmini and 50-year reports). Lagna-based parts are left out
    when the birth time is not exact enough for the lagna."""
    try:
        import connected as CN
        lore = CN.lore(b, on)
        if not lagna_ok:
            for k in ("house_lord_verses", "upagraha_verses", "d9_seventh", "paya", "sav_income_house", "bk_second_reading"):
                lore.pop(k, None)
        return {"lore": lore, "remedy_paths": CN.remedy_paths(b, on), "lagna_ok": lagna_ok}
    except Exception as e:  # noqa: BLE001
        return {"error": f"{type(e).__name__}: {e}"}


def v5_deep(b, today, debt=False, live=None, parallel=True) -> dict:
    return v5_collect(v5_start(b, today, debt, live) if parallel else None, b, today, debt, live)


def pack(b: BirthData, today: datetime, relation: str | None = None, gender: str | None = None, live=None, debt: bool = False,
         deep: bool = False, yogas_only: bool = False) -> dict:
    """yogas_only: stop after the yoga list, which reads nothing computed later (yoga_registry needs only that; the full pack took ~20 s)"""
    on = today.date().isoformat()
    v5h = v5_start(b, today, debt, live) if deep else None   # runs beside the rest of the pack (deep only from the CLI:
    # yoga_registry calls pack() inside summary_engine, so a default of True would start workers inside workers)
    r = analyse(b, on)
    v = r["chart"]
    P = r["planets"]
    lons = {p["name"]: p["longitude"] for p in v["planets"]}
    asc_i = SIGNS.index(v["lagna"]["sign"])
    sign_of = {p["name"]: int(p["longitude"] // 30) for p in v["planets"]}
    sb = shadbala(b)
    vs = vimshopaka({p: lons[p] for p in SEVEN})
    ik = C.ishta_kashta(sb)

    bts = CL.birth_time_stability(b)
    d9_shaky = "D9" in bts["unstable_vargas"]
    # ---------- strength: one model (S = shadbala-based, F = good or bad for this lagna, E = net effect)
    st = {}
    for p in PL:
        d = P[p]
        fn = "works for you" if d["F"] > 0.25 else "works against you" if d["F"] < -0.25 else "neutral for you"
        PLAIN = {"papa kartari": "hemmed in by hard planets", "shubha kartari": "helped by good planets on both sides",
                 "pushkara": "in a lucky degree (pushkara)", "own": "in its own sign", "vargottama": "same sign in navamsa (vargottama)",
                 "exalted": "exalted", "debilitated": "in a sign where it feels uncomfortable", "combust": "too close to the Sun"}
        raw = [d.get("dignity") if d.get("dignity") not in (None, "", "neutral", "friend", "enemy") else None,
               "retrograde" if d.get("retrograde") and p not in ("Rahu", "Ketu") else None,
               *[x for x in (d.get("strength_notes") or []) if not (d9_shaky and x == "vargottama")]]
        why = [PLAIN.get(x, x) for x in raw if x and not str(x).startswith("neecha bhanga")]
        if d.get("neecha_bhanga"):
            why.append("but the weakness is repaired (neecha bhanga)")
        why = list(dict.fromkeys(why))
        st[p] = {"S": round(d["S"], 2), "word": strength_word(d["S"]), "F": d["F"], "role": fn, "E": round(d["E"], 2),
                 "house": d["house"], "sign": d["sign"], "owns": d["owns"], "why": why,
                 "vimshopaka": vs[p]["score_of_20"] if p in vs else None,
                 "ishta_kashta": ik[p]["net"] if p in ik else None}
    # the weighed book rules nudge each planet's net effect (capped at 0.3 either way), so the planet cards,
    # helper / pressure and the remedy choice all read the books too (17 Dec 2026)
    coded = {} if yogas_only else _safe_coded(v, gender, bts["lagna_stable"], today.date() if hasattr(today, "date") else None, b)
    for p in PL:
        zb = (coded.get("planets") or {}).get(p, {}).get("z", 0.0) or 0.0
        nudge = max(-0.3, min(0.3, 0.1 * zb))
        st[p]["E_books"] = round(nudge, 2)
        st[p]["E"] = round(st[p]["E"] + nudge, 2)
    nonnode = [p for p in PL if p not in ("Rahu", "Ketu")]
    helper = max(PL, key=lambda p: st[p]["E"])
    pressure = min(PL, key=lambda p: st[p]["E"])
    weakest = min(nonnode, key=lambda p: st[p]["S"])

    # ---------- yogas: classical, with their effective (strength-adjusted) weight; popular ones labelled
    ys, seen = [], set()
    def add(name, hi, members, why, w, src, kind, status=""):
        fam = "Viparita" if name.split()[0] in ("Vimala", "Sarala", "Harsha", "Viparita") else name.split()[0]
        key = (fam, tuple(sorted(members)))
        if not members and any(k[0] == fam for k in seen):
            return                                     # a same-family yoga with named planets is already listed
        if w is None and kind == "hard":
            return                                     # a cancelled hard yoga is not shown to the client
        if key in seen:
            return
        seen.add(key)
        level = "popular" if kind == "popular" else "cancelled" if w is None else "strong" if abs(w) >= 0.55 else "moderate" if abs(w) >= 0.38 else "mild"
        ms = [P[m]["S"] for m in members if m in P]
        if level in ("strong", "moderate") and members and all(P[m]["house"] in (6, 8, 12) for m in members if m in P) and not name.startswith(("Sarala", "Vimala", "Harsha", "Viparita")):
            level = "mild"                             # all its planets sit in hidden houses
        if level in ("strong", "moderate") and ms and min(ms) < 0.85:
            level = "mild"                             # a yoga is only as strong as its weakest planet
        elif level == "strong" and ms and min(ms) < 1.0:
            level = "moderate"
        ys.append({"name": name, "hi": hi, "members": members, "why": why, "level": level, "kind": kind,
                   "meaning": yoga_meaning(name), "source": src, "status": status})
    for y in r["yogas"]:
        k = "popular" if "popular" in (y.get("source_status") or "") or y["yoga"].startswith(("Guru-chandal", "Kaal Sarp")) else "good" if y["base_weight"] > 0 else "hard"
        add(y["yoga"], y.get("yoga_hi", ""), y["members"], y["why"] + (f"; cancelled: {y['cancelled_because']}" if y.get("cancelled_because") else ""),
            None if y.get("cancelled_because") else y["effective_weight"], y["source"], k, y.get("source_status", ""))
    ctx = _context(b, on)
    for p in CL.patterns(ctx):
        if p["name"].startswith("Badhaka"):
            continue
        add(p["name"], "", p["members"], p["why"], p.get("weight", 0.2) * (1 if p.get("kind", 1) > 0 else -1), p.get("src", ""),
            "good" if p.get("kind", 1) > 0 else "hard")
    for y in NL.extra_yogas(P, sign_of, asc_i, lons):         # Amala, Parvata, Chamara, named viparita
        add(y["yoga"], y.get("yoga_hi", ""), y.get("members", []), y["why"], y.get("base_weight", 0.3) * min([P[m]["S"] for m in y.get("members", []) if m in P] or [1]),
            y.get("source", ""), "good" if y.get("base_weight", 0.3) > 0 else "hard")
    for y in C.nabhasa_yogas(v) + C.moon_sun_yogas(v) + C.wealth_ascetic_yogas(v, P):
        add(y["yoga"], y.get("yoga_hi", ""), y.get("members", []), y["why"], 0.2, y.get("source", ""),
            "hard" if y["yoga"].split()[0] in ("Sarpa", "Kemadruma", "Daridra") else "good", y.get("status", ""))
        if y.get("type") in ("dala", "sankhya", "akriti", "ashraya") or (not y.get("members") and not y["yoga"].startswith(("Dhana", "Lakshmi", "Daridra"))):
            ys[-1]["level"] = "pattern"            # shape patterns have no strength weighting

    if sign_of["Sun"] == sign_of["Mercury"]:
        gap = abs((lons["Sun"] - lons["Mercury"] + 180) % 360 - 180)
        add("Budhaditya", "बुधादित्य", ["Sun", "Mercury"], f"Sun and Mercury together, {gap:.0f}° apart",
            None if gap < 4 else 0.25 * min(P["Sun"]["S"], P["Mercury"]["S"]), "popular, Phaladeepika", "good")
    if sign_of["Moon"] == sign_of["Mars"]:
        add("Chandra-Mangal", "चंद्र-मंगल", ["Moon", "Mars"], "Moon and Mars together",
            0.3 * min(P["Moon"]["S"], P["Mars"]["S"]), "classical", "good")
    if yogas_only:
        return {"yogas": ys}

    # ---------- classical verse gists (Phaladeepika 18 conjunctions, 20 dasha), softened and fear-filtered
    from texts import conj_text, dasha_text, client_text
    FEAR = ("ill", "injur", "death", "die", "theft", "accident", "disease", "loss of", "danger", "enemy attack", "poison", "surgery",
            "health", "bad news", "worr", "ear", "eye", "fever", "wound", "debt trap", "jail", "separation", "grief")
    safe = lambda t: t and not any(f in t.lower() for f in FEAR)
    conj = []
    for i, a_ in enumerate(SEVEN):
        for c_ in SEVEN[i + 1:]:
            if sign_of[a_] == sign_of[c_]:
                ct = conj_text(a_, c_)
                if ct and not ct["internal_only"] and safe(client_text(ct["gist"])):
                    conj.append({"pair": [a_, c_], "gist": client_text(ct["gist"]), "verse": ct["verse"]})
    md_lord = r["dasha"][0]["md"] if r.get("dasha") else None
    dasha_gists = []
    positive = md_lord in SEVEN and P[md_lord]["E"] > 0
    if md_lord in SEVEN:
        for hh in P[md_lord]["owns"]:
            dt_ = dasha_text(hh, P[md_lord]["E"] > 0)
            g = client_text(dt_["gist"])
            if safe(g):
                dasha_gists.append({"house": hh, "gist": g, "verse": dt_["verse"]})

    # ---------- house lords (BPHS 24 principle)
    order = [10, 2, 11, 7, 1, 4, 5, 9, 6, 3, 8, 12]           # what clients ask about first
    hs = sorted(r["houses"], key=lambda h: order.index(h["house"]))
    lords = [{"house": h["house"], "area": AREA[h["house"] - 1], "sign": h["sign"], "lord": h["lord"], "in": h["lord_in_house"],
              "text": lord_text(h["house"], h["lord_in_house"]), "verdict": h["verdict"]} for h in hs]

    # ---------- work, study, marriage
    lv = C.livelihood(v, P)
    ss = NL.study_subject(P, asc_i)
    j = jaimini(v, b.utc(), on)
    l7 = r["houses"][6]
    manglik = next((y for y in r["yogas"] if y["yoga"].startswith("Mangal dosha")), None)
    marriage = {"seventh_sign": l7["sign"], "seventh_lord": l7["lord"], "lord_in": l7["lord_in_house"],
                "lord_text": lord_text(7, l7["lord_in_house"]), "venus": st["Venus"],
                "jupiter": st["Jupiter"] if gender == "female" else None,     # Jupiter signifies the husband (female charts only)
                "upapada": j["upapada"]["sign"], "upapada_house": j["upapada"]["house_from_lagna"],
                "planets_in_7th": [p for p in PL if P[p]["house"] == 7],
                "manglik": bool(manglik), "manglik_note": "Mangal dosha is a popular rule, not in BPHS; it is not a reason to fear or delay marriage."
                if manglik else ""}

    # ---------- year: Tajika varshaphal for the running solar year and the next, Yogini dasha
    yr = today.year if (today.month, today.day) >= (b.month, b.day) else today.year - 1
    years = []
    for y in (yr, yr + 1):
        yv = year_view(b, y)
        md = next((m for m in yv["mudda_dasha"] if m["start"] <= on < m["end"]), None) if y == yr else None
        years.append({"from": yv["return_moment_local"], "year": y, "varsha_lagna": yv["varsha_lagna"],
                      "muntha_house": yv["muntha_house"], "muntha_area": HOUSE_KEY[yv["muntha_house"] - 1],
                      "muntha_reading": yv["muntha_reading"], "year_lord": yv["year_lord"], "mudda_now": md,
                      "tajika": _taj(yv["tajika_yogas"]),
                      "sahams_supported": _sahams_good(yv),
                      "sahams_weak": [k.split(" (")[1].rstrip(")") for k, x in yv["sahams"].items() if x["reading"] == "weak this year" and "health" not in k]})
    yd = yogini_dasha(lons["Moon"], b.utc(), on)
    at = ashtottari(v, b.utc(), on)

    # ---------- transits that matter now (deep layer)
    dt = double_transit(v, today)
    trans = {"double_transit": [{"house": h, "area": HOUSE_KEY[h - 1]} for h in dt],
             "double_events": NL.double_transit_events(dt),
             "over_natal": over_natal(v, today),
             "eclipses": [e for e in eclipses_on_natal(v, today, 12) if e["touches_natal"]],
             "sav": r["ashtakavarga"]["sav"], "sav_flow": NL.sav_flow(r["ashtakavarga"]["sav"], asc_i),
             "good_months": NL.good_months(r["ashtakavarga"]["bav"])}

    # ---------- remedy start dates
    start = {}
    for p in PL:
        try:
            rt = remedy_timing(b, p, today, 60, *((live or (b.lat, b.lon, b.tz_hours))[:3]))
            start[p] = {k: rt.get(k) for k in ("date", "vara", "time", "why")}
        except Exception:
            pass

    kp = judge_all(b, on)
    # ---------- extra layers (B1-B6)
    import extra_dashas as XD, readings_extra as RX, lal_kitab_rules as LKR, festivals as FE
    from trees import tree_remedy
    bb = C.bhava_bala(v, sb)
    for L_ in lords:
        L_["strength_rank"] = sorted(bb["houses"], key=lambda h: -bb["houses"][h]["virupa"]).index(L_["house"]) + 1
    asp = {(e["a"], e["b"]) for e in r["relations"]["edges"] if e["type"] == "aspect"}
    av = C.avasthas(v, asp)
    bu = b.utc().replace(tzinfo=None)
    moon_lon = lons["Moon"]
    cond_ctx = {"lagna_lon": v["lagna"]["longitude"], "lons": lons, "lord_house": {p: P[p]["house"] for p in P},
                "day_birth": sb["is_day_birth"], "shukla": ((lons["Moon"] - lons["Sun"]) % 360) < 180}
    applies = [n for n, ok in XD.conditions(cond_ctx).items() if ok]
    cond = {n: (XD.conditional_dasha(n, moon_lon, bu, today)["now"] or {}).get("lord") for n in applies}
    kc = XD.kalachakra(moon_lon, bu, today)
    nd = XD.narayana(asc_i, sign_of, bu, today)
    lk = LKR.analyse_teva(v, bu, today)
    birth_nak = int(moon_lon // (360 / 27))
    try:
        fest = FE.year_calendar(today.year, b.lat, b.lon, b.tz_hours, start=today, end=today + __import__("datetime").timedelta(days=62))
    except Exception:
        fest = []
    v5 = v5_collect(v5h, b, today, debt, live) if deep else None
    return {
        "_meta": {"model": "astro-engine report_pack", "on": on},
        "v5": v5,
        "strength": {"planets": st, "helper": helper, "pressure": pressure, "weakest": weakest},
        "yogas": ys,
        "house_lords": lords,
        "conjunctions": conj, "dasha_gists": {"lord": md_lord, "items": dasha_gists, "positive": positive},
        "work": {"direction": lv["main_indication"], "via": lv["navamsa_dispositor_of_10th_lord"], "d9_shaky": d9_shaky,
                 "study": ss["fields"], "study_via": ss["stronger"]},
        "marriage": marriage,
        "years": years,
        "yogini": yd["now"], "ashtottari": at["now"] if at.get("applies_to_this_chart") else None,
        "transits": trans,
        "transit_rules": {"vedha": {g: {str(h): v for h, v in t.items()} for g, t in VEDHA.items()},
                          "no_vedha": [sorted(x) for x in NO_VEDHA_PAIRS], "bav": r["ashtakavarga"]["bav"]},
        "birth_time": {"lagna_stable": bts["lagna_stable"], "unstable_vargas": bts["unstable_vargas"], "minutes": bts["minutes"]},
        "calc": calc_tables(b, v, lons, r, bts["unstable_vargas"]),
        "remedy_start": start,
        "phases": _phases(b, today),
        **_mechanism(b, today),
        "career_fit": _career(b, today, debt),
        "care": {"body_areas": C.body_areas(v, r["houses"], P)["look_after"],
                 "next_maturity": C.maturity(today.year - b.year)["next"]},
        "lal_kitab_rin": NL.lk_rin(P),
        "children": RX.children(r, j, r["ashtakavarga"]["sav"], gender, "D7" in bts["unstable_vargas"]),
        "trees": tree_remedy(birth_nak, PL),
        "classical": _classical(r, bts["lagna_stable"], "D9" not in bts["unstable_vargas"]),
        "coded": coded,
        "connected": _connected(b, on, bts["lagna_stable"]),
        "festivals": fest,
        "lal_kitab": {"effects": {p_: __import__("lal_kitab").EFFECT[p_][P[p_]["house"]] for p_ in PL},
                      "sleeping_houses": lk["sleeping_houses"], "nabalig": lk["nabalig"], "dharmi": lk["dharmi"], "andha": lk["andha"],
                      "dasha_now": lk["lk_dasha_now"]},
        "astrologer": {
            "jaimini": {"atmakaraka": j["atmakaraka"], "karakamsa": j["karakamsa"], "AL": j["arudha_padas"]["AL"]["sign"],
                        "UL": j["upapada"]["sign"], "chara_dasha_now": j.get("chara_dasha_now")},
            "shadbala_rupas": {p: round(P[p].get("shadbala_rupas") or 0, 2) for p in SEVEN},
            "badhaka": NL.badhaka_lord(asc_i)[1],
            "gulika": C.upagrahas(b, v)["Gulika"]["house"],
            "karaka_alerts": NL.karaka_alerts(j["chara_karakas"], sign_of),
            "birth_panchang_yogas": [y["yoga"] for y in NL.panchang_yogas(int(__import__("strength")._sun_events(b)[0] + b.tz_hours / 24 + 1.5) % 7, lons["Moon"], lons["Sun"], __import__("daily").limbs(b.jd_ut())["tithi_no"])],
            "special_lagnas": {k: x["sign"] for k, x in C.special_lagnas(b).items() if isinstance(x, dict) and "sign" in x},
            "bhava_bala": {"strongest": bb["strongest"], "weakest": bb["weakest"]},
            "rays": C.rashmi(v),
            "deeptadi": {p: x["deeptadi"] for p, x in av.items()},
            "abda_masa": [sb["abda_lord"], sb["masa_lord"]], "planetary_war": sb["war"],
            "conditional_dashas": cond, "kalachakra_now": kc["now"], "narayana_now": nd["now"],
            "lk_sleeping_planets": lk["sleeping_planets"],
            "more_yogas": [{k: y[k] for k in ("name", "group", "why", "conf", "sensitive")} for y in __import__("yoga_rules_more").run(b, on) if y["present"]],
            "more_points": __import__("points_more").special(b),
            "rare": __import__("rare_more").all_rare(b, datetime.fromisoformat(on) if isinstance(on, str) else on),
            "consultant_only": {"shapa": RX.shapa(r),"inauspicious_birth": [x["condition"] for x in C.inauspicious_birth(b, v)],
                                "kp_events": {e: x["verdict"] for e, x in kp["events"].items()}},
        },
    }


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True); ap.add_argument("--time", required=True)
    ap.add_argument("--lat", type=float, required=True); ap.add_argument("--lon", type=float, required=True)
    ap.add_argument("--tz", type=float, default=5.5); ap.add_argument("--today"); ap.add_argument("--relation"); ap.add_argument("--gender")
    ap.add_argument("--debt", action="store_true")
    ap.add_argument("--story", default=None, help="path to a private file with the client's life events (life_story.py format)")
    ap.add_argument("--no-deep", action="store_true", help="leave out the v5 layer (summary windows, KP, muhurta...): for scopes that do not print it")
    ap.add_argument("--live", default=None, help="lat,lon,tz,name of where the person lives now (start-day times)")
    ap.add_argument("--sheet-for", default=None, help="path of the report; the private 22-check sheet is written beside it")
    a = ap.parse_args(argv)
    y, m, d = map(int, a.date.split("-")); hh, mm = map(int, a.time.split(":"))
    b = BirthData(y, m, d, hh, mm, a.tz, a.lat, a.lon)
    today = (datetime.fromisoformat(a.today) if a.today else datetime.now()).replace(hour=12)
    live = None
    if a.live:
        la, lo, tzl = a.live.split(",")[:3]; live = (float(la), float(lo), float(tzl))
    out = pack(b, today, a.relation, a.gender, live, a.debt, deep=not a.no_deep)
    try:
        import life_story as LS
        out["story"] = LS.read(b, open(a.story).read() if a.story and os.path.exists(a.story) else "", today.date().isoformat(), a.debt)
    except Exception as e:  # noqa: BLE001
        out["story"] = {"error": str(e)}
    import full_check as FC         # owner, 1 Jan 2027: all 22 checks in every report (here, not in pack(): yoga_registry calls pack())
    out["full_check"] = FC.for_report(b, today.date().isoformat(), live=live)
    if a.sheet_for and out["full_check"]["complete"]:
        out["full_check"]["sheet"] = FC.write_sheet(out["full_check"], a.sheet_for)
    print(json.dumps(out, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
