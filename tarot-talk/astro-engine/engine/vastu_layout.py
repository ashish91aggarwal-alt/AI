"""Text-based Vastu layout check (owner's ask, 16 Dec 2026): ayadi of a plot/house, the 32 outer door padas, plot shape,
slope, extended/cut corners, room zones, and one combined reading.

Sources are the corpus files read for this module (rules/corpus/mayamata.json, manasara.json, samarangana.json,
vishwakarma_prakash.json). Where the texts differ the engine uses Mayamata first and keeps the others as fallbacks
(registered in rules/variants.py: vastu_ayadi_house, vastu_house_star_owner, vastu_door_pada, vastu_round_plot,
vastu_toilet, vastu_stairs; older entries vastu_kitchen, vastu_bedroom, vastu_well).

    ayadi(length, breadth, unit="hasta", owner_nakshatra=None, variant="mayamata") -> dict
    entrance(facing, pada, variant="mayamata") -> dict          best_entrances(facing) -> list
    plot_check(shape, slope=None, extensions=None, cuts=None, ratio=None) -> dict
    room_check(rooms: dict) -> dict                             layout_reading(...) -> dict

Every client line is {"en", "hi", "src"}; "src" carries the verse reference (ask.py strips sources for clients).
Owner rules kept: no demolition or rebuilding advice, no costly rituals, and the texts' fear / death / disease results
are never in client lines; they stay in "astro" (astrologer-only) entries. These are tradition rules, not tested as
predictors.
"""
from __future__ import annotations

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (HERE, os.path.join(HERE, "..", "rules")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from chart import NAKSHATRAS, NAKSHATRAS_HI  # noqa: E402

# ------------------------------------------------------------------ safety
# words the texts use for bad results; client lines must never carry them
BAD_EN = re.compile(r"\b(death|die|dies|dead|disease\w*|illness|ill|sick\w*|fear\w*|theft|thie\w*|poverty|ruin\w*|destr\w*|harm\w*|"
                    r"widow\w*|curse\w*|danger\w*|misfortune|grief|sorrow|quarrel\w*|enem\w*|fire risk|loss of (son|kin|wealth)|"
                    r"demolish\w*|demolition|homa|havan|yagya|yajna|gold|gem\w*)\b", re.I)
BAD_HI = re.compile(r"मृत्यु(?!ंजय)|मौत|रोग|बीमारी|भय|डर|चोरी|गरीबी|नाश|विधवा|हानि|दुख|दुःख|शाप|खतरा|आग(?!्नेय|े)|तोड़|हवन|यज्ञ|रत्न|सोना")


def _line(en: str, hi: str, src: str) -> dict:
    if BAD_EN.search(en) or BAD_HI.search(hi):
        raise ValueError(f"fear/forbidden wording in a client line: {en} | {hi}")
    return {"en": en, "hi": hi, "src": src}


def _astro(en: str, src: str) -> dict:
    """Astrologer-only data (may hold the texts' harsh results); never shown to clients."""
    return {"en": en, "src": src, "client": False}


# ------------------------------------------------------------------ directions
DIR_EN = {"N": "North", "NNE": "North of North-East", "NE": "North-East", "ENE": "East of North-East", "E": "East",
          "ESE": "East of South-East", "SE": "South-East", "SSE": "South of South-East", "S": "South",
          "SSW": "South of South-West", "SW": "South-West", "WSW": "West of South-West", "W": "West",
          "WNW": "West of North-West", "NW": "North-West", "NNW": "North of North-West", "C": "centre (Brahmasthana)"}
DIR_HI = {"N": "उत्तर", "NNE": "उत्तर और ईशान के बीच", "NE": "उत्तर-पूर्व (ईशान)", "ENE": "पूर्व और ईशान के बीच", "E": "पूर्व",
          "ESE": "पूर्व और आग्नेय के बीच", "SE": "दक्षिण-पूर्व (आग्नेय)", "SSE": "दक्षिण और आग्नेय के बीच", "S": "दक्षिण",
          "SSW": "दक्षिण और नैऋत्य के बीच", "SW": "दक्षिण-पश्चिम (नैऋत्य)", "WSW": "पश्चिम और नैऋत्य के बीच", "W": "पश्चिम",
          "WNW": "पश्चिम और वायव्य के बीच", "NW": "उत्तर-पश्चिम (वायव्य)", "NNW": "उत्तर और वायव्य के बीच", "C": "मध्य (ब्रह्मस्थान)"}
_DIR_WORDS = {"north": "N", "east": "E", "south": "S", "west": "W", "northeast": "NE", "southeast": "SE", "southwest": "SW",
              "northwest": "NW", "centre": "C", "center": "C", "middle": "C", "brahmasthana": "C", "brahmasthan": "C",
              "ishan": "NE", "ishanya": "NE", "agneya": "SE", "agni": "SE", "nairitya": "SW", "nairutya": "SW", "nirriti": "SW",
              "vayavya": "NW", "vayu": "NW", "uttar": "N", "purv": "E", "purva": "E", "dakshin": "S", "dakshina": "S",
              "paschim": "W", "pashchim": "W", "madhya": "C",
              "उत्तर": "N", "पूर्व": "E", "दक्षिण": "S", "पश्चिम": "W", "ईशान": "NE", "आग्नेय": "SE", "नैऋत्य": "SW", "वायव्य": "NW",
              "मध्य": "C", "ब्रह्मस्थान": "C"}


def norm_dir(d) -> str:
    """'north-east', 'NE', 'ishan', 'ईशान', 'centre' ... -> zone code (8 main, 8 in-between, or C)."""
    s = str(d).strip()
    if s.upper() in DIR_EN:
        return s.upper()
    k = re.sub(r"[\s\-_()]", "", s.lower())
    if k in _DIR_WORDS:
        return _DIR_WORDS[k]
    raise ValueError(f"unknown direction {d!r}")


def _main_of(code: str) -> str:
    """16-zone code -> nearest of the 8 main directions it touches first (NNE -> N, ENE -> E ...)."""
    return {"NNE": "N", "ENE": "E", "ESE": "E", "SSE": "S", "SSW": "S", "WSW": "W", "WNW": "W", "NNW": "N"}.get(code, code)


# ------------------------------------------------------------------ 1. ayadi
HASTA_PER = {"hasta": 1.0, "ft": 1 / 1.5, "feet": 1 / 1.5, "m": 1 / 0.4572}   # 1 hasta = 24 angulas, taken as 18 in (0.4572 m)
YONI = [("Dhvaja", "ध्वज", "E"), ("Dhuma", "धूम", "SE"), ("Simha", "सिंह", "S"), ("Shvana", "श्वान", "SW"),
        ("Vrisha", "वृष", "W"), ("Khara", "खर", "NW"), ("Gaja", "गज", "N"), ("Kaka", "काक", "NE")]   # 1..8; odd ones good
VARA = [("Sunday", "रविवार"), ("Monday", "सोमवार"), ("Tuesday", "मंगलवार"), ("Wednesday", "बुधवार"), ("Thursday", "गुरुवार"),
        ("Friday", "शुक्रवार"), ("Saturday", "शनिवार")]
GOOD_VARA = {"Monday", "Wednesday", "Thursday", "Friday"}                          # Manasara 9.81-85
TITHI = [("Pratipada", "प्रतिपदा"), ("Dvitiya", "द्वितीया"), ("Tritiya", "तृतीया"), ("Chaturthi", "चतुर्थी"), ("Panchami", "पंचमी"),
         ("Shashthi", "षष्ठी"), ("Saptami", "सप्तमी"), ("Ashtami", "अष्टमी"), ("Navami", "नवमी"), ("Dashami", "दशमी"),
         ("Ekadashi", "एकादशी"), ("Dvadashi", "द्वादशी"), ("Trayodashi", "त्रयोदशी"), ("Chaturdashi", "चतुर्दशी")]

SRC = {
    "mm_house": "Mayamata 26.206-210 (house: yoni from width, star, income and debt from length, tithi and weekday from perimeter)",
    "mm_village": "Mayamata 9.20-23 (sum of width and length)",
    "mm_objects": "Mayamata 32.24 (amsha x4 /9, weekday x9 /7)",
    "mm_yoni_good": "Mayamata 9.22a, 26.206-207a (Dhvaja, Simha, Vrisha, Gaja good)",
    "mm_aya": "Mayamata 26.208, 9.24 (income more than expense is good)",
    "mm_star_owner": "Mayamata 26.211 (house star should agree with the owner's star)",
    "mm_adjust": "Mayamata 9.18-19; Manasara 9.10-14 (add or remove a unit so the measure falls on good results)",
    "ms": "Manasara 9.68-73, 35.395-398",
    "ms_vara": "Manasara 9.81-85 (Monday, Wednesday, Thursday, Friday good)",
    "ms_tithi": "Manasara 9.86-89 (avoid Amavasya, Ashtami, Navami; amsha: all but the 8th good)",
    "ms_star": "Manasara 9.78-80 (odd star count good, even not)",
    "sam_tara": "Samarangana 26 (tara from the owner's star: 3, 5, 7 avoided; 1, 2, 8 middling; others good)",
    "sam_six": "Samarangana 26 (six limbs: four good very auspicious, three good, fewer not; expense never equal to or above income)",
    "vp": "Vishwakarma Prakash 2.66-67 (area times 9, 9, 6, 8, 3, 8, 8, 4, 8 over 8, 7, 9, 12, 8, 27, 15, 27, 120)",
    "vp_range": "Vishwakarma Prakash 2.92 (aya checks for houses 11 to 32 hastas long)",
}


def _r(x: int, d: int) -> int:
    """Remainder counted 1..d (a zero remainder is the full count d)."""
    return x % d or d


def _nak_index(n) -> int:
    """Owner nakshatra (1-27, English or Hindi name, common spellings) -> 0-26."""
    if isinstance(n, int):
        if 1 <= n <= 27:
            return n - 1
        raise ValueError("nakshatra number must be 1-27")
    s = str(n).strip()
    if s in NAKSHATRAS_HI:
        return NAKSHATRAS_HI.index(s)
    k = re.sub(r"[^a-z]", "", s.lower())
    k = k.replace("v", "w").replace("oo", "u").replace("th", "t").replace("sh", "s").replace("aa", "a")
    for i, name in enumerate(NAKSHATRAS):
        m = re.sub(r"[^a-z]", "", name.lower()).replace("v", "w").replace("oo", "u").replace("th", "t").replace("sh", "s")
        if k == m or (len(k) >= 4 and m.startswith(k)):
            return i
    alias = {"swati": 14, "swat": 14, "satabisak": 23, "jyesta": 17, "jesta": 17, "mul": 18, "purwasada": 19, "uttarasada": 20,
             "srawan": 21, "srawana": 21, "danista": 22, "dhanista": 22, "purwabadra": 24, "uttarabadra": 25, "aswini": 0, "asleşa": 8}
    if k in alias:
        return alias[k]
    raise ValueError(f"unknown nakshatra {n!r}")


def to_hasta(x: float, unit: str = "hasta") -> int:
    u = unit.lower()
    if u not in HASTA_PER:
        raise ValueError("unit must be hasta, ft or m")
    return max(1, int(round(x * HASTA_PER[u])))


def _tithi_name(r30: int) -> tuple:
    if r30 == 15:
        return ("Purnima", "पूर्णिमा")
    if r30 == 30:
        return ("Amavasya", "अमावस्या")
    en, hi = TITHI[(r30 - 1) % 15]
    return (("Shukla " if r30 < 15 else "Krishna ") + en, ("शुक्ल " if r30 < 15 else "कृष्ण ") + hi)


def _raw(L: int, B: int, variant: str) -> dict:
    """Remainders per text. Returns item -> (value, formula, src)."""
    P, S, A = 2 * (L + B), L + B, L * B
    if variant == "mayamata":
        return {"aya": (_r(L * 8, 12), "length x8 /12", SRC["mm_house"]), "vyaya": (_r(L * 9, 10), "length x9 /10", SRC["mm_house"]),
                "yoni": (_r(B * 3, 8), "width x3 /8", SRC["mm_house"]), "nakshatra": (_r(L * 8, 27), "length x8 /27", SRC["mm_house"]),
                "vara": (_r(P * 9, 7), "perimeter x9 /7", SRC["mm_house"] + "; " + SRC["mm_objects"]),
                "tithi": (_r(P * 9, 30), "perimeter x9 /30", SRC["mm_house"]),
                "amsha": (_r(S * 4, 9), "(length+width) x4 /9", SRC["mm_objects"] + "; base as in " + SRC["mm_village"])}
    if variant == "mayamata_village":
        f = lambda m, d: (_r(S * m, d), f"(length+width) x{m} /{d}", SRC["mm_village"])
        return {"aya": f(8, 12), "vyaya": f(9, 10), "yoni": f(3, 8), "nakshatra": f(8, 27), "vara": f(9, 7), "tithi": f(9, 30), "amsha": f(4, 9)}
    if variant == "manasara":
        return {"aya": (_r(L * 8, 12), "length x8 /12", SRC["ms"]), "vyaya": (_r(B * 9, 10), "width x9 /10", SRC["ms"]),
                "yoni": (_r(B * 3, 8), "width x3 /8", SRC["ms"]), "nakshatra": (_r(L * 8, 27), "length x8 /27", SRC["ms"]),
                "vara": (_r(P * 9, 7), "perimeter x9 /7", SRC["ms"]), "tithi": (_r(P * 9, 30), "perimeter x9 /30", SRC["ms"]),
                "amsha": (_r(S * 4, 9), "(length+width) x4 /9", SRC["mm_objects"])}
    if variant == "vishwakarma":
        f = lambda m, d: (_r(A * m, d), f"area x{m} /{d}", SRC["vp"])
        return {"yoni": f(9, 8), "vara": f(9, 7), "amsha": f(6, 9), "aya": f(8, 12), "vyaya": f(3, 8), "nakshatra": f(8, 27),
                "tithi15": f(8, 15), "yoga": f(4, 27), "ayu": f(8, 120)}
    raise ValueError("variant must be mayamata, mayamata_village, manasara or vishwakarma")


def ayadi(length: float, breadth: float, unit: str = "hasta", owner_nakshatra=None, variant: str = "mayamata") -> dict:
    """Aya, vyaya, yoni (direction), nakshatra, vara, tithi and amsha of a plot or house, with a verdict per item and overall.
    length = the longer side, breadth = the width; both rounded to whole hastas (texts count in whole units)."""
    L, B = to_hasta(length, unit), to_hasta(breadth, unit)
    if B > L:
        L, B = B, L
    raw = _raw(L, B, variant)
    items, client, astro, notes = {}, [], [], []
    notes.append(f"Measures used: length {L}, width {B} hasta (1 hasta taken as 18 inches / 0.4572 m; the texts allow the working "
                 f"cubit or the owner's own cubit, Samarangana 26).")
    if not 11 <= L <= 32:
        notes.append(f"Length {L} hasta is outside 11-32 hasta, the range {SRC['vp_range']} gives for aya checks; read as indicative.")
    if variant == "mayamata" and _r(L * 8, 12) == 12:
        notes.append("A zero remainder is counted as the full divisor (aya 12, vyaya 10, star Revati, tithi Amavasya); Manasara 9.75 "
                     "reads no remainder in aya and vyaya as good.")

    # aya / vyaya
    aya, aya_f, aya_s = raw["aya"]
    vy, vy_f, vy_s = raw["vyaya"]
    ok = aya > vy
    items["aya_vyaya"] = {"aya": aya, "vyaya": vy, "formula": f"aya {aya_f}, vyaya {vy_f}", "good": ok,
                          "verdict": "good" if ok else "not_good", "src": aya_s + "; " + SRC["mm_aya"]}
    client.append(_line(f"Income (aya) {aya} against expense (vyaya) {vy}: " + ("income is higher, which the texts call good."
                        if ok else "expense is not lower than income, which the texts do not prefer."),
                        f"आय {aya} और व्यय {vy}: " + ("आय अधिक है, ग्रंथ इसे शुभ मानते हैं।" if ok else "व्यय आय से कम नहीं है, ग्रंथ इसे पसंद नहीं करते।"),
                        aya_s + "; " + SRC["mm_aya"]))
    if variant != "vishwakarma" and aya == vy:
        astro.append(_astro("Income equal to expense: Samarangana 26 says expense must never equal income.", SRC["sam_six"]))

    # yoni
    y, y_f, y_s = raw["yoni"]
    yn, yh, yd = YONI[y - 1]
    ok = y % 2 == 1
    items["yoni"] = {"n": y, "name": yn, "direction": yd, "formula": y_f, "good": ok, "verdict": "good" if ok else "not_good",
                     "src": y_s + "; " + SRC["mm_yoni_good"] + "; directions Vishwakarma Prakash 2.49-52"}
    client.append(_line(f"Yoni {y}: {yn} ({DIR_EN[yd]} yoni). " + ("It is one of the four yonis the texts call good (Dhvaja, Simha, Vrisha, Gaja)."
                        if ok else "It is not among the four yonis the texts prefer (Dhvaja, Simha, Vrisha, Gaja)."),
                        f"योनि {y}: {yh} ({DIR_HI[yd]} की योनि)। " + ("यह ग्रंथों की चार शुभ योनियों (ध्वज, सिंह, वृष, गज) में है।"
                        if ok else "यह ग्रंथों की चार शुभ योनियों (ध्वज, सिंह, वृष, गज) में नहीं है।"),
                        items["yoni"]["src"]))

    # nakshatra
    n, n_f, n_s = raw["nakshatra"]
    star = {"n": n, "name": NAKSHATRAS[n - 1], "name_hi": NAKSHATRAS_HI[n - 1], "formula": n_f}
    if owner_nakshatra is not None:
        o = _nak_index(owner_nakshatra)
        count = (n - 1 - o) % 27 + 1
        tara = (count - 1) % 9 + 1
        verdict = "good" if tara in (4, 6, 9) else ("middling" if tara in (1, 2, 8) else "not_good")
        star.update(owner=NAKSHATRAS[o], tara=tara, verdict=verdict, good=verdict == "good",
                    src=n_s + "; " + SRC["mm_star_owner"] + "; " + SRC["sam_tara"])
        word = {"good": ("a good tara", "शुभ तारा"), "middling": ("a middling tara", "मध्यम तारा"),
                "not_good": ("a tara the texts avoid", "ऐसी तारा जिसे ग्रंथ टालते हैं")}[verdict]
        client.append(_line(f"House star {star['name']}; counted from the owner's star {NAKSHATRAS[o]} it is tara {tara}, {word[0]}.",
                            f"भवन नक्षत्र {star['name_hi']}; स्वामी के नक्षत्र {NAKSHATRAS_HI[o]} से गिनने पर तारा {tara} आती है, यह {word[1]} है।",
                            star["src"]))
        if count == 1:
            astro.append(_astro("House star equals the owner's star: Vishwakarma Prakash 2.82-84 calls this ruinous; Mayamata 26.211 "
                                "calls agreement good. Texts conflict; judge in person.", "Vishwakarma Prakash 2.82-84; Mayamata 26.211"))
    else:
        ok = n % 2 == 1
        star.update(verdict="good" if ok else "not_good", good=ok, src=n_s + "; " + SRC["ms_star"] + " (fallback: no owner star given)")
        client.append(_line(f"House star {star['name']} (count {n}); " + ("an odd count, which Manasara calls good."
                            if ok else "an even count, which Manasara does not prefer.") + " Give the owner's birth star for the fuller check.",
                            f"भवन नक्षत्र {star['name_hi']} (गिनती {n}); " + ("विषम गिनती, मानसार इसे शुभ कहता है।" if ok
                            else "सम गिनती, मानसार इसे पसंद नहीं करता।") + " पूरी जाँच के लिए स्वामी का जन्म नक्षत्र दें।", star["src"]))
    items["nakshatra"] = star

    # vara
    v, v_f, v_s = raw["vara"]
    ven, vhi = VARA[v - 1]
    ok = ven in GOOD_VARA
    items["vara"] = {"n": v, "name": ven, "formula": v_f, "good": ok, "verdict": "good" if ok else "not_good", "src": v_s + "; " + SRC["ms_vara"]}
    client.append(_line(f"Weekday of the measure: {ven}" + (", one of the good days (Monday, Wednesday, Thursday, Friday)." if ok
                        else ", not one of the good days (Monday, Wednesday, Thursday, Friday)."),
                        f"माप का वार: {vhi}" + (", यह शुभ वारों (सोम, बुध, गुरु, शुक्र) में है।" if ok else ", यह शुभ वारों (सोम, बुध, गुरु, शुक्र) में नहीं है।"),
                        items["vara"]["src"]))

    # tithi
    if "tithi" in raw:
        t, t_f, t_s = raw["tithi"]
        ten, thi = _tithi_name(t)
        ok = t not in (8, 9, 23, 24, 30)
        items["tithi"] = {"n": t, "name": ten, "formula": t_f, "good": ok, "verdict": "good" if ok else "not_good",
                          "src": t_s + "; " + SRC["ms_tithi"]}
    else:                                   # Vishwakarma Prakash: tithi out of 15, paksha not named
        t, t_f, t_s = raw["tithi15"]
        ten, thi = ("Purnima or Amavasya", "पूर्णिमा या अमावस्या") if t == 15 else TITHI[t - 1]
        ok = None if t == 15 else t not in (8, 9)
        items["tithi"] = {"n": t, "name": ten, "formula": t_f, "good": ok, "verdict": {None: "unclear", True: "good", False: "not_good"}[ok],
                          "src": t_s + "; " + SRC["ms_tithi"]}
    client.append(_line(f"Tithi of the measure: {ten}" + {True: ", not one of the tithis the texts avoid.", False: ", one of the tithis the texts avoid (Ashtami, Navami, Amavasya).",
                        None: "; the text does not say which half of the month, so it is left open."}[ok],
                        f"माप की तिथि: {thi}" + {True: ", यह ग्रंथों की टाली जाने वाली तिथियों में नहीं है।", False: ", यह ग्रंथों की टाली जाने वाली तिथियों (अष्टमी, नवमी, अमावस्या) में है।",
                        None: "; ग्रंथ पक्ष नहीं बताता, इसलिए इसे खुला छोड़ा गया है।"}[ok], items["tithi"]["src"]))

    # amsha
    a, a_f, a_s = raw["amsha"]
    ok = a != 8
    items["amsha"] = {"n": a, "formula": a_f, "good": ok, "verdict": "good" if ok else "not_good", "src": a_s + "; " + SRC["ms_tithi"]}
    client.append(_line(f"Amsha {a} of 9: " + ("good (only the 8th is avoided)." if ok else "the 8th, the one amsha the text avoids."),
                        f"अंश 9 में से {a}: " + ("शुभ (केवल आठवाँ टाला जाता है)।" if ok else "आठवाँ, जिसे ग्रंथ टालता है।"), items["amsha"]["src"]))

    if variant == "vishwakarma":
        items["yoga"] = {"n": raw["yoga"][0], "formula": raw["yoga"][1], "src": SRC["vp"]}
        astro.append(_astro(f"Ayu (life of the house) remainder {raw['ayu'][0]} of 120; Vishwakarma Prakash lists it, kept off client text.", SRC["vp"]))

    judged = [k for k in ("aya_vyaya", "yoni", "nakshatra", "vara", "tithi", "amsha") if items[k].get("good") is not None]
    good = sum(1 for k in judged if items[k]["good"])
    if good == len(judged):
        overall = "good"
    elif good >= 4 and items["aya_vyaya"]["good"]:
        overall = "good"
    elif good >= 3:
        overall = "fair"
    else:
        overall = "adjust"
    word = {"good": ("The measure reads well", "माप शुभ बैठता है"), "fair": ("The measure reads fair", "माप ठीक-ठाक बैठता है"),
            "adjust": ("The measure meets few of the checks", "माप कम जाँचों पर खरा उतरता है")}[overall]
    client.append(_line(f"{word[0]}: {good} of {len(judged)} checks are good.", f"{word[1]}: {len(judged)} में से {good} जाँचें शुभ हैं।",
                        SRC["sam_six"] + "; " + SRC["mm_adjust"]))
    return {"variant": variant, "length_hasta": L, "breadth_hasta": B, "perimeter_hasta": 2 * (L + B), "area_sq_hasta": L * B,
            "items": items, "good_count": good, "judged": len(judged), "overall": overall, "client": client, "astro": astro, "notes": notes}


def suggest_measure(length: float, breadth: float, unit: str = "hasta", owner_nakshatra=None, reach: int = 2) -> list:
    """Planning stage only: nearby whole-hasta sizes (within `reach`) that read better. Mayamata 9.18-19 and Manasara 9.10-14
    allow adding or removing a unit so the measure falls on good results; never a reason to rebuild."""
    L, B = to_hasta(length, unit), to_hasta(breadth, unit)
    out = []
    for dl in range(-reach, reach + 1):
        for db in range(-reach, reach + 1):
            l, b = L + dl, B + db
            if b < 1 or l < 1:
                continue
            r = ayadi(l, b, "hasta", owner_nakshatra)
            out.append({"length_hasta": max(l, b), "breadth_hasta": min(l, b), "good_count": r["good_count"], "overall": r["overall"],
                        "change": abs(dl) + abs(db), "aya_good": r["items"]["aya_vyaya"]["good"]})
    out.sort(key=lambda x: (-x["good_count"], -x["aya_good"], x["change"]))
    return out[:5]


# ------------------------------------------------------------------ 2. entrance (32 outer padas)
# Samarangana 11 (81-grid outer ring, from the north-east clockwise); each side numbered 1-8 starting at the corner where it
# begins going clockwise: E1 next to NE ... E8 next to SE; S1 next to SE ... S8 next to SW; W1 next to SW ... W8 next to NW;
# N1 next to NW ... N8 next to NE. (Some printed charts number a side the other way; check the names.)
PADAS = {
    "E": ["Isha (Shikhi)", "Parjanya", "Jayanta", "Mahendra (Indra)", "Surya", "Satya", "Bhrisha", "Antariksha"],
    "S": ["Agni (Anila)", "Pusha", "Vitatha", "Grihakshata", "Yama", "Gandharva", "Bhringaraja", "Mriga"],
    "W": ["Pitri", "Dauvarika", "Sugriva", "Pushpadanta (Kusuma)", "Varuna", "Asura", "Shosha", "Roga"],
    "N": ["Vayu", "Naga", "Mukhya", "Bhallata", "Soma", "Bhujaga", "Aditi", "Diti"],
}
PADAS_SRC = "Samarangana 11 (outer ring of the 81-square grid); Vishwakarma Prakash 5.53-63"
MAIN_DOOR = {"mayamata": {"E": 4, "S": 4, "W": 4, "N": 4},            # Mayamata 30.44-46, 27.132, 9.57-59
             "manasara": {"E": 4, "S": 4, "W": 4, "N": 3},            # Manasara 36.66-68 (north on Mukhya)
             "samarangana": {"E": 4, "S": 4, "W": 4, "N": 4}}         # Samarangana 39.15 (south also Gandharva)
MAIN_SRC = {"mayamata": "Mayamata 30.44-46, 27.132 (Mahendra, Grihakshata/Rakshasa, Pushpadanta, Bhallata)",
            "manasara": "Manasara 36.66-68, 38.15-33 (Mahendra, Grihakshata, Pushpadanta, Mukhya; Bhallata also for the north)",
            "samarangana": "Samarangana 24, 39.15 (Mahendra, Grihakshata or Gandharva, Pushpadanta, Bhallata)"}
EXTRA_MAIN = {"samarangana": {"S": [6]}, "manasara": {"N": [4]}}
SIDE_DOOR = {"E": [2, 7], "S": [2, 7], "W": [2, 7], "N": [2, 7]}       # Mayamata 30.51-52 (Parjanya, Bhrisha, Pusha, Bhringaraja,
SIDE_SRC = "Mayamata 30.51-52 (side doors on Parjanya, Bhrisha, Pusha, Bhringaraja, Dauvarika, Shosha, Naga, Aditi)"  # Dauvarika, Shosha, Naga, Aditi)
# Vishwakarma Prakash 7.64-72 door results by square. Client-safe positives only here; the full list stays astrologer-only.
VP_GOOD = {("E", 3): ("much wealth", "धन वृद्धि"), ("E", 4): ("favour from people in power", "प्रभावशाली लोगों की कृपा"),
           ("W", 4): ("growth", "उन्नति"), ("W", 5): ("comforts", "सुख-सुविधा"), ("N", 3): ("wealth and children", "धन और संतान"),
           ("N", 4): ("good fortune", "सौभाग्य"), ("N", 7): ("savings", "बचत")}
VP_ALL = {("E", 1): "fire risk", ("E", 2): "more daughters", ("E", 3): "much wealth", ("E", 4): "royal favour", ("E", 5): "anger",
          ("E", 6): "lies", ("E", 7): "cruelty", ("E", 8): "theft", ("S", 2): "menial work", ("S", 3): "lowliness but more children",
          ("S", 7): "poverty", ("S", 8): "harm to sons", ("W", 1): "fear", ("W", 3): "loss of son", ("W", 4): "growth",
          ("W", 5): "pleasures", ("W", 6): "loss of post", ("W", 7): "decline", ("W", 8): "illness", ("N", 3): "wealth and sons",
          ("N", 4): "fortune", ("N", 7): "savings"}
VP_SRC = "Vishwakarma Prakash 7.64-72"
SIDE_EN = {"E": "East", "S": "South", "W": "West", "N": "North"}
SIDE_HI = {"E": "पूर्व", "S": "दक्षिण", "W": "पश्चिम", "N": "उत्तर"}

DOOR_STEPS = [
    ("Keep the space in front of the main door open: no pole, post, heap, bin or parked clutter straight in front of it.",
     "मुख्य द्वार के ठीक सामने जगह खुली रखें: खंभा, ढेर, कूड़ादान या सामान सामने न हो।",
     "Mayamata 30.38-40; Samarangana 39.7; Vishwakarma Prakash 7.97-98 (no fault if the object is twice the house height away)"),
    ("Dress the main door: leaves and creepers, a full water pot and a small Ganesha on the right leaf and Sarasvati on the left.",
     "मुख्य द्वार सजाएँ: पत्ते और बेलें, जल से भरा कलश, दाएँ पल्ले पर छोटे गणेश और बाएँ पर सरस्वती।",
     "Manasara 39.77-83"),
    ("At the door, with joined palms, say a short prayer to Lakshmi and Govinda for the family's wellbeing.",
     "द्वार पर हाथ जोड़कर परिवार की भलाई के लिए लक्ष्मी और गोविंद से छोटी प्रार्थना करें।", "Manasara 37.64-69"),
    ("Do not break a wall to shift the door: the text itself says a door cut into an existing wall does not bring comfort.",
     "द्वार बदलने के लिए दीवार न काटें: ग्रंथ स्वयं कहता है कि बनी दीवार काटकर बनाया द्वार सुख नहीं देता।", "Vishwakarma Prakash 7.42"),
]


def _side(facing) -> str:
    c = norm_dir(facing)
    if c not in PADAS:
        raise ValueError("the texts give door padas for the four sides only: facing must be East, South, West or North")
    return c


def _pada_no(side: str, pada) -> int:
    if isinstance(pada, int) or (isinstance(pada, str) and pada.strip().isdigit()):
        p = int(pada)
    elif isinstance(pada, str) and re.fullmatch(r"\s*[NESW]\s*\d\s*", pada, re.I):
        if pada.strip()[0].upper() != side:
            raise ValueError(f"pada {pada} is not on the {SIDE_EN[side]} side")
        p = int(pada.strip()[1:])
    else:
        k = re.sub(r"[^a-z]", "", str(pada).lower())
        hits = [i + 1 for i, nm in enumerate(PADAS[side]) if k and k in re.sub(r"[^a-z ]", " ", nm.lower()).split() + [re.sub(r"[^a-z]", "", nm.lower())]]
        if not hits:
            raise ValueError(f"unknown pada {pada!r} on the {SIDE_EN[side]} side")
        p = hits[0]
    if not 1 <= p <= 8:
        raise ValueError("pada must be 1-8")
    return p


def _door_class(side: str, p: int, variant: str = "mayamata") -> str:
    if p == MAIN_DOOR[variant][side] or p in EXTRA_MAIN.get(variant, {}).get(side, []):
        return "best"
    if variant == "mayamata" and p in SIDE_DOOR[side]:
        return "side_door_ok"
    return "not_preferred"


def _pada_label(side, p):
    return f"{side}{p} ({PADAS[side][p - 1]})"


def entrance(facing, pada, variant: str = "mayamata") -> dict:
    """Main door on one of the 8 padas of the facing side. Verdict from Mayamata (engine); Manasara, Samarangana and
    Vishwakarma Prakash readings kept alongside."""
    side = _side(facing)
    p = _pada_no(side, pada)
    cls = _door_class(side, p, variant)
    best = best_entrances(side, variant)
    label = _pada_label(side, p)
    others = {v: _door_class(side, p, v) for v in ("mayamata", "manasara", "samarangana") if v != variant}
    client, astro = [], []
    if cls == "best":
        client.append(_line(f"Main door on {label} of the {SIDE_EN[side]} side: this is the door place the texts name first for this side.",
                            f"{SIDE_HI[side]} दिशा में {label} पर मुख्य द्वार: ग्रंथ इस दिशा के लिए यही स्थान सबसे पहले बताते हैं।",
                            MAIN_SRC[variant] + "; " + PADAS_SRC))
    elif cls == "side_door_ok":
        client.append(_line(f"Door on {label} of the {SIDE_EN[side]} side: Mayamata lists this place for a side door; its first choice for the "
                            f"main door here is {best[0]['label']}.",
                            f"{SIDE_HI[side]} दिशा में {label} पर द्वार: मयमत इसे उप-द्वार का स्थान बताता है; यहाँ मुख्य द्वार के लिए उसकी पहली पसंद {best[0]['label']} है।",
                            SIDE_SRC + "; " + MAIN_SRC[variant]))
    else:
        client.append(_line(f"Door on {label} of the {SIDE_EN[side]} side: not one of the door places the texts prefer; their first choice here is "
                            f"{best[0]['label']}. No rebuilding is advised; the simple steps below are what the texts give.",
                            f"{SIDE_HI[side]} दिशा में {label} पर द्वार: यह ग्रंथों के पसंदीदा द्वार-स्थानों में नहीं है; यहाँ पहली पसंद {best[0]['label']} है। "
                            f"कोई निर्माण-बदलाव नहीं सुझाया जाता; नीचे दिए सरल उपाय ग्रंथों से हैं।",
                            MAIN_SRC[variant] + "; " + SIDE_SRC))
    if (side, p) in VP_GOOD:
        en, hi = VP_GOOD[(side, p)]
        client.append(_line(f"Vishwakarma Prakash links a door on this pada with {en}.", f"विश्वकर्मा प्रकाश इस पद के द्वार को {hi} से जोड़ता है।", VP_SRC))
    if (side, p) in VP_ALL:
        astro.append(_astro(f"{label}: Vishwakarma Prakash result '{VP_ALL[(side, p)]}'.", VP_SRC))
    if p in (1, 8):
        astro.append(_astro(f"{label} is a corner pada: Vishwakarma Prakash 7.86 bars doors in the corners.", "Vishwakarma Prakash 7.86"))
    if side == "N" and p == 5:
        astro.append(_astro("North door near the fifth ninth: Vishwakarma Prakash 7.86 calls it pierced by Brahma.", "Vishwakarma Prakash 7.86"))
    differ = {v: c for v, c in others.items() if (c == "best") != (cls == "best")}
    if differ:
        astro.append(_astro(f"Texts differ on {label}: " + ", ".join(f"{v} reads it {c}" for v, c in differ.items()) + ".",
                            "rules/variants.py vastu_door_pada"))
    steps = [] if cls == "best" else [_line(*s) for s in DOOR_STEPS]
    if cls == "best":
        steps = [_line(*DOOR_STEPS[0]), _line(*DOOR_STEPS[1])]
    return {"facing": SIDE_EN[side], "pada": p, "name": PADAS[side][p - 1], "label": label, "verdict": cls, "variant": variant,
            "other_texts": others, "vp_result": VP_ALL.get((side, p)), "client": client, "steps": steps, "astro": astro}


def best_entrances(facing, variant: str = "mayamata") -> list:
    """Door padas of one side, best first: the text's main-door pada(s), then Mayamata's side-door padas, then pada
    with a good Vishwakarma Prakash result."""
    side = _side(facing)
    out = []
    order = sorted(range(1, 9), key=lambda p: ({"best": 0, "side_door_ok": 1, "not_preferred": 2}[_door_class(side, p, variant)],
                                               0 if (side, p) in VP_GOOD else 1, p))
    for p in order:
        cls = _door_class(side, p, variant)
        if cls == "not_preferred" and (side, p) not in VP_GOOD:
            continue
        out.append({"pada": p, "label": _pada_label(side, p), "verdict": cls,
                    "vp_good": VP_GOOD.get((side, p), (None,))[0],
                    "src": MAIN_SRC[variant] if cls == "best" else (SIDE_SRC if cls == "side_door_ok" else VP_SRC)})
    return out


# ------------------------------------------------------------------ 3. plot
SHAPES = {"square": "square", "sq": "square", "rectangle": "rectangle", "rectangular": "rectangle", "rect": "rectangle", "oblong": "rectangle",
          "irregular": "irregular", "round": "round", "circle": "round", "circular": "round", "triangle": "triangular", "triangular": "triangular",
          "gaumukhi": "gaumukhi", "gomukhi": "gaumukhi", "gaumukh": "gaumukhi", "cowfaced": "gaumukhi",
          "sherdaha": "sherdaha", "shermukhi": "sherdaha", "shermukh": "sherdaha", "sherdah": "sherdaha", "tigerfaced": "sherdaha", "lionfaced": "sherdaha"}
SHAPE_HI = {"square": "वर्गाकार", "rectangle": "आयताकार", "irregular": "अनियमित", "round": "गोल", "triangular": "त्रिकोण",
            "gaumukhi": "गौमुखी", "sherdaha": "शेरमुखी (शेरदहा)"}
GOOD_SLOPE = {"N", "E", "NE"}


def plot_check(shape, slope=None, extensions=None, cuts=None, ratio=None, use: str = "home") -> dict:
    """shape: square, rectangle (give ratio, or 'rectangle 1.5'), irregular, round, triangular, gaumukhi, sherdaha.
    slope: direction the ground falls toward (or 'level'). extensions / cuts: lists of directions where the plot juts
    out or has a missing corner."""
    s = str(shape).strip().lower()
    m = re.match(r"([a-z\- ]+?)[\s:=x]*([\d.]+)?$", s)
    key = re.sub(r"[^a-z]", "", m.group(1) if m else s)
    if m and m.group(2) and ratio is None:
        ratio = float(m.group(2))
    sh = SHAPES.get(key)
    if sh is None:
        raise ValueError(f"unknown shape {shape!r}")
    client, astro, steps, res = [], [], [], {}
    if sh == "rectangle" and ratio is not None:
        ratio = max(ratio, 1 / ratio)
        if ratio <= 1.05:
            sh = "square"
    if sh == "square":
        v = "good"
        client.append(_line("Square plot: the texts praise a square, regular plot as the best for a home.",
                            "वर्गाकार भूखंड: ग्रंथ नियमित वर्गाकार भूखंड को घर के लिए सबसे अच्छा मानते हैं।",
                            "Mayamata 3.1; Vishwakarma Prakash 1.27, 1.41-43"))
    elif sh == "rectangle":
        r = ratio
        if r is None or r <= 1.25:
            v = "good"
            en = "Rectangular plot" + (f" (1 : {r:g})" if r else "") + ": the texts accept oblong plots; sites up to a quarter longer than wide are named for homes."
            hi = "आयताकार भूखंड" + (f" (1 : {r:g})" if r else "") + ": ग्रंथ आयताकार भूखंड स्वीकार करते हैं; चौड़ाई से चौथाई तक लंबे भूखंड घरों के लिए बताए गए हैं।"
        elif r <= 2:
            v = "fair"
            en, hi = (f"Rectangular plot (1 : {r:g}): acceptable; the texts plan houses up to twice as long as wide.",
                      f"आयताकार भूखंड (1 : {r:g}): स्वीकार्य; ग्रंथ चौड़ाई से दुगुने तक लंबे घर बताते हैं।")
        else:
            v = "not_preferred"
            en, hi = (f"Long plot (1 : {r:g}): more than twice as long as wide; the texts prefer a plot not much longer than about twice its width.",
                      f"लंबा भूखंड (1 : {r:g}): चौड़ाई से दुगुने से अधिक लंबा; ग्रंथ लगभग दुगुनी लंबाई तक के भूखंड पसंद करते हैं।")
            astro.append(_astro("Vishwakarma Prakash 13.18: a very long house is fruitless.", "Vishwakarma Prakash 13.18"))
        client.append(_line(en, hi, "Mayamata 3.1, 2.11b-14, 27.112-124; Manasara 3.18-29; Vishwakarma Prakash 13.18"))
    elif sh == "round":
        v = "differs"
        client.append(_line("Round plot: the texts differ. Mayamata does not prefer a round site; Vishwakarma Prakash counts a round plot among the best.",
                            "गोल भूखंड: ग्रंथों में मतभेद है। मयमत गोल भूखंड को पसंद नहीं करता; विश्वकर्मा प्रकाश इसे श्रेष्ठ भूखंडों में गिनता है।",
                            "Mayamata 3.12b (primary); Vishwakarma Prakash 1.27 (fallback); rules/variants.py vastu_round_plot"))
    elif sh in ("irregular", "triangular"):
        v = "not_preferred"
        client.append(_line(f"{sh.capitalize()} plot: the texts prefer a regular square or oblong shape. They give no free step for the shape itself; "
                            "nothing needs to be broken or rebuilt.",
                            f"{SHAPE_HI[sh]} भूखंड: ग्रंथ नियमित वर्गाकार या आयताकार आकार पसंद करते हैं। आकार के लिए ग्रंथ कोई सरल उपाय नहीं देते; "
                            "कुछ गिराने या दोबारा बनाने की ज़रूरत नहीं।",
                            "Mayamata 3.1, 3.12b; Manasara 4.23-31; Vishwakarma Prakash 1.28-30"))
        astro.append(_astro("Shape results (triangular harms sons etc.) are in Vishwakarma Prakash 1.44-49 and 13.18.", "Vishwakarma Prakash 1.44-49, 13.18"))
    elif sh == "gaumukhi":
        v = "good" if use == "home" else "fair"
        client.append(_line("Gaumukhi plot (narrow at the front, wider at the back): modern Vastu practice favours it for homes. "
                            "No verse on it was found in Mayamata, Manasara, Samarangana or Vishwakarma Prakash.",
                            "गौमुखी भूखंड (आगे संकरा, पीछे चौड़ा): आधुनिक वास्तु परंपरा इसे घर के लिए अच्छा मानती है। "
                            "मयमत, मानसार, समरांगण या विश्वकर्मा प्रकाश में इस पर कोई श्लोक नहीं मिला।",
                            "modern practice (tier C); not found in the four texts read"))
    else:   # sherdaha
        v = "good" if use == "shop" else "fair"
        client.append(_line("Sherdaha / shermukhi plot (wide at the front, narrower at the back): modern Vastu practice favours it for shops and "
                            "business, less for homes. No verse on it was found in the four texts read.",
                            "शेरमुखी (शेरदहा) भूखंड (आगे चौड़ा, पीछे संकरा): आधुनिक वास्तु परंपरा इसे दुकान और व्यापार के लिए अच्छा मानती है, "
                            "घर के लिए कम। चारों ग्रंथों में इस पर कोई श्लोक नहीं मिला।",
                            "modern practice (tier C); not found in the four texts read"))
    res["shape"] = {"shape": sh, "ratio": ratio, "verdict": v}

    if slope is not None:
        sl = str(slope).strip().lower()
        if sl in ("level", "flat", "none", "समतल"):
            res["slope"] = {"toward": "level", "verdict": "good"}
            client.append(_line("Level ground: the texts praise ground that is level like a mirror inside the plot.",
                                "समतल भूमि: ग्रंथ भूखंड के भीतर दर्पण जैसी समतल भूमि की प्रशंसा करते हैं।", "Samarangana 8 (north and east flow)"))
        else:
            d = norm_dir(slope)
            ok = d in GOOD_SLOPE
            res["slope"] = {"toward": d, "verdict": "good" if ok else "not_preferred"}
            if ok:
                client.append(_line(f"Ground falls toward the {DIR_EN[d]}: this is the slope the texts call good (lower to the north and east, "
                                    "higher in the south and west).",
                                    f"भूमि {DIR_HI[d]} की ओर ढलती है: ग्रंथ इसी ढलान को शुभ कहते हैं (उत्तर और पूर्व नीचे, दक्षिण और पश्चिम ऊँचा)।",
                                    "Mayamata 3.1; Manasara 4.2-3; Vishwakarma Prakash 1.50, 2.15-16; Samarangana 8"))
            else:
                client.append(_line(f"Ground falls toward the {DIR_EN[d]}: the texts prefer it lower to the north and east. "
                                    "A small step they point to: let rain water leave the plot toward the north or east where possible.",
                                    f"भूमि {DIR_HI[d]} की ओर ढलती है: ग्रंथ उत्तर और पूर्व की ओर नीची भूमि पसंद करते हैं। "
                                    "उनका एक छोटा उपाय: जहाँ संभव हो, बारिश का पानी उत्तर या पूर्व की ओर से निकलने दें।",
                                    "Mayamata 3.1, 3.6b (water flowing west to east or south to north)"))
                steps.append(_line("Where you can, guide the rain-water outlet to the north or east side.",
                                   "जहाँ संभव हो, बारिश के पानी की निकासी उत्तर या पूर्व की ओर रखें।", "Mayamata 3.6b; Samarangana 8"))
                astro.append(_astro(f"Slope toward {d}: Vishwakarma Prakash 2.15-16b gives harsh results for SE, S, SW, W, NW slopes.",
                                    "Vishwakarma Prakash 2.15-16b"))

    ext = []
    for e in extensions or []:
        d = norm_dir(e)
        sides = set(d) - {"C"} if d in ("NE", "SE", "SW", "NW") else {_main_of(d)}
        if sides <= {"N", "E"}:
            v = "good"
            client.append(_line(f"Extension toward the {DIR_EN[d]}: Mayamata allows a house to grow toward the north or east.",
                                f"{DIR_HI[d]} की ओर विस्तार: मयमत घर को उत्तर या पूर्व की ओर बढ़ाने की अनुमति देता है।", "Mayamata 35.45-46"))
        elif sides <= {"S", "W"}:
            v = "not_preferred"
            client.append(_line(f"Extension toward the {DIR_EN[d]}: Mayamata prefers growth toward the north or east rather than the south or west. "
                                "No rebuilding is advised; keep using the space.",
                                f"{DIR_HI[d]} की ओर विस्तार: मयमत दक्षिण या पश्चिम की बजाय उत्तर या पूर्व की ओर बढ़ना पसंद करता है। "
                                "कोई निर्माण-बदलाव नहीं सुझाया जाता; जगह का उपयोग करते रहें।", "Mayamata 35.45-46"))
            astro.append(_astro(f"Extension {d}: Mayamata 35.46b says extending south or west ruins the building.", "Mayamata 35.46b"))
        else:
            v = "mixed"
            client.append(_line(f"Extension toward the {DIR_EN[d]}: this corner touches one preferred side (north or east) and one other side; "
                                "the texts do not settle corner extensions.",
                                f"{DIR_HI[d]} की ओर विस्तार: यह कोना एक पसंदीदा दिशा (उत्तर या पूर्व) और एक अन्य दिशा को छूता है; ग्रंथ कोने के विस्तार पर स्पष्ट नहीं हैं।",
                                "Mayamata 35.45-46"))
        ext.append({"direction": d, "verdict": v})
    res["extensions"] = ext

    cut = []
    for c in cuts or []:
        d = norm_dir(c)
        cut.append({"direction": d, "verdict": "not_preferred"})
        client.append(_line(f"Cut (missing) corner in the {DIR_EN[d]}: the texts want a whole, regular plot. They give no free step for a cut; "
                            "nothing needs to be broken or rebuilt." + (" Keep the North-East that remains clean and light, as it is set for prayer and water."
                            if d == "NE" else ""),
                            f"{DIR_HI[d]} में कटा कोना: ग्रंथ पूरा, नियमित भूखंड चाहते हैं। कटे कोने के लिए वे कोई सरल उपाय नहीं देते; कुछ गिराने या दोबारा बनाने की ज़रूरत नहीं।"
                            + (" बचे हुए ईशान को साफ़ और हल्का रखें, यह पूजा और जल का स्थान है।" if d == "NE" else ""),
                            "Mayamata 3.1, 3.12b" + ("; Mayamata 26.216" if d == "NE" else "")))
        astro.append(_astro(f"Cut {d}: Samarangana 48 (cornerless or broken plots) gives harsh results.", "Samarangana 48 (bad plot shapes)"))
    res["cuts"] = cut
    return {**res, "client": client, "steps": steps, "astro": astro}


# ------------------------------------------------------------------ 4. rooms
# room -> (english, hindi, primary zones, primary src, [(fallback zones, src)], variant id)
ROOMS = {
    "kitchen": ("kitchen", "रसोई", {"SE", "ESE", "SSE"},
                "Mayamata 26.215 (cooking on the Antariksha cell, east of south-east); Vishwakarma Prakash 2.94-97a (kitchen in the Agni corner)",
                [({"N", "NE", "NNE", "ENE"}, "Manasara 36.26 (north, north-east or the Parjanya plot)"), ({"NW"}, "modern 16-zone practice (tier C)")],
                "vastu_kitchen"),
    "puja": ("prayer room", "पूजा कक्ष", {"NE", "NNE", "ENE"}, "Mayamata 26.216; Vishwakarma Prakash 2.94-97a",
             [({"N", "E"}, "Manasara 36.29-30 (Aditi or Isha plot, north to north-east)")], None),
    "master_bed": ("master bedroom", "मुख्य शयनकक्ष", {"SW"}, "rules/links.py (engine); Manasara 35.23-24 (main hall and tallest block in the south-west)",
                   [({"S", "SSW", "SSE"}, "Vishwakarma Prakash 2.94-97b (bedroom south)"), ({"W", "WSW"}, "Vishwakarma Prakash 2.154 (bedroom in the west part)"),
                    ({"E", "ESE", "SE"}, "Manasara 36.37 (Satya or Antariksha plot)")], "vastu_bedroom"),
    "toilet": ("toilet", "शौचालय", {"SW", "SSW"}, "Mayamata 26.214 (latrine in the Nirriti, south-west, quarter); Vishwakarma Prakash 2.94-97b (south of south-west)",
               [({"S", "W", "WNW", "NW"}, "modern 16-zone practice (tier C)")], "vastu_toilet"),
    "bath": ("bathing room", "स्नानघर", {"E", "N", "NNE"}, "Mayamata 26.216 (Uditi cell, north); Vishwakarma Prakash 2.94-97b (bath east); Manasara 36.41-42 (Aditi plot)",
             [], None),
    "stairs": ("staircase", "सीढ़ियाँ", {"N", "NE", "E", "SE", "S", "SW", "W", "NW", "NNE", "ENE", "ESE", "SSE", "SSW", "WSW", "WNW", "NNW"},
               "Manasara 36.72 (stairs at the four corners and the four directions); Samarangana 39.9 (stairs run clockwise)",
               [], "vastu_stairs"),
    "water_tank": ("underground water tank / sump", "भूमिगत पानी की टंकी", {"NE", "NNE", "ENE"},
                   "Mayamata 27.105-108 (water store on Apavatsa, tank on Apa, north-east)",
                   [({"N", "E", "W"}, "Vishwakarma Prakash 8.15 (water east, north, north-east or west)")], None),
    "overhead_tank": ("overhead water tank", "छत की पानी की टंकी", {"SW", "W", "S"},
                      "modern practice (tier C); no verse on overhead tanks in the four texts", [], None),
    "well": ("well / borewell", "कुआँ / बोरवेल", {"NE", "NNE", "ENE"}, "Mayamata 26.216 (well in the north-east); Vishwakarma Prakash 14.32-36",
             [({"N", "E", "W"}, "Vishwakarma Prakash 8.15"), ({"SE", "ESE", "SSE"}, "Manasara 36.27 (Antariksha, Agni or Pushan plot)")], "vastu_well"),
    "dining": ("dining", "भोजन कक्ष", {"S"}, "Mayamata 26.215 (dining hall in Yama's quarter)",
               [({"E"}, "Mayamata 27.105-108 (eating on Aryaka)"), ({"W"}, "Vishwakarma Prakash 2.94-97b (dining west)")], None),
    "study": ("study", "अध्ययन कक्ष", {"S"}, "Mayamata 27.105-108 (study on Vivasvan, south)",
              [({"SW", "WSW", "W"}, "Vishwakarma Prakash 2.94-97b (study between south-west and west)"), ({"N"}, "Manasara 36.53-57 (study pavilion on Mriga)")], None),
    "store": ("store", "भंडार", {"N"}, "Vishwakarma Prakash 2.94-97b (store north); Mayamata 26.215 (money store on Soma, north)",
              [({"NW"}, "Vishwakarma Prakash 2.94-97b (granary north-west)"), ({"SE"}, "Mayamata 26.215 (granary at Agni)")], None),
    "cash": ("cash / locker", "तिजोरी", {"N"}, "Mayamata 26.215 (money store on Soma, north)", [], None),
}
ROOM_ALIAS = {"rasoi": "kitchen", "pooja": "puja", "prayer": "puja", "mandir": "puja", "temple": "puja", "pujaroom": "puja",
              "masterbedroom": "master_bed", "masterbed": "master_bed", "bedroom": "master_bed", "bed": "master_bed",
              "latrine": "toilet", "wc": "toilet", "washroom": "toilet", "bathroom": "bath", "bathing": "bath",
              "staircase": "stairs", "stair": "stairs", "sump": "water_tank", "undergroundtank": "water_tank", "tank": "water_tank",
              "watertank": "water_tank", "ohtank": "overhead_tank", "overheadtank": "overhead_tank", "borewell": "well", "bore": "well",
              "dininghall": "dining", "diningroom": "dining", "storeroom": "store", "granary": "store", "locker": "cash", "tijori": "cash",
              "safe": "cash", "centre": "brahmasthana", "center": "brahmasthana", "middle": "brahmasthana", "brahmasthan": "brahmasthana",
              "bedhead": "bed_head"}
OPEN_WORDS = {"open", "empty", "clear", "courtyard", "khula", "aangan", "angan", "true", "yes"}

CENTRE_STEP = ("Keep the centre of the home free: no clutter, footwear, used dishes, ash or junk there.",
               "घर के मध्य भाग को खाली रखें: वहाँ सामान का ढेर, जूते-चप्पल, जूठे बर्तन, राख या कबाड़ न रखें।",
               "Vishwakarma Prakash 7.108-110; Mayamata 27.70 (centre left free of pillars); Vishwakarma Prakash 2.120-125 (leave the centre unbuilt)")
BED_HEAD_STEP = ("Sleep with the head of the bed to the east or the south.", "पलंग का सिरहाना पूर्व या दक्षिण की ओर रखकर सोएँ।", "Mayamata 32.9a")


def _room_key(k: str) -> str:
    s = re.sub(r"[^a-z_]", "", str(k).lower().replace(" ", ""))
    if s in ROOMS or s in ("brahmasthana", "bed_head"):
        return s
    return ROOM_ALIAS.get(s.replace("_", ""), s)


def room_check(rooms: dict) -> dict:
    """rooms: {"kitchen": "SE", "puja": "NE", "master bedroom": "SW", "toilet": "NW", "stairs": "S", "brahmasthana": "open", ...}.
    Zones: 8 main directions, the 8 in-between 16-zone codes, or 'centre'. Returns a verdict per room with the text's rule."""
    out, client, steps, astro = {}, [], [], []
    centre_used = []
    for raw_key, val in rooms.items():
        k = _room_key(raw_key)
        if k == "brahmasthana":
            v = str(val).strip().lower()
            if v in OPEN_WORDS:
                out[k] = {"zone": "C", "verdict": "good"}
                client.append(_line("Centre (Brahmasthana) kept open: this is what the texts ask.",
                                    "मध्य (ब्रह्मस्थान) खुला रखा गया है: ग्रंथ यही कहते हैं।", CENTRE_STEP[2]))
            else:
                out[k] = {"zone": "C", "holds": val, "verdict": "not_preferred"}
                centre_used.append(str(val))
            continue
        if k == "bed_head":
            d = norm_dir(val)
            ok = d in ("E", "S")
            out[k] = {"zone": d, "verdict": "good" if ok else "not_preferred"}
            client.append(_line(f"Bed head to the {DIR_EN[d]}: " + ("as the text asks (east or south)." if ok else "the text asks for east or south; turning the bed is a free change."),
                                f"सिरहाना {DIR_HI[d]} की ओर: " + ("ग्रंथ के अनुसार (पूर्व या दक्षिण)।" if ok else "ग्रंथ पूर्व या दक्षिण कहता है; पलंग घुमाना बिना खर्च का बदलाव है।"),
                                "Mayamata 32.9a"))
            if not ok:
                steps.append(_line(*BED_HEAD_STEP))
            continue
        zones = val if isinstance(val, (list, tuple, set)) else [val]
        for zraw in zones:
            z = norm_dir(zraw)
            if k not in ROOMS:
                out.setdefault(k, []).append({"zone": z, "verdict": "no_rule"})
                client.append(_line(f"{raw_key} in the {DIR_EN[z]}: the four texts read give no fixed place for it.",
                                    f"{raw_key} {DIR_HI[z]} में: पढ़े गए चार ग्रंथ इसके लिए कोई निश्चित स्थान नहीं देते।",
                                    "Mayamata, Manasara, Samarangana, Vishwakarma Prakash (no rule found)"))
                if z == "C":
                    centre_used.append(str(raw_key))
                continue
            en, hi, good, gsrc, falls, vid = ROOMS[k]
            if z == "C":
                verdict, src = "not_preferred", CENTRE_STEP[2]
                centre_used.append(en)
            elif z in good:
                verdict, src = "good", gsrc
            else:
                fb = next(((zs, s) for zs, s in falls if z in zs), None)
                verdict, src = ("ok", fb[1]) if fb else ("not_preferred", gsrc)
            prim = ", ".join(DIR_EN[x] for x in sorted(good, key=list(DIR_EN).index) if x in ("N", "NE", "E", "SE", "S", "SW", "W", "NW")) or \
                ", ".join(DIR_EN[x] for x in good)
            prim_hi = ", ".join(DIR_HI[x] for x in sorted(good, key=list(DIR_EN).index) if x in ("N", "NE", "E", "SE", "S", "SW", "W", "NW")) or \
                ", ".join(DIR_HI[x] for x in good)
            rec = {"zone": z, "verdict": verdict, "src": src, "primary_zones": sorted(good), "variant": vid}
            out.setdefault(k, []).append(rec)
            if k == "stairs" and z != "C":
                client.append(_line(f"Staircase in the {DIR_EN[z]}: the text allows stairs at any side or corner, only not at the centre; let them turn clockwise going up.",
                                    f"सीढ़ियाँ {DIR_HI[z]} में: ग्रंथ सीढ़ियाँ किसी भी दिशा या कोने में मानता है, केवल मध्य में नहीं; ऊपर जाते हुए वे घड़ी की दिशा में मुड़ें।", src))
            elif verdict == "good":
                client.append(_line(f"{en.capitalize()} in the {DIR_EN[z]}: matches the text's place for it.",
                                    f"{hi} {DIR_HI[z]} में: ग्रंथ के बताए स्थान से मेल खाता है।", src))
            elif verdict == "ok":
                modern = "modern" in src
                client.append(_line(f"{en.capitalize()} in the {DIR_EN[z]}: the engine's first text puts it in the {prim}, but this place is allowed by "
                                    + ("modern Vastu practice." if modern else "another text."),
                                    f"{hi} {DIR_HI[z]} में: मुख्य ग्रंथ इसे {prim_hi} में रखता है, पर " + ("आधुनिक वास्तु परंपरा" if modern else "दूसरा ग्रंथ")
                                    + " इस स्थान की अनुमति देता है।", src + (f"; rules/variants.py {vid}" if vid else "")))
            elif z != "C":
                client.append(_line(f"{en.capitalize()} in the {DIR_EN[z]}: the texts place it in the {prim}. No rebuilding is advised; use the space with care and keep it clean.",
                                    f"{hi} {DIR_HI[z]} में: ग्रंथ इसे {prim_hi} में रखते हैं। कोई निर्माण-बदलाव नहीं सुझाया जाता; जगह को साफ़ और व्यवस्थित रखें।", src))
            if k == "toilet" and z == "NE":
                astro.append(_astro("Toilet in the North-East: NE is set for prayer and the well (Mayamata 26.216); modern practice treats this as a major fault.",
                                    "Mayamata 26.216; modern practice"))
            if k == "well" and z in ("S", "SSE", "SSW"):
                astro.append(_astro("Well in the south: Vishwakarma Prakash 14.40-41 holds it faulty (harsh results).", "Vishwakarma Prakash 14.40-41"))
            if k in ("water_tank", "well") and z in ("SW", "S", "SE", "NW") and verdict == "not_preferred":
                astro.append(_astro(f"Water in the {z}: Vishwakarma Prakash 8.17 gives harsh results for this direction.", "Vishwakarma Prakash 8.15-17"))
    if centre_used:
        client.append(_line(f"Centre (Brahmasthana) holds: {', '.join(centre_used)}. The texts ask that the centre be left open and unbuilt. "
                            "No rebuilding is advised; the step the text gives is to keep it clear.",
                            f"मध्य (ब्रह्मस्थान) में: {', '.join(centre_used)}। ग्रंथ मध्य को खुला और बिना निर्माण के रखने को कहते हैं। "
                            "कोई निर्माण-बदलाव नहीं सुझाया जाता; ग्रंथ का उपाय है उसे खाली रखना।", CENTRE_STEP[2]))
        astro.append(_astro("Pillar or nail at the centre: Mayamata 17.59 and Manasara 17.205-208 give harsh results for the owner.",
                            "Mayamata 17.59; Manasara 17.205-208"))
    steps.append(_line(*CENTRE_STEP))
    if "master_bed" in out and "bed_head" not in out:
        steps.append(_line(*BED_HEAD_STEP))
    beds = [r["zone"] for r in out.get("master_bed", [])]
    if "SW" in beds and any(r["zone"] == "SW" for r in out.get("toilet", [])):
        astro.append(_astro("Master bedroom and toilet both in the SW: engine bedroom rule (SW) and Mayamata 26.214 latrine rule (Nirriti) "
                            "share the quarter; see variants vastu_bedroom / vastu_toilet.", "rules/variants.py"))
    return {"rooms": out, "client": client, "steps": steps, "astro": astro}


# ------------------------------------------------------------------ 5. combined
def layout_reading(length=None, breadth=None, unit="hasta", owner_nakshatra=None, facing=None, pada=None, shape=None, slope=None,
                   extensions=None, cuts=None, rooms=None, use="home", planning=False) -> dict:
    """Everything given, in one reading. planning=True adds the measure-adjustment step (Mayamata 9.18-19), which is only for
    houses still on paper."""
    sec, client, steps, astro = {}, [], [], []

    def take(name, r):
        sec[name] = r
        client.extend(r.get("client", []))
        for s in r.get("steps", []):
            if s["en"] not in {x["en"] for x in steps}:
                steps.append(s)
        astro.extend(r.get("astro", []))

    if length and breadth:
        a = ayadi(length, breadth, unit, owner_nakshatra)
        take("ayadi", a)
        if a["overall"] != "good" and planning:
            sug = [s for s in suggest_measure(length, breadth, unit, owner_nakshatra) if s["overall"] == "good"]
            a["suggest"] = sug
            if sug:
                s0 = sug[0]
                steps.append(_line(f"Since the house is still being planned, the texts allow adding or removing a unit: about "
                                   f"{s0['length_hasta']} x {s0['breadth_hasta']} hasta reads well ({s0['good_count']} good checks).",
                                   f"घर अभी योजना में है, इसलिए ग्रंथ एक इकाई घटाने-बढ़ाने की अनुमति देते हैं: लगभग {s0['length_hasta']} x "
                                   f"{s0['breadth_hasta']} हस्त शुभ बैठता है ({s0['good_count']} शुभ जाँचें)।", SRC["mm_adjust"]))
        if shape is None:
            r = max(a["length_hasta"], a["breadth_hasta"]) / min(a["length_hasta"], a["breadth_hasta"])
            shape = "square" if r <= 1.05 else f"rectangle {r:.2f}"
    if facing is not None and pada is not None:
        take("entrance", entrance(facing, pada))
    elif facing is not None:
        best = best_entrances(facing)
        sec["best_entrances"] = best
        b0 = best[0]
        client.append(_line(f"For a {SIDE_EN[_side(facing)]}-facing home the texts name {b0['label']} first for the main door.",
                            f"{SIDE_HI[_side(facing)]} मुखी घर के लिए ग्रंथ मुख्य द्वार हेतु पहले {b0['label']} बताते हैं।", b0["src"]))
    if shape is not None or slope or extensions or cuts:
        take("plot", plot_check(shape or "rectangle", slope, extensions, cuts, use=use))
    if rooms:
        take("rooms", room_check(rooms))
    verdicts = []
    if "ayadi" in sec: verdicts.append(sec["ayadi"]["overall"])
    if "entrance" in sec: verdicts.append({"best": "good", "side_door_ok": "fair"}.get(sec["entrance"]["verdict"], "adjust"))
    if "plot" in sec: verdicts.append({"good": "good", "fair": "fair", "differs": "fair"}.get(sec["plot"]["shape"]["verdict"], "adjust"))
    if "rooms" in sec:
        rv = [r["verdict"] for lst in sec["rooms"]["rooms"].values() for r in (lst if isinstance(lst, list) else [lst])]
        verdicts.append("good" if all(v in ("good", "no_rule") for v in rv) else ("fair" if sum(v == "not_preferred" for v in rv) <= 1 else "adjust"))
    n_good = sum(v == "good" for v in verdicts)
    summary = {"parts": len(verdicts), "good": n_good, "fair": verdicts.count("fair"), "adjust": verdicts.count("adjust")}
    if verdicts:
        client.insert(0, _line(f"Overall: {n_good} of {len(verdicts)} parts read well by the texts; the rest have simple notes below. "
                               "These are tradition rules, read as guidance only.",
                               f"कुल मिलाकर: {len(verdicts)} में से {n_good} भाग ग्रंथों के अनुसार शुभ हैं; बाकी के लिए नीचे सरल बातें हैं। "
                               "ये परंपरा के नियम हैं, केवल मार्गदर्शन के रूप में पढ़ें।", "vastu_layout.layout_reading"))
    return {"sections": sec, "summary": summary, "client": client, "steps": steps, "astro": astro}


if __name__ == "__main__":
    import json
    r = layout_reading(30, 20, "ft", owner_nakshatra="Rohini", facing="East", pada=4, slope="NE", cuts=["SW"],
                       rooms={"kitchen": "SE", "puja": "NE", "master bedroom": "SW", "toilet": "NW", "stairs": "S", "brahmasthana": "open"})
    for x in r["client"] + r["steps"]:
        print("-", x["en"], "|", x["hi"], "|", x["src"])
    print(json.dumps(r["summary"]))
