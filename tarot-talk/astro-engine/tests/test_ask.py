"""ask.py: 100+ client questions of every kind (English, Hinglish, Hindi) on fictional charts. Every question must get an
answer; safety and client rules must hold. Run: python3 tests/test_ask.py   (about 10 minutes)"""
import os, re, sys, time, collections
from datetime import datetime
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "engine"))
sys.path.insert(0, os.path.join(HERE, "..", "rules"))
from chart import BirthData
import ask as K, summary_engine as SE, classical_match as CM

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
    if K.DISCLAIMER not in txt and K.DISCLAIMER_HI not in txt:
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

print(f"ask: {len(Q)} questions + 4 without birth details in {time.time() - t0:.0f}s; intents {dict(intents)}")
for f in fails:
    print("FAIL", f)
print("ask:", "PASS" if not fails else f"{len(fails)} FAIL")
sys.exit(1 if fails else 0)
