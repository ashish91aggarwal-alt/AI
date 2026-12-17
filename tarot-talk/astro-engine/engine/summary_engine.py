"""
SUMMARY ENGINE (owner request, 15 Dec 2026): one exhaustive reading of a chart that puts every rule layer
the engine has together, life area by life area, with the weight of each layer, the priority of each area,
the final effect, and tentative timing windows. Astrologer view: it keeps everything (sensitive areas too)
and marks what a client copy may never show. Method and weights: tools/summary_engine.md.

Order of judgement (fixed, so a weaker layer can never overturn a stronger one):
  0. gates        birth-time stability (lagna / D9 rules skipped when they shift), safety-only areas unread
  1. promise      domain_model.domain_reading: planets (lordship, occupation, aspect, karaka, Jaimini chara,
                  varga, arudha, nodes' dispositor), houses (SAV, chains), classical_links patterns (dhana,
                  raja, parivartana, badhaka ...), capacity (baladi). This is the base score B in -1..+1.
                  "A period gives only what the birth chart promises" (BPHS 46-47 dasha principle).
  2. books        classical_match.read: placement rules from the corpus that hold for the chart, weighed by
                  dignity, agreed by 2+ books, above the 400-chart base rate. Signed signal -> adjustment
                  of at most +-W_BOOKS.
  3. yogas        yoga_registry rule-yogas (good / hard, not cancelled, not in conflict), weighted by rarity
                  (1 - base rate). Engine yogas and lord-link patterns are already inside layer 1, so they are
                  listed, not scored again. Adjustment at most +-W_YOGAS.
  4. votes        KP cusp sub-lord promise and the sign of each layer vote on direction. Votes change the
                  agreement label, never the score.
  5. notes        Jaimini rules, argala, double transit now: shown, not scored.
  final F = clip(B + books + yogas, -1, 1); care-only areas get no verdict.
  priority P = 0.6 x |F| + 0.4 x |running-period pull on the area|; tiers high >= 0.40, medium >= 0.22.

Timing (tentative; the engine's blind tests on ~10,000 public life events found no timing method that beat
chance, see data/public/README.md): for every antardasha, the area's pull = 0.6 x c(MD lord) + 0.4 x c(AD lord)
over the largest |c| in the area (c = the planet's contribution in layer 1). A period is "switched on" when
its pull is in the top quarter of the person's life; its sign gives good / hard. Saturn and Jupiter are then
checked month by month: both touching a main house of the area (double transit) narrows the window. Each transit
span is rated by the planets' own ashtakavarga bindus in the transit sign (and the sign's SAV) and by gochara vedha
from the Moon (a good transit obstructed by vedha is weakened). Inside the window the pratyantar whose lord most
supports (good) or presses (hard) the area is marked as the strongest stretch. Yogini dasha, Chara and Narayana
(Jaimini sign votes, jaimini_score.py) and every BPHS conditional dasha whose condition holds give each window an
agreement count; they never create windows. Book
period rules (classical_match.read_period) for that main and sub-period are attached as tradition's reading.
Sade Sati and dhaiya spans run on Saturn positions from 10 years before today to 10 years past the horizon, with
retrograde gaps of up to 12 months merged, so no span is cut; each phase shows Saturn's bindus and a load label.

All weights are engineering priors written down here, not fitted to outcomes.
"""
from __future__ import annotations

import json
import math
import os
import re
import sys
from datetime import datetime, timedelta

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "rules"))

from chart import BirthData, SIGNS                                   # noqa: E402
from analysis import analyse, aspects_of                             # noqa: E402
import domain_model as DM                                            # noqa: E402
import classical_match as CM                                         # noqa: E402
import classical_links as CLK                                        # noqa: E402

W_BOOKS, W_YOGAS = 0.15, 0.10           # largest move each confirming layer may make on the base score
PRIORITY = (0.6, 0.4)                   # |final effect|, |running-period pull|
TIER = (0.40, 0.22)
LEVELS = (0.6, 0.4)                     # main period, sub-period share of a period's pull
HORIZON_YEARS = 30

# book trait themes -> life areas (classical_placements.json vocab / period_vocab themes)
THEME_DOM = {"nature": ["self_personality"], "looks": ["self_personality"], "mind": ["mental_health"],
             "speech": ["speech_communication"], "money": ["money_income", "savings_retention"],
             "work": ["career_job", "business"], "status": ["status_reputation"],
             "learning": ["education_school", "higher_education"], "home": ["property_home", "vehicles_comforts"],
             "travel": ["travel_foreign"], "spirit": ["spirituality"], "friends": ["friends_networks"],
             "health": ["health_physical"], "marriage": ["marital_harmony", "marriage_timing"],
             "children": ["children_wellbeing"], "family": ["family_harmony"]}
# yoga groups (yoga_rules_more) -> life areas; name keywords win over the group
GROUP_DOM = {"raja": ["status_reputation", "career_job"], "wealth": ["money_income", "savings_retention"],
             "property": ["property_home", "vehicles_comforts"], "marriage": ["marriage_timing", "marital_harmony"],
             "children": ["children_wellbeing", "children_conception"], "family": ["family_harmony"],
             "mind": ["mental_health"], "body": ["health_physical"], "longevity": ["healthy_ageing"],
             "chandra": ["mental_health", "general"], "surya": ["status_reputation"], "jaimini": ["status_reputation"],
             "curse": ["spirituality"], "bhava": ["general"], "info": [], "popular": []}
NAME_DOM = [(r"Dhana|Daridra|Lakshmi|wealth", ["money_income", "savings_retention"]), (r"Rina|debt", ["debt_loans"]),
            (r"Vivaha|kalatra|Upapada|marriage|spouse", ["marriage_timing", "marital_harmony"]),
            (r"Putra|child", ["children_wellbeing"]), (r"Bhoomi|Saudha|Vahana|house|land", ["property_home", "vehicles_comforts"]),
            (r"Pravrajya|Moksha|Sanyasa|ascetic", ["spirituality"]), (r"Matru|mother", ["mother"]),
            (r"Pitri|father", ["father"]), (r"Bhratri|sibling", ["siblings"]), (r"Vidya|Saraswati|learn", ["education_school"]),
            (r"Yuddha|fighter", ["enemies_competition"]), (r"Sanchara|travel", ["travel_foreign"])]
KP_DOM = {"marriage": ["marriage_timing"], "job_career": ["career_job"], "children": ["children_conception"],
          "property_home": ["property_home"], "foreign_travel_settle": ["travel_foreign", "immigration_settlement"],
          "education": ["education_school"], "recovery_from_illness": ["health_physical"],
          "win_dispute": ["legal_disputes", "enemies_competition"], "business_gain": ["business"],
          "loan_get": ["debt_loans"], "loan_repay": ["debt_loans"]}
# owner rules: health and mind are never read to a client; marriage, children and family get no timing and no
# book lines; care-only areas get care steps only. Derived from each area's parent, so sub-areas follow.
NEVER_ROOTS = {"health_physical", "mental_health"}
NEVER_EXTRA = {"children_conception", "separation_divorce", "intimacy_wellbeing", "accidents_safety", "domestic_safety"}
NO_TIMING_ROOTS = {"marriage_timing", "marital_harmony", "love_romance", "children_wellbeing", "children_conception",
                   "family_harmony", "mother", "father", "siblings"}


def client_rule(dmn):
    d = DM.DOMAINS[dmn]; root = d.get("parent") or dmn
    if dmn in NEVER_EXTRA or dmn in NEVER_ROOTS or root in NEVER_ROOTS:
        return "never"
    if dmn in NO_TIMING_ROOTS or root in NO_TIMING_ROOTS:
        return "no_timing"
    if d.get("score_mode", "scored") != "scored":
        return "care_only"
    return "gates"


CLIENT_TEXT = {"never": "astrologer only, never in a client copy",
               "no_timing": "client: general reading only, no timing and no book lines",
               "care_only": "client: care steps only, no reading or timing",
               "gates": "client copy allowed through the report gates"}
CLIENT_NEVER = {d for d in DM.DOMAINS if client_rule(d) == "never"}
NO_CLIENT_TIMING = {d for d in DM.DOMAINS if client_rule(d) != "gates"}


KEY_DOM = [(r"^mother_|_mother$|^matru", ["mother"]), (r"^father_|_father$|fortunate_father|prominent_father", ["father"]),
           (r"sibling", ["siblings"]), (r"parent", ["mother", "father"]),
           (r"intelligent|wise|inventive|strategic|perceptive|deep_thinker|limited_intellect", ["self_personality", "education_school"]),
           (r"good_food|loves_nature|stays_home", ["self_personality"])]


def _book_domains(key, theme):
    for pat, doms in KEY_DOM:
        if re.search(pat, key):
            return doms
    return THEME_DOM.get(theme, [])


def _sgn(x, eps=0.05):
    return 1 if x > eps else -1 if x < -eps else 0


def _yoga_domains(name, group):
    for pat, doms in NAME_DOM:
        if re.search(pat, name, re.I):
            return doms
    return GROUP_DOM.get(group, ["general"])


# ---------------------------------------------------------------- layers 2-4 (chart level, split by area)
def book_layer(r, lagna_ok, nav_ok):
    x = CM.read(CM.Chart.from_analysis(r), lagna_ok=lagna_ok, nav_ok=nav_ok)
    by = {}
    for e in x["all"]:
        if len(e["books"]) < CM.MIN_BOOKS or e.get("above_base", 0) <= 0 or e.get("held") == "books disagree":
            continue                                         # not agreed, common in most charts, or contradicted
        V = CM.data()["vocab"][e["key"]]
        sign = {"+": 1, "-": -1}.get(e["tone"], 0)
        for dmn in _book_domains(e["key"], e["theme"]):
            by.setdefault(dmn, []).append({"key": e["key"], "line": V["en"], "tone": e["tone"], "score": e["score"],
                                           "books": e["books"], "refs": [q["ref"] for q in e["rules"]],
                                           "signal": round(sign * min(e["score"], 2.0), 3),
                                           "client_ok": bool(V["client"]) and e.get("held") in (None, "past the cap")})
    return by, x


# yoga_registry tags every yoga_rules_more yoga "good"; the tone is read from the name (review, 15 Dec 2026)
HARD = re.compile(r"(Raja|Dhana) Yoga Bhanga|Vivaha Bhanga|Ashubha|Grihanasha|Nasha|Tyakta|Vilambita|Dvivivaha|Bahu Stree|Jara|"
                  r"Bhaga Chumbana|Vyabhichara|Kalatrashanda|Vikalangapatni|Putrakalatraheena|Anapatya|Vamsacheda|Putranasha|"
                  r"[Ss]hapa|Shatrutva|Sodaranasha|Buddhi Jada|Durmukha|Asatyavadi|Mooka|Vakchalana|Pashchad Druta|^Kapata|"
                  r"Parannabhojana|Shraddhannabhukta|Pamara|Apakeerti|Dushkriti|Kuhu|Bandhana|Matibhramana|Dehakashta|"
                  r"Rogagrastha|^Balarishta \(|Mriti|Daridra|Kemadruma|Nisswa|Nirbhagya|Duryoga|Avayoga|Vanchana|Adhama|Rina")
NEUTRAL = re.compile(r"^Sama |Varishtha|Ekaputra|Ekabhagini|Dattaputra|Dehasthaulya|Krishanga|Sada Sanchara|Kalanirdeshat Putra \(|"
                     r"^Vivaha \(|Sheeghra Vivaha|^Ayu |Activation|Lagna lord amsa|Vaiseshikamsa|Arudha-Darapada|popular|Dwadasha|Kaal Amrita")


def yoga_tone(name, kind, group):
    if kind == "hard" or HARD.search(name):
        return -1
    if NEUTRAL.search(name) or kind in ("pattern", "popular") or group in ("info", "popular", None):
        return 0
    return 1


def yoga_layer(b, on, ctx):
    import yoga_registry as YR
    import yoga_rules_more as YM
    group = {R["name"]: R["group"] for R in YM.RULES}
    reg = YR.register(b, on)
    pnames = [str(p.get("name", "")) for p in ctx.get("patterns", [])]
    by, inside = {}, []
    for y in reg["present"]:
        kind, lvl = y.get("kind"), y.get("level")
        if lvl in ("cancelled", "popular") or kind == "popular":
            continue
        base = y["name"].split(" (")[0]
        if any(base and base.lower() in n.lower() for n in pnames):
            inside.append(y["name"]); continue           # a classical_links pattern: already scored in layer 1
        tone = yoga_tone(y["name"], kind, group.get(y["name"]))
        br = y.get("base_rate")
        rarity = round(1 - br / 100, 3) if isinstance(br, (int, float)) else 0.5
        scored = kind in ("good", "hard") and tone != 0 and not y.get("conflict")
        w = (y.get("weight") or 0.1) * rarity * tone if scored else 0.0
        for dmn in _yoga_domains(y["name"], group.get(y["name"], "")):
            by.setdefault(dmn, []).append({"name": y["name"], "kind": {1: "good", -1: "hard", 0: "neutral"}[tone], "scored": scored, "why": y.get("why"), "source": y.get("source"),
                                           "base_rate": br, "rarity": rarity, "signal": round(w, 3),
                                           "conflict": y.get("conflict"), "sensitive": y.get("sensitive")})
    return by, inside, reg


def kp_layer(b, on):
    import kp as KP
    out = {}
    ev2d = {}
    for dmn, d in DM.DOMAINS.items():
        if d.get("kp"):
            ev2d.setdefault(d["kp"], []).append(dmn)
    for ev, j in KP.judge_all(b, on)["events"].items():
        for dmn in sorted(set(KP_DOM.get(ev, []) + ev2d.get(ev, []))):
            out.setdefault(dmn, []).append({"event": ev, "verdict": j.get("verdict"), "score": j.get("score"),
                                            "cusp_sub_lord": j.get("cusp_sub_lord"), "source": j.get("source")})
    return out


# ---------------------------------------------------------------- timing
def _transit_months(today, years, back_years=0):
    """Saturn and Jupiter signs month by month (sidereal, Lahiri as the rest of the engine), from back_years
    before today's month to `years` after it."""
    import transits as TR
    rows, d = [], datetime(today.year - back_years, today.month, 1)
    for _ in range((years + back_years) * 12):
        T = TR.L(TR._jd(d))
        rows.append((d, int(T["Saturn"][0] // 30), int(T["Jupiter"][0] // 30)))
        d = (d + timedelta(days=32)).replace(day=1)
    return rows


def _spans(months, pred):
    out, cur = [], None
    for d, s, j in months:
        if pred(s, j):
            cur = [d, d] if cur is None else [cur[0], d]
        elif cur:
            out.append(cur); cur = None
    if cur:
        out.append(cur)
    return [(a.strftime("%Y-%m"), b.strftime("%Y-%m")) for a, b in out]


def _mi(ym):
    return int(ym[:4]) * 12 + int(ym[5:7]) - 1


def _merge_spans(spans, gap=None):
    """join spans whose gap (months strictly between them) is at most `gap` months: a retrograde step back
    out of a sign belongs to the same Sade Sati or dhaiya."""
    gap = SPAN_GAP if gap is None else gap
    out = []
    for a, z in sorted(spans):
        if out and _mi(a) - _mi(out[-1][1]) - 1 <= gap:
            out[-1] = (out[-1][0], max(z, out[-1][1]))
        else:
            out.append((a, z))
    return out


# ---- ashtakavarga bindus (engine/strength.py ashtakavarga, BAV per planet and SAV per sign)
AV_BAV = (5, 4)          # a planet's own BAV bindus in the transit sign: 5+ eases (Saturn) / strengthens (Jupiter), 4 usual, 3- weighs
AV_SAV = (30, 24)        # the sign's SAV: 30+ one step better, 24 or less one step worse
SPAN_GAP = 12            # retrograde gaps of up to 12 months are merged into one Sade Sati / dhaiya span
SS_EXTRA_YEARS = 10      # Saturn positions are run this far before today and past the horizon, so no span is cut


def av_step(bav, sav):
    """-1 (worse), 0 (usual), +1 (better) for a transit through a sign with these bindus (engineering prior on
    the classical rule: more than 4 own bindus gives good results, fewer gives trouble; SAV 28 is the mean)."""
    k = (1 if bav >= AV_BAV[0] else 0 if bav >= AV_BAV[1] else -1) + (1 if sav >= AV_SAV[0] else -1 if sav <= AV_SAV[1] else 0)
    return max(-1, min(1, k))


SS_PHASE = {11: "phase 1 (12th from Moon)", 0: "phase 2 (over the Moon)", 1: "phase 3 (2nd from Moon)"}
DH_PHASE = {3: "kantaka (4th from Moon)", 7: "ashtama (8th from Moon)"}


def _ss_detail(spans, months, moon_sign, phases, av, today, reduced=None):
    """each merged span with its phases: sign, months spent, Saturn's own BAV bindus and the SAV there, and a
    load label (lighter / usual / heavier)."""
    out = []
    now = today.strftime("%Y-%m")
    for a, z in spans:
        ph = {}
        for d, s, _ in months:
            m = d.strftime("%Y-%m")
            k = (s - moon_sign) % 12
            if a <= m <= z and k in phases:
                e = ph.setdefault(k, {"phase": phases[k], "sign": SIGNS[s], "from": m, "to": m, "months": 0,
                                      "saturn_bindus": av["bav"]["Saturn"][s], "sav": av["sav"][s]})
                e["to"], e["months"] = m, e["months"] + 1
        rows = sorted(ph.values(), key=lambda e: e["from"])
        for e in rows:
            e["load"] = {1: "lighter", 0: "usual", -1: "heavier"}[av_step(e["saturn_bindus"], e["sav"])]
            if reduced:                                  # BPHS 67-69 reductions: data only, the load label is unchanged
                e["saturn_reduced_bindus"] = reduced["planets"]["Saturn"]["reduced"][SIGNS.index(e["sign"])]
        tot = sum(e["months"] for e in rows) or 1
        mean = sum(av_step(e["saturn_bindus"], e["sav"]) * e["months"] for e in rows) / tot
        out.append({"from": a, "to": z, "running_now": a <= now <= z, "phases": rows,
                    "load": "lighter" if mean >= 0.34 else "heavier" if mean <= -0.34 else "usual",
                    "note": "Saturn's own bindus 5+ (and SAV 30+) make the stretch lighter, 3 or fewer (SAV 24-) heavier; tentative"})
    return out


def sade_sati(moon_sign, months, av=None, today=None, horizon_end=None, reduced=None):
    """months should start SS_EXTRA_YEARS before today and run SS_EXTRA_YEARS past the horizon, so a span that
    starts inside the horizon is shown whole. Spans that end before today or start after the horizon are dropped."""
    today = today or months[0][0]
    now = today.strftime("%Y-%m")
    hz = horizon_end or months[-1][0].strftime("%Y-%m")
    keep = lambda sp: [x for x in _merge_spans(sp) if x[1] >= now and x[0] <= hz]
    spans = keep(_spans(months, lambda s, j: (s - moon_sign) % 12 in SS_PHASE))
    dhaiya = keep(_spans(months, lambda s, j: (s - moon_sign) % 12 in (3, 7)))
    out = {"sade_sati": spans, "dhaiya (4th / 8th from Moon)": dhaiya, "source": "tradition (gochara from the Moon)",
           "horizon": {"listed_from": now, "starting_up_to": hz, "retrograde_gap_merged_months": SPAN_GAP}}
    if av is not None:
        out["sade_sati_detail"] = _ss_detail(spans, months, moon_sign, SS_PHASE, av, today, reduced)
        out["dhaiya_detail"] = _ss_detail(dhaiya, months, moon_sign, DH_PHASE, av, today, reduced)
        if reduced:
            sp = reduced["planets"]["Saturn"]
            out["saturn_shodhya_pinda"] = {"rashi_pinda": sp["rashi_pinda"], "graha_pinda": sp["graha_pinda"],
                                           "shodhya_pinda": sp["shodhya_pinda"], "source": reduced["source"],
                                           "note": "BPHS 67-69 reductions (av_reduced); shown as data, the load label still uses plain bindus"}
        out["ashtakavarga_source"] = "BAV / SAV (engine/strength.py ashtakavarga); bindu rule: BPHS Ashtakavarga chapters"
    return out


# ---- gochara vedha (engine/daily.py tables, Phaladeepika 26) on Jupiter and Saturn, sampled weekly
_SKY = {}
VEDHA_SAMPLE_DAYS = (1, 8, 15, 22)


def _sky_month(ym):
    """signs of every planet on the sample days of a month (no chart in it, so cached across charts)."""
    if ym not in _SKY:
        import transits as TR
        rows = []
        for dd in VEDHA_SAMPLE_DAYS:
            T = TR.L(TR._jd(datetime(int(ym[:4]), int(ym[5:7]), dd, 12)))
            rows.append({p: int(v[0] // 30) for p, v in T.items()})
        _SKY[ym] = rows
    return _SKY[ym]


def _gochara(planet, ym_from, ym_to, moon_sign):
    """Jupiter or Saturn counted from the natal Moon over a span: share of samples in a good house, and share of
    those good samples obstructed by vedha (the Moon is left out: it crosses a sign in 2.5 days)."""
    import daily as DY
    good = blocked = n = 0
    by, houses = {}, set()
    for k in range(_mi(ym_from), _mi(ym_to) + 1):
        for sky in _sky_month(f"{k // 12:04d}-{k % 12 + 1:02d}"):
            n += 1
            h = (sky[planet] - moon_sign) % 12 + 1
            houses.add(h)
            if h not in DY.GOCHARA_GOOD[planet]:
                continue
            good += 1
            vh = DY.VEDHA[planet].get(h)
            if vh is None:
                continue
            obs = [o for o, s in sky.items() if o not in (planet, "Moon") and {o, planet} not in DY.NO_VEDHA_PAIRS
                   and (s - moon_sign) % 12 + 1 == vh]
            if obs:
                blocked += 1
                for o in obs:
                    by[o] = by.get(o, 0) + 1
    n = n or 1
    return {"houses_from_moon": sorted(houses), "good_share": round(good / n, 2),
            "obstructed_share": round(blocked / good, 2) if good else 0.0, "vedha_by": sorted(by, key=lambda o: -by[o]),
            "state": "good" if good / n >= 0.5 and (not good or blocked / good < 0.5) else
                     "good, obstructed by vedha" if good / n >= 0.5 else "not a good house from the Moon"}


def _rate_span(a, z, months, av, moon_sign, planets=("Saturn", "Jupiter")):
    """ashtakavarga bindus and gochara vedha for one transit span. Score: each planet's av_step (-1..+1) plus,
    from the Moon, +1 for a good unobstructed transit and -1 for a good one obstructed by vedha.
    strong >= 2, weakened <= -1 (or any good transit obstructed without bindu support), else usual."""
    ins = [(s, j) for d, s, j in months if a <= d.strftime("%Y-%m") <= z]
    if not ins:
        return None
    s, j = max(set(ins), key=ins.count)
    sign = {"Saturn": s, "Jupiter": j}
    out, score, obstructed = {"from": a, "to": z}, 0, False
    for p in planets:
        g = _gochara(p, a, z, moon_sign)
        step = av_step(av["bav"][p][sign[p]], av["sav"][sign[p]])
        score += step + (1 if g["state"] == "good" else -1 if g["state"].startswith("good, obstructed") else 0)
        obstructed |= g["state"].startswith("good, obstructed")
        out[p] = {"sign": SIGNS[sign[p]], "bindus": av["bav"][p][sign[p]], "sav": av["sav"][sign[p]], "bindu_step": step, "gochara": g}
    out["score"] = score
    out["rating"] = "strong" if score >= 2 and not obstructed else "weakened" if score <= -1 or (obstructed and score <= 0) else "usual"
    return out


AD_CUT = 0.25          # the sub-period lord's own |c| / max |c| must reach this for its period to switch on


def period_pulls(r, rows, today, years, birth_iso):
    cmax = max(abs(v["c"]) for v in rows.values()) or 1
    allp = []
    for md in r["chart"]["vimshottari"]["mahadashas"]:
        for ad in md["sub"]:
            if ad["end"] < birth_iso:
                continue                                   # the cycle before birth is not part of this life
            c1, c2 = rows[md["lord"]]["c"] / cmax, rows[ad["lord"]]["c"] / cmax
            allp.append({"md": md["lord"], "ad": ad["lord"], "start": ad["start"], "end": ad["end"],
                         "pull": round(LEVELS[0] * c1 + LEVELS[1] * c2, 3),
                         "activation": round(LEVELS[0] * abs(c1) + LEVELS[1] * abs(c2), 3), "ad_share": round(abs(c2), 3)})
    # top quarter of the lifetime by duration (a long sub-period counts for its length), birth to 100 years
    life_end = f"{int(birth_iso[:4]) + 100}"
    days = lambda p: (datetime.fromisoformat(min(p["end"], life_end + "-12-31")) - datetime.fromisoformat(max(p["start"], birth_iso))).days
    life = sorted([p for p in allp if p["start"] < life_end], key=lambda p: -p["activation"])
    total, run, cut = sum(max(0, days(p)) for p in life) or 1, 0, 9.0
    for p in life:
        run += max(0, days(p))
        if run / total > 0.25:
            cut = p["activation"]; break
    now, end = today.date().isoformat(), f"{today.year + years}-12-31"
    for p in allp:
        p["switched_on"] = p["activation"] >= cut and p["ad_share"] >= AD_CUT
        p["reading"] = ("good" if p["pull"] > 0.2 else "hard" if p["pull"] < -0.2 else "mixed") if p["switched_on"] else "quiet"
    return [p for p in allp if p["end"] >= now and p["start"] <= end]


def _touches(sign, planet, lagna, houses):
    hs = {(s - lagna) % 12 + 1 for s in {sign} | aspects_of(planet, sign)}
    return bool(hs & houses)


def _touched(sign, planet, lagna):
    return {(s - lagna) % 12 + 1 for s in {sign} | aspects_of(planet, sign)}


_PERIOD_CACHE = {}


def _period_read(cchart, md, ad, lagna_ok, nav_ok):
    k = (id(cchart), md, ad, lagna_ok, nav_ok)
    if k not in _PERIOD_CACHE:
        cchart.md, cchart.ad = md, ad
        _PERIOD_CACHE[k] = CM.read_period(cchart, lagna_ok=lagna_ok, nav_ok=nav_ok)
    return _PERIOD_CACHE[k]


# ---- third level (pratyantar) and the cross-check by other dasha systems
def pratyantars(ad_lord, start, end):
    """the nine pratyantars of a sub-period: same order and shares as chart.vimshottari (years / 120)."""
    from chart import DASHA_ORDER, DASHA_YEARS
    t0, t1 = datetime.fromisoformat(start), datetime.fromisoformat(end)
    i0, t, out = DASHA_ORDER.index(ad_lord), t0, []
    for k in range(9):
        l = DASHA_ORDER[(i0 + k) % 9]
        e = t1 if k == 8 else t + (t1 - t0) * DASHA_YEARS[l] / 120
        out.append({"lord": l, "start": t.date().isoformat(), "end": e.date().isoformat()})
        t = e
    return out


def _strongest_stretch(p, rows, cmax, reading, now):
    """the pratyantar whose lord most supports (good window) or most presses (hard window) the area; for mixed
    and care windows the one with the largest |c|. Only pratyantars not yet over are considered."""
    pds = [x for x in pratyantars(p["ad"], p["start"], p["end"]) if x["end"] >= now]
    if not pds:
        return None
    c = lambda x: rows[x["lord"]]["c"] / cmax if x["lord"] in rows else 0.0
    key = {"good": c, "hard": lambda x: -c(x)}.get(reading, lambda x: abs(c(x)))
    best = max(pds, key=key)                            # max keeps the earliest on a tie
    v = c(best)
    return {**best, "level": "pratyantar (third level)", "c_share": round(v, 3),
            "role": "supports" if v > 0.05 else "presses" if v < -0.05 else "neutral",
            "matches_window": (reading == "good" and v > 0) or (reading == "hard" and v < 0) or reading not in ("good", "hard"),
            "note": "strongest stretch, tentative"}


def other_dashas(b, r, today):
    """Yogini (always) and every BPHS conditional dasha whose condition holds for the chart, as period lists."""
    from annual import yogini_dasha
    from strength import shadbala
    import extra_dashas as XD
    on = today.date().isoformat()
    lons = {p["name"]: p["longitude"] for p in r["chart"]["planets"]}
    out = [("Yogini", yogini_dasha(lons["Moon"], b.utc(), on)["periods"])]
    cctx = {"lagna_lon": r["chart"]["lagna"]["longitude"], "lons": lons,
            "lord_house": {p: r["planets"][p]["house"] for p in r["planets"]},
            "day_birth": shadbala(b)["is_day_birth"], "shukla": ((lons["Moon"] - lons["Sun"]) % 360) < 180}
    bu = b.utc().replace(tzinfo=None)
    for n, ok in XD.conditions(cctx).items():
        if ok:
            out.append((n + " (conditional)", XD.conditional_dasha(n, lons["Moon"], bu, today)["periods"]))
    return out


def _agreement(p, rows, cmax, reading, systems, now, dmn=None):
    """how many timing systems support the same stretch. Vimshottari made the window, so it counts; another system
    agrees when its period lord with the most overlap is itself active for the area (|c| / max |c| >= AD_CUT) in
    the window's direction (any direction for mixed and care windows). Other systems never create windows.
    A sign-dasha period that carries its own votes {area: -1..+1} (jaimini_score.jaimini_votes) is read by its vote
    for this area instead of a planet's c."""
    a0, z0 = max(p["start"], now), p["end"]
    res = [{"system": "Vimshottari", "lord": f"{p['md']}-{p['ad']}", "agrees": True}]
    span = lambda x: (datetime.fromisoformat(min(x["end"], z0)) - datetime.fromisoformat(max(x["start"], a0))).days
    for name, periods in systems:
        ov = [x for x in periods if x["start"] < z0 and x["end"] > a0]
        if not ov:
            continue
        x = max(ov, key=span)
        v = (x["votes"].get(dmn, 0.0) if dmn else 0.0) if "votes" in x else rows[x["lord"]]["c"] / cmax if x["lord"] in rows else 0.0
        ok = v >= AD_CUT if reading == "good" else v <= -AD_CUT if reading == "hard" else abs(v) >= AD_CUT
        res.append({"system": name, "lord": x["lord"], "from": x["start"], "to": x["end"], "c_share": round(v, 3), "agrees": ok})
    k = sum(1 for e in res if e["agrees"])
    return {"count": k, "of": len(res), "label": f"{k} of {len(res)} timing systems", "systems": res,
            "note": "rates the window only; tentative like every window"}


def timing_for(dmn, rows, r, today, months, cchart, years, birth_iso, lagna_ok=True, nav_ok=True, care=False, extra=None):
    """extra (from summarise): {"systems": other_dashas(...)}; ashtakavarga and the Moon sign are read from r."""
    d = DM.DOMAINS[dmn]
    lagna = SIGNS.index(r["chart"]["lagna"]["sign"])
    moon = SIGNS.index(next(x for x in r["chart"]["planets"] if x["name"] == "Moon")["sign"])
    av = r["ashtakavarga"]
    systems = (extra or {}).get("systems", [])
    prim = {int(h) for h, w in d["houses"]["primary"].items() if w > 0}
    periods = period_pulls(r, rows, today, years, birth_iso)
    cmax = max(abs(v["c"]) for v in rows.values()) or 1
    now = today.date().isoformat()
    out = []
    for p in periods:
        if not p["switched_on"]:
            continue
        s0, e0 = p["start"][:7], p["end"][:7]
        inside = [(m, s, j) for m, s, j in months if s0 <= m.strftime("%Y-%m") <= e0]
        # double transit: Saturn and Jupiter both on the SAME main house (as transits.double_transit)
        dt = _spans(inside, lambda s, j: bool(_touched(s, "Saturn", lagna) & _touched(j, "Jupiter", lagna) & prim))
        jup = _spans(inside, lambda s, j: _touches(j, "Jupiter", lagna, prim))
        dt_rated = [x for x in (_rate_span(a, z, inside, av, moon) for a, z in dt) if x]
        jup_rated = [x for x in (_rate_span(a, z, inside, av, moon, ("Jupiter",)) for a, z in jup[:3]) if x]
        pr = _period_read(cchart, p["md"], p["ad"], lagna_ok, nav_ok)
        PV = CM.data()["period_vocab"]
        lines = [{"line": PV[e["key"]]["en"], "tone": e["tone"], "refs": [q["ref"] for q in e["rules"]], "score": e["score"],
                  "client_ok": e.get("held") is None}
                 for e in pr["all"] if e.get("held") in (None, "private theme", "past the cap") and dmn in _book_domains(e["key"], e["theme"])]
        if care:
            p = {**p, "reading": "care period"}             # care-only areas: no good / hard reading
        best = max(dt_rated, key=lambda x: x["score"]) if dt_rated else None
        out.append({**p, "double_transit": dt, "jupiter_support": jup[:3], "book_period_lines": lines,
                    "strength": "narrowed by double transit" if dt else "period only",
                    "double_transit_rated": dt_rated, "jupiter_support_rated": jup_rated,
                    "transit_rating": best["rating"] if best else None,
                    "strongest_stretch": _strongest_stretch(p, rows, cmax, p["reading"], now),
                    "agreement": _agreement(p, rows, cmax, p["reading"], systems, now, dmn)})
    return out


def _av_reduced(r):
    from av_reduced import av_reduced_from, sign_of_chart
    return av_reduced_from(r["ashtakavarga"], sign_of_chart(r["chart"]))


# ---------------------------------------------------------------- the summary
def summarise(b: BirthData, today: datetime | None = None, gender=None, years=HORIZON_YEARS) -> dict:
    today = today or datetime.now()
    on = today.date().isoformat()
    r = analyse(b, on)
    st = CLK.birth_time_stability(b)
    lagna_ok, nav_ok = st["lagna_stable"], "D9" not in st["unstable_vargas"]
    ctx = DM._context(b, on, r)
    books, bx = book_layer(r, lagna_ok, nav_ok)
    yogas, inside, reg = yoga_layer(b, on, ctx)
    kp = kp_layer(b, on)
    months = _transit_months(today, years)
    ss_months = _transit_months(today, years + SS_EXTRA_YEARS, SS_EXTRA_YEARS)   # Saturn spans are never cut by the horizon
    from jaimini_score import jaimini_votes
    extra = {"systems": other_dashas(b, r, today) + jaimini_votes(b, today, years)}
    birth_iso = f"{b.year:04d}-{b.month:02d}-{b.day:02d}"
    cchart = CM.Chart.from_analysis(r)
    md_now, ad_now = cchart.md, cchart.ad
    areas = []
    for dmn, d in DM.DOMAINS.items():
        mode = d.get("score_mode", "scored")
        if mode == "safety_only":
            areas.append({"domain": dmn, "en": d["en"], "mode": mode, "note": d.get("sensitive"), "client": "safety steps only"})
            continue
        dr = DM.domain_reading(b, dmn, today, gender, ctx)
        B = dr["score"]
        bk = books.get(dmn, []); ys = yogas.get(dmn, []); kv = kp.get(dmn, [])
        bsig = sum(x["signal"] for x in bk); ysig = sum(x["signal"] for x in ys)
        badj = round(W_BOOKS * math.tanh(bsig / 2), 3) if bk else 0.0
        yadj = round(W_YOGAS * math.tanh(ysig * 3), 3) if ys else 0.0
        F = max(-1, min(1, B + badj + yadj))
        if abs(B) >= 0.05 and F * B < 0:
            F = 0.0                                       # confirming layers may temper the promise, never reverse it
        F = round(F, 3)
        votes = [("promise", _sgn(B))] + ([("books", _sgn(bsig))] if bk else []) + ([("yogas", _sgn(ysig, 0.01))] if ys else []) \
            + [("KP " + k["event"], _sgn(k["score"] or 0)) for k in kv if k.get("score") is not None]
        fs = _sgn(F)
        agree = sum(1 for _, v in votes if v == fs and fs != 0)
        cur = [p for p in period_pulls(r, dr["planets"], today, 0, birth_iso) if p["start"] <= on < p["end"]]
        pull_now = cur[0]["pull"] if cur else 0.0
        # care-only areas carry no verdict, so only the running period's pull sets how soon they need care
        P = round((PRIORITY[0] * abs(F) if mode == "scored" else 0) + PRIORITY[1] * min(1, abs(pull_now)), 3)
        # high needs a marked chart effect as well as an active period (a busy period alone is medium at most)
        tier = "high" if P >= TIER[0] and (mode != "scored" or abs(F) >= 0.15) else "medium" if P >= TIER[1] else "low"
        en, hi = DM.W.label(F * 2)
        areas.append({
            "domain": dmn, "en": d["en"], "hi": d["hi"], "parent": d.get("parent"), "mode": mode,
            "final": F, "verdict": en if mode == "scored" else dr["verdict"], "verdict_hi": hi if mode == "scored" else dr["verdict_hi"],
            "weights": {"promise": B, "books": badj, "yogas": yadj, "book_signal": round(bsig, 3), "yoga_signal": round(ysig, 3),
                        "planet_part": dr["planet_part"], "house_part": dr["house_part"], "capacity": dr["corroboration"]["capacity"]},
            "votes": votes, "agreement": f"{agree} of {len(votes)} layers agree", "chart_confidence": dr["confidence"],
            "priority": P, "tier": tier, "pull_now": pull_now, "running": [md_now, ad_now],
            "supports": [{"planet": x["planet"], "c": x["c"], "why": x["why_relevant"][:3]} for x in dr["supports"]],
            "drivers": [{"planet": x["planet"], "c": x["c"], "why": x["why_relevant"][:3]} for x in dr["drivers"]],
            "planets": {p: {"c": v["c"], "r": v["r"], "q": v["q"], "role": v["role"]} for p, v in dr["planets"].items()},
            "patterns": [{"name": p.get("name"), "effect": p.get("effect")} for p in dr["patterns"]],
            "books": sorted(bk, key=lambda x: -abs(x["signal"])), "yogas": sorted(ys, key=lambda x: -abs(x["signal"])), "kp": kv,
            "notes": [n["why"] for n in dr["corroboration"]["notes"]], "ledger_size": len(dr["ledger"]),
            "timing": timing_for(dmn, dr["planets"], r, today, months, cchart, years, birth_iso, lagna_ok, nav_ok, care=mode != "scored", extra=extra),
            "client": CLIENT_TEXT[client_rule(dmn)], "client_rule": client_rule(dmn),
            "care": d.get("sensitive")})
    # life timeline: for each coming sub-period, the scored areas it switches on, good and hard
    life = {}
    for a in areas:
        if a.get("mode") != "scored":
            continue
        for t in a["timing"]:
            k = (t["md"], t["ad"], t["start"], t["end"])
            e = life.setdefault(k, {"md": t["md"], "ad": t["ad"], "start": t["start"], "end": t["end"], "good": [], "hard": [], "mixed": []})
            nm = a["en"] + ("†" if a["client_rule"] != "gates" else "")
            e[t["reading"] if t["reading"] in ("good", "hard") else "mixed"].append((nm, t["pull"], bool(t["double_transit"])))
    for e in life.values():
        for k in ("good", "hard", "mixed"):
            e[k] = [x for x in sorted(e[k], key=lambda x: -abs(x[1]))]
    cchart.md, cchart.ad = md_now, ad_now
    pr_now = CM.read_period(cchart, lagna_ok, nav_ok)
    moon = SIGNS.index(next(p for p in r["chart"]["planets"] if p["name"] == "Moon")["sign"])
    import corpus_loader as C
    return {"made_on": on, "birth_time": st, "rules_used": {
                "corpus_rules": len(C.load_all()), "encoded_as_chart_conditions": len(CM.data()["rules"]),
                "book_rules_holding_for_chart": bx["matched"], "yoga_register_checked": reg.get("checked"),
                "yogas_present": len(reg["present"]), "yogas_counted_in_promise": len(inside),
                "not_machine_checked": "corpus rules that are definitions, tables, remedies, conduct or not yet encoded as conditions"},
            "running_period": {"md": md_now, "ad": ad_now, "book_lines": pr_now["client"]},
            "sade_sati": sade_sati(moon, ss_months, r["ashtakavarga"], today, f"{today.year + years}-12", _av_reduced(r)),
            "timing_systems": {"main": "Vimshottari (main, sub-period; pratyantar marks the strongest stretch)",
                               "cross_check": [n for n, _ in extra["systems"]],
                               "rule": "other systems only rate the Vimshottari windows (agreement), they never add windows; "
                                       "Chara and Narayana (Jaimini) vote by sign quality per area (jaimini_score)"},
            "life_timeline": sorted(life.values(), key=lambda e: e["start"]),
            "areas": sorted(areas, key=lambda a: -a.get("priority", -1)),
            "caveat": "Structured reading from expert-prior weights. Timing windows are tentative: blind tests on about 10,000 "
                      "public life events found no timing method that beat chance. Use windows for preparation, never as dated predictions.",
            "method": "tools/summary_engine.md"}


# ---------------------------------------------------------------- markdown
def to_markdown(S: dict, name: str = "Chart") -> str:
    L = [f"# Complete summary: {name}", "", f"Made on {S['made_on']}. Astrologer view: every area, sensitive ones included. "
         "Lines marked 'never in a client copy' or 'without timing' follow the owner's report rules.", "",
         "> " + S["caveat"], ""]
    bt = S["birth_time"]
    L += ["## Gates", f"- Lagna stable within the checked minutes: {bt['lagna_stable']}. Divisional charts that shift: {', '.join(bt['unstable_vargas']) or 'none'}."]
    ru = S["rules_used"]
    L += [f"- Book rules: {ru['corpus_rules']:,} in the corpus; {ru['encoded_as_chart_conditions']:,} are encoded as chart conditions; "
          f"{ru['book_rules_holding_for_chart']} hold for this chart. The rest are definitions, tables, remedies or not yet encoded.",
          f"- Yogas: {ru['yogas_present']} present; {ru['yogas_counted_in_promise']} are life-area patterns already scored in the promise; "
          "the rest are listed under their areas, scored only when their tone is clear (good or hard) and they do not conflict.", ""]
    L += ["## Not included in this summary", "- Remedies (fault funnel, balance, arbiter), the annual chart (varshphal), Kalachakra dasha, "
          "KP significator timing (engine/kp_timing.py, separate), Lal Kitab house readings, nakshatra lore and birth-panchang lines. "
          "They are in the engine and feed the client reports; they are not weighed here yet. Yogini, Chara and Narayana (Jaimini), and the conditional dashas "
          f"that hold for this chart ({', '.join(S.get('timing_systems', {}).get('cross_check', [])) or 'none'}) only rate the windows (agreement).",
          "- Corpus rules that are not encoded as chart conditions (see Gates).", ""]
    rp = S["running_period"]
    L += ["## Running period", f"{rp['md']} main period, {rp['ad']} sub-period."]
    L += [f"- {l['en']} ({' · '.join(l['refs'])})" for l in rp["book_lines"]] or ["- No book period line passes the gates."]
    ss = S["sade_sati"]
    L += ["", "## Saturn from the Moon (next years)", "- Sade sati: " + ("; ".join(f"{a} to {b}" for a, b in ss["sade_sati"]) or "none in the horizon"),
          "- Dhaiya: " + ("; ".join(f"{a} to {b}" for a, b in ss["dhaiya (4th / 8th from Moon)"]) or "none")]
    for lab, key in (("Sade sati", "sade_sati_detail"), ("Dhaiya", "dhaiya_detail")):
        for x in ss.get(key, []):
            L.append(f"  - {lab} {x['from']} to {x['to']}{' (running now)' if x['running_now'] else ''}: {x['load']} by bindus; "
                     + "; ".join(f"{e['phase']} in {e['sign']} {e['from']} to {e['to']}, Saturn {e['saturn_bindus']} bindus, SAV {e['sav']} ({e['load']})" for e in x["phases"]))
    L += ["- Spans are merged across retrograde gaps of up to 12 months and run to their real end, even past the horizon.", ""]
    L += ["## Life timeline (tentative)", "Each coming sub-period with the areas it switches on (scored areas only; * = Saturn and Jupiter both on the same main house of the area inside the period; † = astrologer only or no timing in a client copy).", "",
          "| Period | Dates | Good | Hard | Mixed |", "|---|---|---|---|---|"]
    fmt = lambda xs: ", ".join(f"{n}{'*' if dt else ''}" for n, _, dt in xs[:6]) + (f" +{len(xs) - 6}" if len(xs) > 6 else "") or "-"
    for e in S["life_timeline"]:
        L.append(f"| {e['md']}-{e['ad']} | {e['start']} to {e['end']} | {fmt(e['good'])} | {fmt(e['hard'])} | {fmt(e['mixed'])} |")
    L += ["", "## Priorities", "| Area | Final effect | Priority | Agreement | Client |", "|---|---|---|---|---|"]
    for a in S["areas"]:
        if a["mode"] == "safety_only":
            continue
        L.append(f"| {a['en']} | {a['verdict']} ({a['final']:+.2f}) | {a['tier']} ({a['priority']:.2f}) | {a['agreement']} | {a['client']} |")
    L.append("")
    for a in S["areas"]:
        L += [f"## {a['en']}"]
        if a["mode"] == "safety_only":
            L += [f"Safety first, not read from the chart. {a['note']}", ""]; continue
        w = a["weights"]
        L += [f"**Final effect:** {a['verdict']} ({a['final']:+.2f}). **Priority:** {a['tier']} ({a['priority']:.2f}); running-period pull {a['pull_now']:+.2f}. "
              f"**Agreement:** {a['agreement']}; chart signals agree {a['chart_confidence']}. **Client:** {a['client']}.", ""]
        if a.get("care"):
            L += [f"Care rule: {a['care']}.", ""]
        L += ["| Layer | Value | Note |", "|---|---|---|",
              f"| 1 Promise (planets {w['planet_part']:+.2f}, houses {w['house_part']:+.2f}, capacity x{w['capacity']}) | {w['promise']:+.3f} | base |",
              f"| 2 Books (signal {w['book_signal']:+.2f}) | {w['books']:+.3f} | at most ±{W_BOOKS} |",
              f"| 3 Yogas (signal {w['yoga_signal']:+.2f}) | {w['yogas']:+.3f} | at most ±{W_YOGAS} |",
              "| 4 Votes | " + ", ".join(f"{k} {'+' if v > 0 else '-' if v < 0 else '0'}" for k, v in a["votes"]) + " | direction only |", ""]
        if a["supports"]:
            L.append("- Helps: " + "; ".join(f"{s['planet']} ({s['c']:+.2f}: {', '.join(s['why'])})" for s in a["supports"]))
        if a["drivers"]:
            L.append("- Presses: " + "; ".join(f"{s['planet']} ({s['c']:+.2f}: {', '.join(s['why'])})" for s in a["drivers"]))
        for p in a["patterns"]:
            L.append(f"- Pattern: {p['name']} ({p['effect']})")
        for x in a["books"]:
            L.append(f"- Books ({len(x['books'])} agree, {x['tone']}): {x['line']} [{' · '.join(x['refs'])}]" + ("" if x["client_ok"] else " (astrologer only)"))
        for y in a["yogas"]:
            L.append(f"- Yoga {y['name']} ({y['kind']}, base rate {y['base_rate']}%, " + (f"signal {y['signal']:+.3f}" if y["scored"] else "listed, not scored")
                     + f"): {y['why']} [{y['source']}]" + (f"; conflicts with {y['conflict']}" if y["conflict"] else ""))
        for k in a["kp"]:
            L.append(f"- KP {k['event']}: {k['verdict']} (cusp sub-lord {k['cusp_sub_lord']})")
        for n in a["notes"]:
            L.append(f"- Note: {n}")
        if a["timing"]:
            L += ["", "Tentative windows (switched-on periods)" + (" (astrologer only)" if a["domain"] in NO_CLIENT_TIMING else "") + ":"]
            for t in a["timing"]:
                L.append(f"- {t['md']}-{t['ad']} {t['start']} to {t['end']}: {t['reading']} (pull {t['pull']:+.2f}); "
                         + (f"double transit {', '.join(f'{x}–{y}' for x, y in t['double_transit'])}" if t["double_transit"] else "no double transit")
                         + (f" ({t['transit_rating']}: " + ", ".join(f"{p} {x[p]['bindus']} bindus, {x[p]['gochara']['state']}" for x in t["double_transit_rated"][:1] for p in ("Saturn", "Jupiter")) + ")" if t.get("transit_rating") else "")
                         + (f"; strongest stretch {t['strongest_stretch']['lord']} pratyantar {t['strongest_stretch']['start']} to {t['strongest_stretch']['end']} ({t['strongest_stretch']['role']})" if t.get("strongest_stretch") else "")
                         + (f"; agreement {t['agreement']['label']}" if t.get("agreement") else "")
                         + "".join(f"; books: {l['line']}" for l in t["book_period_lines"][:2]))
        L.append("")
    return "\n".join(L)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Exhaustive summary of one chart (astrologer view)")
    ap.add_argument("--date"); ap.add_argument("--time"); ap.add_argument("--lat", type=float); ap.add_argument("--lon", type=float)
    ap.add_argument("--tz", type=float, default=5.5); ap.add_argument("--today"); ap.add_argument("--name", default="Chart")
    ap.add_argument("--gender"); ap.add_argument("--json"); ap.add_argument("--md")
    a = ap.parse_args()
    y, m, d = map(int, a.date.split("-")); hh, mm = map(int, a.time.split(":"))
    S = summarise(BirthData(y, m, d, hh, mm, a.tz, a.lat, a.lon), datetime.fromisoformat(a.today) if a.today else None, a.gender)
    if a.json:
        json.dump(S, open(a.json, "w"), ensure_ascii=False, indent=1, default=str)
    md = to_markdown(S, a.name)
    if a.md:
        open(a.md, "w").write(md)
    else:
        print(md)
