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


def _dates(when, step, today, place, n=4):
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
    for _ in range(900):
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
            held = "giving a planet's things away reduces it, and this chart cannot spare it "
        elif x["kind"] in ("prayer", "vow") and not b.get("prayer_ok"):
            held = ("its strength is at the enough line, so prayer waits for a birth-time check" if b.get("borderline") else
                    "it already helps this chart, so it is not pushed further")
        by[p].append({"id": x["id"], "ref": x["ref"], "books": x["books"], "tier": x["tier"], "kind": x["kind"], "step": x["step"], "when": x.get("when"),
                      "weight": round(100 * call * src * x["fit"] * agree / 1.2), "parts": {"call": call, "source": src, "fit": x["fit"], "agree": round(agree, 1)},
                      "fit_why": x["fit_why"], "status": "held" if held else "allowed", "held_why": held,
                      "next_dates": _dates(x.get("when"), x["step"], today, place) if x["kind"] == "vow" else [], "src": x["src"]})
    for p in NINE:
        by[p].sort(key=lambda x: (-x["weight"], x["status"], x["id"]))
    return by
