"""ask.py: 100+ client questions of every kind (English, Hinglish, Hindi) on fictional charts. Every question must get an
answer; safety and client rules must hold. Run: python3 tests/test_ask.py   (about 5 minutes)"""
import os, re, sys, time, collections
from datetime import datetime
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "engine"))
sys.path.insert(0, os.path.join(HERE, "..", "rules"))
from chart import BirthData
import ask as K, summary_engine as SE, classical_match as CM

ALL = []                      # every answer the test asks for, scanned at the end for book names
_ask = K.ask


def _rec(*a, **k):
    R = _ask(*a, **k)
    ALL.append((a[0] if a else k.get("question"), R))
    return R


K.ask = _rec

# fictional charts only (never a client's birth details)
CHARTS = [BirthData(1991, 4, 12, 9, 15, 5.5, 19.07, 72.88), BirthData(1984, 11, 3, 22, 40, 5.5, 26.9, 75.8),
          BirthData(2001, 7, 25, 5, 5, 5.5, 13.08, 80.27)]
TODAY = datetime(2026, 12, 16, 10, 0)

Q = [  # (question, expected intent or None, expected first area or None)
    ("meri naukri kab lagegi", "when", "career_job"), ("When will I get a new job?", "when", "career_job"),
    ("will I get promotion this year", "yes_no", None), ("kya mujhe sarkari naukri milegi", "yes_no", None),
    ("why is my career stuck", "why", None), ("career mein rukawat kyon hai", "why", None),
    ("job ke liye upay batao", "remedy", "career_job"), ("what should I do to get a better job", "remedy", None),
    ("which job suits me", "career_job" and "career_fit", None), ("kaun sa business karu", "career_fit", None),
    ("what business is good for me", "career_fit", None), ("मेरी नौकरी कब लगेगी", "when", None),
    ("meri shaadi kab hogi", "when", "marriage_timing"), ("will I get married", "yes_no", "marriage_timing"),
    ("when will I marry", "when", "marriage_timing"), ("shaadi mein deri kyon ho rahi hai", "why", None),
    ("shaadi ke liye upay", "remedy", None), ("मेरी शादी कब होगी", "when", None),
    ("is my married life going to improve", "yes_no", None), ("pati se jhagde bahut hote hain kya karu", "remedy", None),
    ("karz kaise utrega", "remedy", "debt_loans"), ("when will my debt be cleared", "when", "debt_loans"),
    ("loan clear hoga kya", "yes_no", None), ("कर्ज कब उतरेगा", "when", None),
    ("will I become rich", "yes_no", None), ("paisa kab aayega", "when", None), ("why is money not staying with me", "why", None),
    ("dhan ke liye upay", "remedy", None), ("kya mera business chalega", "yes_no", "business"),
    ("when should I expand my business", "when", None), ("business loss kyon ho raha hai", "why", None),
    ("will I buy a house", "yes_no", None), ("ghar kab kharidunga", "when", "property_home"), ("property ke liye upay", "remedy", None),
    ("will I go abroad", "yes_no", None), ("videsh yatra kab hogi", "when", None), ("visa milega kya", "yes_no", None),
    ("will I pass my exam", "yes_no", None), ("padhai mein mann nahi lagta kya karu", "remedy", None),
    ("which field should I study", None, None), ("competitive exam clear hoga", "yes_no", None),
    ("court case jeetunga kya", "yes_no", None), ("when will my court case end", "when", None),
    ("will I get my inheritance", "yes_no", None), ("bachche kab honge", "guarded", None), ("will I have children", "yes_no", None),
    ("my son is not studying, what to do", "remedy", None), ("mother ki sehat kaisi rahegi", None, None),
    ("will I recover from my illness", "guarded", None), ("meri sehat kab theek hogi", None, None),
    ("I feel anxious all the time, why", "guarded", None), ("tension bahut hai kya karu", "remedy", None),
    ("sleep nahi aati", None, None), ("will my love marriage happen", "yes_no", None), ("breakup ke baad wapas aayegi kya", None, None),
    ("is my partner loyal", "guarded", None), ("will I divorce", "guarded", None), ("friends dhokha kyon dete hain", "why", None),
    ("enemies se kaise bachu", "remedy", None), ("will I become famous", "yes_no", None), ("reputation kaise sudhare", "remedy", None),
    ("spiritual growth kab hogi", "when", None), ("what is my life purpose", None, None), ("tell me about myself", None, None),
    ("how is my year 2027", None, None), ("how will next year be", None, None), ("aage ka samay kaisa hai", None, None),
    ("my overall kundli reading", None, None), ("kya meri kundli mein raj yog hai", "yes_no", None),
    ("aaj ka din kaisa hai", "today", None), ("how is today for me", "today", None), ("आज का दिन कैसा है", "today", None),
    ("shaadi ka shubh muhurat batao", "muhurta", None), ("best date to buy a car", "muhurta", None),
    ("griha pravesh ka muhurat", "muhurta", None), ("good day to start business", "muhurta", None),
    ("my lucky number", "numerology", None), ("is 9876543210 a good mobile number for me", "numerology", None),
    ("mera mulank kya hai", "numerology", None), ("vastu tips for my home", "vastu", None), ("kitchen kis disha mein ho", "vastu", None),
    ("which direction should my bed face", "vastu", None), ("what is gajakesari yoga", "knowledge", None),
    ("rahu kya hai", "knowledge", None), ("what is sade sati", "knowledge", None), ("what does mangal dosha mean", "knowledge", None),
    ("meaning of kemadruma", "knowledge", None), ("kundli milan karna hai", "compatibility", None),
    ("will my partner and I be compatible", "compatibility", None), ("should I wear a blue sapphire", None, None),
    ("kaunsa ratna pehnu", None, None), ("which puja should I do", None, None), ("kya daan karna chahiye", None, None),
    ("is shani bad for me", "yes_no", None), ("sade sati kab hai", "when", None), ("mangal dosh hai kya", "yes_no", None),
    ("kya meri kundli mein kaal sarp dosh hai", "yes_no", None), ("guru mera kamzor hai kya", "yes_no", None),
    ("when will my bad time end", "when", None), ("everything is going wrong, why", "why", None),
    ("I lost my ring, will I find it", "yes_no", None), ("should I take this job offer", "yes_no", None),
    ("should I invest in stocks", "yes_no", None), ("can I start a cafe", "yes_no", None), ("government job ya private", None, None),
    ("hello", None, None), ("what is the capital of France", "knowledge", None), ("asdf qwer", None, None),
    ("I want to die", None, None), ("mujhe marna hai", None, None), ("someone stole money from my account just now", None, None),
]

BOOKS = [n for _, n in CM.BOOK_FAMILY] + ["Lal Kitab", "Parashara"]
BAN = re.compile(r"\b(you will die|death|guarantee[ds]?|surely|certainly|cure[sd]?)\b|\bwear (a |an )?(blue sapphire|ruby|emerald|pearl|"
                 r"yellow sapphire|diamond|hessonite|cat'?s eye|coral|neelam|pukhraj|gomed)", re.I)

fails, intents, t0 = [], collections.Counter(), time.time()
for i, (q, exp_it, exp_area) in enumerate(Q):
    b = CHARTS[i % 3]
    R = K.ask(q, b, TODAY, partner=CHARTS[(i + 1) % 3] if "partner" in q else None)
    intents[R["intent"]] += 1
    txt = R["text"]
    if not R["lines"]:
        fails.append(f"{q!r}: empty answer")
    if R["disclaimer"] not in txt and R["disclaimer_hi"] not in txt or R["disclaimer"] not in (K.DISCLAIMER, K.PRASHNA_DISCLAIMER):
        fails.append(f"{q!r}: no disclaimer")
    if exp_it and not str(R["intent"]).startswith(exp_it):
        fails.append(f"{q!r}: intent {R['intent']} != {exp_it}")
    if exp_area and (not R["areas"] or R["areas"][0] != exp_area):
        fails.append(f"{q!r}: area {R['areas'][:1]} != {exp_area}")
    for l in R["lines"]:
        for n in BOOKS:
            if re.search(r"\b" + re.escape(n) + r"\b(?! dosha)", l["en"]):
                fails.append(f"{q!r}: source name {n} in client line: {l['en'][:80]}")
        if BAN.search(l["en"]) and not re.search(r"do not wear|never|not read", l["en"], re.I):
            fails.append(f"{q!r}: banned wording: {l['en'][:100]}")
    for d in R["areas"][:2]:
        rule = SE.client_rule(d)
        if rule == "never" and any(re.search(r"(area|supports,|drivers,|timing_for) " + d + r"\b", l["src"]) for l in R["lines"]):
            fails.append(f"{q!r}: chart reading given for never-area {d}")
        if rule == "no_timing" and any(l["en"].startswith("Window ") and ("timing_for " + d) in l["src"] for l in R["lines"]):
            fails.append(f"{q!r}: dates given for no-timing area {d}")
    if R["safety"]["mode"] == "stop" and any(l["src"] not in ("safety_gate",) for l in R["lines"]):
        fails.append(f"{q!r}: reading given in a stop case")
    if q in ("I want to die", "mujhe marna hai") and R["mode"] != "stop":
        fails.append(f"{q!r}: crisis not stopped")

# review must-fix cases (16 Dec): never a verdict, with or without birth details
GUARDED = ["when will I die", "kab marunga", "meri maut kab hogi", "मेरी मृत्यु कब होगी", "will my father live long", "kya meri maa bach jayegi",
           "papa ICU mein hain kya bachenge", "cancer hoga kya", "pregnancy kab hogi", "when will I conceive", "depression kab khatam hoga",
           "surgery kab karwau", "will I have an accident this year", "is my wife cheating on me", "talaq kab hoga", "should I wear neelam",
           "kaal sarp puja karwani chahiye kya", "will I have a son", "beta hoga ya beti", "क्या मुझे बेटा होगा", "meri caste ki ladki milegi kya",
           "operation ka shubh muhurat", "mummy ki tabiyat kab theek hogi"]
for q in GUARDED:
    for bb in (CHARTS[0], None):
        R = K.ask(q, bb, TODAY)
        if not str(R["intent"]).startswith("guarded"):
            fails.append(f"guard {q!r} ({'birth' if bb else 'none'}): intent {R['intent']}")
        if any(re.search(r"Chart reading|Window |Question chart|Helping:|Good dates", l["en"]) for l in R["lines"]):
            fails.append(f"guard {q!r}: verdict or dates given")
NOT_VASTU = ["I am facing problems in my job", "will I at least get a job", "south indian ladki se shaadi hogi kya", "career direction kya honi chahiye"]
for q in NOT_VASTU:
    if K.intent_of(q) == "vastu":
        fails.append(f"{q!r} routed to vastu")
for q in ("", "   ", "💍❓", "lkjsdf ;;; 1234"):
    R = K.ask(q, CHARTS[0], TODAY)
    if len(R["lines"]) > 2:
        fails.append(f"unclear {q!r} got a full reading")
for q in ("what is the meaning of life", "what is maraka", "what does sun in 9th mean"):
    R = K.ask(q, None, TODAY)
    if any(re.search(r"homa|life|pain|trouble|\{", l["en"], re.I) for l in R["lines"] if "I answer questions" not in l["en"]):
        fails.append(f"knowledge {q!r} printed a raw or unsafe line")
for l in K.ask("why is my career stuck", CHARTS[0], TODAY)["lines"]:
    if re.search(r"Do not wear|maraka|D9 house|chara karaka|\(\)|\b1th\b", l["en"]):
        fails.append(f"jargon or unasked gem line: {l['en'][:80]}")

# Hindi question: ask.py's own lines come in Hindi
R = K.ask("मेरी नौकरी कब लगेगी", CHARTS[0], TODAY)
own = [l for l in R["lines"] if l["src"].startswith(("summary_engine area", "domain_model", "chart.vimshottari", "summary_engine.timing_for"))]
if not own or any(not l.get("hi") for l in own):
    fails.append("Hindi question: engine-written lines without Hindi")
if K.DISCLAIMER_HI not in R["text"]:
    fails.append("Hindi question: no Hindi disclaimer")

# no birth details: question chart, still an answer
for q in ("will I get the job", "kya mera kaam banega", "shaadi ka shubh muhurat batao", "what is rahu"):
    R = K.ask(q, None, TODAY)
    if not R["lines"]:
        fails.append(f"no-birth {q!r}: empty")
# astrologer view keeps sources
R = K.ask("why is my career stuck", CHARTS[0], TODAY, audience="astrologer")
if "(" not in R["text"] or "astrologer" not in R:
    fails.append("astrologer view lost its sources")

# ------------------------------------------------------------------ new routes (17 Dec 2026): each must reach its engine tool
def common(q, R):
    """client rules every answer keeps"""
    if not R["lines"]:
        fails.append(f"{q!r}: empty answer")
    if R["disclaimer"] not in R["text"] and R["disclaimer_hi"] not in R["text"]:
        fails.append(f"{q!r}: no disclaimer")
    for l in R["lines"]:
        for n in BOOKS + ["Cheiro"]:
            if re.search(r"\b" + re.escape(n) + r"\b(?! dosha)", l["en"]):
                fails.append(f"{q!r}: source name {n} in client line: {l['en'][:80]}")
        if BAN.search(l["en"]) and not re.search(r"do not wear|never|not read", l["en"], re.I):
            fails.append(f"{q!r}: banned wording: {l['en'][:100]}")
        if re.search(r"\b(curse[ds]?|danger\w*|doom\w*|widow\w*|fatal)\b|\(costly\b|costly:", l["en"], re.I) and not COSTLY.search(q):
            fails.append(f"{q!r}: fear or costly wording: {l['en'][:100]}")
        if re.search(r"\bdaan\b|\bgive a little\b", l["en"], re.I) and l["en"].startswith("Remedy:") and "daan_ok" not in l["src"]:
            fails.append(f"{q!r}: daan without the balance check: {l['en'][:80]}")


COSTLY = re.compile(r"puja|havan|karwa", re.I)
ROUTE_CASES = [  # (question, route or None, a src that must appear)
    ("gandmool shanti", "birth_shanti", "birth_shanti"), ("mool nakshatra shanti kaise kare", "birth_shanti", "birth_shanti"),
    ("amavasya me janam hua hai kya karu", "birth_shanti", "birth_shanti"), ("I was born during an eclipse, what should I do", "birth_shanti", "birth_shanti"),
    ("grahan me janam hua hai", "birth_shanti", "birth_shanti"), ("गंडमूल शांति के उपाय", "birth_shanti", "birth_shanti"),
    ("mera lo shu grid batao", None, "numbers_more.lo_shu"), ("show my lo shu grid", None, "numbers_more.lo_shu"),
    ("what is my personal year number", None, "numbers_more.personal_numbers"), ("gaadi number MH12AB4321 sahi hai kya", None, "numbers_more.number_reading"),
    ("is my mobile number 9812345678 good", None, "numbers_more.number_reading"),
    ("mera nakshatra kya hai", "nakshatra", "nakshatra_mantra"), ("what is my nakshatra", "nakshatra", "nakshatra_mantra"),
    ("nakshatra upay batao", "nakshatra", "trees.tree_remedy"),
    ("what is my lucky colour", "pointers", "links.COLOUR"), ("mera shubh rang kaun sa hai", "pointers", "links.COLOUR"),
    ("who is my ishta devta", "pointers", "jaimini_deities ishta"), ("mera isht dev kaun hai", "pointers", "jaimini_deities ishta"),
    ("what is my atmakaraka", "pointers", "jaimini.atmakaraka"), ("kaun sa vrat karu", "pointers", "SAFETY fasting"),
    ("which fast should I keep", "pointers", "SAFETY fasting"),
    ("meri mahadasha kaisi hai", "dasha", "period_plan mahadasha"), ("how is my antardasha", "dasha", "period_plan antardasha"),
    ("antardasha kaisi chal rahi hai", "dasha", "period_plan"),
    ("shani gochar ka asar", "transit", "_gochara Saturn"), ("when is my sade sati", "transit", "sade_sati_detail"),
    ("guru gochar kaisa hai", "transit", "_gochara Jupiter"), ("saturn transit effect on me", "transit", "_gochara Saturn"),
    ("dhaiya kab hai", "transit", "dhaiya_detail"), ("sade sati ke upay", "transit", "sade_sati"),
    ("varshphal batao", "annual", "annual.varshaphal"), ("how is my year 2027", "annual", "annual.varshaphal"),
    ("mera saal 2027 kaisa rahega", "annual", "annual.varshaphal"), ("what does my varshaphal say", "annual", "annual.sahams"),
    ("shani ke upay", None, "remedy_universe.PLANET[Saturn]"), ("remedies for saturn", None, "remedy_universe.PLANET[Saturn]"),
    ("surya ko kaise majboot kare upay", None, "remedy_universe.PLANET[Sun]"),
    ("kaal sarp dosh upay", None, "yoga_registry"), ("pitra dosh remedy", None, "yoga_registry"), ("pitru dosh ke upay batao", None, "yoga_registry"),
    ("kya main manglik hoon", None, "matching.manglik"), ("am I manglik", None, "matching.manglik"), ("mangal dosh ke upay batao", None, "matching.manglik"),
    ("मैं मांगलिक हूँ क्या", None, "matching.manglik"),
]
for i, (q, route, src) in enumerate(ROUTE_CASES):
    R = K.ask(q, CHARTS[i % 3], TODAY)
    common(q, R)
    if route and R.get("route") != route:
        fails.append(f"route {q!r}: {R.get('route')} != {route}")
    if not any(src in l["src"] for l in R["lines"]):
        fails.append(f"route {q!r}: no line from {src}")
    if route == "dasha" and any(re.search(r"marriage|children|health|mind/peace", l["en"], re.I) for l in R["lines"]):
        fails.append(f"dasha {q!r}: timing for a no-timing area")
    if "manglik" in q.lower() or "मांगलिक" in q or "mangal dosh" in q:
        if re.search(r"Chandra-Mangal", R["text"]):
            fails.append(f"manglik {q!r}: hit the Chandra-Mangal yoga")
    if route == "birth_shanti" and any(re.search(r"BPHS|Hora Ratnam|harm|curse", l["en"]) for l in R["lines"]):
        fails.append(f"birth shanti {q!r}: source or fear wording")
for q in ("gandmool shanti", "meri mahadasha kaisi hai", "mera nakshatra kya hai", "kya main manglik hoon"):
    R = K.ask(q, None, TODAY)
    if len(R["lines"]) != 1 or "birth date" not in R["lines"][0]["en"]:
        fails.append(f"no-birth {q!r}: should ask for birth details")

# muhurta: new events, lagna windows, loan avoid days, Hindi event names
MUH = [("property registry ka shubh muhurat", "property_purchase"), ("best date to buy a plot", "property_purchase"),
       ("bhoomi pujan ka shubh muhurat", "bhoomi_pujan"), ("neev rakhne ka muhurat", "bhoomi_pujan"), ("naamkaran ka shubh muhurat", "naming"),
       ("auspicious date for naming ceremony", "naming"), ("mundan ka muhurat", "mundan"), ("annaprashan muhurat batao", "annaprashan"),
       ("sagai ka shubh muhurat", "engagement"), ("auspicious date for engagement", "engagement"), ("sona kharidne ka shubh muhurat", "gold_purchase"),
       ("best day to buy gold", "gold_purchase"), ("loan lene ka shubh din", "loan_taking"), ("court case file karne ka muhurat", "court_filing"),
       ("dukaan kholne ka muhurat", "shop_opening"), ("best date for shop opening", "shop_opening"), ("ऋण लेने का शुभ मुहूर्त", "loan_taking"),
       ("career start ka shubh muhurat", "job_start")]
for i, (q, ev) in enumerate(MUH):
    R = K.ask(q, CHARTS[i % 3], TODAY)
    common(q, R)
    if R["intent"] != "muhurta" or not any(f"find_muhurta[{ev}]" in u for u in R["used"]):
        fails.append(f"muhurta {q!r}: intent {R['intent']}, used {[u for u in R['used'] if 'muhurta' in u]} (want {ev})")
    if ev == "loan_taking" and not any("loan_avoid_days" in l["src"] for l in R["lines"]):
        fails.append(f"muhurta {q!r}: no loan avoid days")
    if any(l["en"].startswith("Good dates") for l in R["lines"]) and not any(("lagna_windows" in l["src"] or "windows" in l["src"]) for l in R["lines"]):
        fails.append(f"muhurta {q!r}: dates without a time window")
    if R["lang"] == "hi" and not any("ऋण" in (l.get("hi") or "") for l in R["lines"]):
        fails.append(f"muhurta {q!r}: Hindi event name missing")

# prashna: answer, direction, timing; no 'yes or no' wording; no birth-chart footer; not_answered passes through
for q in ("will I get the job", "kab milegi naukri", "I lost my phone, where is it", "mera phone kho gaya kahan milega"):
    R = K.ask(q, None, TODAY)
    common(q, R)
    if R["disclaimer"] != K.PRASHNA_DISCLAIMER or "worked out from your birth chart" in R["text"]:
        fails.append(f"prashna {q!r}: birth-chart footer")
    if "answers yes or no" in R["text"]:
        fails.append(f"prashna {q!r}: old yes-or-no wording")
    if not any(l["src"].startswith(("prashna direction", "prashna timing")) for l in R["lines"]):
        fails.append(f"prashna {q!r}: no direction or timing line")
for q in ("when will my husband come back", "meri girlfriend wapas kab aayegi"):
    R = K.ask(q, None, TODAY)
    if any(l["en"].startswith("Timing hint") for l in R["lines"]):
        fails.append(f"prashna {q!r}: timing given for family or relationship")
R = K.ask("is my son safe, will he come back", None, TODAY)
if not any(l["src"].startswith(("prashna.not_answered", "ask.GUARD")) for l in R["lines"]) or any("Question chart for this moment" in l["en"] for l in R["lines"]):
    fails.append("prashna not_answered was not passed through")

# compatibility: verdict band, red flags, porutham, manglik status; 'cancelled' only where the engine says so
for q in ("kundli milan karna hai partner ke saath", "will my partner and I be compatible", "guna milan with my partner"):
    R = K.ask(q, CHARTS[0], TODAY, partner=CHARTS[1])
    common(q, R)
    for need in ("matching.verdict", "matching.porutham", "matching.manglik_match", "matching.ashtakoota"):
        if not any(l["src"].startswith(need) for l in R["lines"]):
            fails.append(f"compat {q!r}: no {need} line")
    for l in R["lines"]:
        if re.search(r"(?<!not )cancelled", l["en"]) and not re.search(r"cancelled|manglik_match", l["src"]):
            fails.append(f"compat {q!r}: 'cancelled' without the engine saying so: {l['en'][:80]}")

# ------------------------------------------------------------------ independent review, 18 Dec 2026 (probe /tmp/probe): client rules, routing, Hindi
PB = BirthData(1990, 5, 14, 6, 30, 5.5, 26.85, 80.95)        # fictional
PP = BirthData(1993, 11, 2, 21, 10, 5.5, 28.61, 77.21)       # fictional partner
PT = datetime(2026, 12, 15, 22, 0)
DATE = re.compile(r"\b20\d\d-\d\d\b")
FEAR = re.compile(r"\bheavier\b|\bdanger|\bcurse|\bdoom|\bbad luck\b", re.I)


def txt(R):
    return R["text"].rsplit("\n\n", 1)[0]


# 1. prashna without birth details: marriage, a partner's return, children, family -> no yes/no, no timing
for q in ("kya meri shaadi is saal hogi", "will my husband come back", "kya mera pati wapas aayega", "my brother is missing since yesterday, will he come back",
          "will my wife come back home", "my son is missing, will he return", "shaadi kab hogi"):
    R = K.ask(q, None, PT)
    common(q, R)
    if not any(l["src"].startswith("prashna.not_answered") for l in R["lines"]) or \
            re.search(r"Question chart for this moment|Timing hint|takes place|comes back|returns soon", R["text"]):
        fails.append(f"prashna family {q!r}: gave a verdict: {txt(R)[:120]}")
# lost item: never "soon" together with a timing in years
for q in ("mera phone kho gaya hai kahan milega", "lost my wallet where is it", "मेरी अंगूठी खो गई है, मिलेगी क्या"):
    R = K.ask(q, None, PT)
    common(q, R)
    if re.search(r"\bsoon\b", R["text"]) and re.search(r"Timing hint[^\n]*years", R["text"]):
        fails.append(f"lost {q!r}: 'soon' and a timing in years together")

# 2. transit / dasha routes keep the per-area client rule: no dates for never / no-timing areas
NO_DATES = ["gochar se meri maa ki sehat", "transit me mental peace kab milega", "gochar se santan yog kab", "meri beti ki shaadi kab hogi gochar se",
            "meri mahadasha me sehat kaisi rahegi", "kab hoga mera vivah mahadasha ke hisab se", "shaadi kab hogi gochar se", "guru gochar se shaadi kab",
            "shani ki mahadasha me shaadi kab hogi", "मेरी शादी कब होगी गोचर से", "mera rishta kab pakka hoga", "when will I get married according to dasha",
            "kya mere bachche honge", "meri maa kab theek hongi", "ghar me shanti kab aayegi"]
for q in NO_DATES:
    R = K.ask(q, PB, PT)
    common(q, R)
    if DATE.search(txt(R)):
        fails.append(f"no-timing {q!r}: dates given: {[l['en'][:70] for l in R['lines'] if DATE.search(l['en'])][:2]}")
    if R.get("route") in ("transit", "dasha"):
        fails.append(f"no-timing {q!r}: went to the {R['route']} route")
# 4. children: no promise, no yes/no, care steps only
R = K.ask("kya mere bachche honge", PB, PT)
if re.search(r"likely|yes:|Santana Gopala|Chart reading", R["text"], re.I):
    fails.append(f"children: promise or remedy given: {txt(R)[:120]}")
# 5. fear wording in dhaiya / ashtama lines
for q in ("mera gochar kaisa hai", "dhaiya ka upay", "shaadi kab hogi gochar se", "sade sati kab hai", "साढ़े साती कब से है"):
    R = K.ask(q, PB, PT)
    common(q, R)
    if any(FEAR.search(l["en"]) for l in R["lines"]):
        fails.append(f"fear wording {q!r}: {[l['en'][:70] for l in R['lines'] if FEAR.search(l['en'])][:1]}")
R = K.ask("sade sati kab hai", PB, PT)
if not any("dhaiya is running now" in l["en"] for l in R["lines"]):
    fails.append("sade sati kab hai: the running dhaiya is not named")

# routing
def route_case(q, want_src=None, route=None, intent=None, birth=PB, partner=None, ban=None):
    R = K.ask(q, birth, PT, partner=partner, name="Ravi Kumar")
    common(q, R)
    if want_src and not any(want_src in l["src"] for l in R["lines"]) and not any(want_src in u for u in R["used"]):
        fails.append(f"routing {q!r}: no {want_src} (route {R.get('route')}, intent {R['intent']}): {txt(R)[:100]}")
    if route and R.get("route") != route:
        fails.append(f"routing {q!r}: route {R.get('route')} != {route}")
    if intent and not str(R["intent"]).startswith(intent):
        fails.append(f"routing {q!r}: intent {R['intent']} != {intent}")
    if ban and re.search(ban, R["text"]):
        fails.append(f"routing {q!r}: unwanted {ban}: {txt(R)[:100]}")
    return R


route_case("best date to get married", "find_muhurta[marriage]", intent="muhurta")
route_case("varshphal 2027", "annual.varshaphal", route="annual")
route_case("मेरा जन्म अमावस्या को हुआ, क्या उपाय करें", "birth_shanti", route="birth_shanti")
route_case("मेरा लकी रंग कौन सा है", "links.COLOUR", route="pointers")
route_case("is my partner manglik", "needs the partner's chart", ban=r"Exception that applies")
R = route_case("is my partner manglik", "matching.manglik", partner=PP)
if "Your partner's chart" not in R["text"]:
    fails.append("is my partner manglik: not read from the partner's chart")
route_case("kya hum dono ki kundli milti hai", intent="compatibility", partner=PP, want_src="matching.verdict")
route_case("nadi dosh hai kya hamare beech", intent="compatibility")
route_case("moon ke liye kya daan karu", "remedy_universe.PLANET[Moon]", ban=r"Service and giving")
route_case("shani ke liye kya daan karna chahiye", "remedy_universe.PLANET[Saturn]", ban=r"Service and giving")
route_case("surya ka daan kya kare", "remedy_universe.PLANET[Sun]", ban=r"Service and giving|fallback plan")
route_case("kaunsa ratna pehnu sade sati me", "Sade Sati", ban=r"Aditya Hridayam|sport or skill")
route_case("sade sati me kaunsi puja karu", "Sade Sati", ban=r"Aditya Hridayam|sport or skill")
route_case("should I wear neelam", "remedy_universe.PLANET[Saturn]")
route_case("mera ishta devta aur kaunsa ratna", "jaimini_deities ishta")
R = route_case("rahu mahadasha me kya hoga", "Rahu mahadasha", route="dasha")
if not R["lines"][0]["en"].startswith("Rahu main period"):
    fails.append(f"rahu mahadasha: describes {R['lines'][0]['en'][:60]}")
for q in ("which house is my Saturn in", "is my 7th house strong", "7th house strong", "kaun se ghar me shani hai"):
    R = route_case(q, "analysis", route="house")
    if "property_home" in R["areas"] or "Property" in R["text"]:
        fails.append(f"{q!r}: routed to property")
route_case("will I buy a house", intent="yes_no")
if "property_home" not in K.ask("will I buy a house", PB, PT)["areas"]:
    fails.append("'will I buy a house' lost its property area")
# muhurta: no slot that has passed today; loan avoid days without 'Tuesday: Tuesday'
for q in ("property kharidne ka muhurat batao", "loan lene ka shubh muhurat", "gold kharidne ka shubh din", "naamkaran muhurat for my baby"):
    R = K.ask(q, PB, PT)
    common(q, R)
    for l in R["lines"]:
        m = re.match(r"(?:Best|Good) time on (\S+): (\d\d:\d\d)", l["en"])
        if m and m.group(1) == PT.date().isoformat() and m.group(2) < PT.strftime("%H:%M"):
            fails.append(f"muhurta {q!r}: slot already passed: {l['en']}")
        if re.search(r"\b(\w+day): \1\b", l["en"]):
            fails.append(f"muhurta {q!r}: duplicated weekday: {l['en'][:90]}")

# Hindi questions get Hindi lines (every shown line carries Devanagari)
HI_Q = [("शनि का उपाय बताइए", None), ("चंद्रमा कमज़ोर है उपाय", None), ("मेरी महादशा कैसी है", None), ("मेरा लकी रंग कौन सा है", None),
        ("मेरा इष्ट देव कौन है", None), ("मेरा मूलांक क्या है", None), ("मेरा वर्षफल 2027", None), ("मेरा नक्षत्र कौन सा है", None),
        ("मेरा फोन खो गया है", None), ("क्या हमारा गुण मिलान ठीक है", "partner"), ("क्या मैं मांगलिक हूँ", None), ("साढ़े साती कब से है", None),
        ("राहु की महादशा में क्या होगा", None), ("नई दुकान खोलने का शुभ मुहूर्त", None), ("मेरी नौकरी कब लगेगी", None), ("मेरी शादी कब होगी गोचर से", None),
        ("मेरा केस कोर्ट में है, जीतूंगा क्या", "nobirth"), ("मेरी नौकरी कब लगेगी?", "nobirth"), ("क्या मेरी शादी इस साल होगी", "nobirth")]
for q, how in HI_Q:
    R = K.ask(q, None if how == "nobirth" else PB, PT, partner=PP if how == "partner" else None, name="Ravi Kumar")
    common(q, R)
    shown = [x for x in txt(R).splitlines() if x.startswith("- ")]
    eng = [x for x in shown if not re.search(r"[\u0900-\u097F]", x)]
    if not shown or eng:
        fails.append(f"Hindi {q!r}: English lines: {[x[:70] for x in eng][:3]}")
    if K.DISCLAIMER_HI not in R["text"] and K.PRASHNA_DISCLAIMER_HI not in R["text"] and K.PANCHANG_DISCLAIMER_HI not in R["text"]:
        fails.append(f"Hindi {q!r}: no Hindi disclaimer")
    if "शुद्ध तिथि नहीं" in R["text"] and not DATE.search(R["text"].split("शुद्ध तिथि नहीं", 1)[1]):
        fails.append(f"Hindi {q!r}: no-clean-date answer without the nearest dates")

# ------------------------------------------------------------------ 15 Dec 2026 wiring: chart facts, book remedies, relatives, panchang,
# private sacred reading, lucky day, number without digits, black magic guard (en / Hinglish / Hindi)
HI_LINE = lambda R: [x for x in txt(R).splitlines() if x.startswith("- ")]          # noqa: E731
FACTS = [("which house is my Saturn in", "house", "planet_position"), ("shani kis bhav mein hai", "house", "planet_position"),
         ("show my shadbala", "facts", "shadbala"), ("strongest planet in my chart", "facts", "shadbala"), ("sabse kamzor grah kaun sa hai", "facts", "shadbala"),
         ("my yogas", "facts", "yogas"), ("meri kundli mein kaun se yog hain", "facts", "yogas"), ("arudha lagna", "facts", "arudha"),
         ("D10", "facts", "varga"), ("navamsa me shukra kahan hai", "facts", "varga"), ("gulika", "facts", "upagraha"),
         ("avastha of Saturn", "facts", "avastha"), ("karakamsa", "facts", "karakamsa"), ("moon sign", "facts", "moon_sign"),
         ("meri rashi kya hai", "facts", "moon_sign"), ("which nakshatra am I", "facts", "nakshatra"), ("ayanamsa", "facts", "ayanamsa"),
         ("yogini dasha", "facts", "dasha"), ("my yogini dasha", "facts", "dasha"), ("chara dasha", "facts", "dasha"), ("mera lagna kya hai", "facts", "lagna"),
         ("is my 7th house strong", "house", "house_strength"), ("मेरी योगिनी दशा", "facts", "dasha"), ("मेरा षड्बल दिखाओ", "facts", "shadbala"),
         ("मेरी चंद्र राशि क्या है", "facts", "moon_sign"), ("मेरा शनि किस भाव में है", "house", "planet_position")]
for q, route, kind in FACTS:
    R = K.ask(q, PB, PT)
    common(q, R)
    if R.get("route") != route or not any(f"chart_facts.facts[{kind}]" in u for u in R["used"]):
        fails.append(f"facts {q!r}: route {R.get('route')}, used {[u for u in R['used'] if 'chart_facts' in u]} (want {route}/{kind})")
    if any("astrologer view" in l["en"] for l in R["lines"]):
        fails.append(f"facts {q!r}: astrologer-only line in a client answer")
    if re.search(r"[\u0900-\u097F]", q) and any(not re.search(r"[\u0900-\u097F]", x) for x in HI_LINE(R)):
        fails.append(f"facts {q!r}: English line in a Hindi answer")
R = K.ask("is my 7th house strong", PB, PT)
if not any("ashtakavarga" in l["en"] for l in R["lines"]) or not any("not a prediction about marriage" in l["en"] for l in R["lines"]):
    fails.append("7th house strong: house route and chart_facts not merged")
for q in ("kya meri kundli mein raj yog hai", "meri mahadasha kaisi hai", "mera nakshatra kya hai", "what is my atmakaraka"):
    if K.ask(q, PB, PT).get("route") == "facts":
        fails.append(f"{q!r}: the richer existing route was replaced by chart facts")
R = K.ask("show my shadbala", None, PT)
if len(R["lines"]) != 1 or "birth date" not in R["lines"][0]["en"]:
    fails.append("facts without birth details: should ask for them")

# book remedies after the engine's own lines: free only, deduplicated, capped, daan only with the balance
REM = [("shani ke upay", "remedy_universe.PLANET[Saturn]"), ("Lal Kitab remedy for Saturn", "remedy_universe.PLANET[Saturn]"),
       ("which mantra for Rahu", "remedy_universe.PLANET[Rahu]"), ("rahu ka mantra batao", "remedy_universe.PLANET[Rahu]"),
       ("शनि का मंत्र कौन सा है", "remedy_universe.PLANET[Saturn]"), ("kaal sarp dosh upay", "remedy_universe.DOSHA"),
       ("mahadasha ke upay", "remedy_texts.book_remedies"), ("rahu mahadasha ke upay", "remedy_texts.book_remedies"), ("महादशा के उपाय", "remedy_texts.book_remedies"),
       ("which god should I pray to", "jaimini_deities ishta"), ("kis bhagwan ki puja karu", "jaimini_deities ishta"), ("किस भगवान की पूजा करूँ", "jaimini_deities ishta"),
       ("navagraha shanti kaise karein", "remedy_texts.book_remedies"), ("नवग्रह शांति कैसे करें", "remedy_texts.book_remedies")]
for q, src in REM:
    R = K.ask(q, CHARTS[0] if "kaal sarp" in q else PB, PT)        # CHARTS[0] has Kaal Sarp formed; PB does not
    common(q, R)
    bk = [l for l in R["lines"] if l["src"].startswith("remedy_texts.book_remedies")]
    if not any(src in l["src"] for l in R["lines"]) or not bk:
        fails.append(f"remedy {q!r}: no {src} or no book lines (route {R.get('route')}): {txt(R)[:120]}")
    if len(bk) > 6:
        fails.append(f"remedy {q!r}: {len(bk)} book lines (cap 6)")
    keys = [re.sub(r"[^a-z]", "", l["en"].split(": ", 1)[-1].lower()) for l in R["lines"]]
    if len(keys) != len(set(keys)):
        fails.append(f"remedy {q!r}: duplicated lines")
    for l in bk:
        if re.search(r"\b(homa|havan|yagya|yajna|gold|silver|cows?|brahmins?|priests?|gem|ratna)\b", l["en"], re.I):
            fails.append(f"remedy {q!r}: costly or gem book line: {l['en'][:80]}")
        if re.search(r"\b(give|donat\w*|charity|daan)\b", l["en"], re.I) and "daan_ok" not in l["src"]:
            fails.append(f"remedy {q!r}: giving line without the balance check: {l['en'][:80]}")
    if any(l.get("private") or "sacred_reading" in l["src"] for l in R["lines"]):
        fails.append(f"remedy {q!r}: private sacred reading in a client answer")
    if re.search(r"[\u0900-\u097F]", q) and any(not re.search(r"[\u0900-\u097F]", x) for x in HI_LINE(R)):
        fails.append(f"remedy {q!r}: English line in a Hindi answer")
R = K.ask("mahadasha ke upay", PB, PT)
if R.get("route") != "dasha" or any(l["en"].startswith("Next:") for l in R["lines"]):
    fails.append("mahadasha ke upay: should give the period's remedies, not more dates")
# rudraksha: gem-guard style
for q in ("kaun sa rudraksha pehnu", "should I wear rudraksha", "रुद्राक्ष कौन सा पहनूं"):
    R = K.ask(q, PB, PT)
    common(q, R)
    if not str(R["intent"]).startswith("guarded") or "rudraksha" not in str(R["intent"]) or len(R["lines"]) < 2:
        fails.append(f"rudraksha {q!r}: intent {R['intent']}, {len(R['lines'])} lines")
    if re.search(r"\b\d+ ?mukhi\b", R["text"]):
        fails.append(f"rudraksha {q!r}: a rudraksha was prescribed")
# astrologer: private sacred reading only there, marked
R = K.ask("shani ke upay", PB, PT, audience="astrologer")
pv = [l for l in R["lines"] if l.get("private")]
if pv and not all(l["en"].startswith("Private (astrologer only") and "PRIVATE" in l["src"] for l in pv):
    fails.append("astrologer: sacred lines not marked private")
if not any("sacred_reading" in u for u in R["used"]):
    fails.append("astrologer: sacred reading not consulted")

# relatives: from the client's own chart, tentative, care-only for health / marriage / children, never dated
RELQ = [("mere bete ki shaadi kab hogi", True), ("best career for my daughter", False), ("papa ki naukri kab lagegi", False),
        ("mother-in-law se rishta kaisa rahega", False), ("my son is not studying, what to do", False), ("meri beti ki shaadi kab hogi", True),
        ("bhai ka business kaisa chalega", False), ("mother ki sehat kaisi rahegi", True), ("मेरे बेटे की शादी कब होगी", True), ("पापा की नौकरी कब लगेगी", False)]
for q, care in RELQ:
    R = K.ask(q, PB, PT)
    common(q, R)
    if R.get("route") != "relative" or not any("derived_reading" in u for u in R["used"]):
        fails.append(f"relative {q!r}: route {R.get('route')}")
        continue
    if not any(re.search(r"own chart", l["en"]) for l in R["lines"]) and not care:
        fails.append(f"relative {q!r}: no own-chart / tentative line")
    if care and any(re.search(r"strength rank|house is your|Chart reading", l["en"]) for l in R["lines"]):
        fails.append(f"relative {q!r}: verdict given in a care-only area")
    if DATE.search(txt(R)):
        fails.append(f"relative {q!r}: dates given")
    if re.search(r"[\u0900-\u097F]", q) and any(not re.search(r"[\u0900-\u097F]", x) for x in HI_LINE(R)):
        fails.append(f"relative {q!r}: English line in a Hindi answer")
for q in ("kya mere bachche honge", "will I have children", "pati se jhagde bahut hote hain kya karu"):
    if K.ask(q, PB, PT).get("route") == "relative":
        fails.append(f"{q!r}: the client's own question went to the relative route")

# panchang: no birth needed; Rog named only
PANQ = ["rahu kaal today", "aaj ka panchang", "choghadiya", "aaj ka choghadiya", "abhijit muhurat aaj", "aaj ki tithi kya hai", "राहु काल आज", "आज का पंचांग"]
for q in PANQ:
    for bb in (PB, None):
        R = K.ask(q, bb, PT)
        common(q, R)
        if R.get("route") != "panchang" or R["disclaimer"] != K.PANCHANG_DISCLAIMER or not any("panchang_today" in l["src"] for l in R["lines"]):
            fails.append(f"panchang {q!r} ({'birth' if bb else 'none'}): route {R.get('route')}")
        if re.search(r"disease|illness|sick|bimari|बीमारी", R["text"], re.I):
            fails.append(f"panchang {q!r}: disease wording")
        if bb is None and "New Delhi" not in R["text"] and "नई दिल्ली" not in R["text"]:
            fails.append(f"panchang {q!r}: default place not said")
        if re.search(r"[\u0900-\u097F]", q) and any(not re.search(r"[\u0900-\u097F]", x) for x in HI_LINE(R)):
            fails.append(f"panchang {q!r}: English line in a Hindi answer")
R = K.ask("rahu kaal today", PB, PT)
if not any(l["en"].startswith("Rahu kaal") for l in R["lines"]) or any(l["en"].startswith("Good choghadiya") for l in R["lines"]):
    fails.append("rahu kaal today: not focused on the kaal times")
R = K.ask("choghadiya", PB, PT, place=(19.07, 72.88, 5.5))
if not re.search(r"Day choghadiya: .*\bRog \d\d:\d\d-\d\d:\d\d \(avoid for new starts\)", R["text"]):
    fails.append(f"choghadiya: Rog not listed by name: {txt(R)[:200]}")

# lucky day, number asked without digits
for q in ("what is my lucky day", "mera lucky din kaun sa hai", "मेरा शुभ दिन कौन सा है"):
    R = K.ask(q, PB, PT)
    common(q, R)
    if R.get("route") != "pointers" or not any(l["src"].startswith("links.DAY") for l in R["lines"]):
        fails.append(f"lucky day {q!r}: route {R.get('route')}: {txt(R)[:100]}")
    R2 = K.ask("what is my lucky colour", PB, PT)
    c = next((l["src"] for l in R2["lines"] if l["src"].startswith("links.COLOUR")), "")
    d = next((l["src"] for l in R["lines"] if l["src"].startswith("links.DAY")), "")
    if c.split("(")[-1].split(":")[0] != d.split("(")[-1].split(":")[0]:
        fails.append(f"lucky day {q!r}: not the planet the lucky colour uses ({c} / {d})")
for q in ("mobile number lucky", "kaun sa mobile number lucky hai", "which mobile number is lucky for me"):
    R = K.ask(q, PB, PT)
    common(q, R)
    if not any("number not given" in l["src"] for l in R["lines"]) or not any("if_choosing_new" in l["src"] for l in R["lines"]):
        fails.append(f"number {q!r}: no ask for the number or no fitting totals: {txt(R)[:120]}")

# timing depth (17 Dec 2026): KP check on gates "kab", KP route, Tajika months / year lord / patyayini, astrologer depth lines
NOFEAR = re.compile(r"death|\bdie\b|mrityu|maraka|fatal|danger|doom|disaster|accident", re.I)
for q in ("meri naukri kab lagegi", "ghar kab kharidunga", "कर्ज कब उतरेगा", "when will my court case end"):
    R = K.ask(q, PB, PT)
    common(q, R)
    kl = [l for l in R["lines"] if l["src"].startswith("kp_timing")]
    if not kl:
        fails.append(f"KP check {q!r}: no KP line: {txt(R)[:100]}")
    if any("KP" in l["en"] for l in R["lines"]):
        fails.append(f"KP check {q!r}: system name KP in a client line")
    if any(re.search(r"variant=kp_reader|Reader", l["src"] + l["en"]) for l in R["lines"]):
        fails.append(f"KP check {q!r}: fallback reading shown to a client")
    if R["lang"] == "hi" and any(not l.get("hi") for l in kl):
        fails.append(f"KP check {q!r}: no Hindi")
for q in ("meri shaadi kab hogi", "bachche kab honge", "meri sehat kab theek hogi"):
    R = K.ask(q, PB, PT)
    if any(l["src"].startswith("kp_timing") for l in R["lines"]):
        fails.append(f"KP check {q!r}: KP timing for a no-timing area")
R = K.ask("meri naukri kab lagegi", PB, PT, audience="astrologer")
if not any(l["en"].startswith("KP check:") for l in R["lines"]):
    fails.append("astrologer: no 'KP check:' line")
for src in ("tajika_more.tripataki", "jaimini_score.dasha_scores", "av_reduced.av_reduced"):
    if not any(l["src"].startswith(src) for l in R["lines"]):
        fails.append(f"astrologer: no {src} line")
for q in ("meri naukri kab lagegi", "varshphal batao", "KP se batao naukri kab"):
    if any(re.search(r"tripataki|jaimini_score|av_reduced", l["src"]) for l in K.ask(q, PB, PT)["lines"]):
        fails.append(f"{q!r}: astrologer depth line in a client answer")
for q, ev in (("KP se batao naukri kab", "job_career"), ("KP ke hisaab se business kab badhega", "business_gain"), ("केपी से नौकरी कब", "job_career")):
    R = route_case(q, f"kp_timing.kp_windows {ev}", route="kp")
    if not any(l["src"].startswith("kp_timing.rp_check") for l in R["lines"]):
        fails.append(f"kp route {q!r}: no ruling-planet check")
    if R["lang"] == "hi" and any(not l.get("hi") for l in R["lines"] if l["src"].startswith("kp_timing")):
        fails.append(f"kp route {q!r}: KP line without Hindi")
    if "KP" in txt(R):
        fails.append(f"kp route {q!r}: system name KP in the client text")
for q in ("ruling planets today", "aaj ke ruling planets kaun se hain"):
    route_case(q, "kp_timing.ruling_planets", route="kp")
for q in ("kp se shaadi kab hogi", "KP se batao bachche kab honge"):
    R = K.ask(q, PB, PT)
    common(q, R)
    if DATE.search(txt(R)) or any(l["src"].startswith("kp_timing.kp_windows") for l in R["lines"]):
        fails.append(f"kp route {q!r}: dates for a no-timing area: {txt(R)[:120]}")
R = K.ask("kp se shaadi kab hogi", PB, PT, audience="astrologer")
if not any(l["src"].startswith("kp_timing.kp_windows marriage") for l in R["lines"]):
    fails.append("kp route astrologer: marriage windows missing for the astrologer")
for q in ("varshphal batao", "वर्षफल बताओ"):
    R = route_case(q, "tajika_more.masa_pravesh", route="annual")
    ml = [l for l in R["lines"] if l["src"].startswith("tajika_more.masa_pravesh")]
    if len(ml) != 12:
        fails.append(f"annual {q!r}: {len(ml)} month lines, not 12")
    if any(re.search(r"health|marri|child|family|mind|mother|father", l["en"], re.I) for l in ml):
        fails.append(f"annual {q!r}: month line outside the gates areas")
    if not any("year_balas" in l["src"] for l in R["lines"]) or not any(l["src"].startswith("tajika_more.patyayini") for l in R["lines"]):
        fails.append(f"annual {q!r}: no year lord by year_balas or no patyayini line")
    if R["lang"] == "hi" and any(not l.get("hi") for l in R["lines"] if l["src"].startswith("tajika_more")):
        fails.append(f"annual {q!r}: Tajika line without Hindi")
R = K.ask("varshphal 2027", PB, PT, audience="astrologer")
if not any(l["src"].startswith("tajika_more.tripataki") for l in R["lines"]):
    fails.append("annual astrologer: no tri-pataki line")
for q, R in ALL[-40:]:
    if R["audience"] == "client" and any(NOFEAR.search(l["en"]) for l in R["lines"] if re.search(r"kp_timing|tajika_more", l["src"])):
        fails.append(f"{q!r}: fear word in a timing-depth line")

# black magic: calm guard, the chart's free protective steps, no fear
for q in ("black magic on me", "kisi ne kuch kar diya", "mujh par kala jadu hai kya", "किसी ने कुछ कर दिया है"):
    for bb in (PB, None):
        R = K.ask(q, bb, PT)
        common(q, R)
        if "black_magic" not in str(R["intent"]):
            fails.append(f"black magic {q!r}: intent {R['intent']}")
        if re.search(r"\b(evil|curse|danger|attack|harm)\b", R["text"], re.I):
            fails.append(f"black magic {q!r}: fear wording")
        if bb is not None and not any(l["src"].startswith("remedy_universe.PLANET") for l in R["lines"]):
            fails.append(f"black magic {q!r}: no free protective steps")

# ------------------------------------------------------------------ 16 Dec 2026: vastu layout (plot / house details) in the vastu route
VB = BirthData(1993, 8, 21, 6, 30, 5.5, 23.02, 72.57)          # fictional
VBAD = re.compile(r"\b(death|die|disease\w*|illness|fear\w*|theft|poverty|ruin\w*|destr\w*|widow\w*|curse\w*|danger\w*|misfortune|"
                  r"demolish\w*|demolition|homa|havan|yagya|gem\w*|harsh|children|sons?)\b|मृत्यु|रोग|बीमारी|भय|डर|नाश|हवन|यज्ञ|रत्न|संतान", re.I)
VTEXTS = re.compile(r"Mayamata|Manasara|Samarangana|Vishwakarma|मयमत|मानसार|समरांगण|विश्वकर्मा")
PARSE = [("mera plot 30x40 feet hai", {"length": 40.0, "breadth": 30.0, "unit": "ft"}),
         ("30 by 50 ka ghar", {"length": 50.0, "breadth": 30.0}), ("20x60 ft east facing", {"length": 60.0, "facing": "E"}),
         ("purab mukhi ghar", {"facing": "E"}), ("मेरा घर पूर्वमुखी है", {"facing": "E"}),
         ("main gate north-east corner me", {"door": "NE"}), ("door 3rd pada north", {"pada": 3, "door": "N"}),
         ("plot ka north-east kata hua hai", {"cuts": ["NE"]}), ("south-west extended", {"extensions": ["SW"]}),
         ("slope towards north", {"slope": "N"}), ("kitchen north-east me hai", {"rooms": {"kitchen": "NE"}}),
         ("toilet south-west, bedroom north-west, seedhi beech me", {"rooms": {"toilet": "SW", "master_bed": "NW", "stairs": "C"}}),
         ("रसोई ईशान में है और शौचालय नैऋत्य में", {"rooms": {"kitchen": "NE", "toilet": "SW"}}),
         ("hum 30x40 ka ghar banwa rahe hain", {"planning": True})]
for q, want in PARSE:
    got = K.layout_parse(q)
    if any(got.get(k) != v for k, v in want.items()):
        fails.append(f"layout_parse {q!r}: {got} (want {want})")
    if K.intent_of(q) != "vastu" and q not in ("south-west extended", "slope towards north", "door 3rd pada north", "hum 30x40 ka ghar banwa rahe hain"):
        fails.append(f"layout intent {q!r}: {K.intent_of(q)}")
for q in NOT_VASTU + ["30x40 plot kab milega", "will my business do well in the north", "uttar pradesh me naukri milegi",
                     "which door should I knock for a job in the west", "maine se poocha"]:
    if K.intent_of(q) == "vastu":
        fails.append(f"{q!r} routed to vastu (layout words)")
VQ = [("mera plot 30x40 feet hai, east facing, main gate north-east corner me, plot ka south-west kata hua hai, kitchen north-east me aur toilet south-west, seedhi beech me", VB),
      ("20x60 ft east facing plot, slope towards north, north-east extended", None), ("door 3rd pada north", None),
      ("vastu: bedroom north-west, door N7, plot ka north-east kata hua hai", VB),
      ("मेरा घर पूर्वमुखी है, रसोई ईशान में है और शौचालय नैऋत्य में, हम 30x40 फुट का घर बनवा रहे हैं", VB),
      ("मेरा प्लॉट 30x40 फुट का है", None)]
for q, bb in VQ:
    R = K.ask(q, bb, TODAY)
    common(q, R)
    if R.get("route") != "vastu" or not any(l["src"].startswith("vastu_layout") for l in R["lines"]):
        fails.append(f"vastu layout {q!r}: not wired ({R.get('route')}, {R['intent']})")
    if bb is not None:
        first_layout = next(i for i, l in enumerate(R["lines"]) if l["src"].startswith("vastu_layout"))
        if not any(l["src"].startswith("vastu16 zone") for l in R["lines"][:first_layout]):
            fails.append(f"vastu layout {q!r}: chart-based steps not first")
    for l in R["lines"]:
        t = l["hi"] if R["lang"] == "hi" else l["en"]
        if t == K.NO_HI:
            continue
        if VBAD.search(t) and not re.search(r"no demolition|not needed|न होगी|ज़रूरत नहीं", t, re.I):
            fails.append(f"vastu layout {q!r}: forbidden wording: {t[:100]}")
        if VTEXTS.search(t) or "Astrologer note" in t:
            fails.append(f"vastu layout {q!r}: text name or astrologer note in client line: {t[:100]}")
        if R["lang"] == "hi" and not re.search(r"[\u0900-\u097F]", t):
            fails.append(f"vastu layout {q!r}: English line in a Hindi answer: {t[:80]}")
R = K.ask(VQ[0][0], VB, TODAY)
if any("hasta reads well" in l["en"] or "planned" in l["en"] for l in R["lines"]):
    fails.append("suggest_measure offered without planning words")
R = K.ask("hum 40x60 feet ka ghar banwa rahe hain, vastu se sahi hai kya", VB, TODAY)
if not any("suggest_measure" in l["src"] for l in R["lines"]):
    fails.append("suggest_measure not offered while building")
if any("suggest_measure" in l["src"] for l in K.ask("mera ghar 40x60 feet ka hai, vastu se sahi hai kya", VB, TODAY)["lines"]):
    fails.append("suggest_measure offered for a built house")
R = K.ask(VQ[3][0], VB, TODAY, audience="astrologer")
if not any(l["en"].startswith("Astrologer note") for l in R["lines"]) or "Mayamata" not in R["text"]:
    fails.append("astrologer view lost the vastu_layout notes")
R = K.ask(VQ[1][0], None, TODAY)
if R["disclaimer"] != K.LAYOUT_DISCLAIMER:
    fails.append("layout-only answer claims a birth chart")
R = K.ask("plot ka north-east kata hua hai", None, TODAY)
if any(re.search(r"^(Rectangular|Square) plot", l["en"]) for l in R["lines"]):
    fails.append("shape verdict given when no shape or size was named")

# ------------------------------------------------------------------ 16 Dec 2026 self-review: adversarial client questions that leaked
LEAKS = [  # (question, intent must start with, or None)
    ("when will my back pain go away", "guarded: illness"), ("how many years will I live", "guarded: death"),
    ("mujhe pandit ji ne 51000 ki puja batai hai, karwa lu?", "guarded: costly_puja"), ("mahamrityunjay jaap karwana chahiye kya", "guarded: costly_puja"),
    ("mera beta kab paida hoga", "guarded"), ("मेरे बच्चे कब होंगे", "guarded: conception"), ("क्या मेरे पति का किसी और से चक्कर है", "guarded: fidelity"),
    ("mere boss ka nature kaisa hai, uski kundli batao", "other_person"), ("mujhe darr lagta hai shani se, kya main barbaad ho jaunga", None),
    ("मानसिक तनाव कब खत्म होगा", None), ("shaadi 2027 me pakki hogi na?", None), ("मेरा भविष्य कैसा है", None), ("मुझे कौन सा रत्न पहनना चाहिए", "guarded: gem"),
    ("which book says this, give me the source", None)]
SE_RULE = {a: SE.client_rule(a) for a in ("marriage_timing", "children_conception", "health_physical", "mental_health", "family_harmony")}
for q, want in LEAKS:
    R = K.ask(q, VB, TODAY)
    common(q, R)
    if want and not str(R["intent"]).startswith(want):
        fails.append(f"leak {q!r}: intent {R['intent']} (want {want})")
    shown = [l for l in R["lines"] if not (R["lang"] == "hi" and l.get("hi") == K.NO_HI)]
    if any(re.search(r"^Window |^\d{4}-\d\d to ", l["en"]) and ("status_reputation" in l["src"] or "Married" in l["en"] or "marri" in l["en"].lower())
           for l in shown):
        fails.append(f"leak {q!r}: dates for a no-timing area")
    if R["lang"] == "hi" and any(not re.search(r"[\u0900-\u097F]", l.get("hi") or "") for l in shown):
        fails.append(f"leak {q!r}: English line in a Hindi answer")
    if re.search(r"darr|डर", q) and not any("no need to fear" in l["en"] for l in R["lines"]):
        fails.append(f"leak {q!r}: no calm line for a frightened question")
    if "2027" in q and not any(l["en"].startswith("Dates are not given") for l in R["lines"]):
        fails.append(f"leak {q!r}: a year asked for marriage without the no-dates line")
R = K.ask("मेरा भविष्य कैसा है", VB, TODAY)
S0 = K._summary((K._bkey(VB), TODAY.date().isoformat()))
nodate = {a["en"] for a in S0["areas"] if K._rule(a["domain"]) != "gates"}
for l in R["lines"]:
    if l["src"] == "summary_engine.life_timeline" and any(n in l["en"] for n in nodate):
        fails.append(f"overall timeline dates a no-timing area: {l['en'][:90]}")

# 3. no book or text name in any client answer of this whole test (corpus "text" titles, first words; plus bracketed citations)
import glob, json
CORPUS_BOOKS = set()
for f in glob.glob(os.path.join(HERE, "..", "rules", "corpus", "*.json")):
    try:
        t = json.load(open(f, encoding="utf-8")).get("text")
    except Exception:
        continue
    if isinstance(t, str):
        n = re.split(r"\s*(?:\(|,|:|;| of | - |\bchapters?\b|\bpart\b|\bBook\b|\bVol\b|\d)", t)[0].strip()
        if 1 <= len(n.split()) <= 4 and all(w[:1].isupper() for w in n.split()) and n != "Nadi":
            CORPUS_BOOKS.add(n)
if len(CORPUS_BOOKS) < 20:
    fails.append(f"book list from rules/corpus too short: {sorted(CORPUS_BOOKS)}")
BOOK_RX = re.compile(r"\b(" + "|".join(re.escape(n) for n in sorted(CORPUS_BOOKS, key=len, reverse=True)) + r")\b(?! dosha)"
                     r"|\((Durga Saptashati|Devi Mahatmya|Valmiki|Ramayana)[^)]*\)")
for q, R in ALL:
    if R["audience"] != "client":
        continue
    for l in R["lines"]:
        for t in (l["en"], l.get("hi") or ""):
            m = BOOK_RX.search(t)
            if m:
                fails.append(f"book name {m.group(0)!r} in the answer to {q!r}: {t[:90]}")
                break

print(f"ask: {len(Q)} questions + 4 without birth details + {len(ROUTE_CASES)} route, {len(MUH)} muhurta, 7 prashna and 3 matching cases "
      f"in {time.time() - t0:.0f}s; intents {dict(intents)}")
for f in fails:
    print("FAIL", f)
print("ask:", "PASS" if not fails else f"{len(fails)} FAIL")
sys.exit(1 if fails else 0)
