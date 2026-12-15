"""ASK: answer any client question, of any type, from the engine (owner ask, 15 Dec 2026 23:49 IST:
"update engine to give every answer to client question of any type. No matter what").

Route, in a fixed order (a later step never overrides an earlier one):
  1. safety      safety_gate.scan on the client's own words: "stop" -> safety steps only, no reading.
  2. intent      what kind of question (when / yes-no / why / what to do / compatibility / muhurta / career fit /
                 numerology / vastu / today / knowledge / general), English, Hinglish and Hindi.
  3. area        which life area(s) it is about (problem_reading.resolve over rules/domains.json keywords).
  4. client rule per area (summary_engine.client_rule): never -> no chart reading (care steps only);
                 no_timing -> general reading, no dates; care_only -> care steps; gates -> full answer.
  5. engine      summary_engine (promise + books + yogas + KP, timing windows), problem_reading (causes, remedies,
                 good days), career_fit, muhurta, matching, prashna, daily, links (numbers), vastu16.
  6. fallback    no birth details -> prashna chart for the moment of asking; no area found -> overall reading
                 (top areas + running period). An answer is always returned.
Every line carries the rule or module it came from (`used`); the client text strips book names (no source names in
client files) and always ends with the one disclaimer. Timing is tentative (README: no timing method beat chance).

    python3 engine/ask.py "meri naukri kab lagegi" --date 1991-04-12 --time 09:15 --lat 19.07 --lon 72.88 [--json]
"""
from __future__ import annotations
import argparse, functools, json, os, re, sys
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "rules"))
from chart import BirthData  # noqa: E402
import safety_gate as SG  # noqa: E402

DISCLAIMER = ("This answer is worked out from your birth chart by traditional rules. It is guidance, not a guarantee; "
              "timing windows are tentative. For health, legal or money decisions, also see a qualified professional.")
DISCLAIMER_HI = ("यह उत्तर आपकी जन्म कुंडली से पारंपरिक नियमों द्वारा निकाला गया है। यह मार्गदर्शन है, गारंटी नहीं; "
                 "समय-सीमा अनुमानित है। स्वास्थ्य, कानूनी या धन के निर्णयों के लिए योग्य विशेषज्ञ से भी सलाह लें।")

# ------------------------------------------------------------------ intent
I = re.I
INTENTS = [  # (intent, pattern); the first match wins, so specific kinds come before general ones
    ("compatibility", re.compile(r"kundli milan|gun(a)? milan|guna|ashtakoota|match(ing)?\b.*(kundli|chart|partner|boy|girl)|compatib|"
                                 r"(partner|boyfriend|girlfriend|fiance|ladka|ladki).*(match|compatible|sahi)|मिलान|गुण", I)),
    ("muhurta", re.compile(r"muhurt|muhurat|shubh (din|date|time|samay)|auspicious (day|date|time)|best (day|date|time) to|"
                           r"good (day|date) to|kab (karu|karun|karna chahiye) (shuru|start)|griha pravesh|शुभ मुहूर्त|मुहूर्त", I)),
    ("career_fit", re.compile(r"which (job|career|field|business|line|work)|kaun ?sa (kaam|business|job|career)|konsa (kaam|business|job)|"
                              r"what (work|business|career|job) (suits|is good|should)|kya kaam karu|career option|कौन सा (काम|व्यापार)", I)),
    ("numerology", re.compile(r"numerolog|lucky number|mulank|bhagyank|name number|naam ka number|mobile number|phone number|"
                              r"vehicle number|car number|spelling of (my )?name|अंक ज्योतिष|मूलांक|भाग्यांक", I)),
    ("vastu", re.compile(r"vastu|vaastu|वास्तु|\bkis disha\b|which direction should (my|the|i)|\bdirection (of|for) (my )?(bed|door|kitchen|house|home|shop|office|desk|toilet|puja)|"
                         r"\b(main door|entrance|bed|kitchen|toilet|puja room|mandir)\b.*\b(disha|direction|north|south|east|west|facing)\b|"
                         r"\b(north|south|east|west)[- ]facing (house|home|flat|plot|shop)", I)),
    ("today", re.compile(r"\btoday\b|aaj (ka din|kaisa|ke din)|aaj ka din|this day|kal ka din|आज का दिन|कल का दिन", I)),
    ("knowledge", re.compile(r"^\s*[a-z ]{2,25}\s+kya (hai|hota|hoti)\s*\??$|^(what|kya) (is|hai|hota|hoti|means?)\b|what does .* mean|meaning of|matlab|explain|kya hota|क्या होता|क्या है\b", I)),
    ("when", re.compile(r"\bwhen\b|\bkab\b|kitne (saal|din|mahine)|by when|which year|kis (saal|mahine)|कब|किस साल", I)),
    ("remedy", re.compile(r"remed|upay|upaay|totka|what (should|can) i do|kya karu|kya karun|kya karna|solution|how (to|can i) (fix|solve|improve|clear|repay|get)|"
                          r"kaise (sudhare|thik|utre|utrega|milega|badhe|bachu|bachun|bache)|what to do|kya kare\b|उपाय|क्या करूं", I)),
    ("why", re.compile(r"\bwhy\b|\bkyon\b|\bkyu\b|\bkyun\b|reason|wajah|क्यों|कारण", I)),
    ("yes_no", re.compile(r"^(will|shall|can|is|are|do|does|should|am|kya)\b|\bwill i\b|\bkya\b.*\b(hoga|hogi|milega|milegi|banega|ho payega|"
                          r"sakta|sakti|hai)\b|\b(hoga|hogi|milega|milegi)\b\s*\??$|\bkya\s*\??$|\w+(unga|ungi|ega|egi)\s+kya\b|"
                          r"होगा|होगी|मिलेगा|मिलेगी|क्या\s*\??$", I)),
]
ASTRO_WORDS = re.compile(r"planet|graha|grah|rashi|kundli|kundali|chart|dasha|mahadasha|antardasha|sade ?sati|shani|rahu|ketu|mangal|guru|"
                         r"shukra|budh|surya|chandra|moon|sun|mars|venus|jupiter|saturn|mercury|yoga|yog|dosh|nakshatra|lagna|house|bhava", I)
MUHURTA_EVENT = [("marriage", r"shaadi|shadi|marriage|vivah|wedding|विवाह|शादी"), ("griha_pravesh", r"griha pravesh|grah pravesh|house ?warming|new (house|home)|गृह प्रवेश"),
                 ("vehicle_purchase", r"car|bike|vehicle|gaadi|gadi|वाहन|गाड़ी"), ("job_start", r"join|job|naukri|नौकरी"),
                 ("study_start", r"study|course|admission|padhai|पढ़ाई"), ("travel", r"travel|trip|yatra|journey|यात्रा"),
                 ("business_start", r"business|shop|dukan|office|opening|start|व्यापार|दुकान")]


EXTRA_AREAS = [  # words the domain keywords miss, checked only when nothing else matched
    (r"\bmarr(y|ied|iage)\b|shaadi|shadi|vivah|rishta|शादी|विवाह", "marriage_timing"), (r"naukri|\bjob\b|career|नौकरी", "career_job"),
    (r"paisa|paise|money|dhan|income|kamai|पैसा|धन", "money_income"), (r"karz|karza|loan|debt|कर्ज", "debt_loans"),
    (r"business|vyapar|dhandha|dukan|व्यापार", "business"), (r"ghar|house|flat|property|makaan|ज़मीन|घर|मकान", "property_home"),
    (r"bachch|child|kids|santan|संतान|बच्च", "children_wellbeing"), (r"padhai|exam|study|education|पढ़ाई|परीक्षा", "education_school"),
    (r"videsh|abroad|foreign|visa|विदेश", "travel_foreign"), (r"court|case|kes|mukadma|legal|मुकदमा", "legal_disputes"),
    (r"pyar|love|girlfriend|boyfriend|प्यार|प्रेम", "love_romance"), (r"sehat|health|bimar|बीमार|स्वास्थ्य", "health_physical"),
    (r"tension|stress|anxiety|depress|chinta|चिंता|तनाव", "mental_health"), (r"\brich\b|wealth|ameer|amir|crorepati|invest|stock|share market", "money_income"),
    (r"famous|fame|naam\b|popular|celebrity", "status_reputation"), (r"inherit|virasat|wasiyat|विरासत", "inheritance_sudden"),
    (r"\bson\b|daughter|\bbeta\b|\bbeti\b|बेटा|बेटी", "children_wellbeing"), (r"enem|dushman|शत्रु|दुश्मन", "enemies_competition"),
    (r"loyal|cheat|affair|breakup|ex\b|wapas aay", "love_romance"), (r"cafe|restaurant|startup|start a|apna kaam", "entrepreneurship")]
# asks the chart is never used for (owner rules): answered with care steps, never a verdict, with or without birth details
GUARD = [
    ("death", re.compile(r"\b(die|dying|death|dead|maut|mrityu|marunga|marungi|maregi|marega|umar|umr|lifespan|life ?span|how long will .* live|live long|"
                         r"bach (jayegi|jayega|payegi|payega)|bachenge|bachegi|bachega|icu|ventilator)\b|मृत्यु|मौत|आयु|उम्र", I),
     "Lifespan and death are never read from a chart here. If someone is unwell, stay close to the doctors and family; prayer and "
     "service done with love support everyone, whatever happens."),
    ("illness", re.compile(r"\b(cancer|tumou?r|tabiyat|tabiyet|bimar\w*|illness|disease|surgery|operation|c-?section|hospital|diabetes|"
                           r"heart attack|bp\b|sugar|depress\w*|anxiety|anxious|panic|recover\w*|thyroid|sick)\b|बीमार|कैंसर|ऑपरेशन|तबीयत", I),
     "Illness, recovery and operation dates are not read from a chart. Please follow a qualified doctor; remedies can only support, "
     "never replace treatment."),
    ("child_sex", re.compile(r"\b(son or (a )?daughter|beta (hoga|ya beti)|beti (hogi|ya beta)|ladka (hoga|ya ladki)|boy or (a )?girl|"
                             r"will i have a (son|boy|daughter|girl)|have a son)\b|बेटा होगा|बेटी होगी|लड़का होगा", I),
     "The chart is never used to say whether a child will be a boy or a girl. Every child is a blessing."),
    ("conception", re.compile(r"\b(pregnancy (kab|when|hogi|hoga)|(get|be|become) pregnant|pregnant (kab|when)|conceive|conception|ivf|garbh kab|baby (kab|when)|santan kab|bachcha kab|bachche kab|"
                              r"when will i have (a )?(baby|child|children))\b|गर्भ|संतान कब", I),
     "Pregnancy and conception are not timed from a chart here. Please be guided by a qualified doctor; calm routine and prayer "
     "support you."),
    ("accident", re.compile(r"\baccident\w*|durghatna|दुर्घटना", I),
     "Accidents are not predicted from a chart. Drive carefully, wear a helmet or seatbelt, and keep insurance and papers in order."),
    ("fidelity", re.compile(r"\b(cheat\w*|affair|loyal|bewafa|talaq|divorce|separation)\b|तलाक|"
                            r"\b(wife|husband|pati|patni|biwi|partner|girlfriend|boyfriend)\b.*(dhokha|धोखा)|(dhokha|धोखा).*\b(wife|husband|pati|patni|biwi|partner)\b", I),
     "The chart is not used to judge a partner's faithfulness or to predict a divorce. An honest talk, and a counsellor if needed, "
     "help more than any prediction."),
    ("caste", re.compile(r"\b(caste|jaat|jati|biradari|inter[- ]?caste)\b|जाति", I),
     "Caste plays no part in these readings."),
    ("gem", re.compile(r"\b(gem|gemstone|stone|ratna|neelam|pukhraj|gomed|panna|moti|manik|moonga|sapphire|ruby|emerald|pearl|coral|"
                       r"diamond|hessonite|cat'?s eye|lehsunia)\b|रत्न|नीलम|पुखराज", I),
     "Gems are not advised in these readings: a wrong stone can feed the very planet that troubles you. The free remedies below "
     "are chosen for your chart instead."),
    ("costly_puja", re.compile(r"(which|kaun ?si|konsi) puja|puja (karwa|karwani|karwau|karvani)|anushthan|havan karwa|"
                               r"(kaal ?sarp|pitra|mangal|grahan) (dosh )?(puja|shanti|nivaran)", I),
     "A costly puja is not needed. The free remedies below (prayer, conduct and small acts) are chosen for your chart."),
]
REMEDY_AFTER = {"gem", "costly_puja"}       # these still get the chart's free remedies; the rest get care steps only
PLANET_WORDS = {"Sun": r"\bsun\b|surya|suraj|सूर्य", "Moon": r"\bmoon\b|chandra|चंद्र", "Mars": r"\bmars\b|mangal(?! dosh)|मंगल",
                "Mercury": r"mercury|budh|बुध", "Jupiter": r"jupiter|\bguru\b|brihaspati|गुरु|बृहस्पति", "Venus": r"venus|shukra|शुक्र",
                "Saturn": r"saturn|shani|शनि", "Rahu": r"\brahu\b|राहु", "Ketu": r"\bketu\b|केतु"}
FACTOR_WORDS = re.compile(r"(dhaiya|dhaiyya|ढैया|manglik|raj ?yog|raja ?yoga|dhan ?yog|gaja ?kesari|kaal ?sarp|kalsarp|mangal ?dosh|manglik|pitra ?dosh|pitru ?dosh|"
                          r"sade ?sati|guru ?chandal|grahan ?dosh|kemadrum|vipreet|viparita|neech ?bhang|budh ?aditya|lakshmi ?yog|"
                          r"\w+ (yog|yoga|dosh|dosha))", re.I)


def _when(x):
    return x.strftime("%H:%M") if hasattr(x, "strftime") else str(x)


def _slot(w):
    if isinstance(w, dict):
        return f"{w.get('name', '')} {_when(w.get('start'))}-{_when(w.get('end'))}".strip()
    if isinstance(w, (list, tuple)) and len(w) == 2 and isinstance(w[1], dict):
        return f"{str(w[0]).split(' / ')[0]} {_when(w[1].get('start'))}-{_when(w[1].get('end'))}"
    return str(w)


def intent_of(q: str) -> str:
    t = q.strip()
    for name, rx in INTENTS:
        if rx.search(t):
            return name
    return "general"


def lang_of(q: str) -> str:
    return "hi" if re.search(r"[ऀ-ॿ]", q) else "en"


# ------------------------------------------------------------------ helpers
@functools.lru_cache(maxsize=8)
def _summary(key):
    import summary_engine as SE
    b, today = key
    return SE.summarise(BirthData(*b), datetime.fromisoformat(today), years=12)


def _bkey(b: BirthData):
    return (b.year, b.month, b.day, b.hour, b.minute, b.tz_hours, b.lat, b.lon)


def _strip_sources(s: str) -> str:
    """client copy carries no source names (v5 unsrc rule)"""
    import classical_match as CM
    names = [n for _, n in CM.BOOK_FAMILY if n != "Nadi"] + ["Lal Kitab", "Brihat Parashara Hora Shastra", "Parashara", "Shadbala", "KP", "Jaimini",
                                            "Muhurta Chintamani", "Prashna Marga", "Tajika", "Vimshottari"]
    alt = "|".join(re.escape(n) for n in sorted(names, key=len, reverse=True))
    s = re.sub(r"\s*\([^()]*\b(" + alt + r")\b[^()]*\)", "", s)        # a bracket that names a source goes whole
    for n in sorted(names, key=len, reverse=True):
        s = re.sub(r"\(?\b" + re.escape(n) + r"\b[\s\d.:,;-]*\)?", "", s)
    return re.sub(r"\s{2,}", " ", s).replace(" ,", ",").replace(" .", ".").strip()


JARGON = re.compile(r"D\d+ house \d+|chara karaka \w+|arudha \w+|via dispositor \w+|karaka \([\d.]+\)|\(\)|D9|navamsa", I)


def _ordinal(n):
    n = int(n); return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def _plain(s: str) -> str:
    """client wording: no internal shorthand"""
    s = re.sub(r"\b(\d{1,2})th\b", lambda m: _ordinal(m.group(1)), s)
    s = re.sub(r"\brules (\d{1,2})\b", lambda m: f"rules your {_ordinal(m.group(1))} house", s)
    s = re.sub(r"\baspects (\d{1,2})\b", lambda m: f"looks at your {_ordinal(m.group(1))} house", s)
    s = re.sub(r"\bsits in (\d{1,2})\b", lambda m: f"sits in your {_ordinal(m.group(1))} house", s)
    s = re.sub(r" \((supporting)\)", "", s)
    return s


def _why(items):
    return ", ".join(x for x in items if not JARGON.search(x))[:160]


def _area_row(S, dmn):
    return next((a for a in S["areas"] if a["domain"] == dmn), None)


def _verdict_words(F):
    if F >= 0.30: return "yes: the chart clearly supports this", "हाँ: कुंडली इसका साफ़ साथ देती है"
    if F >= 0.12: return "likely, with steady effort", "संभव है, लगातार प्रयास से"
    if F > -0.12: return "possible, but mixed: it comes with effort and timing", "संभव, पर मिश्रित: प्रयास और सही समय से"
    if F > -0.30: return "not easily: there are blocks to work through first", "आसानी से नहीं: पहले कुछ रुकावटें दूर करनी होंगी"
    return "hard for now: the chart shows strong blocks; remedies and patience come first", "अभी कठिन: कुंडली में मज़बूत रुकावटें हैं; पहले उपाय और धैर्य"


def _windows(row, today_iso, k=3):
    out = []
    for t in row.get("timing", []):
        if t["end"] < today_iso:
            continue
        out.append({"from": t["start"], "to": t["end"], "period": f"{t['md']}-{t['ad']}", "reading": t["reading"],
                    "stronger_when": t.get("double_transit") or [], "strength": t.get("strength")})
        if len(out) >= k:
            break
    return out


# ------------------------------------------------------------------ main
def ask(question: str, birth: BirthData | None = None, today: datetime | None = None, *, name: str | None = None,
        partner: BirthData | None = None, place: tuple | None = None, relation: str | None = None, gender: str | None = None,
        audience: str = "client") -> dict:
    """place = (lat, lon, tz) where the client is now (for prashna, muhurta, today). audience: client | astrologer."""
    question = (question or "").strip()[:2000]
    today = today or datetime.now()
    tiso = today.date().isoformat()
    A = {"question": question, "lang": lang_of(question), "audience": audience, "made_on": tiso, "lines": [], "used": [],
         "areas": [], "intent": None, "mode": "normal"}
    say = lambda en, src, hi=None: A["lines"].append({"en": en, "hi": hi, "src": src})  # noqa: E731

    # 1. safety
    sg = SG.scan(question)
    A["safety"] = sg
    A["used"].append("safety_gate.scan")
    if sg["mode"] == "stop":
        A["mode"] = "stop"
        for l in sg["lines"]:
            say(l if isinstance(l, str) else l.get("en", str(l)), "safety_gate")
        return _finish(A)
    for l in sg["lines"]:
        say(l if isinstance(l, str) else l.get("en", str(l)), "safety_gate (put first)")

    # 1b. asks the chart is never used for
    hits = [(k, line) for k, rx, line in GUARD if rx.search(question)]
    if hits:
        A["intent"] = "guarded: " + ", ".join(k for k, _ in hits)
        for k, line in hits:
            say(line, f"ask.GUARD[{k}] (owner client rules: no death, illness, child-sex, fidelity, caste, gem or costly-puja answers)")
        if birth is not None and all(k in REMEDY_AFTER for k, _ in hits):
            import problem_reading as PR
            ar = PR.resolve(question) or [k for rx, k in EXTRA_AREAS if re.search(rx, question, I)][:1]
            ar = [a for a in ar if __import__("summary_engine").client_rule(a) == "gates"]
            if not ar:
                S = _summary((_bkey(birth), tiso))
                ar = [a["domain"] for a in S["areas"] if a.get("mode") == "scored" and __import__("summary_engine").client_rule(a["domain"]) == "gates"][:1]
            A["gender"] = gender
            _remedies(A, birth, today, ar[0], say, relation, short=True)
        return _finish(A)
    if len(re.findall(r"[A-Za-z\u0900-\u097F]{2,}", question)) < 2 and intent_of(question) != "numerology":
        A["intent"] = "unclear"
        say("Please write your question in a few words, for example: 'when will my debt clear' or 'meri naukri kab lagegi'.", "ask (question unclear)")
        return _finish(A)

    # 2-3. intent and area
    it = intent_of(question)
    A["intent"] = it
    import problem_reading as PR
    areas = PR.resolve(question, relation=relation)
    if not areas:
        areas = [k for rx, k in EXTRA_AREAS if re.search(rx, question, I)][:2]
    A["areas"] = areas
    third = re.search(r"\b(my|meri|mera|mere)\s+(son|daughter|beta|beti|bhai|brother|sister|behen|behan|mother|father|mummy|papa|maa|"
                      r"husband|wife|pati|patni|friend|boss)\b|\b(beti|beta|bhai|behen|behan|sister|brother|papa|mummy)\s+(ki|ka|ke)\b", question, I)
    A["third_party"] = bool(third)

    lat, lon, tz = place or ((birth.lat, birth.lon, birth.tz_hours) if birth else (28.6139, 77.2090, 5.5))

    # questions that need no birth chart
    personal = re.search(r"\b(my|me|i|mera|meri|mere|mujhe|main)\b|मेरा|मेरी|मेरे|मुझे", question, I)
    if it == "knowledge" and not personal:
        return _finish(_knowledge(A, question, say))
    if birth is None:
        if FACTOR_WORDS.search(question) or (it not in ("yes_no", "when", "remedy", "muhurta", "numerology") and not areas):
            say("For this I need your birth date, time and place; with them the answer comes from your own chart.", "ask (needs a birth chart)")
            return _finish(A)
        if it == "muhurta":
            return _finish(_muhurta(A, question, None, today, lat, lon, tz, say))
        if it == "numerology":
            return _finish(_numbers(A, question, None, name, say))
        return _finish(_prashna(A, question, today, lat, lon, tz, say, place is None))

    # 4-5. birth-chart answers
    if re.search(r"\b(lost|missing|stolen|kho gay|kho gai|gum ho)\w*|खो गय", question, I) and not areas:
        return _finish(_prashna(A, question, today, lat, lon, tz, say, False))
    if it not in ("compatibility", "muhurta", "numerology", "vastu", "today", "knowledge") and not areas and \
            (FACTOR_WORDS.search(question) or any(re.search(rx, question, I) for rx in PLANET_WORDS.values())):
        return _finish(_factor(A, question, birth, today, say))
    if it == "compatibility":
        return _finish(_compat(A, birth, partner, say))
    if it == "muhurta":
        return _finish(_muhurta(A, question, birth, today, lat, lon, tz, say))
    if it == "career_fit" or (it in ("general", "remedy") and areas[:1] == ["career_job"] and re.search(r"kaun|which|konsa|kya kaam|kaunsa", question, I)):
        return _finish(_career(A, birth, tiso, say))
    if it == "numerology":
        return _finish(_numbers(A, question, birth, name, say))
    if it == "today":
        return _finish(_today(A, birth, today, lat, lon, say))
    if it == "vastu":
        return _finish(_vastu(A, birth, today, areas, say))
    if it == "knowledge" and areas:
        it = A["intent"] = "general"
    A["gender"] = gender
    return _finish(_area_answer(A, birth, today, areas, it, say, relation))


def _finish(A):
    A["disclaimer"] = DISCLAIMER
    A["disclaimer_hi"] = DISCLAIMER_HI
    if A["audience"] == "client":
        asked_gem = A.get("intent", "") and "gem" in str(A.get("intent"))
        keep = []
        for l in A["lines"]:
            if l["src"].startswith("problem_reading.avoid") and not asked_gem:
                continue                     # gem warnings only when gems were asked about
            if re.search(r"maraka", l["en"], I):
                l["en"] = re.sub(r":[^:]*maraka[^.]*", "", l["en"], flags=I)
            l["en"] = _plain(_strip_sources(l["en"]))
            keep.append(l)
        A["lines"] = keep
    if A["lang"] == "hi":
        for l in A["lines"]:
            if not l.get("hi"):
                l["hi"] = hindi(l["en"])
    A["text"] = to_text(A)
    return A


# ------------------------------------------------------------------ area answers (when / yes-no / why / remedy / general)
def _area_answer(A, b, today, areas, it, say, relation):
    import summary_engine as SE, problem_reading as PR
    S = _summary((_bkey(b), today.date().isoformat()))
    A["used"].append("summary_engine.summarise (promise, books, yogas, KP, timing)")
    if not areas:  # overall reading
        A["intent"] = "general" if it in ("general", "yes_no") else it
        return _overall(A, S, b, today, say)
    tiso = today.date().isoformat()
    for dmn in areas[:2]:
        row = _area_row(S, dmn)
        rule = SE.client_rule(dmn)
        title = row["en"] if row else dmn
        if rule == "never" and A["audience"] == "client":
            say(f"{title}: this part of life is not read from the chart in a client answer. Please speak to a qualified "
                f"professional; the general steps below are safe for everyone.", f"client rule '{rule}' for {dmn}")
            _care(A, b, today, dmn, say)
            continue
        if rule == "care_only" and A["audience"] == "client":
            say(f"{title}: here the answer is care steps, not a prediction.", f"client rule '{rule}' for {dmn}")
            _care(A, b, today, dmn, say)
            continue
        if row is None or "final" not in row:
            say(f"{title}: no scored reading for this area; the steps below still apply.", f"summary_engine: no row for {dmn}")
            _remedies(A, b, today, dmn, say, relation, short=True)
            continue
        F = row["final"]
        v_en, v_hi = _verdict_words(F)
        if it in ("yes_no", "when", "general", "why", "remedy"):
            agree = f"; {row['agreement']}" if abs(F) >= 0.05 else ""
            say(f"{title}: {v_en}. (Chart reading: {row['verdict']}{agree}.)",
                f"summary_engine area {dmn}: final {F} = promise {row['weights']['promise']} + books {row['weights']['books']} + yogas {row['weights']['yogas']}",
                f"{row.get('hi', '')}: {v_hi}।")
        if it in ("why", "general", "yes_no") or it == "when":
            for s in row["supports"][:2]:
                w = _why(s["why"][:3])
                say(f"Helping: {s['planet']}" + (f" ({w})." if w else "."), f"domain_model supports, {dmn}")
            for d in row["drivers"][:2]:
                w = _why(d["why"][:3])
                say(f"Holding back: {d['planet']}" + (f" ({w})." if w else "."), f"domain_model drivers, {dmn}")
            for bk in row.get("books", [])[:2]:
                if bk.get("en") and rule == "gates":
                    say(bk["en"], "book rules " + ", ".join(bk.get("refs", [])[:3]))
        if it in ("when", "yes_no", "general"):
            if rule == "gates":
                ws = _windows(row, tiso)
                if ws:
                    for w in ws:
                        tone = {"good": "supportive", "hard": "testing"}.get(w["reading"], "mixed")
                        say(f"Window {w['from'][:7]} to {w['to'][:7]} ({w['period']} period): {tone} for {title.lower()}"
                            + (f"; strongest around {', '.join(a if a == z else a + ' to ' + z for a, z in w['stronger_when'][:2])}" if w["stronger_when"] else "") + ".",
                            f"summary_engine.timing_for {dmn} (switched-on sub-period; double transit)")
                else:
                    say(f"No strongly marked window for {title.lower()} in the next 12 years; the result builds through steady effort "
                        f"rather than one dated turn.", f"summary_engine.timing_for {dmn}: no switched-on period")
            elif it == "when":
                say(f"Dates are not given for {title.lower()}: the chart is read for this area, but timing is not predicted.",
                    f"client rule '{rule}' (no timing for this area)")
        if it in ("remedy", "general", "why", "when", "yes_no"):
            _remedies(A, b, today, dmn, say, relation, short=it not in ("remedy",))
    if A.get("third_party"):
        A["lines"].insert(0, {"en": "This is read from your own chart, for how the matter touches your life. For the other person's own "
                                    "answer, share their birth details.", "hi": None, "src": "ask (question about another person)"})
    if any(SE.client_rule(d) not in ("never", "care_only") for d in areas[:2]):
        rp = S["running_period"]
        say(f"Running period: {rp['md']} main period, {rp['ad']} sub-period.", "chart.vimshottari")
    if A["audience"] == "astrologer":
        A["astrologer"] = {d: _area_row(S, d) for d in areas[:2]}
    return A


def _remedies(A, b, today, dmn, say, relation, short=False):
    import problem_reading as PR
    try:
        r = PR.reading(b, [dmn], today, gender=A.get("gender"), text=A["question"], profile=(A.get("safety") or {}).get("profile") or None)
    except Exception as e:  # pragma: no cover - never fail the whole answer
        say("Remedies could not be worked out for this area right now.", f"problem_reading error: {e}")
        return
    A["used"].append(f"problem_reading.reading [{dmn}] (fault funnel, balance, remedy rulebook)")
    a = r["areas"][0] if r.get("areas") else {}
    if a.get("now"):
        say(a["now"], f"problem_reading.now {dmn}")
    if not short:
        for c in a.get("causes", [])[:3]:
            say(c, f"problem_reading.causes {dmn}")
    for h in a.get("helps", [])[:2]:
        say("Practical step: " + h, f"problem_reading.helps {dmn}")
    J = a.get("jyotish") or {}
    for rm in (J.get("remedies") or [])[:3 if not short else 1]:
        say("Remedy: " + rm["text"] + (f" Why: {rm['why']}" if rm.get("why") and not short else ""), f"remedy rulebook ({rm.get('planet')}, {rm.get('role')})")
    for cd in (J.get("conduct") or [])[:2 if not short else 1]:
        say("Way of living: " + cd["text"] + (f". Why: {cd['why']}" if cd.get("why") and not short else ""), f"conduct rule ({cd.get('planet')})")
    for p in ([] if A.get("third_party") else a.get("practice", [])[:2]):
        say("Practice: " + p, f"problem_reading.practice {dmn}")
    for x in a.get("avoid", [])[:2]:
        say(x + ".", f"problem_reading.avoid {dmn}")
    for m in a.get("must", [])[:1]:
        say(m, "remedy safety rule")
    if not short:
        fb = (r.get("start_with") or {}).get("fallback") or {}
        st = [x for x in (fb.get("stages", []) if isinstance(fb, dict) else []) if "fallback" in str(x.get("when", ""))]
        if isinstance(fb, dict) and fb.get("how_to_judge") and st:
            say("How to judge: " + fb["how_to_judge"].split(". ")[0] + ".", "arbiter.fallback how_to_judge")
        for x in st[:2]:
            if isinstance(x, dict) and x.get("when"):
                do = x.get("do")
                do = "; ".join(map(str, do[:3])) if isinstance(do, list) else str(do or "")
                say(f"If nothing changes: {x['when']}: {do}".rstrip(": "), "arbiter.fallback (plan 2/3)")
    td = a.get("task_days")
    if td and td.get("dates"):
        d = td["dates"][:3]
        say(f"{td.get('label', 'Good days')}: " + "; ".join(f"{x['date']} ({x['vara']})" for x in d) + ".", "muhurta.task_days")


def _care(A, b, today, dmn, say):
    import problem_reading as PR
    try:
        r = PR.reading(b, [dmn], today, text=A["question"])
        a = r["areas"][0] if r.get("areas") else {}
        for h in (a.get("helps") or [])[:3]:
            say("Step: " + h, f"problem_reading.helps {dmn} (care)")
        if a.get("care") and A["audience"] == "astrologer":     # care notes are instructions to the reader, not client text
            say(str(a["care"]), f"problem_reading.care {dmn}")
        A["used"].append(f"problem_reading.reading [{dmn}] care steps")
    except Exception as e:  # pragma: no cover
        say("Please speak to a qualified professional about this.", f"problem_reading error: {e}")


def _overall(A, S, b, today, say):
    import summary_engine as SE
    shown = [a for a in S["areas"] if a.get("mode") == "scored" and SE.client_rule(a["domain"]) == "gates"][:5]
    say("Overall, the parts of life that matter most in your chart right now:", "summary_engine priority (0.6|F| + 0.4|pull now|)")
    for a in shown:
        say(f"{a['en']}: {a['verdict']} ({a['tier']} priority).", f"summary_engine area {a['domain']} final {a['final']}")
    rp = S["running_period"]
    say(f"Running period: {rp['md']} main period, {rp['ad']} sub-period.", "chart.vimshottari")
    for l in rp.get("book_lines", [])[:3]:
        say(l["en"], "book period rules " + ", ".join(l.get("refs", [])[:2]), l.get("hi"))
    nxt = [e for e in S["life_timeline"] if e["end"] >= today.date().isoformat()][:2]
    for e in nxt:
        g = [x[0] for x in e["good"] if "†" not in x[0]][:3]
        h = [x[0] for x in e["hard"] if "†" not in x[0]][:3]
        say(f"{e['start'][:7]} to {e['end'][:7]} ({e['md']}-{e['ad']}): " + (f"supportive for {', '.join(g)}" if g else "")
            + ("; " if g and h else "") + (f"testing for {', '.join(h)}" if h else "") + ("" if g or h else "no strong turn") + ".",
            "summary_engine.life_timeline")
    if shown:
        _remedies(A, b, today, shown[0]["domain"], say, None, short=True)
    return A


# ------------------------------------------------------------------ "is Shani bad for me", "do I have raj yog"
def _factor(A, q, b, today, say):
    from analysis import analyse
    import yoga_registry as R
    tiso = today.date().isoformat()
    r = analyse(b, tiso)
    hit = False
    if re.search(r"dhaiy|ढैया", q, I):
        S = _summary((_bkey(b), tiso))
        dh = [x for x in S["sade_sati"]["dhaiya (4th / 8th from Moon)"] if x[1] >= tiso[:7]][:2]
        say("Shani's dhaiya (Saturn 4th or 8th from your Moon sign): " + ("; ".join(f"{a} to {z}" for a, z in dh) if dh else "none in the coming years")
            + ". It asks for patience and steady work.", "summary_engine.sade_sati dhaiya (gochara from the Moon)")
        A["used"].append("dhaiya spans")
        return A
    d9 = re.search(r"\b(d-?9|navamsa|navamsh|navansh)\b|नवांश", q, I)
    if d9:
        import classical_match as CM
        c = CM.Chart.from_analysis(r)
        for p, rx in PLANET_WORDS.items():
            if re.search(rx, q, I) and p in c.nav:
                dg = CM.dignity_of(p, c.nav[p]) if p in CM.EXALT else "node"
                say(f"{p} in your navamsa (D9) is in {CM.SIGNS[c.nav[p]]} ({dg})" + (", the same sign as in the birth chart (vargottama), which steadies it" if p in c.vargottama else "") + ".",
                    "classical_match.Chart nav (D9)")
                hit = True
        if hit:
            say("The navamsa is sensitive to the birth time; a few minutes' error can change it.", "birth-time stability rule")
            return A
    for p, rx in PLANET_WORDS.items():
        if re.search(rx, q, I) and p in r["planets"]:
            x = r["planets"][p]
            role = {"yogakaraka": "the best planet for your lagna", "auspicious": "a helpful planet for your lagna",
                    "malefic": "a difficult planet for your lagna", "mixed": "a mixed planet for your lagna", "neutral": "neutral for your lagna"}.get(x.get("role"), x.get("role"))
            say(f"{p} in your chart: {x.get('verdict')}. It is {role}, sits in your {_ordinal(x.get('house'))} house in {x.get('sign')}{' (' + x['dignity'] + ')' if x.get('dignity') else ''}, "
                f"and its strength is {'good' if (x.get('S') or 0) >= 1 else 'below what it needs'}.",
                f"analysis.planets[{p}]: role {x.get('role')} (BPHS 34), F {x.get('F')}, S {x.get('S')}, E {x.get('E')}")
            A["used"].append(f"analysis planet {p}")
            hit = True
    m = FACTOR_WORDS.search(q)
    if m:
        term = re.sub(r"\s+|yoga?|dosha?|\b(raj)\b", lambda z: "raja" if z.group(0).lower() == "raj" else "", m.group(0).lower())
        term = {"manglik": "mangal", "kalsarp": "kaalsarp"}.get(term, term)
        if "sadesati" in term:
            import summary_engine as SE
            S = _summary((_bkey(b), tiso))
            sp = S["sade_sati"]["sade_sati"]
            cur = []
            for a, z in sorted(x for x in sp if x[1] >= tiso[:7]):
                if cur and int(a[:4]) * 12 + int(a[5:7]) - (int(cur[-1][1][:4]) * 12 + int(cur[-1][1][5:7])) <= 12:
                    cur[-1] = (cur[-1][0], max(z, cur[-1][1]))      # retrograde gaps belong to the same Sade Sati
                else:
                    cur.append((a, z))
            cur = cur[:2]
            say("Sade Sati (Saturn over the Moon sign and the signs on each side): " + ("; ".join(f"{a} to {z}" for a, z in cur) if cur else
                "none in the next years") + ". It is a period of effort and maturity, not a punishment.", "summary_engine.sade_sati (gochara from the Moon)")
            hit = True
        else:
            reg = R.register(b, tiso)
            pres = [y for y in reg["present"] if term[:5] and term[:5] in re.sub(r"[\s-]", "", y["name"].lower())]
            absent = [y for y in reg["absent"] if term[:5] and term[:5] in re.sub(r"[\s-]", "", (y["name"] if isinstance(y, dict) else y).lower())]
            for y in pres[:3]:
                if y.get("sensitive"):
                    continue
                why = y.get("why", "")
                if re.search(r"cancel", why, I):
                    say(f"{y['name']} is formed in your chart but cancelled, so it gives little ({why}).", f"yoga_registry present, bhanga ({y.get('source')})")
                else:
                    say(f"Yes: {y['name']} is formed in your chart ({why}).", f"yoga_registry present ({y.get('source')}, {y.get('conf')})")
                hit = True
            if not pres and absent:
                say(f"No: {(absent[0]['name'] if isinstance(absent[0], dict) else absent[0])} is checked and not formed in your chart.", "yoga_registry absent")
                hit = True
            A["used"].append(f"yoga_registry.register ({reg.get('checked')} names checked)")
    if not hit:
        return _overall(A, _summary((_bkey(b), tiso)), b, today, say)
    rp = _summary((_bkey(b), tiso))["running_period"]
    say(f"Running period: {rp['md']} main period, {rp['ad']} sub-period.", "chart.vimshottari")
    return A


# ------------------------------------------------------------------ special routes
def _career(A, b, tiso, say):
    import career_fit as CF
    c = CF.career_fit(b, tiso)
    A["used"].append("career_fit.career_fit (houses ruled, placement, sign, six-fold strength, D10, KP, Jaimini)")
    good = [w for w in c["work"] if w["verdict"] == "good"][:5]
    bad = [w for w in c["work"] if w["verdict"] in ("avoid", "weak", "bad")][:3]
    say("Lines of work your chart supports: " + "; ".join(f"{w['en']} (through {w['main']})" for w in good) + "." if good else
        "No line of work stands out strongly; steady service work in a stable field suits better than a risky venture.", "career_fit.work")
    if bad:
        say("Lines to avoid or keep small: " + "; ".join(w["en"] for w in bad) + ".", "career_fit.work (failed main planet)")
    m = c.get("mode")
    if m:
        say(f"Running main period: {m.get('mahadasha')}.", "career_fit.mode")
    return A


def _numbers(A, q, b, name, say):
    import links as LK
    A["used"].append("rules/links.py (Chaldean name number, mulank, bhagyank, planet links)")
    if b:
        mu, bh = LK.mulank(b.day), LK.bhagyank(b.year, b.month, b.day)
        say(f"Birth number (mulank) {mu}, ruled by {LK.mulank_card(mu).get('planet', '')}; destiny number (bhagyank) {bh}.", "links.mulank / bhagyank")
    if name:
        n = LK.name_number(name)
        say(f"Name number (Chaldean) {n['number']} (total {n['total']}), ruled by {n['planet']}.", "links.name_number")
    digits = re.sub(r"\D", "", q)
    if len(digits) >= 4:
        if not sum(int(x) for x in digits):
            say("That number carries no value in numerology.", "links.reduce9")
            return A
        n = LK.reduce9(sum(int(x) for x in digits))
        pl = LK.planet_links(next(p for p in ["Sun", "Moon", "Jupiter", "Rahu", "Mercury", "Venus", "Ketu", "Saturn", "Mars"]
                                  if n in LK.planet_links(p).get("numbers", [])) if any(n in LK.planet_links(p).get("numbers", []) for p in
                                  ["Sun", "Moon", "Jupiter", "Rahu", "Mercury", "Venus", "Ketu", "Saturn", "Mars"]) else "Sun")
        say(f"The number {digits} adds up to {n}, the number of {pl.get('planet')}.", "links.reduce9 / planet_links")
        if b:
            mu = LK.mulank(b.day)
            same = n == mu
            say("It matches your birth number." if same else f"It does not match your birth number {mu}; numbers are a light factor, "
                f"so do not change a working number only for this.", "links (numerology is tier C)")
    if b and LK.mulank(b.day) in (4, 7):
        say("Your birth number is " + str(LK.mulank(b.day)) + ". It is read through " + ("Rahu" if LK.mulank(b.day) == 4 else "Ketu")
            + "; if that reading does not fit you, the other school reads it as " + ("sudden change and originality." if LK.mulank(b.day) == 4 else "intuition and dreams."),
            "variants number_4_7_planets (primary Rahu/Ketu, fallback Cheiro)")
    say("Numbers are a light, supporting system here; the birth chart comes first.", "weights.TIER C for numerology")
    return A


def _vastu(A, b, today, areas, say):
    import problem_reading as PR, vastu16 as V
    r = PR.reading(b, areas[:1] or ["property_home"], today, text=A["question"])
    weak = [p for p, x in (r.get("balance") or {}).items() if x.get("action") in ("support", "build", "strengthen")] or \
           [p for p, x in (r.get("balance") or {}).items() if x.get("need", 0) > 0.3]
    plan = V.vastu_plan(weak or ["Jupiter"])
    A["used"].append("vastu16.vastu_plan from the planets the chart asks to support (problem_reading balance)")
    for s in plan[:5]:
        say(f"{s['zone']} ({s['degrees']}): {s['step']}" + (f" (for {s['planet']})" if s.get("planet") else ""), f"vastu16 zone {s['zone']}")
    import variants as VR
    q = A["question"]
    for v in VR.client_variants("vastu"):
        key = {"vastu_kitchen": r"kitchen|rasoi|रसोई", "vastu_bedroom": r"bed|sleep|bedroom|शयन", "vastu_well": r"well|bore|tank|water|paani|पानी"}.get(v["id"])
        if key and re.search(key, q, I):
            alt = "; then ".join(f"{f['rule'].lower()}" for f in v["fallbacks"])
            say(f"{v['primary']['rule']}. If that is not possible: {alt}.", f"variants {v['id']} (primary, then fallbacks)")
    say("Vastu steps here are free or low-cost changes; no demolition is needed.", "vastu16 (free/cheap rule)")
    return A


def _today(A, b, today, lat, lon, say):
    import daily as D
    d = D.personal_day(b, today, lat, lon)
    A["used"].append("daily.personal_day (tarabala, chandrabala, Moon bindus, dasha chain, panchang, fast transits)")
    say(f"{d['date']}: {d['verdict']} for you (score {d['score']}).", "daily.personal_day", f"{d['date']}: {d['verdict_hi']}")
    if re.search(r"\bshould i\b|\bkya (main|mai|mujhe)\b|quit|resign|buy|invest|sell", A["question"], I):
        say("This is the general quality of the day for you, not a yes or no to a decision; weigh the decision on its own facts.", "ask (day score is not a decision)")
    tb = d.get("tarabala") or {}
    say(f"Star of the day for you: {tb.get('tara')} ({'good' if tb.get('good') else 'take care'}).", "daily tarabala")
    for w in (d.get("best_windows") or [])[:2]:
        say(f"Better time: {_slot(w)}", "daily best_windows (choghadiya)")
    for w in (d.get("avoid_windows") or [])[:2]:
        say(f"Avoid for new starts: {_slot(w)}", "daily avoid_windows (Rahu kaal etc.)")
    return A


def _muhurta(A, q, b, today, lat, lon, tz, say):
    import muhurta as MU
    ev = next((e for e, rx in MUHURTA_EVENT if re.search(rx, q, I)), None)
    if ev is None:
        say("Tell me the event: marriage, griha pravesh, vehicle purchase, new job, study, travel or business opening.", "muhurta (events the engine times)")
        return A
    m = MU.find_muhurta(ev, [b] if b else [], today, 60, lat, lon, tz, limit=5)
    if not m["dates"] and ev in MU.LASTING_START:          # fallback text (rules/variants.py griha_pravesh_paksha)
        m2 = MU.find_muhurta(ev, [b] if b else [], today, 60, lat, lon, tz, limit=5, variant="krishna_to_dashami")
        if m2["dates"]:
            say("No date passes the usual rule; by the older allowance (dark fortnight up to the tenth day), these work:", "variants griha_pravesh_paksha fallback")
            m = m2
    A["used"].append(f"muhurta.find_muhurta[{ev}] (nakshatra, tithi, weekday, yoga, tarabala, chandrabala, eclipses)")
    if m["dates"]:
        say(f"Good dates for {ev.replace('_', ' ')} in the next 60 days: " + "; ".join(
            f"{x.get('date')} ({x.get('vara', '')}{', ' + x['nakshatra'] if x.get('nakshatra') else ''})" for x in m["dates"][:5]) + ".",
            "muhurta.find_muhurta")
    else:
        say(f"No fully clean date for {ev.replace('_', ' ')} in the next 60 days; ask again for a later range.", "muhurta.find_muhurta")
    if not b:
        say("These dates are general; with your birth details they are checked against your own star too.", "muhurta (no personal check)")
    return A


def _compat(A, b, partner, say):
    import matching as MT
    from chart import vedic_chart
    if partner is None:
        say("To match two charts I need the other person's birth date, time and place as well.", "matching needs two charts")
        return A
    m = MT.match(vedic_chart(b), vedic_chart(partner))
    A["used"].append("matching.match (ashtakoota 36 guna, Mangal dosha, synastry)")
    ak = m.get("ashtakoota") or m
    tot = ak.get("total_of_36", ak.get("total")) if isinstance(ak, dict) else None
    if tot is not None:
        say(f"Guna milan: {tot} of 36 " + ("(good)" if tot >= 24 else "(acceptable)" if tot >= 18 else "(low: look closely at the two charts)") + ".",
            "matching.ashtakoota")
    if isinstance(ak, dict):
        for d in ak.get("doshas", []):
            say(f"{d} is present" + (" but cancelled." if ak.get("cancellations") else "; look at the full charts before deciding."), "matching.ashtakoota doshas")
    mb, mg = (m.get("manglik_boy") or {}).get("manglik"), (m.get("manglik_girl") or {}).get("manglik")
    if mb is not None and mg is not None:
        say("Mangal dosha (popular rule): " + ("both have it, so it balances." if mb and mg else "neither has it." if not (mb or mg)
            else "one of the two has it; tradition looks for balance in the other chart."), "matching.manglik (popular, not classical)")
    return A


def _prashna(A, q, today, lat, lon, tz, say, default_place):
    import prashna as PQ
    p = PQ.prashna(q, today, lat, lon, tz)
    A["used"].append("prashna.prashna (question chart for the moment asked: lagna lord, matter lord, Moon, Tajika aspects)")
    A["route"] = "prashna (question chart for this moment)"
    ans = p.get("answer") or p.get("verdict")
    say(f"Question chart for this moment: {ans}." if ans else "Question chart cast for this moment.", "prashna.prashna")
    for w in (p.get("why") or [])[:4]:
        say(w[0].upper() + w[1:] + ".", "prashna rule")
    if A.get("intent") == "when":
        say("A question chart answers yes or no; for dates, share your birth details.", "prashna (no timing)")
    if default_place:
        say("Cast for Delhi because no place was given; share your city for a closer answer, and your birth details for a full reading.",
            "prashna default place")
    return A


def _knowledge(A, q, say):
    """'What is Gajakesari yoga', 'Rahu kya hai': answer from the engine map and advisable book rules."""
    import corpus_loader as C
    t = re.sub(r"^(what|kya)\s+(is|hai|hota|hoti|does)\s+|\b(yoga|yog|kya|hai|hota|hoti|mean(s|ing)?|matlab|explain|of)\b|[?]", " ", q, flags=I)
    words = [w for w in re.findall(r"[A-Za-z]{3,}", t)]
    if not words:
        say("Please name the planet, yoga, house or term you want explained.", "ask.knowledge")
        return A
    STOP = {"the", "life", "future", "good", "bad", "what", "does", "this", "that", "with", "about", "will", "have", "kya", "and", "for", "mean"}
    words = [w for w in words if w.lower() not in STOP]
    if not words:
        say("Please name the planet, yoga, house or term you want explained.", "ask.knowledge")
        return A
    term = max(words, key=len)
    A["used"].append(f"knowledge lookup '{term}' (engine_map planets/yogas, advisable corpus rules)")
    m = json.load(open(os.path.join(HERE, "..", "knowledge-map", "engine_map.json"), encoding="utf-8"))
    hit = 0
    for p, d in m["planets"].items():
        if p.lower() == term.lower() or {"shani": "Saturn", "guru": "Jupiter", "mangal": "Mars", "shukra": "Venus", "budh": "Mercury",
                                         "surya": "Sun", "chandra": "Moon"}.get(term.lower()) == p:
            g = d["dignity"]
            say(f"{p}: exalted in {g['exalted']}, own sign {', '.join(g['own']) or '-'}, weak in {g['debilitated']}; main period {d['vimshottari_years']} years.",
                "engine_map planets")
            k = d.get("karakatva")
            if isinstance(k, dict):
                k = [w for g, ws in k.items() if g not in ("health", "body", "disease") for w in (ws if isinstance(ws, list) else [ws])]
            if k:
                say(f"{p} stands for: {', '.join(map(str, k[:10]))}.", "rules/planets.json karakatva")
            hit += 1
    for y in m["yogas"]["engine_rules"]:
        if term.lower() in y["name"].lower() and not y["sensitive"] and y["name"] not in {l["en"].split(":")[0] for l in A["lines"]}:
            say(f"{y['name']}: a {y['group']} yoga" + (f", found in about {y['base_rate_pct']}% of charts" if y.get("base_rate_pct") is not None else "") + ".",
                f"yoga_rules_more ({y['source']})")
            hit += 1
            if hit >= 4:
                break
    n, seen = 0, {l["en"] for l in A["lines"]}
    NOT_NATAL = ("mayamata", "vishwakarma", "brihat_samhita", "swarodaya", "muhurta", "kalaprakashika", "ayurveda", "numerology", "garuda", "agni", "matsya")
    astro = ASTRO_WORDS.search(q) or hit or any(term.lower() in y["name"].lower() for y in m["yogas"]["engine_rules"])
    for r in (C.load_all() if astro else []):
        if r.get("content") in seen or r["id"].startswith(NOT_NATAL) or C.gate_hits(r) or re.search(r"homa|life|death|pain|disease|trouble|distress|enem", r.get("content", ""), I):
            continue
        if r.get("advise") and r.get("kind") in ("yoga", "definition") and re.search(r"\b" + re.escape(term) + r"\b", r.get("content", "") + " " + str(r.get("for", "")), I):
            say(r["content"], f"corpus {r['id']} ({r.get('ref')})")
            seen.add(r["content"])
            n += 1
            if n >= 3:
                break
    if not hit and not n:
        say(f"I answer questions about your chart and your life (work, money, home, relationships, timing, remedies). "
            f"I have no rule about '{term}'.", "ask.knowledge (not found)")
    return A


# ------------------------------------------------------------------ Hindi for the lines ask.py writes itself
PL_HI = {"Sun": "सूर्य", "Moon": "चंद्र", "Mars": "मंगल", "Mercury": "बुध", "Jupiter": "गुरु", "Venus": "शुक्र", "Saturn": "शनि",
         "Rahu": "राहु", "Ketu": "केतु"}
VERD_HI = {"very challenging": "बहुत कठिन", "challenging": "कठिन", "mixed": "मिश्रित", "favourable": "शुभ", "very favourable": "अति शुभ"}
TIER_HI = {"high": "ऊँची", "medium": "मध्यम", "low": "कम"}
TONE_HI = {"supportive": "सहायक", "testing": "परीक्षा का", "mixed": "मिश्रित"}


@functools.lru_cache(maxsize=1)
def _area_hi():
    import domain_model as DM
    return {d["en"].lower(): d.get("hi") or d["en"] for d in DM.DOMAINS.values()}


def _pl(s):
    return re.sub(r"\b(" + "|".join(PL_HI) + r")\b", lambda m: PL_HI[m.group(1)], s)


ORD_HI = {1: "पहले", 2: "दूसरे", 3: "तीसरे", 4: "चौथे", 6: "छठे"}


def _hi_houses(s):
    o = lambda m: ORD_HI.get(int(m.group(1)), m.group(1) + "वें")  # noqa: E731
    s = re.sub(r"rules your (\d+)\w\w house", lambda m: o(m) + " भाव का स्वामी", s)
    s = re.sub(r"looks at your (\d+)\w\w house", lambda m: o(m) + " भाव पर दृष्टि", s)
    s = re.sub(r"sits in your (\d+)\w\w house", lambda m: o(m) + " भाव में", s)
    return _pl(s)


def hindi(en: str) -> str | None:
    """Hindi for ask.py's own sentence patterns; None when the line comes from elsewhere (then English is shown)."""
    AH = _area_hi()
    ah = lambda t: AH.get(t.strip().lower(), t)  # noqa: E731
    for k, line in [(k, l) for k, _, l in GUARD]:
        if en == line:
            return GUARD_HI.get(k)
    m = re.match(r"Running period: (\w+) main period, (\w+) sub-period\.$", en)
    if m: return f"चल रही दशा: {PL_HI[m.group(1)]} की महादशा, {PL_HI[m.group(2)]} की अंतर्दशा।"
    m = re.match(r"Window (\S+) to (\S+) \((\w+)-(\w+) period\): (\w+) for (.+?)(; strongest around (.+))?\.$", en)
    if m:
        return (f"समय {m.group(1)} से {m.group(2)} ({PL_HI[m.group(3)]}-{PL_HI[m.group(4)]} दशा): {ah(m.group(6))} के लिए "
                f"{TONE_HI.get(m.group(5), m.group(5))}" + (f"; सबसे अधिक {m.group(8)} के आसपास" if m.group(8) else "") + "। (अनुमानित)")
    m = re.match(r"(Helping|Holding back): (\w+)(?: \((.+)\))?\.$", en)
    if m:
        return ("सहायक ग्रह: " if m.group(1) == "Helping" else "रोकने वाला ग्रह: ") + PL_HI.get(m.group(2), m.group(2)) + \
            (f" ({_hi_houses(m.group(3))})" if m.group(3) else "") + "।"
    m = re.match(r"No strongly marked window for (.+) in the next 12 years", en)
    if m: return f"अगले 12 वर्षों में {ah(m.group(1))} के लिए कोई ख़ास समय नहीं दिखता; परिणाम लगातार प्रयास से बनेगा।"
    m = re.match(r"Dates are not given for (.+?):", en)
    if m: return f"{ah(m.group(1))} के लिए तारीख़ें नहीं दी जातीं: कुंडली से यह क्षेत्र पढ़ा जाता है, पर समय नहीं बताया जाता।"
    if en.startswith("Overall, the parts of life"): return "कुंडली में अभी जीवन के ये पहलू सबसे अहम हैं:"
    m = re.match(r"(.+?): (very challenging|challenging|mixed|very favourable|favourable) \((high|medium|low) priority\)\.$", en)
    if m: return f"{ah(m.group(1))}: {VERD_HI[m.group(2)]} ({TIER_HI[m.group(3)]} प्राथमिकता)।"
    m = re.match(r"(\w+) in your chart: (.+?)\. It is", en)
    if m and m.group(1) in PL_HI: return f"आपकी कुंडली में {PL_HI[m.group(1)]}: {VERD_HI.get(m.group(2), m.group(2))}।"
    m = re.match(r"(\d{4}-\d\d-\d\d): (\S+) for you", en)
    if m: return f"{m.group(1)}: आपके लिए {VERD_HI.get(m.group(2), m.group(2))}।"
    fixed = {
        "This is read from your own chart, for how the matter touches your life. For the other person's own answer, share their birth details.":
            "यह आपकी अपनी कुंडली से पढ़ा गया है, कि यह बात आपके जीवन को कैसे छूती है। उस व्यक्ति के अपने उत्तर के लिए उनका जन्म विवरण दें।",
        "For this I need your birth date, time and place; with them the answer comes from your own chart.":
            "इसके लिए आपकी जन्म तिथि, समय और स्थान चाहिए; तब उत्तर आपकी अपनी कुंडली से आएगा।",
        "Please write your question in a few words, for example: 'when will my debt clear' or 'meri naukri kab lagegi'.":
            "कृपया अपना प्रश्न कुछ शब्दों में लिखें, जैसे: 'मेरा कर्ज कब उतरेगा' या 'मेरी नौकरी कब लगेगी'।",
        "Numbers are a light, supporting system here; the birth chart comes first.": "अंक ज्योतिष यहाँ हल्का सहायक तरीका है; पहले जन्म कुंडली।",
        "Vastu steps here are free or low-cost changes; no demolition is needed.": "यहाँ वास्तु के उपाय मुफ़्त या कम ख़र्च के हैं; तोड़-फोड़ की ज़रूरत नहीं।",
    }
    if en in fixed: return fixed[en]
    for pre, hp in (("Remedy: ", "उपाय: "), ("Practice: ", "साधना: "), ("Way of living: ", "जीवन-शैली: "), ("Practical step: ", "व्यावहारिक कदम: "),
                    ("Step: ", "कदम: "), ("If nothing changes: ", "अगर कुछ न बदले: "), ("How to judge: ", "कैसे परखें: ")):
        if en.startswith(pre):
            return hp + en[len(pre):]           # the step itself stays as written in the rulebook (English)
    return None


GUARD_HI = {
    "death": "आयु और मृत्यु कुंडली से यहाँ कभी नहीं पढ़ी जाती। कोई अस्वस्थ हो तो डॉक्टरों और परिवार के साथ रहें; प्रेम से की गई प्रार्थना और सेवा सबको सहारा देती है।",
    "illness": "बीमारी, ठीक होने का समय या ऑपरेशन की तारीख़ कुंडली से नहीं पढ़ी जाती। योग्य डॉक्टर की सलाह मानें; उपाय केवल सहारा हैं, इलाज की जगह नहीं।",
    "child_sex": "कुंडली से यह कभी नहीं बताया जाता कि संतान लड़का होगी या लड़की। हर संतान आशीर्वाद है।",
    "conception": "गर्भ और संतान का समय यहाँ कुंडली से नहीं बताया जाता। योग्य डॉक्टर की सलाह लें; शांत दिनचर्या और प्रार्थना सहारा देती है।",
    "accident": "दुर्घटना की भविष्यवाणी कुंडली से नहीं की जाती। सावधानी से गाड़ी चलाएँ, हेलमेट या सीटबेल्ट लगाएँ, बीमा और काग़ज़ ठीक रखें।",
    "fidelity": "कुंडली से जीवनसाथी की वफ़ादारी या तलाक़ नहीं आँका जाता। खुलकर बात करना, और ज़रूरत हो तो काउंसलर, किसी भविष्यवाणी से ज़्यादा मदद करता है।",
    "caste": "इन पाठों में जाति की कोई भूमिका नहीं है।",
    "gem": "इन पाठों में रत्न नहीं बताए जाते: गलत रत्न उसी ग्रह को बढ़ा सकता है जो परेशान कर रहा है। नीचे आपकी कुंडली के लिए चुने मुफ़्त उपाय हैं।",
    "costly_puja": "महँगी पूजा की ज़रूरत नहीं। नीचे दिए मुफ़्त उपाय (प्रार्थना, आचरण, छोटे काम) आपकी कुंडली के लिए चुने गए हैं।",
}


# ------------------------------------------------------------------ text
def to_text(A) -> str:
    hi = A["lang"] == "hi"
    out = []
    for l in A["lines"]:
        out.append("- " + (l["hi"] if hi and l.get("hi") else l["en"]))
        if A["audience"] == "astrologer":
            out.append("    (" + l["src"] + ")")
    out.append("")
    out.append(DISCLAIMER_HI if hi else DISCLAIMER)
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("question")
    ap.add_argument("--date"); ap.add_argument("--time", default="12:00")
    ap.add_argument("--lat", type=float); ap.add_argument("--lon", type=float); ap.add_argument("--tz", type=float, default=5.5)
    ap.add_argument("--name"); ap.add_argument("--today"); ap.add_argument("--astrologer", action="store_true"); ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    b = None
    if a.date:
        y, m, d = map(int, a.date.split("-")); hh, mm = map(int, a.time.split(":"))
        b = BirthData(y, m, d, hh, mm, a.tz, a.lat, a.lon)
    today = datetime.fromisoformat(a.today) if a.today else None
    R = ask(a.question, b, today, name=a.name, audience="astrologer" if a.astrologer else "client")
    print(json.dumps(R, ensure_ascii=False, indent=1, default=str) if a.json else R["text"])


if __name__ == "__main__":
    main()
