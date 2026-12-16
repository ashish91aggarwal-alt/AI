"""chart_facts: classify (en / Hinglish / Hindi), line shapes, Hindi present, no unsafe words, matches the engine, deterministic."""
import os, re, sys, random
ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "engine")); sys.path.insert(0, os.path.join(ROOT, "rules"))
from chart import BirthData, vedic_chart
import chart_facts as CF

fails = []
def check(n, ok, info=""):
    if not ok: fails.append(f"{n}: {info}")

DEV = re.compile(r"[ऀ-ॿ]")
BAD_EN = re.compile(r"\b(gem|gems|ratna|ruby|pearl|coral|emerald|sapphire|diamond|homa|havan|yagya|gold|cow|brahmins?|death|die|dies|dead|disease\w*|illness|sick|widow\w*|marriage will|childless)\b", re.I)
LATIN = re.compile(r"[A-Za-z][A-Za-z0-9'\-]*")
ALLOWED_LATIN = re.compile(r"^D\d{1,2}$")              # varga codes (D9, D10); digits are not Latin
def latin_words(s): return [w for w in LATIN.findall(s) if not ALLOWED_LATIN.match(w)]
BAD_HI = re.compile(r"मृत्यु(?!ंजय)|मौत|रोग|बीमारी|रत्न|हवन|यज्ञ|विधवा")

CASES = [  # question, kind, planet, house, varga, system
    ("which house is saturn in", "planet_position", "Saturn", None, None, None),
    ("shani kis ghar mein hai", "planet_position", "Saturn", None, None, None),
    ("शनि किस भाव में है", "planet_position", "Saturn", None, None, None),
    ("where is my lagna lord", "planet_position", None, 1, None, None),
    ("what is my ascendant", "lagna", None, None, None, None),
    ("मेरा लग्न क्या है", "lagna", None, None, None, None),
    ("meri rashi kya hai", "moon_sign", None, None, None, None),
    ("what is my moon sign", "moon_sign", "Moon", None, None, None),
    ("what is my sun sign", "sun_sign", "Sun", None, None, None),
    ("mera janma nakshatra aur pada", "nakshatra", None, None, None, None),
    ("मेरा नक्षत्र कौन सा है", "nakshatra", None, None, None, None),
    ("which ayanamsa do you use", "ayanamsa", None, None, None, None),
    ("which is my strongest planet", "shadbala", None, None, None, None),
    ("sabse kamzor grah kaun sa hai", "shadbala", None, None, None, None),
    ("सबसे बलवान ग्रह कौन सा है", "shadbala", None, None, None, None),
    ("bhava bala strongest houses", "bhava_bala", None, None, None, None),
    ("is my 7th house strong", "house_strength", None, 7, None, None),
    ("mera saptam bhav kaisa hai", "house_strength", None, 7, None, None),
    ("दशम भाव कितना मजबूत है", "house_strength", None, 10, None, None),
    ("avastha of mars", "avastha", "Mars", None, None, None),
    ("which yogas are in my chart", "yogas", None, None, None, None),
    ("kaun se yog hai meri kundli me", "yogas", None, None, None, None),
    ("what is my arudha lagna", "arudha", None, None, None, None),
    ("karakamsa", "karakamsa", None, None, None, None),
    ("who is my atmakaraka", "atmakaraka", None, None, None, None),
    ("where is venus in D9", "varga", "Venus", None, "D9", None),
    ("D10 me surya kahan hai", "varga", "Sun", None, "D10", None),
    ("navamsa chart", "varga", None, None, "D9", None),
    ("where is gulika", "upagraha", None, None, None, None),
    ("which dasha am i running", "dasha", None, None, None, "vimshottari"),
    ("current yogini dasha", "dasha", None, None, None, "yogini"),
    ("chara dasha kaun si chal rahi hai", "dasha", None, None, None, "chara"),
    ("meri kaun si mahadasha chal rahi hai", "dasha", None, None, None, "vimshottari"),
    ("narayana dasha", "dasha", None, None, None, "narayana"),
    ("will i get a job this year", None, None, None, None, None),
    ("is my saturn dasha good", None, "Saturn", None, None, None),
]
for q, k, p, h, vg, sy in CASES:
    c = CF.classify(q)
    check("classify kind", c["kind"] == k, (q, c))
    if p: check("classify planet", c["planet"] == p, (q, c))
    if h: check("classify house", c["house"] == h, (q, c))
    if vg: check("classify varga", c["varga"] == vg, (q, c))
    if sy: check("classify system", c["system"] == sy, (q, c))

random.seed(11)
births = [BirthData(1991, 7, 4, 14, 35, 5.5, 23.03, 72.58)] + [
    BirthData(random.randint(1955, 2015), random.randint(1, 12), random.randint(1, 28), random.randint(0, 23), random.randint(0, 59), 5.5,
              random.uniform(9, 31), random.uniform(70, 92)) for _ in range(3)]
QS = [q for q, k, *_ in CASES if k]
ON = "2026-12-15"
for i, b in enumerate(births):
    v = vedic_chart(b)
    P = {x["name"]: x for x in v["planets"]}
    for q in QS:
        if i and "yog" in q:          # the full yoga register is slow; one chart is enough
            continue
        f = CF.facts(b, q, ON)
        check("kind set", f["kind"] is not None, q)
        check("private False", f["private"] is False, q)
        check("has lines", len(f["lines"]) >= 1, q)
        for l in f["lines"]:
            check("line keys", set(l) == {"en", "hi", "src"}, (q, l))
            check("hindi present", bool(DEV.search(l["hi"])), (q, l["hi"]))
            check("no English words in hindi", not latin_words(l["hi"]), (q, latin_words(l["hi"]), l["hi"]))
            check("src present", bool(l["src"].strip()), (q, l))
            check("no unsafe en", not BAD_EN.search(l["en"]), (q, l["en"]))
            check("no unsafe hi", not BAD_HI.search(l["hi"]), (q, l["hi"]))
    # facts agree with the engine
    f = CF.facts(b, "which house is saturn in", ON)
    check("saturn house", f["data"]["position"]["house"] == P["Saturn"]["house"], f["data"])
    check("saturn sign", f["data"]["position"]["sign"] == P["Saturn"]["sign"], f["data"])
    check("lagna", CF.facts(b, "what is my ascendant", ON)["data"]["lagna"] == v["lagna"]["sign"])
    check("moon sign", CF.facts(b, "meri rashi kya hai", ON)["data"]["moon_sign"] == v["moon_sign"])
    n = CF.facts(b, "mera nakshatra", ON)["data"]
    check("nakshatra", (n["nakshatra"], n["pada"]) == (P["Moon"]["nakshatra"], P["Moon"]["pada"]), n)
    s = CF.facts(b, "strongest planet", ON)["data"]
    check("shadbala sorted", [x["ratio"] for x in s["ranking"]] == sorted([x["ratio"] for x in s["ranking"]], reverse=True))
    hs = CF.facts(b, "is my 7th house strong", ON)
    check("7th house care note", any("not a prediction" in l["en"] for l in hs["lines"]), hs["lines"])
    check("7th lord", hs["data"]["lord"] == v["houses"][6]["lord"], hs["data"])
    d = CF.facts(b, "which dasha am i running", ON)["data"]
    check("dasha chain 3", len(d["chain"]) == 3 and d["chain"][0]["start"] <= ON < d["chain"][0]["end"], d)
    for sy in ("yogini", "chara", "narayana", "kalachakra", "ashtottari"):
        d = CF.facts(b, f"{sy} dasha", ON)["data"]
        check(f"{sy} now", d.get("now") and d["now"]["start"] <= ON < d["now"]["end"], (sy, d.get("now")))
    vg = CF.facts(b, "D10 chart", ON)["data"]
    check("varga 9 planets", len(vg["positions"]) == 9 and all(1 <= x["house"] <= 12 for x in vg["positions"].values()), vg)
    check("deterministic", CF.facts(b, "is my 7th house strong", ON) == CF.facts(b, "is my 7th house strong", ON))

# yogas: no sensitive or fear-named yoga in client lines
y = CF.facts(births[0], "which yogas are in my chart", ON)
check("yogas data", "present" in y["data"] and "held_back_sensitive" in y["data"])
check("no fear yoga in lines", not any(CF.FEAR.search(l["en"]) for l in y["lines"]), y["lines"])
check("yoga lines all Hindi", not any(latin_words(l["hi"]) for l in y["lines"]), [l["hi"] for l in y["lines"]])
import yoga_registry as YR, yoga_rules_more as YM
_names = {n for g in YR.ENGINE_CHECKED.values() for n in g} | set(YR.EXTRA) | {r["name"] for r in YM.RULES} | {
    "Nipuna (Budhaditya, Mercury not combust)", "Arudha Dhana (benefic 2nd/11th from AL)", "Sama (Moon panaphara from Sun)"}
check("every yoga name has Hindi", not [n for n in _names if latin_words(CF.yoga_hi(n)) or not DEV.search(CF.yoga_hi(n))],
      [(n, CF.yoga_hi(n)) for n in _names if latin_words(CF.yoga_hi(n))][:5])
check("yoga_hi known", CF.yoga_hi("Raja yoga (kendra-kona lords)") == "राज योग (केंद्र-त्रिकोण के स्वामी)" and CF.yoga_hi("Mangal dosha") == "मंगल दोष",
      (CF.yoga_hi("Raja yoga (kendra-kona lords)"), CF.yoga_hi("Mangal dosha")))
check("not a fact question", CF.facts(births[0], "will i get a job", ON)["lines"] == [])

print("FAILURES:" if fails else "ALL CHECKS PASSED")
for f in fails[:25]: print(" -", f)
sys.exit(1 if fails else 0)
