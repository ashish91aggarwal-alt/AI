"""Connected layer (owner, 21 Dec 2026: "connect everything with kundli, padmini and the 50-year report").

The engine map of 21 Dec found three groups of engine work that no client report used:
  1. what the daily knowledge scout adopts (engine/nakshatra_lore.py: star class, BPHS 24 house-lord verses,
     BPHS 25 upagraha verses, eight chara karakas, D9 7th-house partner nature, dasha-lord tara, paya, mukha,
     special stars, Ashtakavarga trikona/wealth/income);
  2. remedy paths (engine/remedy_path.py: goal -> chart -> channel -> steps);
  3. the v5 deep layer (book remedies, birth shanti, numerology, Tajika year) for padmini and the 50-year plan.

`extras(b, on)` returns all of it as plain data, every item with its rule, tier and source, so the rule-only
gates of the three reports can cite it. Deterministic: same inputs and `on` give the same output.
Nothing here is a dated prediction (README: timing methods did not beat chance). Held-back verse halves
(spouse, health, longevity, harsh labels) never leave this module.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "rules"))

from chart import BirthData, vedic_chart, SIGNS   # noqa: E402
import nakshatra_lore as NL                       # noqa: E402

# harsh labels the never-advise list keeps out of client text (rules/corpus/BRIEF.md "harsh labels"); a verse half that
# carries one is held back here even when the corpus gate let it through
HARSH = __import__("re").compile(r"\b(angry|unhappy|wicked|sinful|thie(f|ves|ving)|cruel|miserable|mean[- ]minded|deceitful|"
                                 r"wretched|foolish|fool|dull|lazy|base|vile|evil|crooked|quarrelsome|cheat\w*|poor|poverty|"
                                 r"diseased|sick|short[- ]lived|enemy of|hated|despised|addicted)\b", __import__("re").I)
PLANETS = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
VERSION = "connected 2"  # 22 Dec 2026: + slow transits, rulebook extras, life story


def _md_now(v, on):
    return next((m for m in v["vimshottari"]["mahadashas"] if m["start"] <= on < m["end"]), None)


def lore(b: BirthData, on: str, v: dict | None = None) -> dict:
    """Every scout-adopted reading for this chart (client-safe parts only)."""
    import classical as C
    v = v or vedic_chart(b)
    P = {p["name"]: p for p in v["planets"]}
    moon = P["Moon"]
    base = NL.lore_for_chart(v)
    out = {"version": VERSION, "birth_star": moon["nakshatra"],
           "navatara": base["navatara"], "special_stars": base["special"], "paya": base["paya"],
           "mukha": base["mukha_of_birth_star"], "sav_trikona": base["sav_trikona"],
           "sav_wealth_balance": base["sav_wealth_balance"], "sav_income_house": base["sav_income_house"]}
    sc = NL.star_class_work(moon["nakshatra"])
    sc["classes"] = [c for c in sc["classes"] if not c["held_back"]]
    out["star_class_work"] = sc
    # BPHS 24: the lord of every house in the house it occupies
    asc = SIGNS.index(v["lagna"]["sign"])
    lords = []
    for h in v["houses"]:
        lp = h["lord"]
        if lp not in P:
            continue
        x = NL.bhava_lord_verse(h["house"], P[lp]["house"])
        x["lines"] = [l for l in x["lines"] if not HARSH.search(l["text"])]
        if x["lines"]:
            lords.append({"lord_of": h["house"], "planet": lp, "in_house": P[lp]["house"], "lines": x["lines"],
                          "rule": x["rule"], "tier": x["tier"], "source": x["source"]})
    out["house_lord_verses"] = lords
    # BPHS 25: upagrahas (Mandi left out: BPHS 25 reads Gulika only)
    up = []
    for name, u in C.upagrahas(b, v).items():
        if name == "Mandi":
            continue
        x = NL.upagraha_house_verse(name, u["house"])
        x["lines"] = [l for l in x["lines"] if not HARSH.search(l["text"])]
        if x["lines"]:
            up.append({"upagraha": x["upagraha"], "house": u["house"], "lines": x["lines"], "refs": x["refs"],
                       "tier": x["tier"], "source": x["source"]})
    out["upagraha_verses"] = up
    out["chara_karakas_8"] = NL.chara_karakas_8({p: P[p]["longitude"] for p in PLANETS if p in P})
    # D9: planets in the 7th sign from the navamsa lagna (lagna's own navamsa sign)
    nl = v["lagna"].get("navamsa")
    if nl in SIGNS:
        s7 = SIGNS[(SIGNS.index(nl) + 6) % 12]
        out["d9_seventh"] = {**NL.d9_seventh_partner_nature([p for p in PLANETS if P.get(p, {}).get("navamsa") == s7]),
                             "d9_lagna": nl, "d9_seventh_sign": s7}
    md = _md_now(v, on)
    if md and md["lord"] in P:
        out["dasha_lord_tara"] = {"md_lord": md["lord"], "md_end": md["end"][:10],
                                  **NL.dasha_lord_tara(moon["nakshatra_no"], P[md["lord"]]["nakshatra_no"])}
    try:   # Bhava Kutuhalam states (PR 14, owner: "as a second reading"); astrologer data, never a verdict
        import bk_avastha as BK
        r2 = BK.second_reading(b)
        out["bk_second_reading"] = {"shayanadi_bk": {p: x["state"] for p, x in r2["shayanadi_bk"]["states"].items()},
                                    "shayanadi_engine": r2["shayanadi_engine"], "garvitadi_bk": r2["garvitadi_bk"]["moods"],
                                    "rules_holding": sorted({x["ref"] for x in r2["rules_holding"] if x.get("ref")}),
                                    "sources": [r2["shayanadi_bk"]["source"], r2["garvitadi_bk"]["source"]], "note": r2["note"]}
    except Exception as e:  # noqa: BLE001
        out["bk_second_reading_error"] = f"{type(e).__name__}: {e}"
    return out


def remedy_paths(b: BirthData, on: str) -> dict:
    import remedy_path as RPATH
    return RPATH.build(b, on)


# owner, 21 Dec 2026 ("connect everything"): start dates from the person's own chart for the events a birth report can plan.
# Marriage, engagement, naming, mundan, annaprashan and loan taking are left out (owner rules: no marriage or child verdicts,
# no loan push); prashna needs a question asked at a moment and milan a second chart, so neither runs from birth details.
START_EVENTS = ("job_start", "business_start", "property_purchase", "griha_pravesh", "vehicle_purchase", "study_start")
START_EN = {"job_start": "join a new job", "business_start": "start a business or open a shop", "property_purchase": "buy or register property",
            "griha_pravesh": "move into a new home", "vehicle_purchase": "buy a vehicle", "study_start": "start a course or study"}


def muhurta_dates(b: BirthData, on: str, days: int = 90, limit: int = 3, lat=None, lon=None, tz=None) -> dict:
    """find_muhurta (Muhurta Chintamani lists + the person's tarabala/chandrabala) for START_EVENTS. When no day passes every
    check, the nearest days that miss only one minor check are given as 'second' with that check named."""
    from datetime import datetime
    import muhurta as MU
    lat, lon, tz = lat if lat is not None else b.lat, lon if lon is not None else b.lon, tz if tz is not None else b.tz_hours
    start = datetime.fromisoformat(on).replace(hour=12)
    out = {}
    for e in START_EVENTS:
        r = MU.find_muhurta(e, [b], start, days, lat, lon, tz, limit=limit)
        out[e] = {"en": START_EN[e], "hi": MU.EVENT_HI.get(e, ""), "days": days,
                  "dates": [{"date": x["date"], "vara": x["vara"], "nakshatra": x["nakshatra"], "window": (x.get("windows") or [None])[0]}
                            for x in r["dates"]],
                  "second": [] if r["dates"] else [{"date": x["date"], "vara": x["vara"], "nakshatra": x["nakshatra"], "only_issue": x["only_issue"]}
                                                   for x in (r.get("second_best_dates") or [])[:2]],
                  "source": r.get("source")}
    return out


# owner, 22 Dec 2026 ("I told to add all"): the remedy rulebook parts the Python reports did not read, and life story.
def slow_transits(b: BirthData, on: str) -> list:
    """Saturn, Jupiter, Rahu, Ketu now, by house from the birth Moon (gochara, Phaladeepika 26, with vedha), with the
    rulebook's use / care / leave words (rules/transit_advice.py), as the kundli prints them."""
    from datetime import datetime
    import daily as D, transit_advice as TA
    from life_story import HOUSE_AREA
    g = D.personal_day(b, datetime.fromisoformat(on).replace(hour=12), b.lat, b.lon, b.tz_hours)["gochara"]
    out = []
    for x in g:
        p = x["planet"]
        if p not in TA.CARE:
            continue
        h = x["house_from_moon"]; area = HOUSE_AREA.get(h, f"house {h}")
        out.append({"planet": p, "sign": x["sign"], "house_from_moon": h, "area": area, "good": x["good"], "bindus": x.get("bindus"),
                    "use": f"{TA.USE[p]} {area}." if x["good"] else None,
                    "care": None if x["good"] else f"{TA.CARE[p]} {area}.", "leave": f"{TA.LEAVE[p]} {area}.",
                    "source": "Gochara from the birth Moon (Phaladeepika 26, vedha); words from rules/transit_advice.py"})
    return out


def rulebook_extras(areas=None) -> dict:
    """Area practice + practical step (rules/ontology_domains.py via the rulebook), the remedy scout's accepted
    remedies, and its never-advise list (a step matching it must not be printed)."""
    import json as _j
    rb = _j.load(open(os.path.join(HERE, "..", "rules", "remedy_rulebook.json")))
    A = rb.get("areas") or {}
    keep = {k: {"title": v.get("title"), "practice": [x for x in v.get("practice") or [] if x.get("tier") in ("A", "B", "C", "D")],
                "practical": v.get("practical")} for k, v in A.items() if not areas or k in areas}
    sc = [{"planet": x.get("planet"), "problem": x.get("problem"), "remedy": x.get("remedy"),
           "why": (x.get("review") or {}).get("why"), "tradition": (x.get("review") or {}).get("tradition")} for x in rb.get("scouted") or []]
    nv = [{"remedy": x.get("remedy"), "why": x.get("why_negative")} for x in rb.get("never_advise") or []]
    return {"areas": keep, "scouted": sc, "never_advise": nv}


def life_story_parts(b: BirthData, on: str, debt: bool = False) -> dict:
    """life_story.py without a private story: who helps and through whom, the coming sub-period dates, work list."""
    import life_story as LS
    out = {}
    for k, f in (("who_helps", lambda: LS.who_helps(b, on)), ("dates", lambda: LS.dates(b, on, 3)), ("jobs", lambda: LS.jobs(b, on, debt))):
        try:
            out[k] = f()
        except Exception as e:  # noqa: BLE001
            out[k + "_error"] = f"{type(e).__name__}: {e}"
    return out


def extras(b: BirthData, on: str, deep: bool = True, debt: bool = False) -> dict:
    """lore + remedy paths (+ the v5 deep layer when deep: book remedies, birth shanti, numerology, Tajika year...)."""
    from datetime import datetime
    v = vedic_chart(b)
    out = {"version": VERSION, "lore": lore(b, on, v), "remedy_paths": remedy_paths(b, on),
           "transits": slow_transits(b, on), "rulebook": rulebook_extras(), "life_story": life_story_parts(b, on, debt)}
    if deep:
        import report_pack as RP
        out["deep"] = RP.v5_deep(b, datetime.fromisoformat(on).replace(hour=12), debt=debt, parallel=False)
    return out


if __name__ == "__main__":
    import argparse, json
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", required=True); ap.add_argument("--time", required=True)
    ap.add_argument("--lat", type=float, required=True); ap.add_argument("--lon", type=float, required=True)
    ap.add_argument("--tz", type=float, default=5.5); ap.add_argument("--today", required=True)
    ap.add_argument("--no-deep", action="store_true")
    a = ap.parse_args()
    y, mo, d = map(int, a.date.split("-")); hh, mm = map(int, a.time.split(":"))
    print(json.dumps(extras(BirthData(y, mo, d, hh, mm, a.tz, a.lat, a.lon), a.today, deep=not a.no_deep),
                     ensure_ascii=False, indent=1, default=str, sort_keys=True))
