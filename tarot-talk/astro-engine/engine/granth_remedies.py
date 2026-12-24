"""Granth remedies per planet, weighed (owner, 23 Dec 2026: a report's solutions must come from the granths, "with proper
weights", not from money advice or good habits).

    weigh(house_of, balance, faults, period, owns, today=None, place=None) -> {planet: [row, ...]}   best weight first

A row is one remedy that a text itself gives: corpus id, book + verse, the step, the kind of practice, its weight with the
four parts of that weight, and whether the balance layer allows it for this chart now (`allowed`) or holds it back (`held`).

weight (0-100) = 100 x call x source x fit x agree / 1.2   (1.2 is the highest possible `agree`)
  call    how strongly THIS chart asks for the planet: 0.30 + 0.40 x min(1, balance need / 2) + 0.15 if the planet has a
          chart fault + 0.10 if it rules the running major or sub period
  source  the book: weights.TIER (A 1.0, B 0.7, C 0.4, D 0.3) x the school weight of engine/paths.py (Lal Kitab 0.7)
  fit     how exactly the text's own condition matches: 1.0 names this very placement or running period, or trouble from
          this planet; 0.8 a vow or worship of the planet for general good; 0.5 the text's condition is only partly met
  agree   1 + 0.1 for each further book that gives the same kind of practice for the planet, at most 1.2
These are expert priors, like every number in rules/weights.py: they rank remedies against each other for one chart. They
are not a chance of success. The order itself follows the texts: Yajnavalkya Smriti 1.307 (the planet that is adverse to a
person gets the special worship) and Matsya Purana 93.79 (with limited means, worship the one planet that keeps troubling
you first). `allowed` is the balance layer's decision, never the weight's. rules/lal_kitab.py (a website's retelling, everyday habits, no page of the book) is left out on purpose. Never pads: a planet with nothing usable gets an empty list.
"""
from __future__ import annotations

import functools
import os
import re
import sys
from datetime import date, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (HERE, os.path.join(HERE, "..", "rules")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import corpus_loader as CL  # noqa: E402
import graha_shanti_texts as GS  # noqa: E402
import remedies as RM  # noqa: E402
import weights as W  # noqa: E402
from paths import SCHOOL_W  # noqa: E402
from remedy_texts import _advisable_remedies, _house_ok  # noqa: E402

I = re.I
NINE = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
# only books whose planet remedies apply to any birth chart: a Nadi verse belongs to one amsha, a dosha book to its dosha,
# and a building or question-chart text is about another matter
BOOKS = ("agni_purana_graha", "navagraha_stotras", "vrata_texts_graha", "remedy_leftovers", "mantra_mahodadhi_b", "mantra_texts_graha",
         "lal_kitab_19", "bphs_w5b")
# conditions in `for` that a general birth chart does not meet by itself
OFF_SCOPE = re.compile(r"eclipse|expiation|education|solar month|manglik|kaal|enem|contest|struggle|danger|bad dream|being lost|merit\b|"
                       r"start of|amulet|\bkids?\b|child\b|chart \d|food$|food rule|2nd monday|\d(st|nd|rd|th) monday|two malefics|with bad", I)
DETAIL = re.compile(r"^(after siddhi|purashcharana|on a sunday with|offer damana|offer lamp|circumambulate|with |after the 21 names|close with|place four|sixth monday|if |the hymn's close|regular reciters|shani promises|"
                    r"reciting or devoutly|praise the lord|use 'bhur|prayer: |seeing \(darshan|in silence draw|worship that linga|on a bright-half monday)|\d,\d{3}|\bnyasa\b|dikpala|\bhoma\b", I)
DAAN = re.compile(r"\b(give|giving|donate|daan|charity|gift|feed)\b", I)
VOW = re.compile(r"\b(vow|vrata|chaturthi falls|eat only at night|nakta|one meal|one-meal|observe monday)\b", I)
PRAYER = re.compile(r"\b(recite|worship\w*|prayer|prostrat\w*|offer|bathe|japa|mantra|hymn|stotra|names|repeat|meditate|pray|remember|arghya)\b", I)
GOLD = re.compile(r"\bgold\b|\bbangle\b|\bivory\b", I)
ALT = {"Swati": "Svati"}                                    # corpus spelling of a star name
WD = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
# the books that name each planet's Vedic mantra. Matsya 93.33-37 has other mantras for the rest; for Rahu it is the source of
# 'Kaya nash chitra' (Yajnavalkya and Agni give 'Kandat kandat' for Rahu), so those two are not cited there
VEDIC = {p: [("Yajnavalkya Smriti", "1.300-301"), ("Agni Purana", "164.6-7")] + ([("Matsya Purana", "93.33-37")] if p in ("Sun", "Mars", "Saturn") else [])
         for p in NINE if p != "Rahu"}
VEDIC["Rahu"] = [("Matsya Purana", "93.33-37"), ("Garuda Purana", "101")]
# rows whose chapter is about something wider than a birth chart's planet: the fit is a general one, and says why
WIDER = {"agni_purana_graha_300_5": "a chapter on troubles from grahas in the older sense of seizing powers; it turns to the planets from 300.14"}


@functools.lru_cache(maxsize=1)
def _lk_conduct() -> tuple:
    """Lal Kitab's own conduct lines (kind 'conduct'); the house filter in _rows keeps only the person's placements"""
    return tuple(r for r in CL.advisable(kind="conduct") if r["_file"].startswith("lal_kitab_19"))


def _ref(r) -> str:
    """the verse without the scan's line numbers and edition notes"""
    s = re.sub(r"\s*\((Gita Press[^)]*|third part, gutka)\)|, approx\. line \d+.*$", "", r["ref"])
    return s + (f", {r['planet']} in house" + str(r["for"]).split("house")[-1][:3].rstrip(" ,(") if "approx. line" in r["ref"] and "house" in str(r["for"]) else "")


def _book(ref: str) -> str:
    return re.split(r"\s+\(|,|\s+\d|\s+Uttara|\s+Prabhasa|\s+Brahma Parva|\s+Srishti|\s+Yuddha", ref)[0].strip()


def _kind(text: str) -> str:
    if re.match(r"(avoid|never|do not|visit)\b", text, I):
        return "conduct"
    if VOW.search(text):
        return "vow"
    if PRAYER.search(text):
        return "prayer"
    return "daan" if DAAN.search(text) else "conduct"


def _rows(house_of, period, owns):
    md, ad = (list(period or []) + [None, None])[:2]
    out = []
    for r in _advisable_remedies() + _lk_conduct():
        f = r["_file"]
        p, cond, step = r.get("planet"), str(r.get("for") or ""), re.sub(r"^remedy:\s*", "", r["content"].strip(), flags=I)
        step = re.sub(r"helps stop harm to children", "helps", step.replace(", as above)", ")"))      # a pointer inside the book, and a worry no client list should print
        if not f.startswith(BOOKS) or p not in NINE or DETAIL.search(step):
            continue
        if f.startswith("bphs_w5b"):                       # BPHS dasha chapters: only the sub-period running now
            if not md or r.get("when") != f"{md}/{ad or md}":
                continue
            # the verses give the remedy for a sub-period lord that rules the 2nd or 7th (or is badly placed)
            met = bool({2, 7} & set(owns.get(ad or md) or []))
            out.append(dict(id=r["id"], planet=p, ref=r["ref"], tier=r["tier"], step=step, when=f"{md}-{ad} period", fit=1.0 if met else 0.5,
                            fit_why="your running period; " + (f"{ad} rules the 2nd or 7th house, as the verse asks" if met else
                                                               f"but the verse asks for a sub-period lord that rules the 2nd or 7th, and {ad} does not"),
                            src="corpus"))
            continue
        lal = f.startswith("lal_kitab")
        if lal:                                            # Lal Kitab: only a rule that names the house the planet really sits in
            m = re.search(rf"\b{p}\b in (house )?{house_of[p]}\b", cond, I)
            if not m or re.search(r"\bwith\b", cond, I) or not _house_ok(r, house_of) or GOLD.search(step):
                continue
        elif OFF_SCOPE.search(cond):
            continue
        if lal and r.get("kind") == "conduct":                # a way of living the book names for that house, not a gift or a prayer
            kind = "conduct"
        else:
            kind = None
        out.append(dict(id=r["id"], planet=p, kind=kind, ref=_ref(r), tier="A", lal=lal, step=step, when=r.get("when"), cond=cond, src="corpus",
                        fit=1.0 if lal or re.search(r"afflict|trouble|pida|distress|adverse|propitiat|dasha|debt|sorrow|obstacle|graha", cond, I) else 0.8,
                        fit_why=(f"written for {p} in house {house_of[p]}, your placement" if lal else f"given for: {cond}")))
        if not lal:
            out[-1]["tier"] = r["tier"]
        if r["id"] in WIDER:
            out[-1].update(fit=0.8, fit_why=WIDER[r["id"]])
    for p in NINE:                                          # the graha-shanti chapters themselves
        out.append(dict(id=f"graha_shanti:{p}:mantra", planet=p, ref="; ".join(f"{b} {v}" for b, v in VEDIC[p]), tier="A", src="graha_shanti_texts", when=None,
                        step=f"Worship {p} with its own Vedic mantra, which opens '{GS.VEDIC_MANTRA_OPENING[p]}'.", fit=1.0, kind="prayer",
                        books=[b for b, _ in VEDIC[p]],
                        fit_why="the graha-shanti chapters: the planet that is adverse to a person should be worshipped with special care (Yajnavalkya Smriti 1.307, Agni Purana 164.13)"))
        out.append(dict(id=f"graha_shanti:{p}:dakshina", planet=p, ref="BPHS 84", tier="A", src="remedies.BPHS84", when=None, kind="daan",
                        step=f"Gift named for {p}: {RM.BPHS84[p]['dakshina']}.", fit=1.0, fit_why="the graha-shanti chapter's gift for this planet"))
    return out


def _dates(when, step, today, place, n=4, days=900):
    """next days on which a weekday + tithi / nakshatra vow falls (checked at local sunrise); [] when the text sets none"""
    t = f"{when or ''} {step}"
    wd = next((i for i, d in enumerate(WD) if re.search(d[:-3] + r"\w*day\b" if d != "Tuesday" else "Tuesday", t, I)), None)
    if not (today and place) or wd is None:
        return []
    import swisseph as swe
    from chart import NAKSHATRAS
    naks = [i for i, x in enumerate(NAKSHATRAS) if re.search(r"\b" + re.sub("[aeiou]+$", "", ALT.get(x, x))[:6], t, I)]
    tithi = {"chaturthi": (4,), "ashtami": (8,)}
    want = next((v for k, v in tithi.items() if re.search(k, t, I)), None)
    if not naks and not want:
        return []
    lat, lon, tz = place
    d, out = date.fromisoformat(str(today)[:10]) + timedelta(days=1), []
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    for _ in range(days):
        if d.weekday() == wd:
            jd0 = swe.julday(d.year, d.month, d.day, -tz)
            sr = swe.rise_trans(jd0, swe.SUN, swe.CALC_RISE, (lon, lat, 0))[1][0]
            moon = swe.calc_ut(sr, swe.MOON, swe.FLG_SIDEREAL | swe.FLG_MOSEPH)[0][0]
            sun = swe.calc_ut(sr, swe.SUN, swe.FLG_SIDEREAL | swe.FLG_MOSEPH)[0][0]
            ti = int(((moon - sun) % 360) / 12) + 1
            shukla_only = re.search(r"shukla|bright", t, I)
            if (not want or (ti if ti <= 15 else ti - 15) in want and not (shukla_only and ti > 15)) and (not naks or int(moon / (360 / 27)) in naks):
                out.append(d.isoformat())
                if len(out) >= n:
                    break
        d += timedelta(days=1)
    return out


def _held(b) -> str:
    """why the balance check holds a planet's prayer, in its own terms (a planet that presses must never read as one that helps)"""
    flags, act = b.get("flags") or [], b.get("action")
    if b.get("borderline"):
        return "its strength is at the enough line, so prayer waits for a birth-time check"
    if "friend_enemy" in flags:
        return next((w for w in b.get("why") or [] if "larger need keeps the prayer" in w), "another planet's larger need keeps the prayer")
    if "cross_area_block" in flags:
        return "building it would pull more life areas down than up"
    if "dusthana_block" in flags:
        return "it rules a 6th, 8th or 12th house, so building it builds those too"
    if act == "calm":
        return "its pressure on this chart is too light to call for prayer"
    if act == "strengthen":
        return "it is short of strength by too little to call for prayer"
    if act == "channel":
        return "it is neutral for this chart, so it is used well and not pushed"
    return "it already helps this chart, so it is not pushed further"


def weigh(house_of, balance, faults, period, owns, today=None, place=None) -> dict:
    md_ad = [x for x in (period or []) if x]
    rows = _rows(house_of, period, owns)
    for x in rows:
        x["kind"] = x.get("kind") or _kind(x["step"] + (" vrata" if "vrata" in str(x.get("cond")) else ""))
        x["books"] = x.get("books") or [_book(x["ref"])]
    by = {p: [] for p in NINE}
    for x in rows:
        p, b = x["planet"], balance.get(x["planet"]) or {}
        call = round(0.30 + 0.40 * min(1.0, (b.get("need") or 0) / 2) + (0.15 if faults.get(p) else 0) + (0.10 if p in md_ad else 0), 3)
        src = round(W.TIER[x["tier"][0]] * (SCHOOL_W["lal_kitab"] if x.get("lal") else 1.0), 2)
        books = {bk for y in rows if y["planet"] == p and y["kind"] == x["kind"] for bk in y["books"]}
        agree = 1 + 0.1 * min(2, len(books) - 1)
        held = None
        if x["kind"] == "daan" and not b.get("daan_ok"):
            held = "giving a planet's things away reduces it, and " + ("this one is left as it is" if b.get("action") in ("protect", "channel") or b.get("action") == "calm" and not b.get("prayer_ok") and not b.get("own_lord")
                                                                      else "this chart cannot spare it") + " "
        elif x["kind"] in ("prayer", "vow") and not b.get("prayer_ok"):
            held = _held(b)
        by[p].append({"id": x["id"], "ref": x["ref"], "books": x["books"], "tier": x["tier"], "kind": x["kind"], "step": x["step"], "when": x.get("when"),
                      "weight": round(100 * call * src * x["fit"] * agree / 1.2), "parts": {"call": call, "source": src, "fit": x["fit"], "agree": round(agree, 1)},
                      "fit_why": x["fit_why"], "status": "held" if held else "allowed", "held_why": held,
                      "next_dates": _dates(x.get("when"), x["step"], today, place) if x["kind"] == "vow" else [], "src": x["src"]})
    for p in NINE:
        by[p].sort(key=lambda x: (-x["weight"], x["status"], x["id"]))
    return by


# ---- remedies that belong to a view of the whole chart, not to one planet (owner, 23 Dec 2026: "Add all") ----------------
SAV_MONTH = {19: ("worship the family deity in the solar month of that sign", None), 20: ("worship Goddess Saraswati in the solar month of that sign", None),
             25: ("worship Goddess Saraswati in the solar month of that sign", None), 27: ("recite the Sri Sukta in the solar month of that sign", "Venus")}   # the verse's other points name death, illness or gold gifts: private report only
NO_REMEDY = {
    "lagna": "The house verses give no remedy of their own. Yajnavalkya Smriti 1.307 sends it to the planet: worship the one that is adverse.",
    "houses": "The house-lord verses (BPHS 24) give readings only, no remedy. The remedy goes to the lord or to the planet hurting it (Yajnavalkya Smriti 1.307).",
    "combinations": "The verses for these combinations state results and give no remedy. The remedy goes to the planets that form the hard ones.",
    "divisional": "No verse the engine holds gives a remedy for a divisional chart. It only confirms or weakens a planet; the remedy stays with the planet.",
    "jaimini": "The karakamsha verses give no remedy for the planets you have there. Where they name a deity (BPHS 33.63-74) the 12th from it must hold planets.",
    "birth_day": "No birth-star or birth-day shanti applies: the texts ask for one only for certain births (for example Amavasya, Krishna Chaturdashi, a sankranti, an eclipse or a gandanta star).",
}


def views(by, balance, sav=None, adverse=(), shanti=(), tara=None, rins=()) -> dict:
    """{view: {"rows": [...], "none": sentence or None}}; `by` = weigh(...). Weights use the same formula as weigh; `call` is that
    of the heaviest planet the row is for, 0.3 when it is for none."""
    def row(view, i, ref, step, kind, fit, why, planets=(), when=None, held=None, src=1.0):
        call = max([by[p][0]["parts"]["call"] for p in planets if by.get(p)] or [0.3])
        return {"id": f"view:{view}:{i}", "view": view, "ref": ref, "kind": kind, "step": step, "when": when, "planets": list(planets), "tier": "A", "books": [_book(ref)],
                "weight": round(100 * call * src * fit / 1.2), "parts": {"call": call, "source": src, "fit": fit, "agree": 1.0}, "fit_why": why,
                "status": "held" if held else "allowed", "held_why": held}
    out = {k: {"rows": [], "none": v} for k, v in NO_REMEDY.items()}
    if shanti:
        out["birth_day"]["none"] = "The books name a small step for your birth star: " + " ".join(shanti)
    if tara:
        # the same verse: in the first nine stars these are wholly bad, in the second nine only for a third of the star, in the third nine good
        nk = {r["tara_no"]: r["nakshatras"] for r in tara}
        part = {3: "first third", 5: "middle third"}
        bad = lambda t: f"{nk[t][0]}, and the {part[t]} of {nk[t][1]}"
        out["birth_day"]["rows"].append(row("birth_day", "tara", "Muhurta Chintamani 4.13",
            f"Before starting something on a bad star day, give the thing the verse names: jaggery on Vipat days ({bad(3)}), vegetables on Janma days ({', '.join(nk[1])}), salt on Pratyari days ({bad(5)})",
            "day gift", 1.0, "the verse is for these very star days, counted from the birth star"))
    g = {"rows": [], "none": None}
    ok = [p for p in adverse if (balance.get(p) or {}).get("prayer_ok")]; no = [p for p in adverse if p not in ok]
    COL = {"Sun": "red", "Mars": "red", "Moon": "white", "Venus": "white", "Saturn": "dark", "Jupiter": "yellow", "Mercury": "green"}
    for ps, st in ((ok, None), (no, "the balance check does not allow a prayer for this planet now")):
        for p in ps:
            if p in COL:
                g["rows"].append(row("gochar", f"worship:{p}", "Prasna Marga 22.27", f"Worship {p} with {COL[p]} flowers, wear {COL[p]}, and recite its mantra while its passage is adverse",
                                     "prayer", 1.0, "the verse is for a planet in adverse transit", [p], held=st))
    if adverse:
        g["rows"].append(row("gochar", "hear", "Prasna Marga 22.31", "Obey elders, listen to the Vedas, Puranas and Vedic chants, and keep the mind pure: then even afflicted planets do good",
                             "conduct", 0.8, "a general line for all adverse passages", adverse))
        g["rows"].append(row("gochar", "bath", "Prasna Marga 22.32", "Bathe daily: it protects from harm by planets in bad transit", "conduct", 0.8, "a general line for all adverse passages", adverse))
    else:
        g["none"] = "No slow planet is in an adverse place from the birth Moon now, so no transit remedy is called for."
    out["gochar"] = g
    a = {"rows": [], "none": "The points themselves have no remedy except the solar-month ones of BPHS 72.11-28. For your point counts those verses either ask for gold, cows or other costly gifts, which are not advised here, or name no remedy."}
    for s, n in enumerate(sav or []):
        if n in SAV_MONTH:
            step, p = SAV_MONTH[n]
            held = None if not p or (balance.get(p) or {}).get("prayer_ok") else f"it is a prayer for {p}'s side of the chart, and the balance check holds those for now"
            a["rows"].append(row("ashtakavarga", f"{SIGNS_EN[s]}", "BPHS 72.11-28", f"{SIGNS_EN[s]} has {n} points: {step}", "prayer", 1.0,
                                 "the verse names this very number of points", [p] if p else [], held=held))
    if a["rows"]:
        a["none"] = "For your other point counts these verses either ask for gold, cows or other costly gifts, which are not advised here, or name no remedy."
    out["ashtakavarga"] = a
    lk = []
    if any("Pitri" in x for x in rins):
        ok = (balance.get("Jupiter") or {}).get("daan_ok")
        lk.append(row("lal_kitab", "pitri_rin", "Lal Kitab 1952 p.135", "For pitri rin: collect one coin from every blood relative and give it at a place of worship on one day; also care for the peepal tree near the family home",
                      "daan", 0.8, "the book's own step for this debt; the sign alone makes it possible, not certain (p.125)", ["Jupiter"], src=0.7,
                      held=None if ok else "it is a gift on Jupiter's side, and the balance check does not allow gifts for Jupiter now"))
    out["lal_kitab"] = {"rows": lk, "none": None}
    for v in out.values():
        v["rows"].sort(key=lambda x: (-x["weight"], x["id"]))
    return out


SIGNS_EN = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]
