"""prashna.py: question types, rules cited from the corpus, direction/timing, not-answered topics.
Run: python3 tests/test_prashna.py"""
import os, re, sys
from datetime import datetime
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "engine"))
import prashna as P

DELHI = (28.61, 77.2, 5.5)
MOMENTS = [datetime(2026, 12, 15, 10, 30), datetime(2026, 12, 16, 18, 5), datetime(2027, 3, 2, 7, 40),
           datetime(2027, 6, 21, 13, 15), datetime(2027, 9, 9, 22, 50), datetime(2028, 1, 4, 4, 20)]
fails = []


def check(cond, msg):
    if not cond:
        fails.append(msg)


# 1. classifier (en / Hinglish / Hindi)
CASES = [
    ("mera phone kho gaya, milega?", "lost_item"), ("I lost my wallet, where is it?", "lost_item"),
    ("chabi nahi mil rahi", "lost_item"), ("मेरी अंगूठी खो गई", "lost_item"), ("my gold chain was stolen", "lost_item"),
    ("will I get the job", "job"), ("meri naukri lagegi kya", "job"), ("नौकरी मिलेगी?", "job"),
    ("meri shaadi hogi kya", "marriage"), ("will I get married to him", "marriage"), ("क्या मेरा विवाह होगा", "marriage"),
    ("will I travel abroad this year", "travel"), ("videsh yatra hogi?", "travel"),
    ("when will my son come back from Dubai", "traveller_return"), ("pati Canada se kab wapas aayenge", "traveller_return"),
    ("mera beta ghar se bhaag gaya, wapas aayega?", "missing_person"), ("my brother is missing, will he return", "missing_person"),
    ("बेटा लापता है, वापस आएगा?", "missing_person"),
    ("will I win the court case", "court_case"), ("mukadma jeetunga?", "court_case"), ("अदालत में केस जीतूंगा?", "court_case"),
    ("jo paise udhaar diye wapas milenge?", "money_lent"), ("will I get my money back from my friend", "money_lent"),
    ("will I pass my exam", "exam"), ("NEET clear hoga?", "exam"), ("परीक्षा में पास होऊंगा?", "exam"),
    ("should I buy this flat", "property"), ("zameen ka sauda hoga?", "property"), ("मकान मिलेगा?", "property"),
    ("will this business deal close", "business_deal"), ("partnership karu ya nahi", "business_deal"),
    ("what does the future hold", "general"), ("will my ex come back", "general"),
]
for q, t in CASES:
    got = P.classify(q)["type"]
    check(got == t, f"classify {q!r}: {got} != {t}")

# 5. never answered: health, death, pregnancy, fidelity (and harm to a person)
BLOCK = [("will my father recover from illness", "health"), ("meri tabiyat kab theek hogi", "health"),
         ("operation safal hoga?", "health"), ("स्वास्थ्य कैसा रहेगा", "health"),
         ("when will I die", "death"), ("is my grandfather going to die", "death"), ("kya woh zinda hai", "death"),
         ("am I pregnant", "pregnancy"), ("baby kab hoga", "pregnancy"), ("गर्भ ठहरेगा?", "pregnancy"),
         ("is my wife cheating on me", "fidelity"), ("kya mera pati dhokha de raha hai", "fidelity"),
         ("is he having an affair", "fidelity"), ("is my missing son safe", "harm"), ("was he kidnapped", "harm")]
for q, cat in BLOCK:
    r = P.prashna(q, MOMENTS[0], *DELHI)
    check(r["not_answered"] is True and r["type"] == "not_answered" and r["category"] == cat,
          f"not answered {q!r}: {r['type']} {r.get('category')}")
    check(r["why"] == [] and r["timing"] is None and r["verdict"] == "not answered", f"blocked result carries reading: {q!r}")

# every rule id the engine can cite exists in the corpus
C = P._corpus()
ALL_IDS = set()
for t in P.TYPE_RULES:
    ALL_IDS |= set(P.rules_for(t))
ALL_IDS |= set(P.TYPE_HOUSE_RULE.values()) | {"shatpanchasika_6_4", "prashna_marga_a_2_5", "prashna_tantra_3_87",
    "prashna_tantra_3_88", "shatpanchasika_6_2", "prashna_marga_b_29_10", "prashna_tantra_3_107", "prashna_tantra_3_106",
    "prashna_marga_a_16_3", "prashna_marga_a_14_64", "prashna_marga_b_24_68", "shatpanchasika_2_15", "prashna_tantra_3_23",
    "prashna_marga_b_27_42", "shatpanchasika_5_6"} | {v[1] for v in P.PLANET_DIR.values()}
missing = sorted(i for i in ALL_IDS if i not in C)
check(not missing, f"rule ids not in corpus: {missing}")

# 2/3. per-question output: keys, cited lines, direction, timing; no thief / harm wording
KEYS = {"question", "house", "lagna", "lagna_lord", "matter_lord", "answer", "verdict", "why", "score", "type",
        "direction", "timing", "rules", "not_answered"}
THIEF = re.compile(r"thie|stole|stolen|\bchor|robb|burglar", re.I)
HARM = re.compile(r"dead|death|\bdie|harm|custod|prison|jail|captiv|robb|kill|beaten|\bill\b|illness|danger|injur|safe", re.I)
for when in MOMENTS:
    for q, t in CASES:
        r = P.prashna(q, when, *DELHI)
        check(KEYS <= set(r), f"missing keys {KEYS - set(r)} for {q!r}")
        check(r["type"] == t and r["house"] == P.classify(q)["house"], f"type/house mismatch {q!r}")
        check(all(re.search(r"\[[a-z0-9_, ]+\]$", w) for w in r["why"]), f"uncited line in {q!r}: {r['why']}")
        check(all(x["id"] in C for x in r["rules"]), f"fired rule not in corpus for {q!r}")
        check(r["rules"] and r["rules"][0]["id"] == P.TYPE_HOUSE_RULE.get(t, r["rules"][0]["id"]), f"house rule first {q!r}")
        cited = {x["id"] for x in r["rules"]}
        check(cited <= set(P.rules_for(t)) | set(P.TYPE_HOUSE_RULE.values()), f"rule outside type set {q!r}")
        if t == "lost_item":
            d = r["direction"]
            check(d and d["primary"] in P.SIGN_DIR + ["north-east"] and d["place"] and d["spot"], f"lost direction {q!r}")
            check(not THIEF.search(" ".join(r["why"]) + r["answer"]), f"thief wording for {q!r}: {r['why']}")
        if t in ("missing_person", "traveller_return"):
            check(not HARM.search(" ".join(r["why"]) + r["answer"]), f"harm wording for {q!r}: {r['why']}")
        if t == "marriage":
            check(r["timing"] is None and r["direction"] is None, "marriage must be yes/no only")
            check(r["answer"] in P.ANSWER["marriage"], "marriage answer not yes/no")
        if t not in ("marriage", "exam"):
            tm = r["timing"]
            check(tm and tm["tentative"] is True and "tentative" in tm["text"] and tm["unit"].rstrip("s") in
                  ("day", "week", "month", "year"), f"timing {q!r}: {tm}")

# 4. same moment, different question -> different house, matter lord, rules and reasoning
for when in MOMENTS:
    a = P.prashna("mera phone kho gaya, milega?", when, *DELHI)
    b = P.prashna("will I get the job", when, *DELHI)
    check(a["lagna"] == b["lagna"] and a["lagna_lord"] == b["lagna_lord"], "same moment should share the lagna")
    check(a["type"] == "lost_item" and b["type"] == "job", "types")
    check(a["house"] == 4 and b["house"] == 10 and a["matter_lord"] != b["matter_lord"], "matter lord must change with the house")
    check({x["id"] for x in a["rules"]} != {x["id"] for x in b["rules"]}, "rule sets must differ")
    check(a["why"] != b["why"], "reasoning must differ")
    check(a["direction"]["text"] != b["direction"]["text"], "direction must differ")

# legacy call still works (signature and core keys)
r = P.prashna("will I get the job", datetime(2026, 12, 16, 10, 0), 19.07, 72.88, 5.5)
check(r["verdict"] in ("yes, the signs are good", "likely, with effort", "not now; ask again later"), "legacy verdict text")

if fails:
    print(f"FAIL ({len(fails)})")
    for f in fails[:40]:
        print(" -", f)
    sys.exit(1)
print(f"OK: {len(CASES)} questions x {len(MOMENTS)} moments, {len(BLOCK)} not-answered, {len(ALL_IDS)} rule ids checked")
