"""Which kinds of work fit a chart, which to avoid, and why: one verdict per line of work, checked the same way for all.

Every line of work is tied to the planets that signify it (Phaladeepika 5 and BPHS significations, modernised in
classical.PROFESSION); the first planet listed is the main one. Each planet gets one work-fitness number, each fact
counted once (independent review 2026-12-11):

  1. the houses it rules, read for work (maraka status is about longevity and is left out)
  2. the house it sits in (natural malefics do well in 3, 6, 11)
  3. its sign: debilitated (cancelled or not), exalted, own
  4. six-fold strength, at half weight
  5. career chart D10 at half weight (birth-time sensitive; its 6th is service, not penalised)
  6. KP: links to 2, 6, 7, 10, 11; the career cusp sub-lord is named
  7. Phaladeepika 5 livelihood planet and the Jaimini Amatyakaraka get a lift

Consistency rules (the owner's demand: no advice that contradicts itself):
  A. a planet "fails" when it is debilitated without cancellation or its fitness is -0.5 or lower; if any planet
     carrying 0.3 or more of a line of work fails, that work is avoided in every form: stock, commission, agency or job
  B. work that holds stock is judged more strictly: if its goods planet sits in the 12th (outflow), stock leaks
  C. speculation and lending are never advised (house rule), whatever the score
  D. work that needs large capital is "not now" while the person is clearing debts

The output is guidance for reflection, not a guarantee.
"""
from __future__ import annotations

from analysis import analyse
from chart import BirthData, vedic_chart, kp_chart
from vargas import all_vargas
import kp as KP

SIGNS = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]
EXALT = {"Sun": 0, "Moon": 1, "Mars": 9, "Mercury": 5, "Jupiter": 3, "Venus": 11, "Saturn": 6}
OWN = {"Sun": [4], "Moon": [3], "Mars": [0, 7], "Mercury": [2, 5], "Jupiter": [8, 11], "Venus": [1, 6], "Saturn": [9, 10]}

# (key, English name, Hindi name, {planet: weight}, holds_stock, never_advise)
WORK = [
    ("apparel_stock", "Clothes or fashion trade with stock", "कपड़े या फ़ैशन का स्टॉक वाला व्यापार", {"Venus": .6, "Moon": .4}, True, False),
    ("apparel_commission", "Clothes sourcing or commission agent", "कपड़ों की सोर्सिंग या कमीशन एजेंट", {"Venus": .6, "Mercury": .4}, False, False),
    ("luxury_goods", "Cosmetics, jewellery, luxury goods", "कॉस्मेटिक, ज्वेलरी, लग्ज़री सामान", {"Venus": 1.0}, True, False),
    ("events", "Events, weddings, hospitality", "इवेंट, शादी, हॉस्पिटैलिटी", {"Venus": .6, "Moon": .4}, False, False),
    ("food", "Food, dairy, restaurant", "खाना, डेयरी, रेस्टोरेंट", {"Moon": .6, "Venus": .4}, True, False),
    ("software", "Software development, coding", "सॉफ़्टवेयर, कोडिंग", {"Mercury": .5, "Ketu": .3, "Rahu": .2}, False, False),
    ("ai_services", "AI, automation and tech services for businesses", "व्यापारियों के लिए AI, ऑटोमेशन और टेक सर्विस", {"Mercury": .4, "Saturn": .3, "Rahu": .3}, False, False),
    ("digital_marketing", "Digital marketing, content, social media", "डिजिटल मार्केटिंग, कंटेंट, सोशल मीडिया", {"Mercury": .5, "Rahu": .3, "Moon": .2}, False, False),
    ("accounts", "Accounts, bookkeeping, GST and tax filing", "हिसाब-किताब, बुककीपिंग, GST और टैक्स फ़ाइलिंग", {"Mercury": .6, "Saturn": .4}, False, False),
    ("data_research", "Data analysis, research", "डेटा एनालिसिस, रिसर्च", {"Ketu": .4, "Mercury": .4, "Saturn": .2}, False, False),
    ("astro_tech", "Astrology reports and guidance (tech-run)", "ज्योतिष रिपोर्ट और गाइडेंस (टेक से)", {"Ketu": .4, "Mercury": .3, "Jupiter": .3}, False, False),
    ("teaching", "Teaching, coaching, training", "पढ़ाना, कोचिंग, ट्रेनिंग", {"Jupiter": .6, "Mercury": .4}, False, False),
    ("operations", "Operations, process and systems management", "ऑपरेशन्स, प्रोसेस और सिस्टम मैनेजमेंट", {"Saturn": .6, "Mercury": .4}, False, False),
    ("property_broker", "Property dealing or brokerage (no own stock)", "प्रॉपर्टी डीलिंग या ब्रोकरेज (अपना स्टॉक नहीं)", {"Saturn": .6, "Mars": .4}, False, False),
    ("construction_stock", "Construction or building material with stock", "कंस्ट्रक्शन या बिल्डिंग मटेरियल (स्टॉक के साथ)", {"Mars": .6, "Saturn": .4}, True, False),
    ("manufacturing", "Small manufacturing unit", "छोटी मैन्युफ़ैक्चरिंग यूनिट", {"Saturn": .7, "Mars": .3}, True, False),
    ("logistics", "Logistics, transport, courier", "लॉजिस्टिक्स, ट्रांसपोर्ट, कूरियर", {"Saturn": .5, "Moon": .3, "Rahu": .2}, False, False),
    ("travel", "Travel agency (online, commission)", "ट्रैवल एजेंसी (ऑनलाइन, कमीशन)", {"Moon": .5, "Rahu": .3, "Mercury": .2}, False, False),
    ("import_export", "Import-export with stock", "इम्पोर्ट-एक्सपोर्ट (स्टॉक के साथ)", {"Rahu": .5, "Moon": .3, "Mercury": .2}, True, False),
    ("engineering", "Engineering, machinery, hardware", "इंजीनियरिंग, मशीनरी, हार्डवेयर", {"Mars": .6, "Saturn": .4}, False, False),
    ("government", "Government or administration job", "सरकारी या प्रशासनिक नौकरी", {"Sun": .6, "Saturn": .2, "Moon": .2}, False, False),
    ("sales_job", "Sales or business development job", "सेल्स या बिज़नेस डेवलपमेंट की नौकरी", {"Mercury": .6, "Mars": .4}, False, False),
    ("agriculture", "Agriculture, farm produce", "खेती, कृषि उपज", {"Moon": .5, "Saturn": .5}, True, False),
    ("lending", "Lending money, finance on interest", "ब्याज पर पैसा देना, फ़ाइनेंस", {"Jupiter": .6, "Saturn": .4}, False, True),
    ("speculation", "Share, crypto or commodity trading", "शेयर, क्रिप्टो या कमोडिटी ट्रेडिंग", {"Rahu": .5, "Jupiter": .5}, False, True),
]


CAPITAL = {"apparel_stock", "luxury_goods", "food", "construction_stock", "manufacturing", "import_export", "agriculture"}


def _o(n):
    return str(n) + ("st" if n == 1 else "nd" if n == 2 else "rd" if n == 3 else "th")


def _d10_dignity(p, sign):
    if p in ("Rahu", "Ketu"):
        return 0.0, ""
    if sign == EXALT[p]:
        return .3, "exalted in the career chart"
    if sign == (EXALT[p] + 6) % 12:
        return -.3, "debilitated in the career chart"
    if sign in OWN[p]:
        return .3, "own sign in the career chart"
    return 0.0, ""


SIGN_LORD = ["Mars", "Venus", "Mercury", "Moon", "Sun", "Mercury", "Venus", "Mars", "Jupiter", "Saturn", "Saturn", "Jupiter"]
# what owning a house means for WORK (not longevity: maraka status is left out on purpose)
OWN_WORK = {1: .6, 5: .6, 9: .6, 10: .6, 4: .3, 7: .3, 2: .4, 11: .4, 3: 0, 6: 0, 8: -.4, 12: -.4}
NODE_DEBIL = {"Rahu": 8, "Ketu": 2}   # one school's view (Sagittarius / Gemini); flagged, not scored


def planet_fitness(b: BirthData, on: str) -> dict:
    """One work-fitness number per planet; each chart fact is counted once."""
    r = analyse(b, on)
    v = vedic_chart(b)
    asc = SIGNS.index(v["lagna"]["sign"])
    lons = {p["name"]: p["longitude"] for p in v["planets"]}
    lons["Asc"] = v["lagna"]["longitude"]
    va = all_vargas(lons)
    d10_asc = SIGNS.index(va["Asc"]["D10"])
    kpc = kp_chart(b)
    sig = KP.significations(kpc)
    sub10 = next(c["sub_lord"] for c in kpc["cusps"] if c["cusp"] == 10)
    lord10 = SIGN_LORD[(asc + 9) % 12]
    navl = SIGN_LORD[SIGNS.index(next(p for p in v["planets"] if p["name"] == lord10)["navamsa"])]   # Phaladeepika 5
    from jaimini import chara_karakas
    amk = next(k["planet"] for k in chara_karakas({k: x for k, x in lons.items() if k not in ("Ketu", "Asc")}) if k["karaka"] == "Amatyakaraka")
    out = {}
    for p, d in r["planets"].items():
        why, h = [], d["house"]
        if p in ("Rahu", "Ketu"):
            disp = SIGN_LORD[int(lons[p] // 30)]
            dh = [((i - asc) % 12) + 1 for i in range(12) if SIGN_LORD[i] == disp]
            own = .5 * max(-.6, min(1.0, sum(OWN_WORK[x] for x in dh)))
            why.append(f"node: acts through {disp}, the ruler of its sign ({own:+.2f})")
        else:
            own = max(-.6, min(1.0, sum(OWN_WORK[x] for x in d["owns"])))
            why.append(f"rules your {', '.join(_o(x) for x in d['owns'])} house ({own:+.2f} for work)")
        w = own
        if p in ("Sun", "Mars", "Saturn", "Rahu", "Ketu") and h in (3, 6, 11):
            w += .4; why.append(f"natural malefic in the {_o(h)} house, where it does well (+0.40)")
        elif h in (1, 4, 7, 10, 5, 9, 11):
            w += .3; why.append(f"sits in the {_o(h)} house, a strong house (+0.30)")
        elif h == 2:
            w += .2; why.append("sits in the 2nd house, money (+0.20)")
        elif h in (8, 12):
            w -= .3; why.append(f"sits in the {_o(h)} house, a hidden house (-0.30)")
        dg = d.get("dignity")
        if dg == "debilitated":
            if d.get("neecha_bhanga"):
                w -= .2; why.append("in its weakest sign, partly cancelled (-0.20)")
            else:
                w -= .5; why.append("in its weakest sign with no cancellation (-0.50)")
        elif dg == "exalted":
            w += .4; why.append("exalted (+0.40)")
        elif dg == "own":
            w += .3; why.append("in its own sign (+0.30)")
        if p in NODE_DEBIL and int(lons[p] // 30) == NODE_DEBIL[p]:
            why.append("one school counts this node weak in this sign (not scored)")
        w += (d["S"] - 1) * .5
        why.append(f"six-fold strength {d['S']:.2f} ({(d['S'] - 1) * .5:+.2f})")
        s10 = SIGNS.index(va[p]["D10"]); h10 = (s10 - d10_asc) % 12 + 1
        dv, dw = _d10_dignity(p, s10)
        if dw:
            w += dv / 2; why.append(dw + f" ({dv / 2:+.2f}; D10 is birth-time sensitive)")
        if h10 in (1, 4, 7, 10, 5, 9, 11):
            w += .1; why.append(f"{_o(h10)} house of the career chart (+0.10)")
        elif h10 in (8, 12):
            w -= .1; why.append(f"{_o(h10)} house of the career chart (-0.10)")
        k = set(sig.get(p, {}).get("strong", []))
        if k & {2, 10, 11, 6, 7}:
            w += .2; why.append(f"KP: connects to work and income houses {sorted(k & {2, 6, 7, 10, 11})} (+0.20)")
        if p == sub10:
            why.append("KP: it is the sub-lord of your career cusp, so it shapes the kind of work")
        if p == navl:
            w += .4; why.append("Phaladeepika: it is your livelihood planet (10th lord's navamsa ruler) (+0.40)")
        if p == amk:
            w += .2; why.append("Jaimini: your career indicator (Amatyakaraka) (+0.20)")
        out[p] = {"fit": round(w, 2), "why": why, "house": h, "role": d["role"], "d10": va[p]["D10"], "d10_house": h10,
                  "debilitated": dg == "debilitated" and not d.get("neecha_bhanga")}
    return out


def _failed(f):
    return f["debilitated"] or f["fit"] <= -.5


def career_fit(b: BirthData, on: str, debt: bool = False) -> dict:
    pf = planet_fitness(b, on)
    rows = []
    for key, en, hi, wts, stock, never in WORK:
        capital = key in CAPITAL
        main = next(iter(wts))                      # the first planet listed is the main one, by design
        score = sum(pf[p]["fit"] * x for p, x in wts.items())
        reasons = []
        verdict = "good" if score >= 1.2 else "okay" if score >= .5 else "avoid"
        failed = [p for p, x in wts.items() if x >= .3 and _failed(pf[p])]
        if never:
            verdict = "never"; reasons.append("never advised (house rule: no speculation or lending advice)")
        elif failed:                                 # rules A and A2: a failed planet with real weight blocks every form
            verdict = "avoid"
            for p in failed:
                reasons.append(("main planet " if p == main else "planet ") + p + (" is in its weakest sign with no cancellation" if pf[p]["debilitated"] else " works clearly against you for work"))
        leak = [p for p, x in wts.items() if x >= .4 and pf[p]["house"] == 12]
        if stock and leak and verdict != "never":    # rule B
            verdict = "avoid"; reasons.append("needs stock while " + " and ".join(leak) + (" sit" if len(leak) > 1 else " sits") + " in the 12th (outflow)")
        weak = [p for p, x in wts.items() if x >= .2 and pf[p]["fit"] < 0 and p not in failed]
        if weak and verdict == "good":
            verdict = "okay"
        if weak and verdict in ("okay", "avoid"):
            reasons.append("weak part: " + ", ".join(weak))
        if capital and debt and verdict in ("good", "okay"):   # rule D
            verdict = "not now"; reasons.append("needs large capital or loans; not while debts are being cleared")
        if verdict == "avoid" and not reasons:
            lo = min(wts, key=lambda p: pf[p]["fit"])
            reasons.append(f"overall weak for work in this chart (score {score:.2f}); weakest part {lo}")
        border = verdict in ("okay", "avoid") and not failed and not (stock and leak) and (abs(score - .5) < .1 or abs(score - 1.2) < .1)
        fail = ("debilitated" if pf[main]["debilitated"] else "against" if _failed(pf[main]) else None)
        rows.append({"key": key, "en": en, "hi": hi, "planets": wts, "main": main, "stock": stock, "borderline": border,
                     "fail_main": fail, "failed": failed, "leak": leak if stock else [], "capital_block": verdict == "not now", "never": never, "weak_support": weak,
                     "score": round(score, 2), "verdict": verdict, "reasons": reasons})
    order = {"good": 0, "okay": 1, "not now": 2, "avoid": 3, "never": 4}
    rows.sort(key=lambda x: (order[x["verdict"]], -x["score"]))
    return {"planets": pf, "work": rows, "mode": work_mode(b, on, pf),
            "method": "per planet: houses it rules (for work), house, sign, six-fold strength, D10 (half weight), KP, Phaladeepika livelihood planet, Jaimini Amatyakaraka; rules A-D in career_fit.py",
            "status": "guidance, not a guarantee"}


def work_mode(b: BirthData, on: str, pf: dict) -> dict:
    """Job or own business, partnership or alone: from the 6th, 7th and 10th and the running mahadasha."""
    r = analyse(b, on)
    P = r["planets"]
    lord = {h: p for p, d in P.items() if p not in ("Rahu", "Ketu") for h in d["owns"]}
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
        notes.append({"code": "job", "planet": md, "en": f"the running main period is of {md}, the ruler of your 6th house (service): salaried or retainer work pays more steadily now than your own risk"})
    bad7 = [p for p in with7 if P[p].get("dignity") == "debilitated"] + ([l7] if P[l7]["house"] in (6, 8, 12) else [])
    if bad7:
        notes.append({"code": "no_partner", "planet": l7, "with": bad7, "en": f"the ruler of your 7th house (partners), {l7}, sits with {', '.join(bad7)} in its weakest sign: avoid partnerships, or put every term in writing"})
    return {"mahadasha": md, "notes": notes}


if __name__ == "__main__":
    import json, sys
    a = sys.argv[1:]
    y, m, d = map(int, a[0].split("-")); hh, mm = map(int, a[1].split(":"))
    b = BirthData(y, m, d, hh, mm, float(a[2]), float(a[3]), float(a[4]))
    print(json.dumps(career_fit(b, a[5] if len(a) > 5 else "2026-12-11", debt="--debt" in a), ensure_ascii=False, indent=1))
