"""Which kinds of work fit a chart, which to avoid, how to work (job, own practice, partnership, own capital), and why.

Rebuilt after the independent audit of 2026-12-19 (AUDIT_CAREER_WEALTH_2026-12-19.md). What changed and why:
  * Lordship is read ONCE per planet, as the mean of two classical readings that used to disagree silently:
      (a) what the houses it owns mean for work (1/5/9/10 good, 8/12 bad, 3/6 neutral), and
      (b) its functional nature for the lagna (BPHS 34 tables, via analysis.functional_nature).
    When (a) and (b) point opposite ways the planet is marked "contested" and cannot carry a "good" verdict alone.
  * Dignity is no longer added on top of six-fold strength: Shadbala already holds exaltation and own-sign strength
    (uchcha and saptavargaja bala). Capacity is pure strength (see _capacity), not analysis' S. Uncancelled
    debilitation stays as a gate (rule A). Cancellation needs at least NB_MIN conditions: 95% of debilitated planets
    met one condition in a 400-chart sample, so one condition alone cancelled almost everything.
  * Birth-time check: every optional layer (D10 sign and house, KP links, livelihood planet per Brihat Jataka 10.1-3, Jaimini
    Amatyakaraka) is used only if it is the same at -window, 0 and +window minutes. Unstable layers are listed, not used.
  * Neutral ranking: each planet's fitness is compared with how that planet fares across 3,000 random charts
    (rules/career_baseline.json), and each line of work with how that line fares. Before this, Mars and Saturn work
    won a priori (Mars/Saturn averaged +1.1, nodes +0.6) and one-planet lines won by sheer spread.
  * Every line of work has a function (what you do), an industry (where) and a basis (classical karakatva or our
    modern mapping). Planet shares follow one fixed scheme by rank (0.6/0.4, 0.5/0.3/0.2), never tuned per line.
  * Job vs own work is answered by evidence (work_structure), not by the running dasha.

Rules that hold for every line of work (the owner's demand: no advice that contradicts itself):
  A. a planet "fails" when it is debilitated without cancellation or its work fitness is -0.5 or lower; a failed
     planet carrying 0.3 or more of a line blocks that line in every form (job, commission, stock)
  B. holding stock is avoided when a planet carrying 0.4 or more of the line sits in the 12th (interpretation); since
     part 3 this demotes the line only when every way of doing it holds stock, otherwise it is a caution on those ways
  C. speculation and lending are never advised (POLICY, not astrology; their chart reading is still shown)
  D. work that needs large capital is "not now" while the person reports clearing debts (PRACTICAL, from intake)

Predictive accuracy is NOT established (see tools/profession_empirical.py). The output is guidance for reflection.
"""
from __future__ import annotations

import bisect
import json
from statistics import NormalDist
import os
from functools import lru_cache

from analysis import analyse
from chart import BirthData, vedic_chart, kp_chart
from vargas import all_vargas
import kp as KP
import work_model as WM
from evidence import shift, ev, band, net, ChartFacts, KENDRA, KONA, DUSTHANA, check_latitude

FORMULA_VERSION = "2026-12-19.10"
TIME_WINDOW = 5       # minutes either side (the review briefs use 5)
NB_MIN = 2            # neecha bhanga conditions needed to count a debilitation as cancelled (interpretation)
BASELINE = os.path.join(os.path.dirname(__file__), "..", "rules", "career_baseline.json")

SIGNS = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]
EXALT = {"Sun": 0, "Moon": 1, "Mars": 9, "Mercury": 5, "Jupiter": 3, "Venus": 11, "Saturn": 6}
OWN = {"Sun": [4], "Moon": [3], "Mars": [0, 7], "Mercury": [2, 5], "Jupiter": [8, 11], "Venus": [1, 6], "Saturn": [9, 10]}
SIGN_LORD = ["Mars", "Venus", "Mercury", "Moon", "Sun", "Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Saturn", "Jupiter"]
SHARES = {1: (1.0,), 2: (.6, .4), 3: (.5, .3, .2), 4: (.4, .3, .2, .1)}

# key, English, Hindi, planets by rank, holds stock, never advise (policy), function, industry, basis
# basis: "classical" = the main planet's work is named in Brihat Jataka 10.1-3 / Jataka Parijata 15.44+ / Uttara Kalamrita 5
#        "modern"    = our mapping of a modern job onto planet significations (interpretation, not in the texts)
_W = [
    ("apparel_stock", "Clothes or fashion trade with stock", "कपड़े या फ़ैशन का स्टॉक वाला व्यापार", ["Venus", "Moon"], True, False, "trade", "fashion & retail", "classical"),
    ("apparel_commission", "Clothes sourcing or commission agent", "कपड़ों की सोर्सिंग या कमीशन एजेंट", ["Venus", "Mercury"], False, False, "trade", "fashion & retail", "classical"),
    ("luxury_goods", "Cosmetics, jewellery, luxury goods", "कॉस्मेटिक, ज्वेलरी, लग्ज़री सामान", ["Venus", "Moon"], True, False, "trade", "luxury & beauty", "classical"),
    ("events", "Events, weddings, hospitality", "इवेंट, शादी, हॉस्पिटैलिटी", ["Venus", "Moon"], False, False, "service", "hospitality", "classical"),
    ("food", "Food, dairy, restaurant", "खाना, डेयरी, रेस्टोरेंट", ["Moon", "Venus"], True, False, "production", "food", "classical"),
    ("software", "Software development, coding", "सॉफ़्टवेयर, कोडिंग", ["Mercury", "Ketu", "Rahu"], False, False, "build & analyse", "technology", "modern"),
    ("ai_services", "AI, automation and tech services for businesses", "व्यापारियों के लिए AI, ऑटोमेशन और टेक सर्विस", ["Mercury", "Rahu", "Saturn"], False, False, "build & analyse", "technology", "modern"),
    ("digital_marketing", "Digital marketing, content, social media", "डिजिटल मार्केटिंग, कंटेंट, सोशल मीडिया", ["Mercury", "Rahu", "Moon"], False, False, "communicate", "media & marketing", "modern"),
    ("accounts", "Accounts, bookkeeping, GST and tax filing", "हिसाब-किताब, बुककीपिंग, GST और टैक्स फ़ाइलिंग", ["Mercury", "Saturn"], False, False, "records & compliance", "finance", "classical"),
    ("data_research", "Data analysis, research", "डेटा एनालिसिस, रिसर्च", ["Mercury", "Ketu", "Saturn"], False, False, "build & analyse", "research", "modern"),
    ("astro_tech", "Astrology reports and guidance (tech-run)", "ज्योतिष रिपोर्ट और गाइडेंस (टेक से)", ["Ketu", "Mercury", "Jupiter"], False, False, "advise", "spiritual services", "modern"),
    ("teaching", "Teaching, coaching, training", "पढ़ाना, कोचिंग, ट्रेनिंग", ["Jupiter", "Mercury"], False, False, "teach", "education", "classical"),
    ("operations", "Operations, process and systems management", "ऑपरेशन्स, प्रोसेस और सिस्टम मैनेजमेंट", ["Saturn", "Mercury"], False, False, "organise", "any industry", "modern"),
    ("property_broker", "Property dealing or brokerage (no own stock)", "प्रॉपर्टी डीलिंग या ब्रोकरेज (अपना स्टॉक नहीं)", ["Mars", "Saturn"], False, False, "trade", "real estate", "classical"),
    ("construction_stock", "Construction or building material with stock", "कंस्ट्रक्शन या बिल्डिंग मटेरियल (स्टॉक के साथ)", ["Mars", "Saturn"], True, False, "build & make", "construction", "classical"),
    ("manufacturing", "Small manufacturing unit", "छोटी मैन्युफ़ैक्चरिंग यूनिट", ["Saturn", "Mars"], True, False, "build & make", "manufacturing", "classical"),
    ("logistics", "Logistics, transport, courier", "लॉजिस्टिक्स, ट्रांसपोर्ट, कूरियर", ["Saturn", "Moon", "Rahu"], False, False, "organise", "transport", "classical"),
    ("travel", "Travel agency (online, commission)", "ट्रैवल एजेंसी (ऑनलाइन, कमीशन)", ["Moon", "Rahu", "Mercury"], False, False, "service", "travel", "modern"),
    ("import_export", "Import-export with stock", "इम्पोर्ट-एक्सपोर्ट (स्टॉक के साथ)", ["Rahu", "Moon", "Mercury"], True, False, "trade", "foreign trade", "modern"),
    ("engineering", "Engineering, machinery, hardware", "इंजीनियरिंग, मशीनरी, हार्डवेयर", ["Mars", "Saturn"], False, False, "build & make", "engineering", "classical"),
    ("government", "Government or administration job", "सरकारी या प्रशासनिक नौकरी", ["Sun", "Saturn", "Moon"], False, False, "administer", "government", "classical"),
    ("sales_job", "Sales or business development job", "सेल्स या बिज़नेस डेवलपमेंट की नौकरी", ["Mercury", "Mars"], False, False, "communicate", "any industry", "modern"),
    ("agriculture", "Agriculture, farm produce", "खेती, कृषि उपज", ["Moon", "Saturn"], True, False, "production", "agriculture", "classical"),
    ("lending", "Lending money, finance on interest", "ब्याज पर पैसा देना, फ़ाइनेंस", ["Jupiter", "Saturn"], False, True, "finance", "finance", "classical"),
    ("speculation", "Share, crypto or commodity trading", "शेयर, क्रिप्टो या कमोडिटी ट्रेडिंग", ["Rahu", "Jupiter"], False, True, "finance", "finance", "modern"),
    # added in the 2026-12-19 audit: the old list had no medicine, law, defence, arts, media, science, religion, finance jobs
    ("medicine", "Medicine, surgery, healthcare", "चिकित्सा, सर्जरी, हेल्थकेयर", ["Sun", "Mars", "Ketu"], False, False, "heal & care", "healthcare", "classical"),
    ("nursing_care", "Nursing, caregiving, counselling", "नर्सिंग, देखभाल, काउंसलिंग", ["Moon", "Jupiter"], False, False, "heal & care", "healthcare", "modern"),
    ("law", "Law, judiciary, legal advice", "कानून, न्यायपालिका, कानूनी सलाह", ["Jupiter", "Saturn", "Mercury"], False, False, "advise", "legal", "modern"),
    ("defence_police", "Army, police, security", "सेना, पुलिस, सुरक्षा", ["Mars", "Sun"], False, False, "protect", "defence & security", "classical"),
    ("sports", "Sports, fitness, athletics", "खेल, फ़िटनेस, एथलेटिक्स", ["Mars", "Sun"], False, False, "perform", "sports", "modern"),
    ("performing_arts", "Music, acting, dance", "संगीत, अभिनय, नृत्य", ["Venus", "Moon"], False, False, "perform", "entertainment", "classical"),
    ("visual_arts", "Design, painting, architecture, photography", "डिज़ाइन, चित्रकला, आर्किटेक्चर, फ़ोटोग्राफ़ी", ["Venus", "Mercury", "Saturn"], False, False, "create", "design & arts", "modern"),
    ("writing_media", "Writing, journalism, publishing", "लेखन, पत्रकारिता, प्रकाशन", ["Mercury", "Moon"], False, False, "communicate", "media", "classical"),
    ("science", "Science, mathematics, laboratory research", "विज्ञान, गणित, प्रयोगशाला अनुसंधान", ["Mercury", "Saturn", "Ketu"], False, False, "build & analyse", "research", "modern"),
    ("religious", "Priesthood, religious or spiritual work", "पुरोहित, धार्मिक या आध्यात्मिक कार्य", ["Jupiter", "Ketu"], False, False, "advise", "religion", "classical"),
    ("banking_finance", "Banking, insurance, financial advice (salaried or fee)", "बैंकिंग, बीमा, वित्तीय सलाह (वेतन या फ़ीस)", ["Jupiter", "Mercury"], False, False, "finance", "finance", "classical"),
    ("management", "Senior management, running an organisation", "वरिष्ठ प्रबंधन, संस्था चलाना", ["Sun", "Saturn"], False, False, "lead", "any industry", "modern"),
    ("politics", "Politics, public leadership", "राजनीति, जन नेतृत्व", ["Sun", "Saturn", "Rahu"], False, False, "lead", "public life", "modern"),
    ("mining_energy", "Mining, oil, metals, energy", "खनन, तेल, धातु, ऊर्जा", ["Saturn", "Mars"], False, False, "build & make", "energy & mining", "classical"),
    ("chemicals_pharma", "Chemicals, pharma, research labs", "केमिकल, फ़ार्मा, रिसर्च लैब", ["Rahu", "Saturn", "Moon"], False, False, "build & make", "chemicals & pharma", "modern"),
    ("aviation_shipping", "Aviation, shipping, foreign postings", "विमानन, शिपिंग, विदेश में नियुक्ति", ["Rahu", "Moon", "Saturn"], False, False, "operate", "transport", "modern"),
]
WORK = [(k, en, hi, dict(zip(pl, SHARES[len(pl)])), stock, never) for k, en, hi, pl, stock, never, *_ in _W]
META = {k: {"function": f, "industry": ind, "basis": bas} for k, _en, _hi, _pl, _s, _n, f, ind, bas in _W}
# lines with the same planet mix score the same on every chart: the chart cannot tell them apart (review objection 5)
_MIX = {}
for _k, _en, _hi, _w, *_r in WORK:
    _MIX.setdefault(tuple(_w.items()), []).append(_k)
TWINS = {k: [x for x in ks if x != k] for ks in _MIX.values() for k in ks}
CAPITAL = {"apparel_stock", "luxury_goods", "food", "construction_stock", "manufacturing", "import_export", "agriculture", "mining_energy"}   # = work_model.CAPITAL_LINES (tested)
# what owning a house means for WORK (reading (a) above; maraka status is longevity and is left out)
OWN_WORK = {1: .6, 5: .6, 9: .6, 10: .6, 4: .3, 7: .3, 2: .4, 11: .4, 3: 0, 6: 0, 8: -.4, 12: -.4}
NODE_DEBIL = {"Rahu": 8, "Ketu": 2}   # one school's view (Sagittarius / Gemini); flagged, not scored
NODES = ("Rahu", "Ketu")


def _o(n):
    return str(n) + ("st" if n == 1 else "nd" if n == 2 else "rd" if n == 3 else "th")


def _d10_dignity(p, sign):
    if p in NODES:
        return 0.0, ""
    if sign == EXALT[p]:
        return .3, "exalted in the career chart"
    if sign == (EXALT[p] + 6) % 12:
        return -.3, "debilitated in the career chart"
    if sign in OWN[p]:
        return .3, "own sign in the career chart"
    return 0.0, ""


def _capacity(p, d, r, v, lons):
    """Pure strength, free of functional nature (review 2026-12-19, objection 4): analysis' S divides strength for a
    functional malefic when its debilitation is cancelled and its relation modifiers use F. Here: Shadbala ratio
    (holds dignity), x combustion (not Venus/Saturn, Uttara Kalamrita 4.15), x marana karaka sthana, x pushkara,
    x cancellation only upward and only with NB_MIN+ conditions. Nodes borrow their sign lord's capacity."""
    import weights as WT
    import notes_layer as NL
    if p in NODES:
        disp = SIGN_LORD[int(lons[p] // 30)]
        Sd, _ = _capacity(disp, r["planets"][disp], r, v, lons)
        return Sd * WT.STRENGTH["node_from_dispositor"], f"borrowed from {disp}"
    P = next(x for x in v["planets"] if x["name"] == p)
    S = min(WT.STRENGTH["ratio_max"], max(WT.STRENGTH["ratio_min"], d["shadbala_ratio"]))
    why = [f"six-fold ratio {d['shadbala_ratio']:.2f}"]
    if P.get("combust") and p not in ("Venus", "Saturn"):
        S *= WT.STRENGTH["combust_factor"]; why.append("combust")
    if NL.in_mks(p, d["house"]):
        S *= WT.NOTES["mks"]; why.append("marana karaka sthana")
    pk = NL.pushkara(P["longitude"])
    if pk["pushkara_navamsa"] or pk["pushkara_bhaga"]:
        S *= WT.NOTES["pushkara"]; why.append("pushkara")
    nb = len(d.get("neecha_bhanga") or [])
    if d.get("dignity") == "debilitated" and nb >= NB_MIN:
        S *= min(WT.NOTES["nb_max"], 1 + WT.NOTES["nb_step"] * nb); why.append(f"debilitation cancelled x{nb}")
    return min(WT.STRENGTH["ratio_max"], S), ", ".join(why)


def _raw(b: BirthData, on: str) -> dict:
    """Per-planet factor list at one birth time. Each factor: (id, value, text, optional). Optional factors are
    dropped later if they are not identical at the neighbouring times."""
    r = analyse(b, on)
    v = r["chart"]
    asc = SIGNS.index(v["lagna"]["sign"])
    lons = {p["name"]: p["longitude"] for p in v["planets"]}
    lons["Asc"] = v["lagna"]["longitude"]
    va = all_vargas(lons)
    d10_asc = SIGNS.index(va["Asc"]["D10"])
    kpc = kp_chart(b)
    sig = KP.significations(kpc)
    # Brihat Jataka 10.1-3 / Hora Sara 22.1: count the 10th from the strongest of lagna, Moon and Sun (strongest by the
    # Shadbala ratio of lagna lord, Moon and Sun: a commentary choice, the verse does not say how); planets in that
    # 10th show livelihood; the navamsa lord of that 10th's lord gives its kind
    refs = {"lagna": (asc, r["planets"][SIGN_LORD[asc]]["shadbala_ratio"]),
            "Moon": (int(lons["Moon"] // 30), r["planets"]["Moon"]["shadbala_ratio"]),
            "Sun": (int(lons["Sun"] // 30), r["planets"]["Sun"]["shadbala_ratio"])}
    ref = max(refs, key=lambda k: refs[k][1])
    tenth = (refs[ref][0] + 9) % 12
    lord10 = SIGN_LORD[tenth]
    navl = SIGN_LORD[SIGNS.index(next(p for p in v["planets"] if p["name"] == lord10)["navamsa"])]
    in10 = {q for q in lons if q != "Asc" and int(lons[q] // 30) == tenth}
    from jaimini import chara_karakas
    amk = next(k["planet"] for k in chara_karakas({k: x for k, x in lons.items() if k not in ("Ketu", "Asc")}) if k["karaka"] == "Amatyakaraka")
    out = {"_lagna": v["lagna"]["sign"], "_planets": {}}
    for p, d in r["planets"].items():
        f, h = [], d["house"]
        F = d["F"]
        if p in NODES:
            disp = SIGN_LORD[int(lons[p] // 30)]
            dh = [((i - asc) % 12) + 1 for i in range(12) if SIGN_LORD[i] == disp]
            work = .5 * max(-.6, min(1.0, sum(OWN_WORK[x] for x in dh)))
            wtxt = f"acts through {disp}, ruler of its sign"
        else:
            work = max(-.6, min(1.0, sum(OWN_WORK[x] for x in d["owns"])))
            wtxt = f"rules your {', '.join(_o(x) for x in d['owns'])} house"
        func = F / 1.5
        lord = .5 * work + .5 * func
        contested = (work > .15 and func < -.15) or (work < -.15 and func > .15)
        f.append(("lordship", lord, f"{wtxt}: for work {work:+.2f}; functional nature for this lagna ({d['role']}, {d['source']}) {func:+.2f}; "
                  f"read once as their mean ({lord:+.2f})" + ("; the two readings disagree (contested)" if contested else ""), False))
        if p in ("Sun", "Mars", "Saturn") + NODES and h in (3, 6):
            f.append((f"house:{h}", .3, f"natural malefic in the {_o(h)} house (upachaya), where it does well (+0.30)", False))
        elif h in KENDRA | KONA | {11}:
            f.append((f"house:{h}", .3, f"sits in the {_o(h)} house, a strong house (+0.30)", False))
        elif h == 2:
            f.append((f"house:{h}", .2, "sits in the 2nd house, money (+0.20)", False))
        elif h in (8, 12):
            f.append((f"house:{h}", -.3, f"sits in the {_o(h)} house, a hidden house (-0.30)", False))
        Sx, swhy = _capacity(p, d, r, v, lons)
        cap = (Sx - 1) * .5
        f.append(("capacity", cap, f"strength {Sx:.2f} ({swhy}) ({cap:+.2f})", False))
        s10 = SIGNS.index(va[p]["D10"]); h10 = (s10 - d10_asc) % 12 + 1
        dv, dw = _d10_dignity(p, s10)
        if dw:
            f.append((f"d10_sign:{s10}", dv / 2, dw + f" (no verse in our corpus, convention {dv / 2:+.2f})", True))
        if h10 in KENDRA | KONA | {11}:
            f.append((f"d10_house:{h10}", .1, f"{_o(h10)} house of the career chart (no verse in our corpus, convention +0.10)", True))
        elif h10 in (8, 12):
            f.append((f"d10_house:{h10}", -.1, f"{_o(h10)} house of the career chart (no verse in our corpus, convention -0.10)", True))
        k = set(sig.get(p, {}).get("strong", []))
        if k & {2, 10, 11, 6, 7}:
            f.append((f"kp:{sorted(k & {2, 6, 7, 10, 11})}", .2, f"KP: connects to work and income houses {sorted(k & {2, 6, 7, 10, 11})} (+0.20; KP school, no verse in our corpus, convention)", True))
        if p == navl:
            # part 3, review 1: the verse names a KIND of work, so it is no longer a +0.40 lift to every line carrying
            # this planet; it is shown as a combination naming its own domain (profession_combos.LIVELIHOOD), unscored
            # like every other combination. Kept as a 0-weight factor so the birth-time check still gates it.
            f.append((f"livelihood:{ref}", 0.0, f"Brihat Jataka 10.1-3: livelihood planet (navamsa lord of the 10th lord, counted from the {ref}); names a kind of work, not scored", True))
        if p in in10:
            f.append((f"in_10th_from:{ref}", .2, f"Hora Sara 22.1: sits in the 10th from the {ref}, so shapes livelihood (+0.20; the size of the lift is our convention)", True))
        if p == amk:
            f.append(("amatyakaraka", .2, "Jaimini: your career indicator (Amatyakaraka) (+0.20; Jaimini school, no verse in our corpus, convention)", True))
        nb = d.get("neecha_bhanga") or []
        out["_planets"][p] = {"factors": f, "house": h, "role": d["role"], "F": F, "contested": contested,
                              "debilitated": d.get("dignity") == "debilitated" and len(nb) < NB_MIN, "nb": len(nb),
                              "dignity": d.get("dignity"), "d10": va[p]["D10"], "d10_house": h10, "sign": int(lons[p] // 30)}
    return out


_RAW = {}


def _raw_cached(b, on):
    k = (b.year, b.month, b.day, b.hour, b.minute, b.second, b.tz_hours, b.lat, b.lon, b.true_node, on)
    if k not in _RAW:
        if len(_RAW) > 4096:
            _RAW.clear()
        _RAW[k] = _raw(b, on)
    return _RAW[k]


def _fitness(b, on, window):
    """Factors kept only when stable across -window/0/+window. Returns (fitness per planet, chart notes)."""
    mid = _raw_cached(b, on)
    side = [_raw_cached(shift(b, m), on) for m in (-window, window)] if window else []
    notes = []
    if any(s["_lagna"] != mid["_lagna"] for s in side):
        notes.append(f"the lagna changes within {window} minutes of the given time: every reading here depends on the exact birth time")
    pf = {}
    for p, d in mid["_planets"].items():
        why, dropped, w = [], [], 0.0
        for fid, val, txt, optional in d["factors"]:
            same = all(any(x[0] == fid for x in s["_planets"][p]["factors"]) for s in side)
            if optional and not same:
                dropped.append(txt.split(" (")[0]); continue
            w += val; why.append(txt)
        if p in NODE_DEBIL and d["sign"] == NODE_DEBIL[p]:
            why.append("one school counts this node weak in this sign (not scored)")
        if dropped:
            why.append(f"not used, changes within {window} min of the birth time: " + "; ".join(dropped))
        if d["dignity"] == "debilitated":
            why.append(f"debilitated, {d['nb']} cancellation condition(s); {NB_MIN} or more needed to count as cancelled")
        pf[p] = {"fit": round(w, 2), "why": why, "house": d["house"], "role": d["role"], "d10": d["d10"], "d10_house": d["d10_house"],
                 "debilitated": d["debilitated"], "contested": d["contested"], "dropped": dropped}
    return pf, notes


@lru_cache(maxsize=1)
def _baseline():
    try:
        x = json.load(open(BASELINE))
        from wealth import WEALTH_VERSION
        return x if x.get("version") == FORMULA_VERSION and x.get("wealth_version") == WEALTH_VERSION else None
    except Exception:  # noqa: BLE001
        return None


def planet_fitness(b: BirthData, on: str, window: int = TIME_WINDOW) -> dict:
    """One work-fitness number per planet ('fit', absolute) plus 'z' (against the same planet in random charts)."""
    pf, _ = _fitness(b, on, window)
    base = _baseline()
    for p, x in pf.items():
        m = base["planets"][p] if base else {"mean": 0.0, "sd": 1.0}
        x["z"] = round(_normal_score(x["fit"], m), 2)    # rank among random charts on the normal scale (part 3)
    return pf


def _normal_score(raw, lm):
    """Place raw among the random charts by rank and report it on the normal scale (rank 69% -> +0.5, 31% -> -0.5).
    Before 2026-12-19.7 this was (raw - mean) / sd; lines with skewed spreads (nursing_care, apparel_commission) then
    reached the top more often than their rank among random charts justified. Between cut points the rank is
    interpolated, and beyond the outermost cut points the line's own sd carries it on, so the score never flattens into
    ties (review finding: a step function tied unrelated lines at the cap)."""
    q = lm.get("q")
    if not q:
        return (raw - lm["mean"]) / lm["sd"]
    n = len(q) + 1                                   # q holds the cut points at j/n, j = 1..n-1
    nd = NormalDist()
    if raw <= q[0]:
        return nd.inv_cdf(1 / n) - (q[0] - raw) / lm["sd"]
    if raw >= q[-1]:
        return nd.inv_cdf(1 - 1 / n) + (raw - q[-1]) / lm["sd"]
    k = bisect.bisect_right(q, raw) - 1              # q[k] <= raw < q[k+1]
    lo, hi = q[k], q[k + 1]
    frac = (raw - lo) / (hi - lo) if hi > lo else 0.5
    return nd.inv_cdf((k + 1 + frac) / n)


def _failed(f):
    return f["debilitated"] or f["fit"] <= -.5


def _lines(pf, debt):
    base = _baseline()
    rows = []
    for key, en, hi, wts, stock, never in WORK:
        main = next(iter(wts))
        score = sum(pf[p]["fit"] * x for p, x in wts.items())
        raw = sum(pf[p]["z"] * x for p, x in wts.items())
        lm = base["lines"][key] if base else {"mean": 0.0, "sd": 1.0}
        rel = _normal_score(raw, lm)
        reasons, layer = [], "chart"
        verdict = "good" if rel >= .5 else "okay" if rel >= -.5 else "avoid"
        if verdict == "avoid":
            reasons.append(f"weaker for this chart than for most charts (relative score {rel:+.2f})")
        failed = [p for p, x in wts.items() if x >= .3 and _failed(pf[p])]
        if never:
            verdict, layer = "never", "policy"; reasons.append("never advised (house rule, not astrology: no speculation or lending advice)")
        elif failed:
            verdict = "avoid"
            for p in failed:
                reasons.append(("main planet " if p == main else "planet ") + p + (" is in its weakest sign without enough cancellation" if pf[p]["debilitated"] else " works clearly against you for work"))
        # Part 3: holding stock and needing capital belong to the WAY of working (work_model), not the occupation. They
        # demote the line only when every way of doing it holds stock / needs capital; otherwise they are model cautions.
        model_cautions = []
        leak = [p for p, x in wts.items() if x >= .4 and pf[p]["house"] == 12]
        stock_line = WM.only_stock(key)
        if leak and verdict != "never" and any(WM.holds_stock(key, m) for m in WM.models(key)):
            txt = "holding stock while " + " and ".join(leak) + (" sit" if len(leak) > 1 else " sits") + " in the 12th (outflow; interpretation)"
            if stock_line:
                verdict = "avoid"; reasons.append("needs " + txt[8:])
            else:
                model_cautions.append({"models": [m for m in WM.models(key) if WM.holds_stock(key, m)], "text": "avoid " + txt})
        weak = [p for p, x in wts.items() if x >= .2 and pf[p]["fit"] < 0 and p not in failed]
        if weak and verdict == "good":
            verdict = "okay"
        if weak and verdict in ("okay", "avoid"):
            reasons.append("weak part: " + ", ".join(weak))
        if verdict == "good" and pf[main]["contested"]:
            verdict = "okay"; reasons.append(f"main planet {main}: the two lordship readings disagree, so not rated above okay")
        if debt and any(WM.needs_capital(key, m) for m in WM.models(key)) and verdict in ("good", "okay"):
            if WM.only_capital(key):
                verdict, layer = "not now", "practical"; reasons.append("needs large capital or loans; not while debts are being cleared (from what you told us, not the chart)")
            else:
                model_cautions.append({"models": [m for m in WM.models(key) if WM.needs_capital(key, m)],
                                       "text": "not with own capital while debts are being cleared (from what you told us, not the chart)"})
        border = verdict in ("good", "okay", "avoid") and not failed and not (stock_line and leak) and (abs(rel - .5) < .15 or abs(rel + .5) < .15)
        fail = ("debilitated" if pf[main]["debilitated"] else "against" if _failed(pf[main]) else None)
        rows.append({"key": key, "en": en, "hi": hi, "planets": wts, "main": main, "stock": stock, "borderline": border,
                     "fail_main": fail, "failed": failed, "leak": leak if stock_line else [], "capital_block": verdict == "not now", "never": never,
                     "ways": WM.models(key), "model_fixed_by_title": WM.fixed_by_title(key), "model_cautions": model_cautions,
                     "weak_support": weak, "score": round(score, 2), "rel": round(rel, 2), "verdict": verdict, "layer": layer,
                     "reasons": reasons, "same_planets_as": TWINS[key],
                     # how this line fares on random charts (first place shared on ties; good; avoid): the line's own
                     # base rate, set by the catalogue and the rules, not by this chart
                     "base_rate": (base or {}).get("line_rates", {}).get(key), **META[key]})
    order = {"good": 0, "okay": 1, "not now": 2, "avoid": 3, "never": 4}
    # Lines with the same verdict and the same score (to two decimals) are tied: twins (same planets) always are. Before
    # 2026-12-19.7 the catalogue order broke the tie, so e.g. luxury_goods, events and performing_arts never came first
    # (apparel_stock, listed first, always did). Ties are now named ("tied_with") and listed by key, not catalogue order.
    rows.sort(key=lambda x: (order[x["verdict"]], -x["rel"], x["key"]))
    for x in rows:
        # any two lines with the same verdict and the same shown score are tied, same planets or not
        x["tied_with"] = [y["key"] for y in rows if y is not x and y["verdict"] == x["verdict"] and y["rel"] == x["rel"]]
    return rows


def top_group(rows, n=1):
    """Keys of the lines in the first n places, counting a tie as one place (the chart cannot separate tied lines)."""
    out, places = [], 0
    for x in rows:
        if x["key"] in out:
            continue
        places += 1
        if places > n:
            break
        out += [x["key"]] + x.get("tied_with", [])
    return out


def career_fit(b: BirthData, on: str, debt: bool = False, window: int = TIME_WINDOW) -> dict:
    check_latitude(b)
    pf = planet_fitness(b, on, window)
    _, notes = _fitness(b, on, window)
    rows = _lines(pf, debt)
    if window:   # verdict check at both ends of the window (each end with its own neighbours)
        ends = [{w["key"]: w["verdict"] for w in _lines(planet_fitness(shift(b, m), on, window), debt)} for m in (-window, window)]
        for w in rows:
            w["time_stable"] = all(e[w["key"]] == w["verdict"] for e in ends)
    top = [w for w in rows if w["verdict"] in ("good", "okay")][:5]
    gap = (top[0]["rel"] - top[1]["rel"]) if len(top) > 1 else None
    # multi-planet combinations from the texts (profession_combos.py): listed per line, never added to the score;
    # where a combination names a line the planet-by-planet reading rates "avoid", both are shown as a conflict
    from profession_combos import stable_combinations
    combo = stable_combinations(b, on, window) if window else stable_combinations(b, on, 0)
    # BJ 10.2-3 kind of livelihood: only when the livelihood factor survived the birth-time check (it uses the navamsa)
    from profession_combos import livelihood_item
    from evidence import ChartFacts
    import re as _re
    for p, x in pf.items():
        hit = next((t for t in x["why"] if t.startswith("Brihat Jataka 10.1-3: livelihood planet")), None)
        if hit:
            it = livelihood_item(ChartFacts(b, on), p, _re.search(r"counted from the (\w+)", hit).group(1))
            if it:
                combo = {**combo, "combinations": combo["combinations"] + [it]}
    for w in rows:
        named = [x for x in combo["combinations"] if w["key"] in x["lines"]]
        w["combos"] = [{"id": x["id"], "strength": x["strength"], "src": x["src"], "domains": x["domains"],
                        "layer": "verse condition classical; domain -> this line is our mapping (interpretation)"} for x in named]
        w["conflicts"] = []
        if w["verdict"] == "avoid" and any(x["strength"] == "full" for x in named):
            doms = sorted({d for x in named if x["strength"] == "full" for d in x["domains"]})
            w["conflicts"].append(f"a verse names {', '.join(d.replace('_', ' ') for d in doms)} for this chart and we map that to this work, "
                                  "but its planets read weak one by one: the combination and the planet reading disagree")
        if w["verdict"] == "good" and named and all(x["strength"] == "weakened" for x in named):
            w["conflicts"].append("rated good, but the combination we map to it has a debilitated or combust member")
    return {"planets": pf, "work": rows, "mode": work_mode(b, on, pf), "structure": work_structure(b, on, window),
            "combinations": combo, "time_margins": time_margins(b),
            "notes": notes + ([f"the top two lines are only {gap:.2f} apart: treat them as equal"] if gap is not None and gap < .3 else []),
            "baseline": "ok" if _baseline() else "missing or out of date: run tools/career_baseline.py (ranking not neutral)",
            "formula": FORMULA_VERSION,
            "method": "per planet: lordship (work meaning and BPHS 34 functional nature, read once), house, six-fold strength (holds dignity), "
                      "and only if stable at +-window min: D10 sign/house, KP, livelihood planet, Amatyakaraka; ranked against random charts; rules A-D",
            "status": "guidance, not a guarantee; predictive accuracy not established"}


def time_margins(b: BirthData) -> dict:
    """Minutes the birth time can move (earlier, later) before the lagna changes sign in D1, D2 (hora), D9 and D10.
    A factor that depends on a lagna with a margin under the check window is already dropped by the gate; this shows
    how close the others are, so a report can flag charts whose reading hangs on a few minutes (audit part 2).
    Display only: it gates nothing; accurate to about +-1 minute (shift() moves whole minutes). Each margin is found by secant steps on the real lagna (review 1: a single
    1-minute rate was off by minutes for D1 margins of an hour or more)."""
    lag = lambda m: vedic_chart(shift(b, m) if m else b)["lagna"]["longitude"]
    a0 = lag(0)
    out = {}
    for name, n in (("D1", 1), ("D2", 2), ("D9", 9), ("D10", 10)):
        span = 30.0 / n
        pos = a0 % span
        res = {}
        for key, target, sgn in (("earlier_min", pos, -1), ("later_min", span - pos, 1)):
            m, moved = 0.0, 0.0
            for _ in range(4):                        # secant on how far the lagna has moved after m minutes
                step = 1.0 if m == 0 else m
                r = (((lag(sgn * step) - a0) * sgn) % 360) / step or 0.25
                m = target / r
                moved = ((lag(sgn * m) - a0) * sgn) % 360
                if abs(moved - target) < 0.02:
                    break
            res[key] = round(m, 1)
        out[name] = res
    return out


def work_mode(b: BirthData, on: str, pf: dict) -> dict:
    """Kept for old callers: the running mahadasha (context only) and a partnership caution. See work_structure."""
    r = analyse(b, on)
    P = r["planets"]
    lord = {h: p for p, d in P.items() if p not in NODES for h in d["owns"]}
    l7 = lord[7]
    with7 = [p for p, d in P.items() if d["house"] == P[l7]["house"] and p != l7]
    md = None
    try:
        from chart import current_dasha
        md = current_dasha(vedic_chart(b)["vimshottari"], on)[0]
    except Exception:  # noqa: BLE001
        pass
    notes = []
    if md and 6 in P.get(md, {}).get("owns", []):
        notes.append({"code": "job", "planet": md, "en": f"the running main period is of {md}, the ruler of your 6th house (service). Timing context only: "
                      "no timing method in this engine has beaten chance on public data"})
    bad7 = [f"{p} debilitated alongside" for p in with7 if P[p].get("dignity") == "debilitated" and len(P[p].get("neecha_bhanga") or []) < NB_MIN] \
        + ([f"{l7} itself in house {P[l7]['house']}"] if P[l7]["house"] in (6, 8, 12) else [])
    if bad7:
        notes.append({"code": "no_partner", "planet": l7, "with": bad7, "en": f"the ruler of your 7th house (partners), {l7}, is held back "
                      f"({'; '.join(bad7)}): if you take partners, put every term in writing"})
    return {"mahadasha": md, "notes": notes}


STRUCT = ("employment", "own_practice", "partnership", "capital_business")


def structure_evidence(c: ChartFacts, w: dict | None = None) -> list:
    """Evidence for HOW to work, separate from WHAT work. w = wealth ratings (for the capital test)."""
    E, H, L = [], c.house, c.lord
    l1, l3, l6, l7, l10 = L(1), L(3), L(6), L(7), L(10)
    in10 = c.occupants(10)
    serv = [q for q in in10 if q in ("Sun", "Saturn", "Mars") and not any(c.aspects_sign(x, c.sign_of_house(10)) for x in c.benefic)]
    if serv:
        E.append(ev("st.bj23_17", "employment", 1, 2, "classical", "Brihat Jataka 23.17", f"{', '.join(serv)} in the 10th without a benefic aspect: works in service", fact="occ10"))
    if (H[l10] == 6 or H[l6] == 10) and l6 != l10:
        E.append(ev("st.link_6_10", "employment", 1, 1, "interpretation", "Uttara Kalamrita 5 (house 10 list)", "10th and 6th houses linked by their lords: work through service", fact="link6_10"))
    if H[l1] in KENDRA | KONA | {3, 11} and c.A[l1]["shadbala_ratio"] >= 1.0 and not c.uncancelled_debility(l1):
        E.append(ev("st.l1_strong", "own_practice", 1, 1, "interpretation", "Uttara Kalamrita 4.11", f"lagna lord {l1} strong and well placed: the self (1st) flourishes, read here as carrying own enterprise", fact="lord1@place"))
    elif H[l1] in DUSTHANA or c.uncancelled_debility(l1):
        E.append(ev("st.l1_strong", "own_practice", -1, 1, "interpretation", "Uttara Kalamrita 4.10", f"lagna lord {l1} in house {H[l1]} or debilitated: the self is held back, read here as own enterprise being harder", fact="lord1@place"))
    if (H[l10] == 1 or H[l1] == 10) and l1 != l10:
        E.append(ev("st.l1_l10", "own_practice", 1, 1, "interpretation", "BPHS 21.22", "lagna lord and 10th lord linked through the 1st/10th (the text says to judge the 10th by this relation): work carries your own name", fact="link1_10"))
    if H[l3] in KENDRA | KONA | {3, 11} and l3 != l1:
        E.append(ev("st.l3", "own_practice", 1, 1, "interpretation", "Uttara Kalamrita 4.11", f"3rd lord (own effort) {l3} well placed", fact="lord3@place"))
    ben7 = [q for q in c.benefic if q != l7 and (c.sign[q] == c.sign[l7] or c.aspects_sign(q, c.sign[l7]))]
    if H[l7] in KENDRA | KONA | {11} and ben7 and not c.uncancelled_debility(l7) and not c.combust_eff(l7):
        E.append(ev("st.l7", "partnership", 1, 1, "interpretation", "BPHS 18.4-5", f"7th lord {l7} well placed with benefic {', '.join(ben7)}: the text speaks of the spouse; read here for partners", fact="lord7@place"))
    elif H[l7] in DUSTHANA or c.uncancelled_debility(l7) or c.combust_eff(l7):
        E.append(ev("st.l7", "partnership", -1, 1, "interpretation", "BPHS 18.4-5", f"7th lord {l7} in house {H[l7]}, debilitated or combust: the text speaks of the spouse; read here for partners", fact="lord7@place"))
    m7 = [q for q in c.occupants(7) if q in c.malefic]
    if m7 and not [q for q in c.occupants(7) if q in c.benefic]:
        E.append(ev("st.mal7", "partnership", -1, 1, "interpretation", "BPHS 18.16", f"{', '.join(m7)} in the 7th without a benefic (text: spouse; read for partners)", fact="occ7"))
    if w and w.get("relative"):   # own capital puts savings at risk, so it borrows the wealth reading's PLACE among charts
        for d in ("retention", "protection", "debt_creation"):
            band_, _ = w["relative"][d]
            if band_ in ("typical", "no indication"):
                continue
            good = (band_ == "above most charts") != (d == "debt_creation")
            E.append(ev(f"st.cap_{d}", "capital_business", 1 if good else -1, 1, "interpretation", None,
                        f"wealth reading: {d.replace('_', ' ')} is {band_} (own capital and stock put savings at risk; "
                        f"this reuses the wealth evidence, it is not a new fact)", fact=f"wealth:{d}"))
    if w is not None and H[l7] in KENDRA | KONA | {11} and H[L(2)] not in DUSTHANA:
        E.append(ev("st.cap_trade", "capital_business", 1, 1, "interpretation", "Uttara Kalamrita 5 (house 7 list)", "7th lord (trade) and 2nd lord (capital) both clear of 6/8/12", fact="lord7+lord2@place"))
    return E


def work_structure(b: BirthData, on: str, window: int = TIME_WINDOW) -> dict:
    check_latitude(b)
    from wealth import wealth
    def one(bb):
        c = ChartFacts(bb, on)
        E = structure_evidence(c, wealth(bb, on, window=0))
        return {m: band([i for i in E if i["dim"] == m], "Supported", "Mixed", "Against") for m in STRUCT}, E
    rating, E = one(b)
    ends = [one(shift(b, m))[0] for m in (-window, window)] if window else []
    from wealth import relative
    base = _baseline()
    nets = {m: net([i for i in E if i["dim"] == m]) for m in STRUCT}
    rel = {m: relative(nets[m], base["structure"][m]) for m in STRUCT} if base and "structure" in base else None
    # order by position among random charts (each mode has a different number of rules, so raw nets are not comparable)
    ranked = sorted(STRUCT, key=lambda m: -(rel[m][1] if rel else nets[m]))
    # only a mode with net positive evidence can lead; absence of evidence is never a recommendation (review round 2)
    order = [m for m in ranked if nets[m] > 0]
    return {"ratings": rating, "relative": rel, "order": order, "all_ranked": ranked, "net": nets,
            "lead": order[0] if order else None, "no_clear_preference": not order, "evidence": {m: [i for i in E if i["dim"] == m] for m in STRUCT},
            "time_stable": {m: all(e[m] == rating[m] for e in ends) for m in STRUCT},
            "one_sided": {"employment": "has only rules in its favour: it can be Supported, Mixed or No indication, never Against"},
            "note": "How you work (job, own practice, partnership, own capital) is read separately from what work. "
                    "Real money gates (savings, debts, family consent, licences) decide any move; the chart does not."}


if __name__ == "__main__":
    import sys
    a = sys.argv[1:]
    y, m, d = map(int, a[0].split("-")); hh, mm = map(int, a[1].split(":"))
    b = BirthData(y, m, d, hh, mm, float(a[2]), float(a[3]), float(a[4]))
    print(json.dumps(career_fit(b, a[5] if len(a) > 5 else "2026-12-11", debt="--debt" in a), ensure_ascii=False, indent=1))
