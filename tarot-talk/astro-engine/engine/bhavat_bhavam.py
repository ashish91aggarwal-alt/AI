"""Relatives read from the client's own chart (bhavat bhavam: the relative's house is taken as their lagna and the
houses are counted again from it). Exposed as relations.derived_reading (relations.py holds the planet graph).

    derived_reading(b, relation, area="general", today=None) -> {
        "relation", "relation_key", "relation_house", "derived_lagna", "area", "care_only", "tentative", "lines", "data"}

Owner rule: a relative's health, marriage or children are never predicted; those areas return care-only lines
(and no house verdicts). Every reading notes that it comes from the client's chart and is tentative.
"""
from __future__ import annotations

import os
import re
import sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (HERE, os.path.join(HERE, "..", "rules")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from chart import BirthData, SIGNS, SIGN_LORD  # noqa: E402
import chart_facts as CF  # noqa: E402
from chart_facts import line, ordinal, hord, phi, shi, DIGNITY_EN, DIGNITY_HI  # noqa: E402

I = re.I
# key: (house from the client's lagna, karaka, English name, Hindi name, alias pattern) - BPHS bhava karakas; derived houses by bhavat bhavam
RELATIONS = {
    "mother": (4, "Moon", "mother", "माता", r"mother|\bmom\b|mummy|\bmaa\b|\bma\b|mata|amma|माँ|मां|माता|मम्मी"),
    "father": (9, "Sun", "father", "पिता", r"father|\bdad\b|daddy|papa|pita|pitaji|abba|पिता|पापा|बाबूजी"),
    "spouse": (7, "Venus", "spouse", "जीवनसाथी", r"spouse|husband|wife|partner|pati\b|patni|biwi|wife|पति|पत्नी|जीवनसाथी|शौहर"),
    "child": (5, "Jupiter", "child", "संतान", r"\bchild\b|children|\bkid|\bson\b|daughter|first child|beta\b|beti|bachch?a|bachche|santan|बेटा|बेटी|संतान|बच्च"),
    "second_child": (7, "Jupiter", "second child", "दूसरी संतान", r"second (child|son|daughter)|doosr[aie] (bachch?a|beta|beti)|दूसरी संतान"),
    "third_child": (9, "Jupiter", "third child", "तीसरी संतान", r"third (child|son|daughter)|teesr[aie] (bachch?a|beta|beti)"),
    "elder_sibling": (11, "Jupiter", "elder sibling", "बड़े भाई-बहन",
                      r"elder (brother|sister|sibling)|older (brother|sister|sibling)|big (brother|sister)|bade bhai|badi (behen|bahan|didi)|\bdidi\b|bhaiya|bada bhai|बड़े भाई|बड़ी बहन|दीदी|भैया"),
    "younger_sibling": (3, "Mars", "younger sibling", "छोटे भाई-बहन",
                        r"younger (brother|sister|sibling)|little (brother|sister)|chhot[aei] (bhai|behen|bahan)|brother|sister|sibling|\bbhai\b|behen|bahan|छोटे भाई|छोटी बहन|भाई|बहन"),
    "mother_in_law": (10, "Moon", "mother-in-law", "सास", r"mother[- ]in[- ]law|\bsaas\b|सास"),
    "father_in_law": (3, "Sun", "father-in-law", "ससुर", r"father[- ]in[- ]law|sasur|ससुर"),
    "spouse_sibling": (9, "Mars", "spouse's sibling", "जीवनसाथी के भाई-बहन", r"brother[- ]in[- ]law|sister[- ]in[- ]law|saala|sali|devar|nanad|jeth|देवर|ननद|साला|साली|जेठ"),
    "child_spouse": (11, "Venus", "son- or daughter-in-law", "दामाद/बहू", r"son[- ]in[- ]law|daughter[- ]in[- ]law|damad|bahu|दामाद|बहू"),
    "maternal_uncle": (6, "Mercury", "maternal uncle", "मामा", r"maternal uncle|\bmama\b|मामा"),
    "paternal_uncle": (11, "Jupiter", "paternal uncle", "चाचा/ताऊ", r"paternal uncle|chacha|tau\b|tauji|चाचा|ताऊ"),
    "paternal_grandfather": (5, "Sun", "paternal grandfather", "दादा", r"paternal grandfather|\bdada\b|dadaji|दादा"),
    "paternal_grandmother": (12, "Moon", "paternal grandmother", "दादी", r"paternal grandmother|\bdadi\b|दादी"),
    "maternal_grandfather": (12, "Sun", "maternal grandfather", "नाना", r"maternal grandfather|\bnana\b|nanaji|नाना"),
    "maternal_grandmother": (7, "Moon", "maternal grandmother", "नानी", r"maternal grandmother|\bnani\b|नानी"),
    "friend": (11, "Mercury", "friend", "मित्र", r"friend|dost|yaar|मित्र|दोस्त"),
    "boss": (10, "Sun", "boss", "बॉस", r"\bboss\b|manager|senior|employer|बॉस"),
    "business_partner": (7, "Mercury", "business partner", "व्यापारिक साझेदार", r"business partner|saajhedar|sajhedar|साझेदार"),
}
ORDER = ["second_child", "third_child", "mother_in_law", "father_in_law", "spouse_sibling", "child_spouse", "maternal_uncle", "paternal_uncle",
         "paternal_grandfather", "paternal_grandmother", "maternal_grandfather", "maternal_grandmother", "business_partner", "elder_sibling",
         "younger_sibling", "mother", "father", "spouse", "child", "friend", "boss"]       # specific names before the general ones
# area: (derived houses, English, Hindi, alias pattern)
AREAS = {
    "general": ([1], "general wellbeing and nature", "सामान्य स्वभाव", r"general|overall|nature|swabhav|kaisa|kaisi|life"),
    "career": ([10], "work and career", "काम और करियर", r"career|job|work|naukri|kaam|business|vyapar|profession|करियर|नौकरी|काम|व्यापार"),
    "money": ([2, 11], "money and gains", "धन और लाभ", r"money|wealth|finance|income|paisa|paise|dhan|kamai|पैसा|धन|आय"),
    "home": ([4], "home and property", "घर और संपत्ति", r"home|house|property|makan|ghar|zameen|घर|मकान|संपत्ति"),
    "education": ([4, 5], "studies", "पढ़ाई", r"education|study|studies|exam|padhai|पढ़ाई|शिक्षा|परीक्षा"),
    "travel": ([9, 12], "travel and abroad", "यात्रा और विदेश", r"travel|abroad|foreign|videsh|yatra|विदेश|यात्रा"),
}
CARE_AREAS = {
    "health": ("health", "स्वास्थ्य", r"health|sehat|tabiyat|bimar|ill|sick|hospital|surgery|स्वास्थ्य|सेहत|बीमार|तबीयत"),
    "marriage": ("marriage", "विवाह", r"marriage|shaadi|shadi|vivah|wedding|rishta|divorce|विवाह|शादी|रिश्ता"),
    "children": ("children", "संतान", r"children|pregnan|baby|santan|bachch?e|bachch?a|kids|conceive|संतान|बच्चे|गर्भ"),
    "longevity": ("life span", "आयु", r"longevity|life ?span|ayu\b|death|die|मृत्यु|आयु"),
}
CARE_LINES = {
    "health": ("Your {rel}'s health is not predicted from a chart. Keep regular check-ups with a doctor, spend unhurried time together and help with daily routines.",
               "आपके {rel_hi} के स्वास्थ्य की भविष्यवाणी कुंडली से नहीं की जाती। डॉक्टर से नियमित जाँच कराएँ, साथ में समय बिताएँ और रोज़ के कामों में हाथ बँटाएँ।"),
    "marriage": ("Your {rel}'s marriage is not predicted from your chart. Support their choices with patience; their own chart can be seen with an astrologer if they wish.",
                 "आपके {rel_hi} के विवाह की भविष्यवाणी आपकी कुंडली से नहीं की जाती। धैर्य से उनका साथ दें; चाहें तो उनकी अपनी कुंडली किसी ज्योतिषी को दिखाएँ।"),
    "children": ("Questions about your {rel}'s children are not predicted from a chart. Offer steady support, and for any medical question a doctor is the right guide.",
                 "आपके {rel_hi} की संतान से जुड़े प्रश्नों की भविष्यवाणी कुंडली से नहीं की जाती। स्थिर साथ दें; चिकित्सा प्रश्नों के लिए डॉक्टर से सलाह लें।"),
    "longevity": ("Life span is never read from a chart. Care, regular check-ups and time together matter most.",
                  "आयु कभी कुंडली से नहीं पढ़ी जाती। देखभाल, नियमित जाँच और साथ बिताया समय सबसे ज़रूरी है।"),
}


def relation_key(relation: str) -> str | None:
    r = (relation or "").strip().lower().replace(" ", "_")
    if r in RELATIONS:
        return r
    for k in ORDER:
        if re.search(RELATIONS[k][4], relation or "", I):
            return k
    return None


def area_key(area: str | None) -> tuple[str, bool]:
    a = (area or "general").strip().lower()
    if a in AREAS:
        return a, False
    if a in CARE_AREAS:
        return a, True
    for k, (_, _, rx) in CARE_AREAS.items():
        if re.search(rx, a, I):
            return k, True
    for k, (_, _, _, rx) in AREAS.items():
        if re.search(rx, a, I):
            return k, False
    return "general", False


def derived_house(rel_house: int, k: int) -> int:
    """the kth house counted from the relative's house (theirs = 1st), as a house of the client's chart"""
    return (rel_house - 1 + k - 1) % 12 + 1


def derived_reading(b: BirthData, relation: str, area: str | None = "general", today=None) -> dict:
    on = (today if isinstance(today, str) else (today or date.today()).isoformat())[:10]
    rk = relation_key(relation)
    ak, care = area_key(area)
    out = {"relation": relation, "relation_key": rk, "area": ak, "care_only": care, "tentative": True, "lines": [], "data": {}}
    L = out["lines"]
    if rk is None:
        L.append(line("Please name the relative (for example mother, father, spouse, child, elder or younger sibling).",
                      "कृपया रिश्ता बताएँ (जैसे माता, पिता, जीवनसाथी, संतान, बड़े या छोटे भाई-बहन)।", "bhavat_bhavam.RELATIONS (not matched)"))
        out.update(relation_house=None, derived_lagna=None)
        return out
    rh, karaka, rel_en, rel_hi, _ = RELATIONS[rk]
    c = CF.ctx(b, on)
    asc = c["asc"]
    lag_sign = (asc + rh - 1) % 12
    out["relation_house"] = rh
    out["derived_lagna"] = {"natal_house": rh, "sign": SIGNS[lag_sign]}
    note = line(f"This is read from your own chart (your {ordinal(rh)} house taken as your {rel_en}'s first house), so it is tentative; "
                f"their own birth chart is needed for a firm reading.",
                f"यह आपकी अपनी कुंडली से पढ़ा गया है (आपका {CF.hord_n(rh)} भाव आपके {rel_hi} का लग्न माना गया), इसलिए यह अनुमान है; "
                f"पक्का पठन उनकी अपनी कुंडली से होगा।", "BPHS bhavat bhavam (derived houses); owner rule: tentative")
    if care:
        en, hi = CARE_LINES[ak]
        L.append(line(en.format(rel=rel_en), hi.format(rel_hi=rel_hi), f"owner rule: no predictions in {CARE_AREAS[ak][0]} (care steps only)"))
        L.append(line(f"A simple daily prayer or a quiet wish for your {rel_en}'s wellbeing is a good support from your side.",
                      f"अपनी ओर से रोज़ एक छोटी प्रार्थना या {rel_hi} की भलाई की शुभकामना अच्छा सहारा है।", "care step (free)"))
        out["data"] = {"care_area": ak, "relation_house": rh, "derived_lagna_sign": SIGNS[lag_sign]}
        return out
    bb = CF.bhava_bala(b, on)["houses"]
    rank = sorted(bb, key=lambda h: -bb[h]["virupa"])
    houses = []
    L.append(line(f"For your {rel_en}, your {ordinal(rh)} house ({SIGNS[lag_sign]}) is taken as their first house.",
                  f"आपके {rel_hi} के लिए आपका {CF.hord_n(rh)} भाव ({shi(lag_sign)}) उनका लग्न माना जाता है।", "bhavat bhavam (BPHS)"))
    hs, an_en, an_hi, _ = AREAS[ak]
    for k in hs:
        nh = derived_house(rh, k)
        s = (asc + nh - 1) % 12
        lord = SIGN_LORD[s]
        lp = CF.planet_place(c, lord)
        occ = [p for p in CF.NINE if c["P"][p]["house"] == nh]
        lord_from_rel = (lp["house"] - rh) % 12 + 1
        pos = rank.index(nh) + 1
        houses.append({"derived_house": k, "natal_house": nh, "sign": SIGNS[s], "lord": lord, "lord_natal_house": lp["house"],
                       "lord_derived_house": lord_from_rel, "lord_dignity": lp["dignity"], "bhava_rupas": bb[nh]["rupas"],
                       "bhava_rank": pos, "occupants": occ})
        what = "their self and nature" if k == 1 else f"their {ordinal(k)} house"
        L.append(line(f"{an_en.capitalize()}: {what} is your {ordinal(nh)} house ({SIGNS[s]}), strength rank {pos} of 12; its lord {lord} is "
                      f"{DIGNITY_EN[lp['dignity']]}, in the {ordinal(lord_from_rel)} house from theirs.",
                      f"{an_hi}: उनका {'लग्न' if k == 1 else CF.hord_n(k) + ' भाव'} आपका {CF.hord_n(nh)} भाव ({shi(s)}) है, बल में 12 में {CF.hord_n(pos)}; "
                      f"इसके स्वामी {phi(lord)} {DIGNITY_HI[lp['dignity']]} हैं, उनके लग्न से {hord(lord_from_rel)} भाव में।",
                      "bhavat bhavam + classical.bhava_bala + classical_match.dignity_of"))
    kp = CF.planet_place(c, karaka)
    L.append(line(f"{karaka}, the natural signifier of {rel_en}, is in your {ordinal(kp['house'])} house, {DIGNITY_EN[kp['dignity']]}.",
                  f"{rel_hi} के कारक {phi(karaka)} आपके {hord(kp['house'])} भाव में, {DIGNITY_HI[kp['dignity']]} हैं।", "BPHS karakas + vedic_chart"))
    L.append(note)
    out["data"] = {"houses": houses, "karaka": {"planet": karaka, "house": kp["house"], "dignity": kp["dignity"]}}
    return out


if __name__ == "__main__":  # fictional sample
    _b = BirthData(1991, 7, 4, 14, 35, 5.5, 23.03, 72.58)
    for rel, ar in [("mother", "career"), ("papa", "money"), ("badi behen", "health"), ("bhai", "shaadi"), ("saas", "general"), ("beta", "padhai")]:
        r = derived_reading(_b, rel, ar, "2026-12-15")
        print(rel, ar, "->", r["relation_key"], r["area"], r["care_only"])
        for l_ in r["lines"]:
            print("   ", l_["en"], "|", l_["hi"])
