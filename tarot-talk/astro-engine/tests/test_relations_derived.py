"""relations.derived_reading (bhavat bhavam, engine/bhavat_bhavam.py): relation map, derived houses, care-only areas,
Hindi present, tentative note, no unsafe words, deterministic. (tests/test_relations.py covers the planet graph.)"""
import os, re, sys, random
ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "engine")); sys.path.insert(0, os.path.join(ROOT, "rules"))
from chart import BirthData, vedic_chart, SIGNS, SIGN_LORD
from relations import derived_reading
import bhavat_bhavam as BB

fails = []
def check(n, ok, info=""):
    if not ok: fails.append(f"{n}: {info}")

DEV = re.compile(r"[\u0900-\u097F]")
BAD_EN = re.compile(r"\b(death|die|dies|dead|disease\w*|illness|sick|accident|divorce|widow\w*|childless|miscarriage|surgery|will (marry|have|get)|delay)\b", re.I)
LATIN = re.compile(r"[A-Za-z][A-Za-z0-9'\-]*")
ALLOWED_LATIN = re.compile(r"^D\d{1,2}$")              # varga codes (D9, D10); digits are not Latin
def latin_words(s): return [w for w in LATIN.findall(s) if not ALLOWED_LATIN.match(w)]
BAD_HI = re.compile(r"मृत्यु|मौत|रोग|बीमारी|विधवा|तलाक|दुर्घटना")
ON = "2026-12-15"

KEYS = {"mother": ("mother", 4), "maa": ("mother", 4), "माँ": ("mother", 4), "papa": ("father", 9), "father": ("father", 9),
        "husband": ("spouse", 7), "patni": ("spouse", 7), "son": ("child", 5), "beti": ("child", 5), "second child": ("second_child", 7),
        "elder brother": ("elder_sibling", 11), "badi behen": ("elder_sibling", 11), "younger sister": ("younger_sibling", 3),
        "bhai": ("younger_sibling", 3), "mother-in-law": ("mother_in_law", 10), "saas": ("mother_in_law", 10),
        "father in law": ("father_in_law", 3), "sasur": ("father_in_law", 3), "mama": ("maternal_uncle", 6), "दादी": ("paternal_grandmother", 12)}
for rel, (k, h) in KEYS.items():
    check("relation key", BB.relation_key(rel) == k, (rel, BB.relation_key(rel)))
    check("relation house", BB.RELATIONS[k][0] == h, (rel, k))
# bhavat bhavam consistency: mother-in-law = 4th from 7th, father-in-law = 9th from 7th, second child = 3rd from 5th
check("MIL 4th from 7th", BB.derived_house(7, 4) == 10)
check("FIL 9th from 7th", BB.derived_house(7, 9) == 3)
check("2nd child 3rd from 5th", BB.derived_house(5, 3) == 7)
check("wrap", BB.derived_house(9, 10) == 6 and BB.derived_house(12, 12) == 11)
for a, (k, care) in {"career": ("career", False), "naukri": ("career", False), "paisa": ("money", False), "ghar": ("home", False),
                     "padhai": ("education", False), "health": ("health", True), "sehat": ("health", True), "shaadi": ("marriage", True),
                     "विवाह": ("marriage", True), "bachche": ("children", True), None: ("general", False)}.items():
    check("area key", BB.area_key(a) == (k, care), (a, BB.area_key(a)))

random.seed(21)
births = [BirthData(1991, 7, 4, 14, 35, 5.5, 23.03, 72.58)] + [
    BirthData(random.randint(1955, 2015), random.randint(1, 12), random.randint(1, 28), random.randint(0, 23), random.randint(0, 59), 5.5,
              random.uniform(9, 31), random.uniform(70, 92)) for _ in range(4)]
for b in births:
    v = vedic_chart(b)
    asc = SIGNS.index(v["lagna"]["sign"])
    for rel in ("mother", "father", "spouse", "son", "elder sister", "younger brother", "saas", "sasur", "boss"):
        for area in ("general", "career", "money", "home", "education", "travel", "health", "marriage", "children", "longevity"):
            r = derived_reading(b, rel, area, ON)
            k = BB.relation_key(rel)
            rh = BB.RELATIONS[k][0]
            check("shape", {"relation", "relation_key", "relation_house", "derived_lagna", "area", "care_only", "tentative", "lines", "data"} <= set(r), r.keys())
            check("tentative", r["tentative"] is True)
            check("derived lagna", r["derived_lagna"] == {"natal_house": rh, "sign": SIGNS[(asc + rh - 1) % 12]}, (rel, r["derived_lagna"]))
            for l in r["lines"]:
                check("line keys", set(l) == {"en", "hi", "src"}, l)
                check("hindi", bool(DEV.search(l["hi"])), l["hi"])
                check("no unsafe en", not BAD_EN.search(l["en"]), l["en"])
                check("no unsafe hi", not BAD_HI.search(l["hi"]), l["hi"])
                check("no English words in hindi", not latin_words(l["hi"]), (rel, area, latin_words(l["hi"]), l["hi"]))
            care = area in ("health", "marriage", "children", "longevity")
            check("care flag", r["care_only"] == care, (rel, area))
            if care:
                check("care: no house verdicts", "houses" not in r["data"] and not any("strength rank" in l["en"] or "lord" in l["en"] for l in r["lines"]), r["lines"])
                check("care: says not predicted", any("not predicted" in l["en"] or "never read" in l["en"] for l in r["lines"]), r["lines"])
            else:
                check("tentative note", any("tentative" in l["en"] for l in r["lines"]), r["lines"])
                for x in r["data"]["houses"]:
                    nh = BB.derived_house(rh, x["derived_house"])
                    check("natal house", x["natal_house"] == nh, x)
                    check("lord", x["lord"] == SIGN_LORD[(asc + nh - 1) % 12], x)
                    check("lord from relative", x["lord_derived_house"] == (x["lord_natal_house"] - rh) % 12 + 1, x)
    check("deterministic", derived_reading(b, "mother", "career", ON) == derived_reading(b, "mother", "career", ON))
r = derived_reading(births[0], "neighbour's cat", "career", ON)
check("unknown relation", r["relation_key"] is None and r["lines"] and DEV.search(r["lines"][0]["hi"]), r)

print("FAILURES:" if fails else "ALL CHECKS PASSED")
for f in fails[:25]: print(" -", f)
sys.exit(1 if fails else 0)
