"""Chart-fact answers: "which house is Saturn in", "meri rashi kya hai", "D10 me surya", "current yogini dasha",
"is my 7th house strong". Everything is read from what the engine already computes (chart, analysis, strength,
classical, jaimini, vargas, annual, extra_dashas, yoga_registry); nothing is recomputed here.

    classify(question) -> {"kind", "planet", "house", "varga", "system"}      kind None = not a chart-fact question
    facts(b, question, today=None) -> {"kind", "query", "lines", "data", "private": False}

Each line is {"en", "hi", "src"}; "src" keeps the engine function / text used (ask.py strips sources for clients).
Owner rules kept: neutral wording, no marriage / children / health predictions from a house strength, sensitive
yogas and points (Mrityu etc.) never in client lines.
"""
from __future__ import annotations

import functools
import os
import re
import sys
from datetime import date, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
for _p in (HERE, os.path.join(HERE, "..", "rules")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from chart import BirthData, SIGNS, SIGNS_HI, PLANETS_HI, SIGN_LORD, NAKSHATRAS, NAKSHATRAS_HI  # noqa: E402

I = re.I
NINE = ["Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn", "Rahu", "Ketu"]
SEVEN = NINE[:7]
DIGNITY_EN = {"exalted": "exalted (very strong sign)", "moolatrikona": "in its moolatrikona sign (strong)", "own": "in its own sign",
              "friend": "in a friendly sign", "neutral": "in a neutral sign", "enemy": "in a less comfortable sign",
              "debilitated": "in its weakest sign (debilitated)"}
DIGNITY_HI = {"exalted": "उच्च राशि में", "moolatrikona": "मूलत्रिकोण राशि में", "own": "अपनी राशि में", "friend": "मित्र राशि में",
              "neutral": "सम राशि में", "enemy": "शत्रु राशि में", "debilitated": "नीच राशि में"}
DASHA_HI = {"vimshottari": "विंशोत्तरी", "yogini": "योगिनी", "chara": "चर", "narayana": "नारायण", "ashtottari": "अष्टोत्तरी",
            "kalachakra": "कालचक्र"}
CARE_HOUSES = {5: "children", 7: "marriage", 8: "health and longevity", 6: "health", 12: "losses and health"}
FEAR = re.compile(r"marriage|love|spouse|child|santan|putra|progeny|debt|rina\b|dainya|dosh|arishta|daridra|kemadrum|grahan|shrapit|nash|loss|maraka|widow|vidhav|death|mrityu|disease|"
                  r"poverty|balarishta|kaal ?sarp|pitru|pitra|bandhan|jail|prison|accident|divorce", I)


# Hindi (Devanagari) for yoga names in client lines: word by word; a parenthesis is kept only when it is in YOGA_PAREN_HI
YOGA_WORD_HI = {
    "activation": "सक्रियता", "adhama": "अधम", "adhi": "अधि", "akasmika": "आकस्मिक", "akhanda": "अखंड", "amala": "अमला", "amaranantha": "अमरानंत",
    "amrita": "अमृत", "amsa": "अंश", "amsavatara": "अंशावतार", "anapatya": "अनपत्य", "anapha": "अनफा", "angaraka": "अंगारक", "annadana": "अन्नदान",
    "anthya": "अंत्य", "apakeerti": "अपकीर्ति", "aputra": "अपुत्र", "ardhachandra": "अर्धचंद्र", "argala": "अर्गला", "arishta": "अरिष्ट",
    "arudha": "आरूढ़", "asatyavadi": "असत्यवादी", "ashtalakshmi": "अष्टलक्ष्मी", "ashubha": "अशुभ", "ashubhamala": "अशुभमाला", "astra": "अस्त्र",
    "asura": "असुर", "atmakaraka": "आत्मकारक", "avayoga": "अवयोग", "ayatna": "अयत्न", "ayatnadhanalabha": "अयत्नधनलाभ", "ayu": "आयु", "bahu": "बहु",
    "bahudravyarjana": "बहुद्रव्यार्जन", "bahuputra": "बहुपुत्र", "balarishta": "बालारिष्ट", "balya": "बाल्य", "bandhana": "बंधन", "bandhu": "बंधु",
    "bandhubhis": "बंधुभिः", "bhadra": "भद्र", "bhaga": "भग", "bhagya": "भाग्य", "bhanga": "भंग", "bharati": "भारती", "bharyasaha": "भार्यासह",
    "bhaskara": "भास्कर", "bhava": "भाव", "bheri": "भेरी", "bhiti": "भीति", "bhojana": "भोजन", "bhoomi": "भूमि", "bhratrishapa": "भ्रातृशाप",
    "bhratru": "भ्रातृ", "bhratrumooladdhana": "भ्रातृमूलाद्धन", "brahma": "ब्रह्म", "brahmana": "ब्राह्मण", "buddhi": "बुद्धि", "budha": "बुध",
    "budhaditya": "बुधादित्य", "chakra": "चक्र", "chamara": "चामर", "chandal": "चांडाल", "chandika": "चंडिका", "chandra": "चंद्र", "chapa": "चाप",
    "chatussagara": "चतुस्सागर", "chhatra": "छत्र", "chora": "चोर", "chumbana": "चुंबन", "daama": "दाम", "dainya": "दैन्य", "dampatya": "दांपत्य",
    "danda": "दंड", "darapada": "दारपद", "daridra": "दरिद्र", "dattaputra": "दत्तपुत्र", "dehakashta": "देहकष्ट", "dehapushti": "देहपुष्टि",
    "dehasthaulya": "देहस्थौल्य", "devendra": "देवेंद्र", "dhana": "धन", "dharma": "धर्म", "dhatrutva": "दातृत्व", "dhenu": "धेनु", "dosha": "दोष",
    "dridhachitta": "दृढ़चित्त", "drishti": "दृष्टि", "druta": "द्रुत", "durmukha": "दुर्मुख", "durudhara": "दुरुधरा", "duryoga": "दुर्योग",
    "dushkriti": "दुष्कृति", "dvivivaha": "द्विविवाह", "dwadasha": "द्वादश", "ekabhagini": "एकभगिनी", "ekaputra": "एकपुत्र", "gada": "गदा",
    "gaja": "गज", "gajakesari": "गजकेसरी", "gandharva": "गंधर्व", "garuda": "गरुड़", "gauri": "गौरी", "ghati": "घटी", "go": "गो", "gola": "गोल",
    "grahan": "ग्रहण", "griha": "गृह", "grihanasha": "गृहनाश", "guru": "गुरु", "hala": "हल", "hamsa": "हंस", "hara": "हर", "hari": "हरि",
    "harsha": "हर्ष", "hora": "होरा", "indra": "इंद्र", "indu": "इंदु", "jada": "जड़", "jaimini": "जैमिनी", "jaladhi": "जलधि", "jara": "जार",
    "jarajaputra": "जारजपुत्र", "jaya": "जय", "kaal": "काल", "kahala": "काहल", "kalanidhi": "कलानिधि", "kalanirdeshat": "कालनिर्देशात्",
    "kalatra": "कलत्र", "kalatramooladdhana": "कलत्रमूलाद्धन", "kalatrashanda": "कलत्रषंड", "kalpadruma": "कल्पद्रुम", "kama": "काम",
    "kamala": "कमल", "kapata": "कपट", "karakamsha": "कारकांश", "karmadhipati": "कर्माधिपति", "kartari": "कर्तरी", "kedara": "केदार",
    "kemadruma": "केमद्रुम", "ketu": "केतु", "khadga": "खड्ग", "khala": "खल", "khyati": "ख्याति", "koota": "कूट", "krishanga": "कृशांग",
    "kuhu": "कुहू", "kulavardhana": "कुलवर्धन", "kurma": "कूर्म", "kusuma": "कुसुम", "labha": "लाभ", "lagna": "लग्न", "lagnadhi": "लग्नाधि",
    "lagnesha": "लग्नेश", "lakshmi": "लक्ष्मी", "lord": "स्वामी", "madhya": "मध्य", "maha": "महा", "mahabhagya": "महाभाग्य", "makuta": "मकुट",
    "mala": "माला", "malavya": "मालव्य", "mangal": "मंगल", "mangala": "मंगल", "marud": "मरुत्", "matibhramana": "मतिभ्रमण", "matrika": "मातृक",
    "matru": "मातृ", "matrudeerghayu": "मातृदीर्घायु", "matrumooladdhana": "मातृमूलाद्धन", "matrunasha": "मातृनाश", "matrushapa": "मातृशाप",
    "matsya": "मत्स्य", "matula": "मातुल", "maturya": "माधुर्य", "mooka": "मूक", "mridanga": "मृदंग", "mriti": "मृति", "mukti": "मुक्ति",
    "musala": "मुसल", "nala": "नल", "nasha": "नाश", "nauka": "नौका", "neecha": "नीच", "nipuna": "निपुण", "nirbhagya": "निर्भाग्य",
    "nishkapata": "निष्कपट", "nishturabhashi": "निष्ठुरभाषी", "nisswa": "निःस्व", "paasha": "पाश", "paitrika": "पैतृक", "pamara": "पामर",
    "papa": "पाप", "parakrama": "पराक्रम", "parannabhojana": "परान्नभोजन", "parihasaka": "परिहासक", "parivartana": "परिवर्तन", "parvata": "पर्वत",
    "pashchad": "पश्चात्", "patni": "पत्नी", "pitrimooladdhana": "पितृमूलाद्धन", "pitrishapa": "पितृशाप", "pitru": "पितृ", "planets": "ग्रह",
    "prakara": "प्राकार", "prapti": "प्राप्ति", "praveena": "प्रवीण", "pravrajya": "प्रव्रज्या", "pretashapa": "प्रेतशाप", "pujya": "पूज्य",
    "punarvivaha": "पुनर्विवाह", "purva": "पूर्व", "pushkala": "पुष्कल", "putra": "पुत्र", "putrakalatraheena": "पुत्रकलत्रहीन",
    "putramooladdhana": "पुत्रमूलाद्धन", "putranasha": "पुत्रनाश", "raja": "राज", "rajadhiraja": "राजाधिराज", "rajalakshana": "राजलक्षण",
    "rajamantri": "राजमंत्री", "rajapujya": "राजपूज्य", "rajatulyata": "राजतुल्यता", "rajju": "रज्जु", "ravi": "रवि", "rina": "ऋण",
    "rogagrastha": "रोगग्रस्त", "ruchaka": "रुचक", "sada": "सदा", "sahodara": "सहोदर", "sama": "सम", "samanvita": "समन्वित", "sampatti": "संपत्ति",
    "samrajya": "साम्राज्य", "samudra": "समुद्र", "sanchara": "संचार", "saptasankhya": "सप्तसंख्य", "sarada": "शारदा", "sarala": "सरल",
    "saraswati": "सरस्वती", "sarp": "सर्प", "sarpa": "सर्प", "sarpashapa": "सर्पशाप", "sarvatobhadra": "सर्वतोभद्र", "satkalatra": "सत्कलत्र",
    "satputra": "सत्पुत्र", "satrumooladdhana": "शत्रुमूलाद्धन", "saudha": "सौध", "saukhya": "सौख्य", "shakata": "शकट", "shakti": "शक्ति",
    "shani": "शनि", "shankha": "शंख", "shapa": "शाप", "shara": "शर", "sharira": "शरीर", "shasha": "शश", "shatrutva": "शत्रुत्व",
    "shaurya": "शौर्य", "sheeghra": "शीघ्र", "shiva": "शिव", "shoola": "शूल", "shraddhannabhukta": "श्राद्धान्नभुक्त", "shrapit": "श्रापित",
    "shrinatha": "श्रीनाथ", "shringataka": "शृंगाटक", "shubha": "शुभ", "shubhamala": "शुभमाला", "simhasana": "सिंहासन", "sneha": "स्नेह",
    "sodaranasha": "सोदरनाश", "sri": "श्री", "srikanta": "श्रीकंठ", "stree": "स्त्री", "sukha": "सुख", "sumukha": "सुमुख", "sunapha": "सुनफा",
    "suparijata": "सुपारिजात", "surya": "सूर्य", "sushubha": "सुशुभ", "sutakshaya": "सुतक्षय", "swamsha": "स्वांश",
    "swaveeryaddhana": "स्ववीर्याद्धन", "teevra": "तीव्र", "tendency": "प्रवृत्ति", "trikalajnana": "त्रिकालज्ञान", "trilochana": "त्रिलोचन",
    "tyakta": "त्यक्त", "ubhayachari": "उभयचरी", "upapada": "उपपद", "uttama": "उत्तम", "vagmi": "वाग्मी", "vahana": "वाहन",
    "vaiseshikamsa": "वैशेषिकांश", "vajra": "वज्र", "vakchalana": "वाक्चलन", "vallaki": "वल्लकी", "vamsacheda": "वंशच्छेद", "vanchana": "वंचना",
    "vapi": "वापी", "varishtha": "वरिष्ठ", "vasi": "वासि", "vasumati": "वसुमती", "vayasi": "वयसि", "vesi": "वेसि", "vichitra": "विचित्र",
    "vidyut": "विद्युत्", "vihaga": "विहग", "vikalangapatni": "विकलांगपत्नी", "vilambita": "विलंबित", "vimala": "विमल", "viparita": "विपरीत",
    "virinchi": "विरिंचि", "vish": "विष", "vishnu": "विष्णु", "vivaha": "विवाह", "viyoga": "वियोग", "vriddhi": "वृद्धि", "vyabhichara": "व्यभिचार",
    "yava": "यव", "yoga": "योग", "yuddha": "युद्ध", "yuddhat": "युद्धात्", "yuga": "युग", "yukti": "युक्ति", "yupa": "यूप",
    "sun": "सूर्य", "moon": "चंद्र", "mars": "मंगल", "mercury": "बुध", "jupiter": "गुरु", "venus": "शुक्र", "saturn": "शनि", "rahu": "राहु",
    "chara": "चर", "dur": "दुर", "chatra": "छत्र", "kakshya": "कक्ष्या", "sreenatha": "श्रीनाथ", "dhanesha": "धनेश", "sahajesha": "सहजेश",
    "chaturthesha": "चतुर्थेश", "panchamesha": "पंचमेश", "shashtesha": "षष्ठेश", "saptamesha": "सप्तमेश", "ashtamesha": "अष्टमेश",
    "navamesha": "नवमेश", "dashamesha": "दशमेश", "ekadashesha": "एकादशेश", "dwadashesha": "द्वादशेश", "sahaja": "सहज", "shatru": "शत्रु",
    "randhra": "रंध्र", "karma": "कर्म", "vyaya": "व्यय", "malika": "मालिका", "kendra": "केंद्र", "kona": "त्रिकोण", "trikona": "त्रिकोण",
}
YOGA_PAREN_HI = {"5th-9th lords": "5वें-9वें भाव के स्वामी", "kendra-kona lords": "केंद्र-त्रिकोण के स्वामी", "pancha mahapurusha": "पंच महापुरुष",
                 "harsha": "हर्ष", "viparita": "विपरीत", "renunciation": "संन्यास", "sarala": "सरल", "vimala": "विमल", "moon-jupiter": "चंद्र-गुरु", "moon": "चंद्र से", "lagna": "लग्न से",
                 "ak-amk": "आत्मकारक-अमात्यकारक", "trimurti": "त्रिमूर्ति", "parijata": "पारिजात", "bhava": "भाव",
                 "property": "संपत्ति", "land": "भूमि", "self-earned wealth": "अपनी मेहनत का धन", "sudden money": "अचानक धन",
                 "easy money": "आसानी से धन", "family property": "पारिवारिक संपत्ति", "early wealth": "जल्दी धन", "late wealth": "देर से धन",
                 "mid-life wealth": "मध्य आयु में धन", "fine house": "सुंदर घर", "house without effort": "बिना मेहनत घर", "sharp mind": "तेज़ बुद्धि",
                 "quick mind": "तेज़ बुद्धि", "skilled speaker": "कुशल वक्ता", "witty": "हाज़िरजवाब", "honest": "ईमानदार", "generous giver": "उदार दाता",
                 "feeds others": "दूसरों को भोजन कराने वाला", "good food": "अच्छा भोजन", "good fighter": "कुशल योद्धा"}
_DEV_RX = re.compile(r"[ऀ-ॿ]")
_LAT_RX = re.compile(r"[A-Za-z]")
_TR_CONS = [("ksh", "क्ष"), ("chh", "छ"), ("shh", "ष"), ("kh", "ख"), ("gh", "घ"), ("ch", "च"), ("jh", "झ"), ("th", "थ"), ("dh", "ध"), ("ph", "फ"),
            ("bh", "भ"), ("sh", "श"), ("k", "क"), ("g", "ग"), ("c", "क"), ("j", "ज"), ("t", "त"), ("d", "द"), ("n", "न"), ("p", "प"), ("b", "ब"),
            ("m", "म"), ("y", "य"), ("r", "र"), ("l", "ल"), ("v", "व"), ("w", "व"), ("s", "स"), ("h", "ह"), ("f", "फ"), ("z", "ज़"), ("q", "क"), ("x", "क्स")]
_TR_VOW = [("aa", "आ", "ा"), ("ai", "ऐ", "ै"), ("au", "औ", "ौ"), ("ee", "ई", "ी"), ("ii", "ई", "ी"), ("oo", "ऊ", "ू"), ("uu", "ऊ", "ू"),
           ("a", "अ", ""), ("i", "इ", "ि"), ("u", "उ", "ु"), ("e", "ए", "े"), ("o", "ओ", "ो")]


def _translit(w: str) -> str:
    """rough Roman -> Devanagari for a Sanskrit word not in YOGA_WORD_HI (so no Latin reaches a Hindi line)"""
    w, out, i, after_c = w.lower(), "", 0, False
    while i < len(w):
        v = next((x for x in _TR_VOW if w.startswith(x[0], i)), None)
        if v:
            out += v[2] if after_c else v[1]; i += len(v[0]); after_c = False; continue
        c = next((x for x in _TR_CONS if w.startswith(x[0], i)), None)
        if c:
            out += ("्" if after_c else "") + c[1]; i += len(c[0]); after_c = True; continue
        out += w[i] if not w[i].isalpha() else ""; i += 1; after_c = False
    return out


def yoga_hi(name: str) -> str:
    """'Raja yoga (kendra-kona lords)' -> 'राज योग (केंद्र-त्रिकोण के स्वामी)'; every Latin word is turned to Devanagari"""
    pars = [YOGA_PAREN_HI.get(x.strip().lower()) for x in re.findall(r"\(([^)]*)\)", name)]
    base = re.sub(r"\s*\([^)]*\)", "", name).strip()
    hi = re.sub(r"[A-Za-z]+", lambda x: YOGA_WORD_HI.get(x.group(0).lower()) or _translit(x.group(0)), base).strip()
    if not re.search(r"\byoga\b|dosha|tendency", base, I):
        hi += " योग"
    pars = [x for x in pars if x]
    return f"{hi} ({', '.join(pars)})" if pars else hi


def line(en: str, hi: str, src: str) -> dict:
    return {"en": en, "hi": hi, "src": src}


def ordinal(n: int) -> str:
    n = int(n)
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


HI_ORD = {1: "पहले", 2: "दूसरे", 3: "तीसरे", 4: "चौथे", 6: "छठे"}
HI_ORD_N = {1: "पहला", 2: "दूसरा", 3: "तीसरा", 4: "चौथा", 6: "छठा"}


def hord(n: int) -> str:
    """Hindi oblique ordinal: 'पहले', '7वें' (as in 'Nवें भाव में')"""
    return HI_ORD.get(int(n), f"{int(n)}वें")


def hord_n(n: int) -> str:
    """Hindi direct ordinal: 'पहला', '7वाँ'"""
    return HI_ORD_N.get(int(n), f"{int(n)}वाँ")


def phi(p: str) -> str:
    return PLANETS_HI.get(p, p)


def shi(s) -> str:
    return SIGNS_HI[s if isinstance(s, int) else SIGNS.index(s)]


# ------------------------------------------------------------------ classify
PLANET_RX = [("Sun", r"\bsun\b|\bsurya\b|\bsuraj\b|सूर्य|सूरज"), ("Moon", r"\bmoon\b|\bchandra\b|\bchand\b|\bchandrama\b|चंद्र|चन्द्र"),
             ("Mars", r"\bmars\b|\bmangal\b|मंगल"), ("Mercury", r"\bmercury\b|\bbudh\b|\bbudha\b|बुध"),
             ("Jupiter", r"\bjupiter\b|\bguru\b|\bbrihaspati\b|गुरु|बृहस्पति"), ("Venus", r"\bvenus\b|\bshukra\b|\bsukra\b|शुक्र"),
             ("Saturn", r"\bsaturn\b|\bshani\b|शनि"), ("Rahu", r"\brahu\b|राहु"), ("Ketu", r"\bketu\b|केतु")]
WORD_ORD = {"first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5, "sixth": 6, "seventh": 7, "eighth": 8, "ninth": 9,
            "tenth": 10, "eleventh": 11, "twelfth": 12, "pratham": 1, "dwitiya": 2, "dvitiya": 2, "tritiya": 3, "chaturth": 4,
            "chaturtha": 4, "pancham": 5, "pancham": 5, "shashth": 6, "shashtham": 6, "shashtam": 6, "saptam": 7, "ashtam": 8,
            "navam": 9, "dasham": 10, "dasam": 10, "ekadash": 11, "dwadash": 12, "dvadash": 12,
            "प्रथम": 1, "द्वितीय": 2, "तृतीय": 3, "चतुर्थ": 4, "पंचम": 5, "षष्ठ": 6, "सप्तम": 7, "अष्टम": 8, "नवम": 9,
            "दशम": 10, "एकादश": 11, "द्वादश": 12}
HOUSE_WORD = r"(house|houses|bhav|bhava|bhaav|ghar|khana|khaana|भाव|घर|खाना)"
DEV_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")

KIND_RX = [  # (kind, pattern); first match wins; planet_position / house_strength are decided in code
    ("varga", r"\bD-?\s?(1|2|3|4|7|9|10|12|16|20|24|27|30|40|45|60)\b|navamsh?a|navansh|navamansh|dash?amsh?a|dasamsa|नवांश|"
              r"नवमांश|दशमांश|drekkana|saptamsh?a|dwadasamsh?a|shashtiamsh?a|divisional chart|varga chart"),
    ("upagraha", r"gulika|gulik\b|mandi\b|maandi|upagraha|dhuma\b|vyatipata|parivesha|indrachapa|upaketu|गुलिक|मांदी|उपग्रह"),
    ("arudha", r"\baa?rudh|\bAL\b|upapada|आरूढ|आरुढ|उपपद"),
    ("karakamsa", r"karakam?sh?a|karkamsh?a|karakansh|कारकांश"),
    ("atmakaraka", r"atma ?karak|chara ?karak|amatya ?karak|dara ?karak|आत्मकारक|चर कारक|अमात्यकारक|दारकारक"),
    ("avastha", r"avastha|avasta|अवस्था|baladi|jagrad|deeptadi|lajjitadi|planet(ary)? state"),
    ("ayanamsa", r"ayanam?sh?a|ayanansh|अयनांश"),
]
DASHA_SYS = [("yogini", r"yogini|योगिनी"), ("chara", r"chara ?dash?a|char ?dash?a|jaimini dash?a|चर दशा"),
             ("narayana", r"narayana ?dash?a|नारायण दशा"), ("ashtottari", r"ashtottari|अष्टोत्तरी"),
             ("kalachakra", r"kala ?chakra|कालचक्र"), ("vimshottari", r"vimshottari|vimsottari|विंशोत्तरी")]
DASHA_RX = r"dash?a|mahadash?a|antar ?dash?a|antardash?a|pratyantar|दशा|अंतर्दशा|महादशा"
NOW_CUE = (r"current|running|which|what|kaun|kaunsi|konsi|kon si|kaun si|chal rahi|chal raha|chalu|now|abhi|kab tak|till when|"
           r"kya hai|कौन|चल रही|चल रहा|अभी|कब तक|my|meri|mera")
STRENGTH_CUE = r"strong|weak|strength|\bbal\b|balwan|balvan|majboot|mazboot|kamzor|kamjor|kaisa|kaise|kitna|मजबूत|मज़बूत|कमजोर|कमज़ोर|बल|कैसा"
WHERE_CUE = (r"where|which house|which sign|which bhav|in which|placed|placement|position|sthiti|kahan|kahaan|kaha\b|kis ghar|kaun se ghar|"
             r"konse ghar|kis bhav|kaun se bhav|kis rashi|kaun si rashi|kis khane|किस भाव|किस घर|किस राशि|कहाँ|कहां|स्थिति|कौन से भाव|is in")


def _planet(q: str):
    for p, rx in PLANET_RX:
        if re.search(rx, q, I):
            return p
    return None


def _house(q: str):
    q = q.translate(DEV_DIGITS)
    m = re.search(r"\b(1[0-2]|[1-9])\s*(st|nd|rd|th|vi|va|ve|wa|we|वें|वाँ|वां|वा)?\s*" + HOUSE_WORD, q, I) or \
        re.search(HOUSE_WORD + r"\s*(no\.?|number|#)?\s*(1[0-2]|[1-9])\b", q, I)
    if m:
        g = [x for x in m.groups() if x and x.isdigit()]
        return int(g[0])
    for w, n in WORD_ORD.items():
        if re.search(r"(?<![\wऀ-ॿ])" + re.escape(w) + r"(?![\wऀ-ॿ])\s*" + HOUSE_WORD, q, I):
            return n
    return None


def _lord_of(q: str):
    """'lagna lord', 'lagnesh', '7th lord', 'lord of the 10th' -> house number"""
    if re.search(r"lagna ?lord|ascendant lord|lagnesh|lagnesha|लग्नेश|lord of (the )?(lagna|ascendant)", q, I):
        return 1
    m = re.search(r"\b(1[0-2]|[1-9])\s*(st|nd|rd|th)?\s*(house )?lord\b|lord of (the )?(1[0-2]|[1-9])", q, I)
    if m:
        return int(m.group(1) or m.group(5))
    return None


def classify(question: str) -> dict:
    q = question or ""
    out = {"kind": None, "planet": _planet(q), "house": _house(q), "varga": None, "system": None}
    m = re.search(r"\bD-?\s?(\d{1,2})\b", q, I)
    if m:
        out["varga"] = "D" + m.group(1)
    elif re.search(r"navamsh?a|navansh|navamansh|नवांश|नवमांश", q, I):
        out["varga"] = "D9"
    elif re.search(r"dash?amsh?a|dasamsa|दशमांश", q, I):
        out["varga"] = "D10"
    elif re.search(r"drekkana", q, I):
        out["varga"] = "D3"
    elif re.search(r"saptamsh?a", q, I):
        out["varga"] = "D7"
    elif re.search(r"dwadasamsh?a", q, I):
        out["varga"] = "D12"
    elif re.search(r"shashtiamsh?a", q, I):
        out["varga"] = "D60"
    sysm = next((k for k, rx in DASHA_SYS if re.search(rx, q, I)), None)
    if sysm and sysm != "vimshottari":
        out.update(kind="dasha", system=sysm)
        return out
    if re.search(DASHA_RX, q, I) and re.search(NOW_CUE, q, I) and not re.search(r"\b(good|bad|kaisi|kaisa|achh?i|buri|effect|result|phal)\b|अच्छ|बुर|फल", q, I):
        out.update(kind="dasha", system=sysm or "vimshottari")
        return out
    for k, rx in KIND_RX:
        if re.search(rx, q, I if k != "arudha" else 0) or (k == "arudha" and re.search(rx.replace(r"|\bAL\b", ""), q, I)):
            out["kind"] = k
            return out
    if out["house"] and re.search(STRENGTH_CUE, q, I) and not out["planet"]:
        out["kind"] = "house_strength"
        return out
    if re.search(r"bhava? ?bala|bhav ?bal|भाव ?बल|(strongest|weakest|strong|weak) house|house strength|sabse (strong|majboot|mazboot|balwan|kamzor|weak) (ghar|bhav)|"
                 r"सबसे (मजबूत|बलवान|कमजोर) भाव", q, I):
        out["kind"] = "bhava_bala"
        return out
    if re.search(r"shad ?bala|षड्बल|षडबल|(strongest|weakest|strong|weak) planet|planet(ary)? strength|graha ?bal|"
                 r"sabse (strong|majboot|mazboot|balwan|kamzor|weak) (grah|graha|planet)|सबसे (बलवान|मजबूत|मज़बूत|कमजोर|कमज़ोर) ग्रह", q, I):
        out["kind"] = "shadbala"
        return out
    if re.search(r"(which|what|any|list|all|kaun ?se|kon ?se|konse|kaunse|kya|my|meri|mere)\b.{0,30}\byog(a|as|s)?\b|yogas? (in|present|formed)|"
                 r"yog (bante|bana|hai)|कौन से योग|कौनसे योग|योग (हैं|बन)", q, I):
        out["kind"] = "yogas"
        return out
    if re.search(r"nakshatra|nakshtra|nakshatr|nakhatra|नक्षत्र|birth star|janma tara|janm tara|\bpada\b|charan", q, I):
        out["kind"] = "nakshatra"
        return out
    lord = _lord_of(q)
    if lord and re.search(WHERE_CUE, q, I):
        out.update(kind="planet_position", house=lord, lord_of=lord)
        return out
    if out["planet"] and re.search(WHERE_CUE, q, I) and not re.search(r"sun ?sign|moon ?sign", q, I):
        out["kind"] = "planet_position"
        return out
    if re.search(r"sun ?sign|surya ?rashi|suraj ?rashi|सूर्य ?राशि|solar sign", q, I):
        out["kind"] = "sun_sign"
        return out
    if re.search(r"moon ?sign|\brashi\b|\braashi\b|\brasi\b|chandra ?rashi|राशि|zodiac sign|janm ?rashi|janma ?rashi", q, I):
        out["kind"] = "moon_sign"
        return out
    if re.search(r"\blagna\b|\blagn\b|ascendant|rising sign|लग्न", q, I):
        out["kind"] = "lagna"
        return out
    return out


# ------------------------------------------------------------------ shared engine results (computed once per birth/day)
def _bkey(b: BirthData):
    return (b.year, b.month, b.day, b.hour, b.minute, b.tz_hours, b.lat, b.lon, b.second, b.true_node)


@functools.lru_cache(maxsize=32)
def _analyse(key, on):
    from analysis import analyse
    return analyse(BirthData(*key[:8], second=key[8], true_node=key[9]), on)


@functools.lru_cache(maxsize=32)
def _shadbala(key):
    from strength import shadbala
    return shadbala(BirthData(*key[:8], second=key[8], true_node=key[9]))


def ctx(b: BirthData, on: str) -> dict:
    r = _analyse(_bkey(b), on)
    v = r["chart"]
    P = {p["name"]: p for p in v["planets"]}
    return {"r": r, "v": v, "P": P, "asc": SIGNS.index(v["lagna"]["sign"]), "on": on}


def bhava_bala(b: BirthData, on: str) -> dict:
    from classical import bhava_bala as BB
    c = ctx(b, on)
    return BB(c["v"], _shadbala(_bkey(b)), c["r"]["relations"]["edges"])


def dignity_of(p: str, sign: int) -> str:
    import classical_match as CM
    return CM.dignity_of(p, sign) if p in SEVEN else "neutral"


def planet_place(c: dict, p: str) -> dict:
    x = c["P"][p]
    s = SIGNS.index(x["sign"])
    return {"planet": p, "sign": x["sign"], "sign_hi": x["sign_hi"], "house": x["house"], "degree": x["degree_in_sign"],
            "nakshatra": x["nakshatra"], "nakshatra_hi": x["nakshatra_hi"], "pada": x["pada"], "dignity": dignity_of(p, s),
            "retrograde": bool(x.get("retrograde")) and p not in ("Rahu", "Ketu"), "combust": bool(x.get("combust"))}


# ------------------------------------------------------------------ handlers
def _position(c, cl, L):
    if cl.get("lord_of"):
        h = cl["lord_of"]
        p = SIGN_LORD[(c["asc"] + h - 1) % 12]
        L.append(line(f"The lord of your {ordinal(h)} house ({SIGNS[(c['asc'] + h - 1) % 12]}) is {p}.",
                      f"आपके {hord(h)} भाव ({shi((c['asc'] + h - 1) % 12)}) के स्वामी {phi(p)} हैं।", "chart.SIGN_LORD (whole-sign houses from lagna)"))
    else:
        p = cl["planet"]
    d = planet_place(c, p)
    extra = (", retrograde" if d["retrograde"] else "") + (", close to the Sun (combust)" if d["combust"] else "")
    extra_hi = (", वक्री" if d["retrograde"] else "") + (", अस्त" if d["combust"] else "")
    L.append(line(f"{p} is in your {ordinal(d['house'])} house, in {d['sign']} at {d['degree']}{extra}.",
                  f"{phi(p)} आपके {hord(d['house'])} भाव में, {d['sign_hi']} राशि में {d['degree']} पर हैं{extra_hi}।", "chart.vedic_chart (Lahiri, whole-sign houses)"))
    if p in SEVEN:
        L.append(line(f"{p} is {DIGNITY_EN[d['dignity']]}.", f"{phi(p)} {DIGNITY_HI[d['dignity']]} हैं।", "classical_match.dignity_of (exaltation, own, friendship)"))
    owns = c["r"]["planets"][p].get("owns") or []
    if owns:
        L.append(line(f"{p} rules your {', '.join(ordinal(h) for h in owns)} house{'s' if len(owns) > 1 else ''}.",
                      f"{phi(p)} आपके {', '.join(f'{hord(h)}' for h in owns)} भाव के स्वामी हैं।", "analysis.owned_houses"))
    return {"position": d, "owns": owns}


def _lagna(c, cl, L):
    g = c["v"]["lagna"]
    lord = SIGN_LORD[c["asc"]]
    L.append(line(f"Your lagna (ascendant) is {g['sign']} at {g['degree_in_sign']}, in {g['nakshatra']} nakshatra pada {g['pada']}.",
                  f"आपका लग्न {g['sign_hi']} है ({g['degree_in_sign']}), {g['nakshatra_hi']} नक्षत्र, चरण {g['pada']}।", "chart.vedic_chart lagna (Lahiri)"))
    lp = planet_place(c, lord)
    L.append(line(f"Its lord {lord} sits in your {ordinal(lp['house'])} house ({lp['sign']}).",
                  f"लग्नेश {phi(lord)} आपके {hord(lp['house'])} भाव ({lp['sign_hi']}) में हैं।", "chart.SIGN_LORD + vedic_chart"))
    return {"lagna": g["sign"], "degree": g["degree_in_sign"], "nakshatra": g["nakshatra"], "pada": g["pada"], "lagna_lord": lord,
            "lagna_lord_house": lp["house"]}


def _moon_sign(c, cl, L):
    m = c["P"]["Moon"]
    L.append(line(f"Your moon sign (rashi) is {m['sign']}; the Moon is in your {ordinal(m['house'])} house.",
                  f"आपकी राशि (चंद्र राशि) {m['sign_hi']} है; चंद्र आपके {hord(m['house'])} भाव में हैं।", "chart.vedic_chart moon_sign (Lahiri, sidereal)"))
    return {"moon_sign": m["sign"], "moon_house": m["house"], "rashi_lord": SIGN_LORD[SIGNS.index(m["sign"])]}


def _sun_sign(c, cl, L):
    s = c["P"]["Sun"]
    L.append(line(f"Your Vedic (sidereal) sun sign is {s['sign']}; the Sun is in your {ordinal(s['house'])} house. "
                  "Western sun signs differ by about 24 degrees.",
                  f"वैदिक (निरयण) सूर्य राशि {s['sign_hi']} है; सूर्य आपके {hord(s['house'])} भाव में हैं। पश्चिमी सूर्य राशि लगभग 24 अंश अलग होती है।",
                  "chart.vedic_chart Sun (Lahiri ayanamsa)"))
    return {"sun_sign": s["sign"], "sun_house": s["house"]}


def _nakshatra(c, cl, L):
    p = cl.get("planet") or "Moon"
    x = c["P"][p]
    if p == "Moon":
        L.append(line(f"Your janma nakshatra (birth star) is {x['nakshatra']}, pada {x['pada']}; its lord is {x['nak_lord']}.",
                      f"आपका जन्म नक्षत्र {x['nakshatra_hi']} है, चरण {x['pada']}; इसके स्वामी {phi(x['nak_lord'])} हैं।", "chart.nakshatra_info (Moon)"))
    else:
        L.append(line(f"{p} is in {x['nakshatra']} nakshatra, pada {x['pada']} (star lord {x['nak_lord']}).",
                      f"{phi(p)} {x['nakshatra_hi']} नक्षत्र, चरण {x['pada']} में हैं (नक्षत्र स्वामी {phi(x['nak_lord'])})।", f"chart.nakshatra_info ({p})"))
    return {"planet": p, "nakshatra": x["nakshatra"], "nakshatra_no": x["nakshatra_no"], "pada": x["pada"], "nak_lord": x["nak_lord"]}


def _ayanamsa(c, cl, L):
    st = c["v"]["settings"]
    L.append(line(f"Ayanamsa used: {st['ayanamsa']}, {st['ayanamsa_value']} for your birth moment; houses are whole-sign, nodes {st['node']}.",
                  f"अयनांश: लाहिड़ी, आपके जन्म समय पर {st['ayanamsa_value']}; भाव पूर्ण-राशि पद्धति से।", "chart.vedic_chart settings"))
    return dict(st)


def _shadbala_h(c, b, cl, L):
    sb = _shadbala(_bkey(b))["planets"]
    rank = sorted(SEVEN, key=lambda p: -sb[p]["ratio"])
    L.append(line(f"Strongest planet by six-fold strength (shadbala): {rank[0]}, at {sb[rank[0]]['ratio']:.2f} times what it needs.",
                  f"षड्बल में सबसे बलवान ग्रह: {phi(rank[0])} (आवश्यक बल का {sb[rank[0]]['ratio']:.2f} गुना)।", "strength.shadbala (BPHS 27, ratio to required rupas)"))
    L.append(line(f"Least strong: {rank[-1]}, at {sb[rank[-1]]['ratio']:.2f} times what it needs; it does its work with more effort.",
                  f"सबसे कम बल: {phi(rank[-1])} (आवश्यक बल का {sb[rank[-1]]['ratio']:.2f} गुना); इसके काम में अधिक प्रयास लगता है।", "strength.shadbala"))
    L.append(line("Order, strongest first: " + ", ".join(rank) + ".", "क्रम, सबसे बलवान पहले: " + ", ".join(phi(p) for p in rank) + "।", "strength.shadbala ranking"))
    if cl.get("planet") in SEVEN:
        p = cl["planet"]
        L.append(line(f"{p}: {sb[p]['rupas']:.2f} rupas against {sb[p]['required_rupas']} needed (rank {rank.index(p) + 1} of 7).",
                      f"{phi(p)}: {sb[p]['rupas']:.2f} रूप, आवश्यक {sb[p]['required_rupas']} (7 में {hord_n(rank.index(p) + 1)} स्थान)।", "strength.shadbala"))
    return {"ranking": [{"planet": p, "rupas": sb[p]["rupas"], "required": sb[p]["required_rupas"], "ratio": sb[p]["ratio"]} for p in rank],
            "strongest": rank[0], "weakest": rank[-1]}


def _bhava_bala_h(c, b, cl, L):
    bb = bhava_bala(b, c["on"])
    H = bb["houses"]
    rank = sorted(H, key=lambda h: -H[h]["virupa"])
    L.append(line("Strongest houses by house strength (bhava bala): " + ", ".join(f"{ordinal(h)} ({H[h]['rupas']} rupas)" for h in rank[:3]) + ".",
                  "भाव बल में सबसे मजबूत भाव: " + ", ".join(f"{hord_n(h)} ({H[h]['rupas']} रूप)" for h in rank[:3]) + "।", "classical.bhava_bala (BPHS 27)"))
    L.append(line("Houses that need more effort: " + ", ".join(ordinal(h) for h in rank[-3:]) + ".",
                  "अधिक प्रयास वाले भाव: " + ", ".join(f"{hord_n(h)}" for h in rank[-3:]) + "।", "classical.bhava_bala"))
    return {"ranking": [{"house": h, "rupas": H[h]["rupas"], "lord": H[h]["lord"]} for h in rank]}


def _house_strength(c, b, cl, L):
    h = cl["house"]
    bb = bhava_bala(b, c["on"])
    H = bb["houses"]
    rank = sorted(H, key=lambda k: -H[k]["virupa"])
    pos = rank.index(h) + 1
    word, word_hi = (("among the stronger houses", "मजबूत भावों में") if pos <= 4 else ("about average", "औसत") if pos <= 8
                     else ("among the houses that need more effort", "अधिक प्रयास वाले भावों में"))
    s = (c["asc"] + h - 1) % 12
    lord = SIGN_LORD[s]
    lp = planet_place(c, lord)
    occ = [p for p in NINE if c["P"][p]["house"] == h]
    L.append(line(f"Your {ordinal(h)} house ({SIGNS[s]}) has {H[h]['rupas']} rupas of house strength, rank {pos} of 12: {word}.",
                  f"आपका {hord_n(h)} भाव ({shi(s)}): भाव बल {H[h]['rupas']} रूप, 12 में {hord_n(pos)} स्थान ({word_hi})।", "classical.bhava_bala (BPHS 27)"))
    L.append(line(f"Its lord {lord} sits in your {ordinal(lp['house'])} house, {DIGNITY_EN[lp['dignity']] if lord in SEVEN else 'in ' + lp['sign']}.",
                  f"इसके स्वामी {phi(lord)} आपके {hord(lp['house'])} भाव में, {DIGNITY_HI[lp['dignity']] if lord in SEVEN else lp['sign_hi'] + ' में'} हैं।",
                  "chart.SIGN_LORD + classical_match.dignity_of"))
    if occ:
        L.append(line(f"Planets in this house: {', '.join(occ)}.", f"इस भाव में ग्रह: {', '.join(phi(p) for p in occ)}।", "chart.vedic_chart houses"))
    if h in CARE_HOUSES:
        L.append(line(f"This is a measure of the house's strength only; it is not a prediction about {CARE_HOUSES[h]}.",
                      "यह केवल भाव के बल का माप है; इससे कोई भविष्यवाणी नहीं की जाती।", "owner rule (no predictions in marriage, children, health)"))
    return {"house": h, "sign": SIGNS[s], "rupas": H[h]["rupas"], "rank": pos, "parts": H[h]["parts"], "lord": lord,
            "lord_house": lp["house"], "lord_dignity": lp["dignity"], "occupants": occ}


JAG_HI = {"Jagrat": "जाग्रत", "Swapna": "स्वप्न", "Sushupti": "सुषुप्ति"}
DEEP_HI = {"Deepta": "दीप्त", "Swastha": "स्वस्थ", "Mudita": "मुदित", "Shanta": "शांत", "Deena": "दीन", "Duhkhita": "दुःखित",
           "Vikala": "विकल", "Khala": "खल", "Peedita": "पीड़ित"}
UPA_HI = {"Gulika": "गुलिक", "Mandi": "मांदी", "Dhuma": "धूम", "Vyatipata": "व्यतीपात", "Parivesha": "परिवेश", "Indrachapa": "इंद्रचाप",
          "Upaketu": "उपकेतु"}


def _avastha(c, cl, L):
    from classical import avasthas
    asp = {(e["a"], e["b"]) for e in c["r"]["relations"]["edges"] if e["type"] == "aspect"}
    av = avasthas(c["v"], asp)
    AGE_HI = {"Bala": "बाल", "Kumara": "कुमार", "Yuva": "युवा", "Vriddha": "वृद्ध", "Mrita": "मृत"}
    AGE_EN = {"Bala": "infant (gives a quarter of its results)", "Kumara": "youth (gives half)", "Yuva": "adult (gives full results)",
              "Vriddha": "old (gives little)", "Mrita": "spent (gives results slowly)"}
    ps = [cl["planet"]] if cl.get("planet") in SEVEN else SEVEN
    for p in ps:
        x = av[p]
        st = x["baladi"]["state"]
        L.append(line(f"{p}: age state {st}, {AGE_EN[st]}; awareness {x['jagradadi']['state']}; mood {x['deeptadi']}.",
                      f"{phi(p)}: बालादि अवस्था {AGE_HI[st] if st != 'Mrita' else 'शिथिल'}; जाग्रदादि {JAG_HI.get(x['jagradadi']['state'].split()[0], '')}; "
                      f"दीप्तादि {DEEP_HI.get(x['deeptadi'].split()[0], '')}।",
                      "classical.avasthas (BPHS 45, Phaladeepika 3)"))
    return {p: av[p] for p in ps}


def _yogas(c, b, cl, L):
    import yoga_registry as YR
    reg = YR.register(b, c["on"])
    ok, held = [], []
    for y in reg["present"]:
        if y.get("sensitive") or y.get("level") in ("cancelled",) or FEAR.search(y["name"]) or y.get("level") == "popular":
            held.append(y["name"])
        else:
            ok.append(y)
    names = list(dict.fromkeys(y["name"] for y in ok if y.get("level") not in ("pattern",)))
    pats = list(dict.fromkeys(y["name"] for y in ok if y.get("level") == "pattern"))
    if names:
        L.append(line("Yogas formed in your chart: " + "; ".join(names[:12]) + ".", "आपकी कुंडली में बनने वाले योग: " + "; ".join(dict.fromkeys(yoga_hi(n) for n in names[:12])) + "।",
                      "yoga_registry.register (present, non-sensitive)"))
    else:
        L.append(line("No major named yoga is formed in your chart; the planets work through their own houses.",
                      "आपकी कुंडली में कोई प्रमुख नामित योग नहीं बनता; ग्रह अपने भावों से फल देते हैं।", "yoga_registry.register"))
    if pats:
        L.append(line(f"Also {len(pats)} smaller house-lord patterns (astrologer view).", f"साथ में {len(pats)} छोटे भावेश संबंध (ज्योतिषी के लिए)।",
                      "yoga_registry.register (pattern level)"))
    return {"present": [{k: y.get(k) for k in ("name", "level", "why", "members", "source")} for y in ok],
            "held_back_sensitive": held, "checked": reg["checked"]}


def _arudha(c, b, cl, L):
    from jaimini import jaimini
    j = jaimini(c["v"], b.utc(), c["on"])
    al, ul = j["arudha_padas"]["AL"], j["upapada"]
    L.append(line(f"Your arudha lagna (how the world sees you) is {al['sign']}, the {ordinal(al['house_from_lagna'])} house from your lagna.",
                  f"आपका आरूढ़ लग्न (दुनिया आपको कैसे देखती है) {shi(al['sign'])} है, लग्न से {hord_n(al['house_from_lagna'])} भाव।", "jaimini.arudha (BPHS 29)"))
    if cl.get("house") and cl["house"] > 1:
        a = j["arudha_padas"][f"A{cl['house']}"]
        L.append(line(f"Arudha of your {ordinal(cl['house'])} house: {a['sign']}.", f"{hord(cl['house'])} भाव का आरूढ़: {shi(a['sign'])}।", "jaimini.arudha"))
    return {"arudha_padas": j["arudha_padas"], "upapada": ul}


def _karakamsa(c, b, cl, L):
    from jaimini import jaimini
    j = jaimini(c["v"], b.utc(), c["on"])
    L.append(line(f"Your karakamsa is {j['karakamsa']}: the navamsa sign of your atmakaraka {j['atmakaraka']}.",
                  f"आपका कारकांश {shi(j['karakamsa'])} है: आत्मकारक {phi(j['atmakaraka'])} की नवांश राशि।", "jaimini.jaimini (BPHS 32-33)"))
    return {"karakamsa": j["karakamsa"], "atmakaraka": j["atmakaraka"], "houses_from_karakamsa": j["houses_from_karakamsa"]}


def _atmakaraka(c, b, cl, L):
    from jaimini import jaimini
    j = jaimini(c["v"], b.utc(), c["on"])
    ck = j["chara_karakas"]
    L.append(line(f"Your atmakaraka (soul planet, highest degree) is {j['atmakaraka']}.",
                  f"आपके आत्मकारक (सबसे अधिक अंश वाला ग्रह) {phi(j['atmakaraka'])} हैं।", "jaimini.chara_karakas (7-karaka scheme)"))
    L.append(line("Chara karakas: " + ", ".join(f"{k['karaka']} {k['planet']}" for k in ck) + ".",
                  "चर कारक: " + ", ".join(f"{k['karaka_hi']} {phi(k['planet'])}" for k in ck) + "।", "jaimini.chara_karakas"))
    return {"chara_karakas": ck, "atmakaraka": j["atmakaraka"]}


def _varga(c, b, cl, L):
    from vargas import all_vargas, VARGA_MEANING
    vg = cl.get("varga") or "D9"
    lons = {p: c["P"][p]["longitude"] for p in NINE}
    lons["Lagna"] = c["v"]["lagna"]["longitude"]
    if vg not in all_vargas({"Lagna": lons["Lagna"]})["Lagna"]:
        L.append(line(f"{vg} is not a divisional chart the engine builds; available: D1, D2, D3, D4, D7, D9, D10, D12, D16, D20, D24, D27, D30, D40, D45, D60.",
                      f"{vg} वर्ग कुंडली इंजन में नहीं है; उपलब्ध: D1, D2, D3, D4, D7, D9, D10, D12, D16, D20, D24, D27, D30, D40, D45, D60।", "vargas.VARGA_FN"))
        return {"varga": vg, "available": False}
    av = all_vargas(lons)
    vl = SIGNS.index(av["Lagna"][vg])
    pos = {p: {"sign": av[p][vg], "house": (SIGNS.index(av[p][vg]) - vl) % 12 + 1} for p in NINE}
    meaning = VARGA_MEANING.get(vg, "")
    L.append(line(f"In your {vg} chart ({meaning}) the lagna is {av['Lagna'][vg]}.",
                  f"आपकी {vg} कुंडली में लग्न {shi(av['Lagna'][vg])} है।", f"vargas.all_vargas {vg}"))
    ps = [cl["planet"]] if cl.get("planet") else NINE
    for p in ps:
        L.append(line(f"{vg}: {p} in {pos[p]['sign']}, {ordinal(pos[p]['house'])} house from the {vg} lagna.",
                      f"{vg}: {phi(p)} {shi(pos[p]['sign'])} में, {vg} लग्न से {hord(pos[p]['house'])} भाव में।", f"vargas.all_vargas {vg}"))
    if vg in ("D9", "D7", "D60", "D30", "D40", "D45"):
        L.append(line(f"The {vg} changes fast with birth time; read it only with an accurate time.", f"{vg} जन्म समय से जल्दी बदलती है; सही समय के साथ ही पढ़ें।",
                      "vargas (time sensitivity)"))
    return {"varga": vg, "lagna": av["Lagna"][vg], "positions": pos, "meaning": meaning}


def _upagraha(c, b, cl, L):
    from classical import upagrahas
    up = upagrahas(b, c["v"])
    g = up["Gulika"]
    L.append(line(f"Gulika is in {g['sign']}, your {ordinal(g['house'])} house.", f"गुलिक {shi(g['sign'])} में, आपके {hord(g['house'])} भाव में है।",
                  "classical.upagrahas (BPHS 25)"))
    m = up["Mandi"]
    L.append(line(f"Mandi (a variant of Gulika) is in {m['sign']}, your {ordinal(m['house'])} house.", f"मांदी {shi(m['sign'])} में, आपके {hord(m['house'])} भाव में है।",
                  "classical.upagrahas (Phaladeepika 25)"))
    rest = [k for k in up if k not in ("Gulika", "Mandi")]
    L.append(line("Other sub-planets: " + ", ".join(f"{k} {up[k]['sign']} (house {up[k]['house']})" for k in rest) + ".",
                  "अन्य उपग्रह: " + ", ".join(f"{UPA_HI[k]} {shi(up[k]['sign'])} ({hord_n(up[k]['house'])} भाव)" for k in rest) + "।", "classical.upagrahas (BPHS 25)"))
    return up


def _dasha_h(c, b, cl, L):
    system = cl.get("system") or "vimshottari"
    on, r, v = c["on"], c["r"], c["v"]
    when = datetime.fromisoformat(on)
    moon_lon = c["P"]["Moon"]["longitude"]
    data = {"system": system}
    src = ""
    if system == "vimshottari":
        from daily import dasha_at
        ch = dasha_at(moon_lon, b.utc(), when, levels=3)
        data["chain"] = [{"level": x["level"], "lord": x["lord"], "start": x["start"].date().isoformat(), "end": x["end"].date().isoformat()} for x in ch]
        md, ad, pd = ch[0], ch[1], ch[2]
        L.append(line(f"Vimshottari: {md['lord']} main period (to {md['end'].date().isoformat()}), {ad['lord']} sub-period "
                      f"(to {ad['end'].date().isoformat()}), {pd['lord']} sub-sub-period (to {pd['end'].date().isoformat()}).",
                      f"विंशोत्तरी: {phi(md['lord'])} महादशा ({md['end'].date().isoformat()} तक), {phi(ad['lord'])} अंतर्दशा ({ad['end'].date().isoformat()} तक), "
                      f"{phi(pd['lord'])} प्रत्यंतर ({pd['end'].date().isoformat()} तक)।", "daily.dasha_at (Vimshottari, BPHS 46)"))
        return data
    if system == "yogini":
        from annual import yogini_dasha
        y = yogini_dasha(moon_lon, b.utc(), on)
        n = y["now"]
        data["now"] = n
        if n:
            L.append(line(f"Yogini dasha: {n['yogini']} (lord {n['lord']}), {n['start']} to {n['end']}.",
                          f"योगिनी दशा: {n['yogini_hi']} (स्वामी {phi(n['lord'])}), {n['start']} से {n['end']} तक।", "annual.yogini_dasha (BPHS 46, 36-year cycle)"))
        nxt = next((p for p in y["periods"] if n and p["start"] == n["end"]), None)
        if nxt:
            L.append(line(f"Next: {nxt['yogini']} (lord {nxt['lord']}) from {nxt['start']}.", f"अगली: {nxt['yogini_hi']} ({phi(nxt['lord'])}) {nxt['start']} से।", "annual.yogini_dasha"))
        data["next"] = nxt
        return data
    if system == "chara":
        from jaimini import jaimini
        j = jaimini(v, b.utc(), on)
        n = j["chara_dasha_now"]
        data["now"], data["periods"] = n, j["chara_dasha"]
        if n:
            L.append(line(f"Chara (Jaimini) dasha: {n['sign']} period, {n['start']} to {n['end']}.",
                          f"चर (जैमिनी) दशा: {shi(n['sign'])} की दशा, {n['start']} से {n['end']} तक।", "jaimini.jaimini chara dasha (K.N. Rao method; one school)"))
        return data
    if system == "narayana":
        import extra_dashas as X
        sign_of = {p: int(c["P"][p]["longitude"] // 30) for p in NINE}
        n = X.narayana(c["asc"], sign_of, b.utc(), when)["now"]
        src = "extra_dashas.narayana"
    elif system == "kalachakra":
        import extra_dashas as X
        n = X.kalachakra(moon_lon, b.utc(), when)["now"]
        src = "extra_dashas.kalachakra"
    else:  # ashtottari
        from annual import ashtottari
        a = ashtottari(v, b.utc(), on)
        n = a["now"]
        data["applies_to_this_chart"] = a["applies_to_this_chart"]
        src = "annual.ashtottari"
        if not a["applies_to_this_chart"]:
            L.append(line("Ashtottari dasha's birth condition does not hold for your chart, so it is shown for reference only.",
                          "अष्टोत्तरी दशा की शर्त आपकी कुंडली में पूरी नहीं होती, इसलिए यह केवल संदर्भ के लिए है।", src))
    data["now"] = n
    if n:
        who = n.get("sign") or n.get("lord")
        who_hi = shi(who) if who in SIGNS else phi(who)
        L.append(line(f"{system.title()} dasha: {who} period, {n['start']} to {n['end']}.",
                      f"{DASHA_HI[system]} दशा: {who_hi} की दशा, {n['start']} से {n['end']} तक।", src))
    return data


HANDLERS = {"planet_position": _position, "lagna": _lagna, "moon_sign": _moon_sign, "sun_sign": _sun_sign, "nakshatra": _nakshatra,
            "ayanamsa": _ayanamsa, "avastha": _avastha}
B_HANDLERS = {"shadbala": _shadbala_h, "bhava_bala": _bhava_bala_h, "house_strength": _house_strength, "yogas": _yogas,
              "arudha": _arudha, "karakamsa": _karakamsa, "atmakaraka": _atmakaraka, "varga": _varga, "upagraha": _upagraha,
              "dasha": _dasha_h}
KINDS = sorted(set(HANDLERS) | set(B_HANDLERS))


def facts(b: BirthData, question: str, today: datetime | date | str | None = None, kind: str | None = None) -> dict:
    """Answer one chart-fact question. kind overrides classify(); returns kind None and no lines when the question is not one."""
    on = (today if isinstance(today, str) else (today or date.today()).isoformat())[:10]
    cl = classify(question)
    if kind:
        cl["kind"] = kind
    k = cl["kind"]
    if k == "planet_position" and not cl.get("planet") and not cl.get("lord_of"):
        cl["planet"] = "Moon"
    if k == "house_strength" and not cl.get("house"):
        k = cl["kind"] = "bhava_bala"
    out = {"kind": k, "query": cl, "lines": [], "data": {}, "private": False, "on": on}
    if k is None:
        return out
    c = ctx(b, on)
    L = out["lines"]
    out["data"] = HANDLERS[k](c, cl, L) if k in HANDLERS else B_HANDLERS[k](c, b, cl, L)
    return out


if __name__ == "__main__":  # fictional sample
    _b = BirthData(1991, 7, 4, 14, 35, 5.5, 23.03, 72.58)
    for q in sys.argv[1:] or ["where is saturn", "meri rashi kya hai", "is my 7th house strong", "current yogini dasha", "D10 me surya kahan hai"]:
        f = facts(_b, q, "2026-12-15")
        print(q, "->", f["kind"])
        for l_ in f["lines"]:
            print("  ", l_["en"], "|", l_["hi"])
